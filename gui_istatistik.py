import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List
from database import Database
from datetime import datetime, timedelta


class VoleybolIstatistikleri:
    def __init__(self, db: Database):
        self.db = db

    def ogrenci_gelisim_grafikleri(self, ogrenci_id: int) -> Dict:
        ogrenci = self.db.ogrenci_getir(ogrenci_id=ogrenci_id)
        if not ogrenci:
            return None

        olcumler = self.db.ogrenci_olcumleri(ogrenci_id)
        
        grafik_verileri = {
            'boy': {'tarihler': [], 'degerler': []},
            'el_yuksekligi': {'tarihler': [], 'degerler': []},
            'smac_yuksekligi': {'tarihler': [], 'degerler': []}
        }

        for olcum in olcumler:
            tip = olcum['olcum_tipi']
            if tip in grafik_verileri:
                grafik_verileri[tip]['tarihler'].append(olcum['olcum_tarihi'])
                grafik_verileri[tip]['degerler'].append(olcum['deger'])

        en_iyi = self.db.en_iyi_olcumler(ogrenci_id)
        
        return {
            'ogrenci': ogrenci,
            'grafik_verileri': grafik_verileri,
            'en_iyi': en_iyi,
            'toplam_olcum': len(olcumler)
        }

    def ogrenci_detayli_istatistik(self, ogrenci_id: int) -> Dict:
        try:
            ogrenci = self.db.ogrenci_getir(ogrenci_id=ogrenci_id)
            if not ogrenci:
                return None

            olcumler = self.db.ogrenci_olcumleri(ogrenci_id)
            en_iyi = self.db.en_iyi_olcumler(ogrenci_id)

            istatistikler = {
                'ogrenci_adi': f"{ogrenci['ad']} {ogrenci['soyad']}",
                'ogrenci_no': ogrenci['ogrenci_no'],
                'kayit_tarihi': ogrenci['kayit_tarihi'],
                'en_iyi_dereceler': en_iyi,
                'olcum_sayilari': {},
                'ortalama_degerler': {},
                'gelisim_durumu': {},
                'son_olcumler': {},
                'basari_orani': {}
            }

            for tip in ['boy', 'el_yuksekligi', 'smac_yuksekligi']:
                tip_olcumler = [o for o in olcumler if o['olcum_tipi'] == tip]
                
                if tip_olcumler:
                    istatistikler['olcum_sayilari'][tip] = len(tip_olcumler)
                    
                    degerler = [o['deger'] for o in tip_olcumler]
                    istatistikler['ortalama_degerler'][tip] = sum(degerler) / len(degerler)
                    
                    basarili_olcumler = [o for o in tip_olcumler if o['basari_durumu']]
                    istatistikler['basari_orani'][tip] = len(basarili_olcumler) / len(tip_olcumler) * 100 if tip_olcumler else 0
                    
                    if len(tip_olcumler) > 1:
                        ilk = tip_olcumler[-1]['deger']
                        son = tip_olcumler[0]['deger']
                        gelisim = son - ilk
                        istatistikler['gelisim_durumu'][tip] = {
                            'fark': gelisim,
                            'yuzde': (gelisim / ilk * 100) if ilk > 0 else 0
                        }
                    
                    istatistikler['son_olcumler'][tip] = tip_olcumler[0]
                else:
                    istatistikler['olcum_sayilari'][tip] = 0
                    istatistikler['ortalama_degerler'][tip] = 0
                    istatistikler['basari_orani'][tip] = 0

            return istatistikler
        except Exception as e:
            print(f"İstatistik hesaplama hatası: {str(e)}")
            return None

    def takim_istatistikleri(self) -> Dict:
        ogrenciler = self.db.tum_ogrenciler()
        
        toplam_istatistik = {
            'toplam_ogrenci': len(ogrenciler),
            'ortalama_boy': 0,
            'ortalama_el_yuksekligi': 0,
            'ortalama_smac_yuksekligi': 0,
            'en_iyi_boy': 0,
            'en_iyi_el': 0,
            'en_iyi_smac': 0,
            'toplam_olcum': 0,
            'ogrenci_dağılımı': {'boy': [], 'el': [], 'smac': []}
        }

        boy_degerleri = []
        el_degerleri = []
        smac_degerleri = []

        for ogrenci in ogrenciler:
            en_iyi = self.db.en_iyi_olcumler(ogrenci['id'])
            
            if en_iyi.get('boy'):
                boy_degerleri.append(en_iyi['boy'])
                toplam_istatistik['ogrenci_dağılımı']['boy'].append({
                    'ad': f"{ogrenci['ad']} {ogrenci['soyad']}",
                    'deger': en_iyi['boy']
                })
            
            if en_iyi.get('el_yuksekligi'):
                el_degerleri.append(en_iyi['el_yuksekligi'])
                toplam_istatistik['ogrenci_dağılımı']['el'].append({
                    'ad': f"{ogrenci['ad']} {ogrenci['soyad']}",
                    'deger': en_iyi['el_yuksekligi']
                })
            
            if en_iyi.get('smac_yuksekligi'):
                smac_degerleri.append(en_iyi['smac_yuksekligi'])
                toplam_istatistik['ogrenci_dağılımı']['smac'].append({
                    'ad': f"{ogrenci['ad']} {ogrenci['soyad']}",
                    'deger': en_iyi['smac_yuksekligi']
                })

        if boy_degerleri:
            toplam_istatistik['ortalama_boy'] = sum(boy_degerleri) / len(boy_degerleri)
            toplam_istatistik['en_iyi_boy'] = max(boy_degerleri)
        
        if el_degerleri:
            toplam_istatistik['ortalama_el_yuksekligi'] = sum(el_degerleri) / len(el_degerleri)
            toplam_istatistik['en_iyi_el'] = max(el_degerleri)
        
        if smac_degerleri:
            toplam_istatistik['ortalama_smac_yuksekligi'] = sum(smac_degerleri) / len(smac_degerleri)
            toplam_istatistik['en_iyi_smac'] = max(smac_degerleri)

        istatistik_ozeti = self.db.istatistik_ozeti()
        toplam_istatistik['toplam_olcum'] = istatistik_ozeti['toplam_olcum']

        return toplam_istatistik

    def aylik_olcum_raporu(self, ay: int, yil: int) -> Dict:
        cursor = self.db.conn.cursor()
        
        ay_baslangic = f"{yil}-{ay:02d}-01"
        if ay < 12:
            sonraki_ay = ay + 1
            sonraki_yil = yil
            ay_bitis = f"{sonraki_yil}-{sonraki_ay:02d}-01"
        else:
            sonraki_ay = 1
            sonraki_yil = yil + 1
            ay_bitis = f"{sonraki_yil}-{sonraki_ay:02d}-01"

        try:
            cursor.execute("""
                SELECT o.olcum_tipi as tip, COUNT(*) as sayi, AVG(o.deger) as ortalama, MAX(o.deger) as max
                FROM olcumler o
                WHERE o.olcum_tarihi >= ? AND o.olcum_tarihi < ?
                GROUP BY o.olcum_tipi
            """, (ay_baslangic, ay_bitis))

            results = cursor.fetchall()
            
            aylik_istatistik = {
                'ay': ay,
                'yil': yil,
                'toplam_olcum': 0,
                'detay': {}
            }

            for row in results:
                tip = row['tip']
                aylik_istatistik['detay'][tip] = {
                    'sayi': row['sayi'],
                    'ortalama': row['ortalama'],
                    'max': row['max']
                }
                aylik_istatistik['toplam_olcum'] += row['sayi']

            return aylik_istatistik
        except Exception as e:
            return {
                'ay': ay,
                'yil': yil,
                'toplam_olcum': 0,
                'detay': {},
                'hata': str(e)
            }


class IstatistikEkrani(tk.Toplevel):
    def __init__(self, parent, db: Database):
        super().__init__(parent)
        self.db = db
        self.istatistik = VoleybolIstatistikleri(db)
        self.title("Voleybol İstatistikleri")
        self.geometry("1200x800")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.create_widgets()
        self.center_window()
        self.grab_set()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def on_closing(self):
        self.destroy()

    def create_widgets(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.create_takim_istatistikleri_tab(notebook)
        self.create_ogrenci_istatistikleri_tab(notebook)
        self.create_gelisim_grafikleri_tab(notebook)

    def create_takim_istatistikleri_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Takım İstatistikleri")

        ttk.Label(frame, text="Takım Genel İstatistikleri", font=('Arial', 16, 'bold')).pack(pady=(0, 20))

        self.takim_istatistik_frame = ttk.Frame(frame)
        self.takim_istatistik_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Button(frame, text="Yenile", command=self.takim_istatistiklerini_guncelle).pack(pady=10)
        
        self.takim_istatistiklerini_guncelle()

    def takim_istatistiklerini_guncelle(self):
        for widget in self.takim_istatistik_frame.winfo_children():
            widget.destroy()

        istatistik = self.istatistik.takim_istatistikleri()

        # Üst panel: Sayısal bilgiler
        info_frame = ttk.LabelFrame(self.takim_istatistik_frame, text="Genel Bilgiler", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 10))

        bilgiler = [
            f"Toplam Öğrenci: {istatistik['toplam_ogrenci']}",
            f"Toplam Ölçüm: {istatistik['toplam_olcum']}",
            f"Ortalama Boy: {istatistik['ortalama_boy']:.1f} cm",
            f"Ortalama El Yüksekliği: {istatistik['ortalama_el_yuksekligi']:.1f} cm",
            f"Ortalama Smaç Yüksekliği: {istatistik['ortalama_smac_yuksekligi']:.1f} cm",
            f"En İyi Boy: {istatistik['en_iyi_boy']} cm",
            f"En İyi El Yüksekliği: {istatistik['en_iyi_el']} cm",
            f"En İyi Smaç Yüksekliği: {istatistik['en_iyi_smac']} cm"
        ]

        for bilgi in bilgiler:
            ttk.Label(info_frame, text=bilgi, font=('Arial', 10)).pack(anchor=tk.W, pady=2)

        # Görsel panel
        try:
            visual_frame = ttk.Frame(self.takim_istatistik_frame)
            visual_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

            # Çubuk grafik - En iyi dereceler
            en_iyi_data = {
                'Boy': istatistik['en_iyi_boy'],
                'El Yüksekliği': istatistik['en_iyi_el'],
                'Smaç Yüksekliği': istatistik['en_iyi_smac']
            }
            self.create_canvas_bar_chart(visual_frame, en_iyi_data, "En İyi Dereceler (cm)")

            # Pasta grafik - Ölçüm dağılımı
            olcum_dagilimi = {
                'Boy': istatistik['toplam_ogrenci'] if istatistik['en_iyi_boy'] > 0 else 0,
                'El': len(istatistik['ogrenci_dağılımı']['el']),
                'Smaç': len(istatistik['ogrenci_dağılımı']['smac'])
            }
            self.create_canvas_pie_chart(visual_frame, olcum_dagilimi, "Ölçüm Dağılımı")
        except Exception as e:
            print(f"Görsel panel hatası: {str(e)}")
            pass

        # Tablo frame
        tablo_frame = ttk.LabelFrame(self.takim_istatistik_frame, text="En İyi Dereceler - Sıralama", padding="10")
        tablo_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        columns = ('sira', 'ad', 'boy', 'el', 'smac')
        self.agac = ttk.Treeview(tablo_frame, columns=columns, show='headings')
        
        self.agac.heading('sira', text='Sıra')
        self.agac.heading('ad', text='Öğrenci Adı')
        self.agac.heading('boy', text='Boy (cm)')
        self.agac.heading('el', text='El Yüksekliği (cm)')
        self.agac.heading('smac', text='Smaç Yüksekliği (cm)')
        
        self.agac.column('sira', width=50)
        self.agac.column('ad', width=200)
        self.agac.column('boy', width=100)
        self.agac.column('el', width=120)
        self.agac.column('smac', width=120)
        
        scrollbar = ttk.Scrollbar(tablo_frame, orient=tk.VERTICAL, command=self.agac.yview)
        self.agac.configure(yscrollcommand=scrollbar.set)
        
        self.agac.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        ogrenciler = self.db.tum_ogrenciler()
        for i, ogrenci in enumerate(ogrenciler, 1):
            en_iyi = self.db.en_iyi_olcumler(ogrenci['id'])
            self.agac.insert('', tk.END, values=(
                i,
                f"{ogrenci['ad']} {ogrenci['soyad']}",
                f"{en_iyi.get('boy', '-')}",
                f"{en_iyi.get('el_yuksekligi', '-')}",
                f"{en_iyi.get('smac_yuksekligi', '-')}"
            ))

    def create_ogrenci_istatistikleri_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Öğrenci İstatistikleri")

        ttk.Label(frame, text="Öğrenci Detaylı İstatistikleri", font=('Arial', 16, 'bold')).pack(pady=(0, 20))

        secim_frame = ttk.Frame(frame)
        secim_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(secim_frame, text="Öğrenci Seç:").pack(side=tk.LEFT, padx=5)
        
        ogrenciler = self.db.tum_ogrenciler()
        ogrenci_listesi = [f"{o['ogrenci_no']} - {o['ad']} {o['soyad']}" for o in ogrenciler]
        
        self.ogrenci_secimi = ttk.Combobox(secim_frame, values=ogrenci_listesi, state='readonly', width=40)
        self.ogrenci_secimi.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(secim_frame, text="Göster", command=self.ogrenci_istatistiklerini_goster).pack(side=tk.LEFT, padx=5)

        self.ogrenci_istatistik_frame = ttk.Frame(frame)
        self.ogrenci_istatistik_frame.pack(fill=tk.BOTH, expand=True)

    def ogrenci_istatistiklerini_goster(self):
        try:
            secim = self.ogrenci_secimi.get()
            if not secim:
                return

            ogrenci_no = secim.split(' - ')[0]
            ogrenci = self.db.ogrenci_getir(ogrenci_no=ogrenci_no)
            
            if not ogrenci:
                return

            for widget in self.ogrenci_istatistik_frame.winfo_children():
                widget.destroy()

            istatistik = self.istatistik.ogrenci_detayli_istatistik(ogrenci['id'])
            
            if not istatistik:
                ttk.Label(self.ogrenci_istatistik_frame, text="İstatistik hesaplanamadı.", 
                         font=('Arial', 12), foreground='red').pack(pady=20)
                return

            bilgi_frame = ttk.LabelFrame(self.ogrenci_istatistik_frame, text="Öğrenci Bilgileri", padding="10")
            bilgi_frame.pack(fill=tk.X, pady=(0, 10))

            bilgiler = [
                f"Öğrenci: {istatistik.get('ogrenci_adi', 'N/A')}",
                f"Öğrenci No: {istatistik.get('ogrenci_no', 'N/A')}",
                f"Kayıt Tarihi: {istatistik.get('kayit_tarihi', 'N/A')}"
            ]

            for bilgi in bilgiler:
                ttk.Label(bilgi_frame, text=bilgi, font=('Arial', 10)).pack(anchor=tk.W, pady=2)

            detay_frame = ttk.LabelFrame(self.ogrenci_istatistik_frame, text="Detaylı İstatistikler", padding="10")
            detay_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

            tip_isimleri = {
                'boy': 'Boy',
                'el_yuksekligi': 'El Yüksekliği',
                'smac_yuksekligi': 'Smaç Yüksekliği'
            }

            for tip in ['boy', 'el_yuksekligi', 'smac_yuksekligi']:
                tip_frame = ttk.LabelFrame(detay_frame, text=tip_isimleri[tip], padding="10")
                tip_frame.pack(fill=tk.X, pady=5)

                # İç frame: sol tarafta bilgiler, sağ tarafta grafik
                inner_frame = ttk.Frame(tip_frame)
                inner_frame.pack(fill=tk.BOTH, expand=True)

                # Sol taraf: metin bilgileri
                info_frame = ttk.Frame(inner_frame)
                info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

                try:
                    olcum_sayisi = istatistik.get('olcum_sayilari', {}).get(tip, 0)
                    ortalama = istatistik.get('ortalama_degerler', {}).get(tip, 0)
                    en_iyi = istatistik.get('en_iyi_dereceler', {}).get(tip, '-')
                    basari_orani = istatistik.get('basari_orani', {}).get(tip, 0)

                    detaylar = [
                        f"Ölçüm Sayısı: {olcum_sayisi}",
                        f"Ortalama: {ortalama:.1f} cm" if ortalama > 0 else "Ortalama: -",
                        f"En İyi: {en_iyi} cm" if en_iyi and en_iyi != '-' else "En İyi: -",
                        f"Başarı Oranı: %{basari_orani:.1f}" if basari_orani > 0 else "Başarı Oranı: -"
                    ]

                    gelisim_durumu = istatistik.get('gelisim_durumu', {})
                    if tip in gelisim_durumu and gelisim_durumu[tip]:
                        gelisim = gelisim_durumu[tip]
                        detaylar.append(f"Gelişim: {gelisim['fark']:+.1f} cm (%{gelisim['yuzde']:+.1f})")

                    for detay in detaylar:
                        ttk.Label(info_frame, text=detay, font=('Arial', 9)).pack(anchor=tk.W, pady=1)
                
                except Exception as e:
                    ttk.Label(info_frame, text=f"İstatistik hesaplanamadı: {str(e)}", 
                             font=('Arial', 9), foreground='red').pack(anchor=tk.W, pady=1)

                # Sağ taraf: zaman serisi grafiği
                try:
                    color = '#3498db' if tip == 'boy' else '#e74c3c' if tip == 'el_yuksekligi' else '#2ecc71'
                    ogrenci_olcumleri = self.db.ogrenci_olcumleri(ogrenci['id'])
                    tip_olcumler = [o for o in ogrenci_olcumleri if o['olcum_tipi'] == tip]
                    
                    if tip_olcumler:
                        self.create_timeline_chart(inner_frame, tip_olcumler, "Zaman Grafiği", color)
                except Exception as e:
                    print(f"Zaman grafiği hatası: {str(e)}")
                    pass

            # Görsel istatistikler ekle
            try:
                visual_frame = ttk.Frame(self.ogrenci_istatistik_frame)
                visual_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

                # Çubuk grafik - En iyi dereceler
                en_iyi_data = {
                    'Boy': istatistik.get('en_iyi_dereceler', {}).get('boy', 0),
                    'El Yüksekliği': istatistik.get('en_iyi_dereceler', {}).get('el_yuksekligi', 0),
                    'Smaç Yüksekliği': istatistik.get('en_iyi_dereceler', {}).get('smac_yuksekligi', 0)
                }
                self.create_canvas_bar_chart(visual_frame, en_iyi_data, "En İyi Dereceler (cm)", width=300, height=200)

                # İlerleme çubukları - Başarı oranları
                basari_data = {
                    'Boy': istatistik.get('basari_orani', {}).get('boy', 0),
                    'El Yüksekliği': istatistik.get('basari_orani', {}).get('el_yuksekligi', 0),
                    'Smaç Yüksekliği': istatistik.get('basari_orani', {}).get('smac_yuksekligi', 0)
                }
                self.create_progress_bars(visual_frame, basari_data, "Başarı Oranları")

            except Exception as e:
                print(f"Öğrenci görsel istatistik hatası: {str(e)}")
                pass

        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"İstatistik hatası: {str(e)}")
            return

    def create_canvas_bar_chart(self, parent, data: Dict, title: str, width: int = 400, height: int = 250):
        """Tablo tabanlı çubuk görselleştirme (daha güvenli)"""
        canvas_frame = ttk.LabelFrame(parent, text=title, padding="10")
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        if not data or all(v == 0 for v in data.values()):
            ttk.Label(canvas_frame, text="Veri Yok", font=('Arial', 12), foreground='#6c757d').pack(pady=20)
            return canvas_frame
        
        max_value = max(data.values()) if data.values() else 1
        
        # Tablo tabanlı çubuk görselleştirme
        table_frame = ttk.Frame(canvas_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        for label, value in data.items():
            if value == 0:
                continue
            
            row_frame = ttk.Frame(table_frame)
            row_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(row_frame, text=label, width=20, font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=10)
            
            # Progress bar container
            progress_frame = ttk.Frame(row_frame, width=300)
            progress_frame.pack(side=tk.LEFT, padx=10)
            
            # Progress bar (tablo tabanlı)
            progress_frame.configure(height=30)
            canvas = tk.Canvas(progress_frame, width=300, height=30, bg='#e9ecef', highlightthickness=0)
            canvas.pack(fill=tk.BOTH, expand=True)
            
            # Background
            canvas.create_rectangle(0, 0, 300, 30, fill='#e9ecef', outline='#ced4da', width=2)
            
            # Progress bar
            bar_width = (value / max_value) * 280
            color = '#3498db' if label == 'Boy' else '#e74c3c' if label == 'El Yüksekliği' else '#2ecc71'
            canvas.create_rectangle(0, 0, bar_width, 30, fill=color, outline='#212529', width=2)
            
            # Value text
            ttk.Label(row_frame, text=f"{value:.1f} cm", width=12, 
                     font=('Arial', 10, 'bold'), foreground=color).pack(side=tk.LEFT, padx=10)
        
        return canvas_frame

    def create_canvas_pie_chart(self, parent, data: Dict, title: str, width: int = 400, height: int = 400):
        """Basit pasta grafik (sadeleştirilmiş)"""
        canvas_frame = ttk.LabelFrame(parent, text=title, padding="10")
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        if not data or sum(data.values()) == 0:
            ttk.Label(canvas_frame, text="Veri Yok", font=('Arial', 12), foreground='#6c757d').pack(pady=20)
            return canvas_frame
        
        total = sum(data.values())
        
        # Tablo tabanlı pasta görselleştirme
        table_frame = ttk.Frame(canvas_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
        
        for i, (label, value) in enumerate(data.items()):
            if value == 0:
                continue
            
            percentage = (value / total) * 100
            color = colors[i % len(colors)]
            
            row_frame = ttk.Frame(table_frame)
            row_frame.pack(fill=tk.X, pady=5)
            
            # Color box
            color_canvas = tk.Canvas(row_frame, width=30, height=30, bg='white', highlightthickness=0)
            color_canvas.pack(side=tk.LEFT, padx=10)
            color_canvas.create_rectangle(5, 5, 25, 25, fill=color, outline='#2c3e50', width=2)
            
            # Label and percentage
            ttk.Label(row_frame, text=f"{label}: %{percentage:.1f}", 
                     font=('Arial', 10, 'bold'), foreground='#2c3e50').pack(side=tk.LEFT, padx=10)
            
            # Progress bar
            progress_canvas = tk.Canvas(row_frame, width=200, height=20, bg='#e9ecef', highlightthickness=0)
            progress_canvas.pack(side=tk.LEFT, padx=10)
            progress_canvas.create_rectangle(0, 0, 200, 20, fill='#e9ecef', outline='#ced4da', width=1)
            progress_canvas.create_rectangle(0, 0, percentage * 2, 20, fill=color, outline='#212529', width=1)
        
        return canvas_frame

    def create_progress_bars(self, parent, data: Dict, title: str):
        """Geliştirilmiş ilerleme çubukları"""
        frame = ttk.LabelFrame(parent, text=title, padding="15")
        frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        for label, value in data.items():
            if value == 0:
                continue
                
            row_frame = ttk.Frame(frame)
            row_frame.pack(fill=tk.X, pady=8)
            
            ttk.Label(row_frame, text=label, width=25, font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=10)
            
            progress_canvas = tk.Canvas(row_frame, width=300, height=25, bg='#e9ecef')
            progress_canvas.pack(side=tk.LEFT, padx=10)
            
            # Background bar
            progress_canvas.create_rectangle(0, 0, 300, 25, fill='#e9ecef', outline='#ced4da', width=2)
            
            # Progress bar
            bar_width = min(value, 100) * 3
            color = '#28a745' if value >= 80 else '#ffc107' if value >= 50 else '#dc3545'
            progress_canvas.create_rectangle(0, 0, bar_width, 25, fill=color, outline='#212529', width=2)
            
            # Percentage text
            ttk.Label(row_frame, text=f"%{value:.1f}", width=10, 
                     font=('Arial', 10, 'bold'), foreground=color).pack(side=tk.LEFT, padx=10)
        
        return frame

    def create_timeline_chart(self, parent, olcumler: List, title: str, color: str):
        """Zaman serisi çizgi grafiği"""
        try:
            if not olcumler:
                return None
                
            chart_frame = ttk.LabelFrame(parent, text=title, padding="5")
            chart_frame.pack(side=tk.RIGHT, padx=5)
            
            canvas = tk.Canvas(chart_frame, width=300, height=60, bg='white', highlightthickness=0)
            canvas.pack(fill=tk.BOTH, expand=True)
            
            # Zaman sırasına göre sırala (eski→yeni)
            sorted_olcumler = sorted(olcumler, key=lambda x: x.get('tarih', ''))
            
            if len(sorted_olcumler) < 2:
                canvas.create_text(150, 30, text="Yetersiz veri", fill='#6c757d', font=('Arial', 8))
                return chart_frame
            
            # Değerleri al
            values = [o.get('deger', 0) for o in sorted_olcumler]
            min_val = min(values)
            max_val = max(values)
            val_range = max_val - min_val if max_val != min_val else 1
            
            # Çizim alanı
            margin = 10
            chart_width = 280
            chart_height = 40
            
            # Çizgi grafiği
            points = []
            for i, value in enumerate(values):
                x = margin + (i / (len(values) - 1)) * chart_width
                y = margin + chart_height - ((value - min_val) / val_range) * chart_height
                points.append(x)
                points.append(y)
            
            # Çizgiyi çiz
            if len(points) >= 4:
                canvas.create_line(points, fill=color, width=2, smooth=True)
            
            # Noktaları çiz
            for i in range(0, len(points), 2):
                x, y = points[i], points[i+1]
                canvas.create_oval(x-3, y-3, x+3, y+3, fill=color, outline='white', width=1)
            
            # Tarih gösterimi (ilk ve son)
            if len(sorted_olcumler) >= 2:
                first_date = sorted_olcumler[0].get('tarih', '').split(' ')[0] if ' ' in sorted_olcumler[0].get('tarih', '') else sorted_olcumler[0].get('tarih', '')
                last_date = sorted_olcumler[-1].get('tarih', '').split(' ')[0] if ' ' in sorted_olcumler[-1].get('tarih', '') else sorted_olcumler[-1].get('tarih', '')
                
                canvas.create_text(margin, 55, text=first_date, fill='#6c757d', font=('Arial', 6), anchor='w')
                canvas.create_text(margin + chart_width, 55, text=last_date, fill='#6c757d', font=('Arial', 6), anchor='e')
            
            return chart_frame
        except Exception as e:
            print(f"Timeline chart creation error: {str(e)}")
            return None

    def create_gelisim_grafikleri_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Gelişim Tablosu")

        ttk.Label(frame, text="Öğrenci Gelişim Tablosu", font=('Arial', 16, 'bold')).pack(pady=(0, 20))

        secim_frame = ttk.Frame(frame)
        secim_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(secim_frame, text="Öğrenci Seç:").pack(side=tk.LEFT, padx=5)
        
        ogrenciler = self.db.tum_ogrenciler()
        ogrenci_listesi = [f"{o['ogrenci_no']} - {o['ad']} {o['soyad']}" for o in ogrenciler]
        
        self.grafik_ogrenci_secimi = ttk.Combobox(secim_frame, values=ogrenci_listesi, state='readonly', width=40)
        self.grafik_ogrenci_secimi.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(secim_frame, text="Göster", command=self.gelisim_tablosu_goster).pack(side=tk.LEFT, padx=5)

        self.grafik_frame = ttk.Frame(frame)
        self.grafik_frame.pack(fill=tk.BOTH, expand=True)

    def gelisim_tablosu_goster(self):
        try:
            secim = self.grafik_ogrenci_secimi.get()
            if not secim:
                messagebox.showwarning("Uyarı", "Lütfen bir öğrenci seçin!")
                return

            ogrenci_no = secim.split(' - ')[0]
            ogrenci = self.db.ogrenci_getir(ogrenci_no=ogrenci_no)
            
            if not ogrenci:
                messagebox.showerror("Hata", "Öğrenci bulunamadı!")
                return

            for widget in self.grafik_frame.winfo_children():
                widget.destroy()

            veriler = self.istatistik.ogrenci_gelisim_grafikleri(ogrenci['id'])

            if not veriler or veriler['toplam_olcum'] == 0:
                ttk.Label(self.grafik_frame, text="Bu öğrenci için ölçüm verisi bulunamadı!", 
                         font=('Arial', 12)).pack(pady=20)
                return

            ttk.Label(self.grafik_frame, text=f"{veriler['ogrenci']['ad']} {veriler['ogrenci']['soyad']} - Gelişim Verileri", 
                     font=('Arial', 12, 'bold')).pack(pady=10)

            tablo_frame = ttk.Frame(self.grafik_frame)
            tablo_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            columns = ('tip', 'olcum_sayisi', 'ilk', 'son', 'fark', 'yuzde')
            self.gelisim_agaci = ttk.Treeview(tablo_frame, columns=columns, show='headings')
            
            self.gelisim_agaci.heading('tip', text='Ölçüm Tipi')
            self.gelisim_agaci.heading('olcum_sayisi', text='Ölçüm Sayısı')
            self.gelisim_agaci.heading('ilk', text='İlk Değer (cm)')
            self.gelisim_agaci.heading('son', text='Son Değer (cm)')
            self.gelisim_agaci.heading('fark', text='Fark (cm)')
            self.gelisim_agaci.heading('yuzde', text='Değişim (%)')
            
            self.gelisim_agaci.column('tip', width=120)
            self.gelisim_agaci.column('olcum_sayisi', width=100)
            self.gelisim_agaci.column('ilk', width=100)
            self.gelisim_agaci.column('son', width=100)
            self.gelisim_agaci.column('fark', width=100)
            self.gelisim_agaci.column('yuzde', width=100)
            
            scrollbar = ttk.Scrollbar(tablo_frame, orient=tk.VERTICAL, command=self.gelisim_agaci.yview)
            self.gelisim_agaci.configure(yscrollcommand=scrollbar.set)
            
            self.gelisim_agaci.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            tip_isimleri = {
                'boy': 'Boy',
                'el_yuksekligi': 'El Yüksekliği',
                'smac_yuksekligi': 'Smaç Yüksekliği'
            }

            for tip in ['boy', 'el_yuksekligi', 'smac_yuksekligi']:
                veri = veriler['grafik_verileri'][tip]
                
                if veri['degerler']:
                    ilk = veri['degerler'][-1]
                    son = veri['degerler'][0]
                    fark = son - ilk
                    yuzde = (fark / ilk * 100) if ilk > 0 else 0
                    
                    durum = "📈 İyileşme" if fark > 0 else "📉 Gerileme" if fark < 0 else "➡️ Sabit"
                    
                    self.gelisim_agaci.insert('', tk.END, values=(
                        tip_isimleri[tip],
                        len(veri['degerler']),
                        f"{ilk:.1f}",
                        f"{son:.1f}",
                        f"{fark:+.1f}",
                        f"%{yuzde:+.1f} {durum}"
                    ))
                else:
                    self.gelisim_agaci.insert('', tk.END, values=(
                        tip_isimleri[tip],
                        0,
                        '-',
                        '-',
                        '-',
                        '-'
                    ))

        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Gelişim tablosu hatası: {str(e)}")
            return
