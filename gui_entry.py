import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional, Callable
from database import Database
from gui_istatistik import VoleybolIstatistikleri, IstatistikEkrani


class OgrenciEkleFormu(tk.Toplevel):
    def __init__(self, parent, db: Database, callback: Callable = None):
        super().__init__(parent)
        self.db = db
        self.callback = callback
        self.title("Öğrenci Ekle")
        self.geometry("500x600")
        self.resizable(False, False)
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

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(main_frame, text="Öğrenci Bilgileri", font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        self.entries = {}
        
        fields = [
            ('Öğrenci No:', 'ogrenci_no'),
            ('Ad:', 'ad'),
            ('Soyad:', 'soyad'),
            ('Doğum Tarihi (YYYY-MM-DD):', 'dogum_tarihi'),
            ('Telefon:', 'telefon'),
            ('Veli Adı:', 'veli_ad'),
            ('Veli Telefonu:', 'veli_telefon'),
            ('Adres:', 'adres'),
            ('Notlar:', 'notlar')
        ]

        for i, (label, key) in enumerate(fields):
            ttk.Label(main_frame, text=label).grid(row=i+1, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(main_frame, width=30)
            entry.grid(row=i+1, column=1, sticky=tk.W, pady=5)
            self.entries[key] = entry

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Kaydet", command=self.kaydet).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="İptal", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def on_closing(self):
        self.destroy()

    def kaydet(self):
        ogrenci_no = self.entries['ogrenci_no'].get().strip()
        ad = self.entries['ad'].get().strip()
        soyad = self.entries['soyad'].get().strip()

        if not ogrenci_no or not ad or not soyad:
            messagebox.showerror("Hata", "Öğrenci No, Ad ve Soyad alanları zorunludur!")
            return

        dogum_tarihi = self.entries['dogum_tarihi'].get().strip() or None
        telefon = self.entries['telefon'].get().strip() or None
        veli_ad = self.entries['veli_ad'].get().strip() or None
        veli_telefon = self.entries['veli_telefon'].get().strip() or None
        adres = self.entries['adres'].get().strip() or None
        notlar = self.entries['notlar'].get().strip() or None

        ogrenci_id = self.db.ogrenci_ekle(
            ogrenci_no, ad, soyad, dogum_tarihi, telefon,
            veli_ad, veli_telefon, adres, notlar
        )

        if ogrenci_id:
            if self.callback:
                self.callback()
            messagebox.showinfo("Başarılı", "Öğrenci başarıyla eklendi!")
            self.destroy()
        else:
            messagebox.showerror("Hata", "Bu öğrenci numarası zaten kayıtlı!")


class OgrenciDuzenleFormu(tk.Toplevel):
    def __init__(self, parent, db: Database, ogrenci_id: int, callback: Callable = None):
        super().__init__(parent)
        self.db = db
        self.ogrenci_id = ogrenci_id
        self.callback = callback
        self.title("Öğrenci Düzenle")
        self.geometry("500x600")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.create_widgets()
        self.load_ogrenci_bilgileri()
        self.center_window()
        self.grab_set()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(main_frame, text="Öğrenci Bilgileri Düzenle", font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        self.entries = {}
        
        fields = [
            ('Öğrenci No:', 'ogrenci_no'),
            ('Ad:', 'ad'),
            ('Soyad:', 'soyad'),
            ('Doğum Tarihi (YYYY-MM-DD):', 'dogum_tarihi'),
            ('Telefon:', 'telefon'),
            ('Veli Adı:', 'veli_ad'),
            ('Veli Telefonu:', 'veli_telefon'),
            ('Adres:', 'adres'),
            ('Notlar:', 'notlar')
        ]

        for i, (label, key) in enumerate(fields):
            ttk.Label(main_frame, text=label).grid(row=i+1, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(main_frame, width=30)
            entry.grid(row=i+1, column=1, sticky=tk.W, pady=5)
            self.entries[key] = entry

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Güncelle", command=self.guncelle).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="İptal", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def on_closing(self):
        self.destroy()

    def load_ogrenci_bilgileri(self):
        ogrenci = self.db.ogrenci_getir(ogrenci_id=self.ogrenci_id)
        if ogrenci:
            self.entries['ogrenci_no'].insert(0, ogrenci['ogrenci_no'] or '')
            self.entries['ad'].insert(0, ogrenci['ad'] or '')
            self.entries['soyad'].insert(0, ogrenci['soyad'] or '')
            self.entries['dogum_tarihi'].insert(0, ogrenci['dogum_tarihi'] or '')
            self.entries['telefon'].insert(0, ogrenci['telefon'] or '')
            self.entries['veli_ad'].insert(0, ogrenci['veli_ad'] or '')
            self.entries['veli_telefon'].insert(0, ogrenci['veli_telefon'] or '')
            self.entries['adres'].insert(0, ogrenci['adres'] or '')
            self.entries['notlar'].insert(0, ogrenci['notlar'] or '')

    def guncelle(self):
        updates = {}
        
        for key, entry in self.entries.items():
            value = entry.get().strip()
            if value:
                updates[key] = value
            else:
                updates[key] = None

        if self.db.ogrenci_guncelle(self.ogrenci_id, **updates):
            if self.callback:
                self.callback()
            messagebox.showinfo("Başarılı", "Öğrenci bilgileri güncellendi!")
            self.destroy()
        else:
            messagebox.showerror("Hata", "Güncelleme başarısız!")


class TopluOgrenciIçeAktarma(tk.Toplevel):
    def __init__(self, parent, db: Database, callback: Callable = None):
        super().__init__(parent)
        self.db = db
        self.callback = callback
        self.title("Toplu Öğrenci İçe Aktarma")
        self.geometry("600x400")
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

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(main_frame, text="CSV Formatında Öğrenci Listesi", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        info_text = """
CSV Formatı: ogrenci_no,ad,soyad,dogum_tarihi,telefon,veli_ad,veli_telefon,adres,notlar
Örnek: 12345,Ahmet,Yılmaz,2010-05-15,5551234567,Mehmet Yılmaz,5559876543,İstanbul,Notlar
        """
        ttk.Label(main_frame, text=info_text, justify=tk.LEFT).grid(row=1, column=0, columnspan=2, pady=10)

        self.dosya_yolu = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.dosya_yolu, width=50).grid(row=2, column=0, pady=5)
        ttk.Button(main_frame, text="Dosya Seç", command=self.dosya_sec).grid(row=2, column=1, pady=5, padx=5)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="İçe Aktar", command=self.ice_aktar).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="İptal", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.sonuc_text = tk.Text(main_frame, height=10, width=70)
        self.sonuc_text.grid(row=4, column=0, columnspan=2, pady=10)

    def on_closing(self):
        self.destroy()

    def dosya_sec(self):
        dosya = filedialog.askopenfilename(
            title="CSV Dosyası Seç",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if dosya:
            self.dosya_yolu.set(dosya)

    def ice_aktar(self):
        dosya_yolu = self.dosya_yolu.get()
        if not dosya_yolu:
            messagebox.showerror("Hata", "Lütfen bir CSV dosyası seçin!")
            return

        try:
            import csv
            with open(dosya_yolu, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader, None)
                
                basarili = 0
                hatali = 0
                hatalar = []

                for row in reader:
                    if len(row) >= 3:
                        ogrenci_no = row[0].strip()
                        ad = row[1].strip()
                        soyad = row[2].strip()
                        
                        dogum_tarihi = row[3].strip() if len(row) > 3 else None
                        telefon = row[4].strip() if len(row) > 4 else None
                        veli_ad = row[5].strip() if len(row) > 5 else None
                        veli_telefon = row[6].strip() if len(row) > 6 else None
                        adres = row[7].strip() if len(row) > 7 else None
                        notlar = row[8].strip() if len(row) > 8 else None

                        ogrenci_id = self.db.ogrenci_ekle(
                            ogrenci_no, ad, soyad, dogum_tarihi, telefon,
                            veli_ad, veli_telefon, adres, notlar
                        )

                        if ogrenci_id:
                            basarili += 1
                        else:
                            hatali += 1
                            hatalar.append(f"{ogrenci_no} - Zaten kayıtlı")
                    else:
                        hatali += 1
                        hatalar.append(f"Satır yetersiz veri: {row}")

                sonuc = f"İçe Aktarma Tamamlandı:\n"
                sonuc += f"Başarılı: {basarili}\n"
                sonuc += f"Hatalı: {hatali}\n"
                
                if hatalar:
                    sonuc += "\nHatalar:\n"
                    for hata in hatalar[:10]:
                        sonuc += f"- {hata}\n"
                    if len(hatalar) > 10:
                        sonuc += f"... ve {len(hatalar) - 10} tane daha"

                self.sonuc_text.delete(1.0, tk.END)
                self.sonuc_text.insert(tk.END, sonuc)

                if basarili > 0 and self.callback:
                    self.callback()

        except Exception as e:
            messagebox.showerror("Hata", f"Dosya okuma hatası: {str(e)}")


class ManuelOlcumGiris(tk.Toplevel):
    def __init__(self, parent, db: Database, ogrenci_id: int, callback: Callable = None):
        super().__init__(parent)
        self.db = db
        self.ogrenci_id = ogrenci_id
        self.callback = callback
        self.title("Manuel Ölçüm Girişi")
        self.geometry("400x300")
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

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(main_frame, text="Manuel Ölçüm Girişi", font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        ttk.Label(main_frame, text="Ölçüm Tipi:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.olcum_tipi = ttk.Combobox(main_frame, values=['boy', 'el_yuksekligi', 'smac_yuksekligi'], state='readonly')
        self.olcum_tipi.grid(row=1, column=1, sticky=tk.W, pady=5)
        self.olcum_tipi.set('boy')

        ttk.Label(main_frame, text="Değer (cm):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.deger = ttk.Entry(main_frame, width=20)
        self.deger.grid(row=2, column=1, sticky=tk.W, pady=5)

        ttk.Label(main_frame, text="Başarılı:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.basari = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, variable=self.basari).grid(row=3, column=1, sticky=tk.W, pady=5)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Kaydet", command=self.kaydet).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="İptal", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def on_closing(self):
        self.destroy()

    def kaydet(self):
        olcum_tipi = self.olcum_tipi.get()
        deger_str = self.deger.get().strip()

        if not deger_str:
            messagebox.showerror("Hata", "Değer girmelisiniz!")
            return

        try:
            deger = float(deger_str)
        except ValueError:
            messagebox.showerror("Hata", "Değer sayı olmalıdır!")
            return

        basari = self.basari.get()

        olcum_id = self.db.olcum_ekle(self.ogrenci_id, olcum_tipi, deger, basari)

        if olcum_id:
            if self.callback:
                self.callback()
            messagebox.showinfo("Başarılı", "Ölçüm kaydedildi!")
            self.destroy()
        else:
            messagebox.showerror("Hata", "Kayıt başarısız!")


class OgrenciDetayFormu(tk.Toplevel):
    def __init__(self, parent, db: Database, ogrenci_id: int):
        super().__init__(parent)
        self.db = db
        self.ogrenci_id = ogrenci_id
        self.istatistik = VoleybolIstatistikleri(db)
        self.title("Öğrenci Detayları")
        self.geometry("900x700")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.create_widgets()
        self.center_window()
        self.grab_set()
        self.verileri_yukle()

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

        self.create_bilgiler_tab(notebook)
        self.create_olcumler_tab(notebook)
        self.create_istatistikler_tab(notebook)

    def create_bilgiler_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Bilgiler")

        self.bilgi_frame = ttk.LabelFrame(frame, text="Öğrenci Bilgileri", padding="10")
        self.bilgi_frame.pack(fill=tk.BOTH, expand=True)

    def create_olcumler_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Ölçüm Geçmişi")

        columns = ('tip', 'deger', 'tarih', 'saat', 'durum')
        self.olcum_agaci = ttk.Treeview(frame, columns=columns, show='headings', height=20)
        
        self.olcum_agaci.heading('tip', text='Tip')
        self.olcum_agaci.heading('deger', text='Değer (cm)')
        self.olcum_agaci.heading('tarih', text='Tarih')
        self.olcum_agaci.heading('saat', text='Saat')
        self.olcum_agaci.heading('durum', text='Durum')
        
        self.olcum_agaci.column('tip', width=100)
        self.olcum_agaci.column('deger', width=80)
        self.olcum_agaci.column('tarih', width=100)
        self.olcum_agaci.column('saat', width=80)
        self.olcum_agaci.column('durum', width=60)
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.olcum_agaci.yview)
        self.olcum_agaci.configure(yscrollcommand=scrollbar.set)
        
        self.olcum_agaci.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_istatistikler_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="İstatistikler")

        self.istatistik_frame = ttk.Frame(frame)
        self.istatistik_frame.pack(fill=tk.BOTH, expand=True)

    def verileri_yukle(self):
        ogrenci = self.db.ogrenci_getir(ogrenci_id=self.ogrenci_id)
        if ogrenci:
            en_iyi = self.db.en_iyi_olcumler(self.ogrenci_id)
            
            bilgi_metni = f"""
Öğrenci No: {ogrenci['ogrenci_no']}
Ad: {ogrenci['ad']}
Soyad: {ogrenci['soyad']}
Doğum Tarihi: {ogrenci['dogum_tarihi'] or '-'}
Telefon: {ogrenci['telefon'] or '-'}
Veli Adı: {ogrenci['veli_ad'] or '-'}
Veli Telefonu: {ogrenci['veli_telefon'] or '-'}
Adres: {ogrenci['adres'] or '-'}
Kayıt Tarihi: {ogrenci['kayit_tarihi']}
Notlar: {ogrenci['notlar'] or '-'}

En İyi Dereceler:
Boy: {en_iyi.get('boy', '-')} cm
El Yüksekliği: {en_iyi.get('el_yuksekligi', '-')} cm
Smaç Yüksekliği: {en_iyi.get('smac_yuksekligi', '-')} cm
            """.strip()
            
            for widget in self.bilgi_frame.winfo_children():
                widget.destroy()
            
            bilgi_label = ttk.Label(self.bilgi_frame, text=bilgi_metni, font=('Arial', 10), justify=tk.LEFT)
            bilgi_label.pack(anchor=tk.W, padx=10, pady=10)

        olcumler = self.db.ogrenci_olcumleri(self.ogrenci_id)
        
        self.olcum_agaci.delete(*self.olcum_agaci.get_children())
        
        tip_gosterge = {
            'boy': 'Boy',
            'el_yuksekligi': 'El Yüksekliği',
            'smac_yuksekligi': 'Smaç Yüksekliği'
        }
        
        for olcum in olcumler:
            tip = tip_gosterge.get(olcum['olcum_tipi'], olcum['olcum_tipi'])
            durum = 'Başarılı' if olcum['basari_durumu'] else 'Başarısız'
            
            self.olcum_agaci.insert('', tk.END, values=(
                tip,
                f"{olcum['deger']:.1f}",
                olcum['olcum_tarihi'],
                str(olcum['olcum_saati']),
                durum
            ))

        self.istatistikleri_goster()

    def istatistikleri_goster(self):
        try:
            for widget in self.istatistik_frame.winfo_children():
                widget.destroy()

            istatistik = self.istatistik.ogrenci_detayli_istatistik(self.ogrenci_id)

            baslik_frame = ttk.Frame(self.istatistik_frame)
            baslik_frame.pack(fill=tk.X, pady=(0, 10))
            
            ttk.Label(baslik_frame, text=f"{istatistik['ogrenci_adi']} - Voleybol İstatistikleri", 
                     font=('Arial', 14, 'bold')).pack()

            detay_frame = ttk.LabelFrame(self.istatistik_frame, text="Detaylı İstatistikler", padding="10")
            detay_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

            tip_isimleri = {
                'boy': 'Boy',
                'el_yuksekligi': 'El Yüksekliği',
                'smac_yuksekligi': 'Smaç Yüksekliği'
            }

            for tip in ['boy', 'el_yuksekligi', 'smac_yuksekligi']:
                tip_frame = ttk.LabelFrame(detay_frame, text=tip_isimleri[tip], padding="10")
                tip_frame.pack(fill=tk.X, pady=5)

                detaylar = [
                    f"Ölçüm Sayısı: {istatistik['olcum_sayilari'][tip]}",
                    f"Ortalama: {istatistik['ortalama_degerler'][tip]:.1f} cm",
                    f"En İyi: {istatistik['en_iyi_dereceler'].get(tip, '-')} cm",
                    f"Başarı Oranı: %{istatistik['basari_orani'][tip]:.1f}"
                ]

                if tip in istatistik['gelisim_durumu']:
                    gelisim = istatistik['gelisim_durumu'][tip]
                    durum = "İyileşme" if gelisim['fark'] > 0 else "Gerileme"
                    detaylar.append(f"Gelişim: {gelisim['fark']:+.1f} cm (%{gelisim['yuzde']:+.1f}) - {durum}")

                for detay in detaylar:
                    ttk.Label(tip_frame, text=detay, font=('Arial', 9)).pack(anchor=tk.W, pady=1)

            performans_frame = ttk.LabelFrame(self.istatistik_frame, text="Voleybol Performans Analizi", padding="10")
            performans_frame.pack(fill=tk.X, pady=(0, 10))

            boy = istatistik['en_iyi_dereceler'].get('boy', 0)
            el = istatistik['en_iyi_dereceler'].get('el_yuksekligi', 0)
            smac = istatistik['en_iyi_dereceler'].get('smac_yuksekligi', 0)

            if boy > 0:
                ortalama_boy = istatistik['ortalama_degerler']['boy']
                boy_degerlendirme = "Ortalama" if abs(boy - ortalama_boy) < 5 else ("İyi" if boy > ortalama_boy else "Geliştirilmeli")
                ttk.Label(performans_frame, text=f"Boy Performansı: {boy_degerlendirme} ({boy} cm)", 
                         font=('Arial', 10)).pack(anchor=tk.W, pady=2)

            if el > 0:
                el_reach = el - boy if boy > 0 else 0
                el_degerlendirme = "İyi" if el_reach > 120 else "Ortalama" if el_reach > 100 else "Geliştirilmeli"
                ttk.Label(performans_frame, text=f"El Yüksekliği Performansı: {el_degerlendirme} (Net Reach: {el_reach:.0f} cm)", 
                         font=('Arial', 10)).pack(anchor=tk.W, pady=2)

            if smac > 0:
                smac_effective = smac - boy if boy > 0 else 0
                smac_degerlendirme = "Mükemmel" if smac_effective > 80 else "İyi" if smac_effective > 60 else "Ortalama" if smac_effective > 40 else "Geliştirilmeli"
                ttk.Label(performans_frame, text=f"Smaç Yüksekliği Performansı: {smac_degerlendirme} (Etkili Smaç: {smac_effective:.0f} cm)", 
                         font=('Arial', 10)).pack(anchor=tk.W, pady=2)

            if boy > 0 and el > 0 and smac > 0:
                genel_puan = (smac_effective * 0.5) + (el_reach * 0.3) + (boy * 0.2)
                genel_degerlendirme = "Üstün" if genel_puan > 100 else "İyi" if genel_puan > 80 else "Ortalama" if genel_puan > 60 else "Geliştirilmeli"
                ttk.Label(performans_frame, text=f"Genel Voleybol Puanı: {genel_puan:.1f} - {genel_degerlendirme}", 
                         font=('Arial', 11, 'bold'), foreground='blue').pack(anchor=tk.W, pady=5)

            # Görsel istatistikler ekle
            try:
                visual_frame = ttk.Frame(self.istatistik_frame)
                visual_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

                # Basit çubuk grafik - En iyi dereceler
                en_iyi_data = {
                    'Boy': boy if boy > 0 else 0,
                    'El Yüksekliği': el if el > 0 else 0,
                    'Smaç Yüksekliği': smac if smac > 0 else 0
                }
                
                chart_frame = ttk.LabelFrame(visual_frame, text="En İyi Dereceler (cm)", padding="10")
                chart_frame.pack(fill=tk.BOTH, expand=True, pady=5)
                
                # Tablo tabanlı çubuk görselleştirme
                table_frame = ttk.Frame(chart_frame)
                table_frame.pack(fill=tk.BOTH, expand=True)
                
                if any(en_iyi_data.values()):
                    max_value = max(en_iyi_data.values()) if en_iyi_data.values() else 1
                    colors = ['#3498db', '#e74c3c', '#2ecc71']
                    labels = ['Boy', 'El', 'Smaç']
                    
                    for i, (label, value) in enumerate(en_iyi_data.items()):
                        if value > 0:
                            row_frame = ttk.Frame(table_frame)
                            row_frame.pack(fill=tk.X, pady=5)
                            
                            ttk.Label(row_frame, text=label, width=10, 
                                     font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=10)
                            
                            # Progress bar
                            progress_canvas = tk.Canvas(row_frame, width=250, height=25, 
                                                       bg='#e9ecef', highlightthickness=0)
                            progress_canvas.pack(side=tk.LEFT, padx=10)
                            progress_canvas.create_rectangle(0, 0, 250, 25, fill='#e9ecef', 
                                                         outline='#ced4da', width=2)
                            
                            bar_width = (value / max_value) * 230
                            color = colors[i]
                            progress_canvas.create_rectangle(0, 0, bar_width, 25, fill=color, 
                                                         outline='#212529', width=2)
                            
                            ttk.Label(row_frame, text=f"{value:.0f} cm", width=10, 
                                     font=('Arial', 10, 'bold'), foreground=color).pack(side=tk.LEFT, padx=10)
                else:
                    ttk.Label(table_frame, text="Veri Yok", font=('Arial', 12), 
                             foreground='#6c757d').pack(pady=20)

                # İlerleme çubukları - Performans değerlendirmeleri
                if boy > 0 and el > 0 and smac > 0:
                    progress_frame = ttk.LabelFrame(visual_frame, text="Performans Göstergeleri", padding="10")
                    progress_frame.pack(fill=tk.BOTH, expand=True, pady=5)
                    
                    metrics = [
                        ('Net Reach', el_reach, 120),
                        ('Etkili Smaç', smac_effective, 80),
                        ('Genel Puan', genel_puan, 100)
                    ]
                    
                    for label, value, target in metrics:
                        row_frame = ttk.Frame(progress_frame)
                        row_frame.pack(fill=tk.X, pady=3)
                        
                        ttk.Label(row_frame, text=label, width=15).pack(side=tk.LEFT, padx=5)
                        
                        progress_canvas = tk.Canvas(row_frame, width=150, height=15, bg='lightgray')
                        progress_canvas.pack(side=tk.LEFT, padx=5)
                        
                        percentage = min((value / target) * 100, 100) if target > 0 else 0
                        bar_width = percentage * 1.5
                        color = '#2ecc71' if percentage >= 80 else '#f39c12' if percentage >= 50 else '#e74c3c'
                        progress_canvas.create_rectangle(0, 0, bar_width, 15, fill=color, outline='')
                        
                        ttk.Label(row_frame, text=f"%{percentage:.0f}", width=6).pack(side=tk.LEFT, padx=5)

            except Exception as e:
                print(f"Öğrenci detay görsel hatası: {str(e)}")
                pass

        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Öğrenci detay istatistik hatası: {str(e)}")
            return
