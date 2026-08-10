import socket
import json
import threading
import logging
from typing import Callable, Optional
from database import Database


class VoleybolServer:
    def __init__(self, host: str = '0.0.0.0', port: int = 5000, db: Database = None):
        self.host = host
        self.port = port
        self.db = db
        self.server_socket = None
        self.running = False
        self.logger = self._setup_logger()
        
        self.handlers = {
            'ogrenci_sorgula': self._handle_ogrenci_sorgula,
            'olcum_kaydet': self._handle_olcum_kaydet,
            'ogrenci_olcumleri': self._handle_ogrenci_olcumleri,
            'en_iyi_olcumler': self._handle_en_iyi_olcumler,
            'ping': self._handle_ping
        }

    def _setup_logger(self):
        logger = logging.getLogger('VoleybolServer')
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        return logger

    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            self.logger.info(f"Server başlatıldı: {self.host}:{self.port}")
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    self.logger.info(f"Bağlantı kabul edildi: {address}")
                    
                    client_thread = threading.Thread(
                        target=self._handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except Exception as e:
                    if self.running:
                        self.logger.error(f"Bağlantı hatası: {e}")
                        
        except Exception as e:
            self.logger.error(f"Server başlatma hatası: {e}")
        finally:
            self.stop()

    def stop(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        self.logger.info("Server durduruldu")

    def _handle_client(self, client_socket: socket.socket, address: tuple):
        try:
            while self.running:
                data = client_socket.recv(4096)
                if not data:
                    break
                
                try:
                    request = json.loads(data.decode('utf-8'))
                    self.logger.info(f"İstek alındı: {request.get('istem')} - {address}")
                    
                    response = self._process_request(request)
                    
                    response_json = json.dumps(response, ensure_ascii=False).encode('utf-8')
                    client_socket.sendall(response_json)
                    
                except json.JSONDecodeError as e:
                    error_response = {
                        'durum': 'hata',
                        'mesaj': 'Geçersiz JSON formatı',
                        'detay': str(e)
                    }
                    client_socket.sendall(json.dumps(error_response, ensure_ascii=False).encode('utf-8'))
                    
                except Exception as e:
                    error_response = {
                        'durum': 'hata',
                        'mesaj': 'İstek işleme hatası',
                        'detay': str(e)
                    }
                    client_socket.sendall(json.dumps(error_response, ensure_ascii=False).encode('utf-8'))
                    
        except Exception as e:
            self.logger.error(f"Client hatası ({address}): {e}")
        finally:
            client_socket.close()
            self.logger.info(f"Bağlantı kapatıldı: {address}")

    def _process_request(self, request: dict) -> dict:
        istem = request.get('istem')
        
        if not istem:
            return {
                'durum': 'hata',
                'mesaj': 'İstem tipi belirtilmedi'
            }
        
        handler = self.handlers.get(istem)
        
        if not handler:
            return {
                'durum': 'hata',
                'mesaj': f'Bilinmeyen istem tipi: {istem}'
            }
        
        try:
            return handler(request)
        except Exception as e:
            self.logger.error(f"Handler hatası ({istem}): {e}")
            return {
                'durum': 'hata',
                'mesaj': f'İşlem hatası: {str(e)}'
            }

    def _handle_ogrenci_sorgula(self, request: dict) -> dict:
        ogrenci_no = request.get('ogrenci_no')
        
        if not ogrenci_no:
            return {
                'durum': 'hata',
                'mesaj': 'Öğrenci numarası gerekli'
            }
        
        ogrenci_bilgileri = self.db.ogrenci_bilgileri_ve_olcumler(ogrenci_no)
        
        if not ogrenci_bilgileri:
            return {
                'durum': 'bulunamadi',
                'mesaj': 'Öğrenci bulunamadı'
            }
        
        return {
            'durum': 'basarili',
            'ogrenci': ogrenci_bilgileri
        }

    def _handle_olcum_kaydet(self, request: dict) -> dict:
        ogrenci_id = request.get('ogrenci_id')
        olcum_tipi = request.get('olcum_tipi')
        deger = request.get('deger')
        basari = request.get('basari', True)
        
        if not all([ogrenci_id, olcum_tipi, deger is not None]):
            return {
                'durum': 'hata',
                'mesaj': 'Eksik parametreler'
            }
        
        if olcum_tipi not in ['boy', 'el_yuksekligi', 'smac_yuksekligi']:
            return {
                'durum': 'hata',
                'mesaj': 'Geçersiz ölçüm tipi'
            }
        
        try:
            olcum_id = self.db.olcum_ekle(ogrenci_id, olcum_tipi, deger, basari)
            
            return {
                'durum': 'basarili',
                'olcum_id': olcum_id,
                'mesaj': 'Ölçüm kaydedildi'
            }
            
        except Exception as e:
            return {
                'durum': 'hata',
                'mesaj': f'Ölçüm kaydetme hatası: {str(e)}'
            }

    def _handle_ogrenci_olcumleri(self, request: dict) -> dict:
        ogrenci_id = request.get('ogrenci_id')
        olcum_tipi = request.get('olcum_tipi')
        
        if not ogrenci_id:
            return {
                'durum': 'hata',
                'mesaj': 'Öğrenci ID gerekli'
            }
        
        olcumler = self.db.ogrenci_olcumleri(ogrenci_id, olcum_tipi)
        
        return {
            'durum': 'basarili',
            'olcumler': olcumler
        }

    def _handle_en_iyi_olcumler(self, request: dict) -> dict:
        ogrenci_id = request.get('ogrenci_id')
        
        if not ogrenci_id:
            return {
                'durum': 'hata',
                'mesaj': 'Öğrenci ID gerekli'
            }
        
        en_iyi = self.db.en_iyi_olcumler(ogrenci_id)
        
        return {
            'durum': 'basarili',
            'en_iyi_olcumler': en_iyi
        }

    def _handle_ping(self, request: dict) -> dict:
        return {
            'durum': 'basarili',
            'mesaj': 'pong',
            'timestamp': request.get('timestamp')
        }


def start_server_thread(host: str = '0.0.0.0', port: int = 5000, db: Database = None) -> threading.Thread:
    server = VoleybolServer(host, port, db)
    server_thread = threading.Thread(target=server.start, daemon=True)
    server_thread.start()
    return server_thread
