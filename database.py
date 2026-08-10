import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class Database:
    def __init__(self, db_path: str = "voleybol.db"):
        self.db_path = db_path
        self.conn = None
        self.connect()
        self.create_tables()

    def connect(self):
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def close(self):
        if self.conn:
            self.conn.close()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ogrenciler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ogrenci_no TEXT UNIQUE NOT NULL,
                ad TEXT NOT NULL,
                soyad TEXT NOT NULL,
                dogum_tarihi DATE,
                telefon TEXT,
                veli_ad TEXT,
                veli_telefon TEXT,
                adres TEXT,
                kayit_tarihi DATETIME DEFAULT CURRENT_TIMESTAMP,
                notlar TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS olcumler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ogrenci_id INTEGER NOT NULL,
                olcum_tipi TEXT NOT NULL,
                deger REAL NOT NULL,
                olcum_tarihi DATE NOT NULL,
                olcum_saati DATETIME NOT NULL,
                basari_durumu BOOLEAN DEFAULT 1,
                FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS seanslar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ogrenci_id INTEGER NOT NULL,
                seans_tarihi DATE NOT NULL,
                seans_tipi TEXT,
                notlar TEXT,
                FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_ogrenci_no ON ogrenciler(ogrenci_no)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_olcum_ogrenci ON olcumler(ogrenci_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_olcum_tip ON olcumler(olcum_tipi)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_olcum_tarih ON olcumler(olcum_tarihi)
        """)

        self.conn.commit()

    def ogrenci_ekle(self, ogrenci_no: str, ad: str, soyad: str, 
                     dogum_tarihi: str = None, telefon: str = None,
                     veli_ad: str = None, veli_telefon: str = None,
                     adres: str = None, notlar: str = None) -> int:
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO ogrenciler 
                (ogrenci_no, ad, soyad, dogum_tarihi, telefon, veli_ad, veli_telefon, adres, notlar)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (ogrenci_no, ad, soyad, dogum_tarihi, telefon, veli_ad, veli_telefon, adres, notlar))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def ogrenci_getir(self, ogrenci_no: str = None, ogrenci_id: int = None) -> Optional[Dict]:
        cursor = self.conn.cursor()
        if ogrenci_no:
            cursor.execute("SELECT * FROM ogrenciler WHERE ogrenci_no = ?", (ogrenci_no,))
        elif ogrenci_id:
            cursor.execute("SELECT * FROM ogrenciler WHERE id = ?", (ogrenci_id,))
        else:
            return None
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

    def ogrenci_guncelle(self, ogrenci_id: int, **kwargs) -> bool:
        cursor = self.conn.cursor()
        update_fields = []
        values = []
        
        for key, value in kwargs.items():
            if key in ['ogrenci_no', 'ad', 'soyad', 'dogum_tarihi', 'telefon', 
                      'veli_ad', 'veli_telefon', 'adres', 'notlar']:
                update_fields.append(f"{key} = ?")
                values.append(value)
        
        if not update_fields:
            return False
        
        values.append(ogrenci_id)
        query = f"UPDATE ogrenciler SET {', '.join(update_fields)} WHERE id = ?"
        
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def ogrenci_sil(self, ogrenci_id: int) -> bool:
        cursor = self.conn.cursor()
        
        cursor.execute("DELETE FROM olcumler WHERE ogrenci_id = ?", (ogrenci_id,))
        cursor.execute("DELETE FROM seanslar WHERE ogrenci_id = ?", (ogrenci_id,))
        cursor.execute("DELETE FROM ogrenciler WHERE id = ?", (ogrenci_id,))
        
        self.conn.commit()
        return cursor.rowcount > 0

    def tum_ogrenciler(self) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM ogrenciler ORDER BY ad, soyad")
        return [dict(row) for row in cursor.fetchall()]

    def ogrenci_ara(self, arama: str) -> List[Dict]:
        cursor = self.conn.cursor()
        arama_pattern = f"%{arama}%"
        cursor.execute("""
            SELECT * FROM ogrenciler 
            WHERE ad LIKE ? OR soyad LIKE ? OR ogrenci_no LIKE ?
            ORDER BY ad, soyad
        """, (arama_pattern, arama_pattern, arama_pattern))
        return [dict(row) for row in cursor.fetchall()]

    def olcum_ekle(self, ogrenci_id: int, olcum_tipi: str, deger: float, 
                   basari_durumu: bool = True) -> int:
        now = datetime.now()
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO olcumler (ogrenci_id, olcum_tipi, deger, olcum_tarihi, olcum_saati, basari_durumu)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (ogrenci_id, olcum_tipi, deger, str(now.date()), str(now.time()), 1 if basari_durumu else 0))
        self.conn.commit()
        return cursor.lastrowid

    def ogrenci_olcumleri(self, ogrenci_id: int, olcum_tipi: str = None) -> List[Dict]:
        cursor = self.conn.cursor()
        if olcum_tipi:
            cursor.execute("""
                SELECT * FROM olcumler 
                WHERE ogrenci_id = ? AND olcum_tipi = ?
                ORDER BY olcum_tarihi DESC, olcum_saati DESC
            """, (ogrenci_id, olcum_tipi))
        else:
            cursor.execute("""
                SELECT * FROM olcumler 
                WHERE ogrenci_id = ?
                ORDER BY olcum_tarihi DESC, olcum_saati DESC
            """, (ogrenci_id,))
        results = []
        for row in cursor.fetchall():
            row_dict = dict(row)
            row_dict['basari_durumu'] = bool(row_dict['basari_durumu'])
            results.append(row_dict)
        return results

    def en_iyi_olcumler(self, ogrenci_id: int) -> Dict:
        cursor = self.conn.cursor()
        
        result = {}
        
        for tip in ['boy', 'el_yuksekligi', 'smac_yuksekligi']:
            cursor.execute("""
                SELECT MAX(deger) as max_deger 
                FROM olcumler 
                WHERE ogrenci_id = ? AND olcum_tipi = ? AND basari_durumu = 1
            """, (ogrenci_id, tip))
            row = cursor.fetchone()
            if row and row['max_deger']:
                result[tip] = row['max_deger']
            else:
                result[tip] = None
        
        return result

    def ogrenci_bilgileri_ve_olcumler(self, ogrenci_no: str) -> Optional[Dict]:
        ogrenci = self.ogrenci_getir(ogrenci_no=ogrenci_no)
        if not ogrenci:
            return None
        
        en_iyi = self.en_iyi_olcumler(ogrenci['id'])
        
        return {
            'id': ogrenci['id'],
            'ad': ogrenci['ad'],
            'soyad': ogrenci['soyad'],
            'ogrenci_no': ogrenci['ogrenci_no'],
            'en_boy': en_iyi.get('boy'),
            'en_el': en_iyi.get('el_yuksekligi'),
            'en_smac': en_iyi.get('smac_yuksekligi')
        }

    def seans_ekle(self, ogrenci_id: int, seans_tipi: str, notlar: str = None) -> int:
        now = datetime.now()
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO seanslar (ogrenci_id, seans_tarihi, seans_tipi, notlar)
            VALUES (?, ?, ?, ?)
        """, (ogrenci_id, str(now.date()), seans_tipi, notlar))
        self.conn.commit()
        return cursor.lastrowid

    def istatistik_ozeti(self) -> Dict:
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as toplam FROM ogrenciler")
        toplam_ogrenci = cursor.fetchone()['toplam']
        
        cursor.execute("SELECT COUNT(*) as toplam FROM olcumler")
        toplam_olcum = cursor.fetchone()['toplam']
        
        cursor.execute("""
            SELECT COUNT(*) as toplam FROM olcumler 
            WHERE olcum_tarihi = DATE('now')
        """)
        bugunki_olcumler = cursor.fetchone()['toplam']
        
        return {
            'toplam_ogrenci': toplam_ogrenci,
            'toplam_olcum': toplam_olcum,
            'bugunki_olcumler': bugunki_olcumler
        }

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
