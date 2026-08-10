import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from database import Database
from gui_entry import OgrenciEkleFormu, OgrenciDuzenleFormu, TopluOgrenciIçeAktarma, ManuelOlcumGiris, OgrenciDetayFormu
from gui_admin import AdminPaneli
from gui_istatistik import IstatistikEkrani


class AnaPencere(tk.Tk):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.title("Toki Spor Kulübü - Voleybol Takip Sistemi")
        self.geometry("1200x800")
        self.minsize(1000, 600)
        
        self.secili_ogrenci_id = None
        self.ogrenci_listesi = []
        
        self.create_widgets()
        self.ogrenci_listesini_yenile()
        self.istatistikleri_guncelle()

    def create_widgets(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        dosya_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Dosya", menu=dosya_menu)
        dosya_menu.add_command(label="Öğrenci Ekle", command=self.ogrenci_ekle)
        dosya_menu.add_command(label="Toplu İçe Aktar", command=self.toplu_ice_aktar)
        dosya_menu.add_separator()
        dosya_menu.add_command(label="Çıkış", command=self.quit)

        islem_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="İşlemler", menu=islem_menu)
        islem_menu.add_command(label="Öğrenci Düzenle", command=self.ogrenci_duzenle)
        islem_menu.add_command(label="Öğrenci Sil", command=self.ogrenci_sil)
        islem_menu.add_command(label="Manuel Ölçüm Girişi", command=self.manuel_olcum_giris)

        admin_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Admin", menu=admin_menu)
        admin_menu.add_command(label="Admin Paneli", command=self.admin_paneli_ac)

        istatistik_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="İstatistikler", menu=istatistik_menu)
        istatistik_menu.add_command(label="İstatistik Ekranı", command=self.istatistik_ekrani_ac)

        ana_frame = ttk.Frame(self)
        ana_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        sol_panel = ttk.Frame(ana_frame, width=400)
        sol_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))
        
        sag_panel = ttk.Frame(ana_frame)
        sag_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_sol_panel(sol_panel)
        self.create_sag_panel(sag_panel)

    def create_sol_panel(self, parent):
        arama_frame = ttk.LabelFrame(parent, text="Öğrenci Ara", padding="10")
        arama_frame.pack(fill=tk.X, pady=(0, 10))

        self.arama_entry = ttk.Entry(arama_frame)
        self.arama_entry.pack(fill=tk.X, pady=(0, 5))
        self.arama_entry.bind('<KeyRelease>', self.arama_yap)
        
        ttk.Button(arama_frame, text="Ara", command=self.arama_yap).pack(fill=tk.X)

        liste_frame = ttk.LabelFrame(parent, text="Öğrenci Listesi", padding="10")
        liste_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('ogrenci_no', 'ad_soyad')
        self.agac = ttk.Treeview(liste_frame, columns=columns, show='headings', height=20)
        
        self.agac.heading('ogrenci_no', text='Öğrenci No')
        self.agac.heading('ad_soyad', text='Ad Soyad')
        
        self.agac.column('ogrenci_no', width=100)
        self.agac.column('ad_soyad', width=200)
        
        scrollbar = ttk.Scrollbar(liste_frame, orient=tk.VERTICAL, command=self.agac.yview)
        self.agac.configure(yscrollcommand=scrollbar.set)
        
        self.agac.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.agac.bind('<<TreeviewSelect>>', self.ogrenci_secildi)
        self.agac.bind('<Double-1>', self.ogrenci_detay)

        buton_frame = ttk.Frame(parent)
        buton_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(buton_frame, text="Öğrenci Ekle", command=self.ogrenci_ekle).pack(fill=tk.X, pady=2)
        ttk.Button(buton_frame, text="Düzenle", command=self.ogrenci_duzenle).pack(fill=tk.X, pady=2)
        ttk.Button(buton_frame, text="Sil", command=self.ogrenci_sil).pack(fill=tk.X, pady=2)

    def create_sag_panel(self, parent):
        istatistik_frame = ttk.LabelFrame(parent, text="Sistem İstatistikleri", padding="10")
        istatistik_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.istatistik_labels = {}
        istatistik_grid = ttk.Frame(istatistik_frame)
        istatistik_grid.pack(fill=tk.X)
        
        labels = ['Toplam Öğrenci:', 'Toplam Ölçüm:', 'Bugünkü Ölçümler:']
        for i, label in enumerate(labels):
            ttk.Label(istatistik_grid, text=label).grid(row=0, column=i*2, sticky=tk.W, padx=5)
            value_label = ttk.Label(istatistik_grid, text="0", font=('Arial', 10, 'bold'))
            value_label.grid(row=0, column=i*2+1, sticky=tk.W, padx=5)
            self.istatistik_labels[label] = value_label

        ogrenci_bilgi_frame = ttk.LabelFrame(parent, text="Öğrenci Bilgileri", padding="10")
        ogrenci_bilgi_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.ogrenci_bilgi_text = tk.Text(ogrenci_bilgi_frame, height=15, width=50, state='disabled')
        self.ogrenci_bilgi_text.pack(fill=tk.BOTH, expand=True)

        olcum_frame = ttk.LabelFrame(parent, text="Ölçüm Geçmişi", padding="10")
        olcum_frame.pack(fill=tk.BOTH, expand=True)
        
        olcum_columns = ('tip', 'deger', 'tarih', 'saat', 'durum')
        self.olcum_agaci = ttk.Treeview(olcum_frame, columns=olcum_columns, show='headings', height=10)
        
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
        
        olcum_scrollbar = ttk.Scrollbar(olcum_frame, orient=tk.VERTICAL, command=self.olcum_agaci.yview)
        self.olcum_agaci.configure(yscrollcommand=olcum_scrollbar.set)
        
        self.olcum_agaci.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        olcum_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def ogrenci_listesini_yenile(self):
        self.ogrenci_listesi = self.db.tum_ogrenciler()
        self.agac.delete(*self.agac.get_children())
        
        for ogrenci in self.ogrenci_listesi:
            self.agac.insert('', tk.END, values=(
                ogrenci['ogrenci_no'],
                f"{ogrenci['ad']} {ogrenci['soyad']}"
            ), tags=(ogrenci['id'],))

    def arama_yap(self, event=None):
        arama_metni = self.arama_entry.get().strip()
        
        if arama_metni:
            sonuclar = self.db.ogrenci_ara(arama_metni)
        else:
            sonuclar = self.db.tum_ogrenciler()
        
        self.agac.delete(*self.agac.get_children())
        
        for ogrenci in sonuclar:
            self.agac.insert('', tk.END, values=(
                ogrenci['ogrenci_no'],
                f"{ogrenci['ad']} {ogrenci['soyad']}"
            ), tags=(ogrenci['id'],))

    def ogrenci_secildi(self, event):
        secim = self.agac.selection()
        if secim:
            item = self.agac.item(secim[0])
            ogrenci_id = item['tags'][0]
            self.secili_ogrenci_id = ogrenci_id
            self.ogrenci_bilgilerini_goster(ogrenci_id)
            self.olcum_gecmisini_goster(ogrenci_id)

    def ogrenci_detay(self, event):
        if self.secili_ogrenci_id:
            detay_formu = OgrenciDetayFormu(self, self.db, self.secili_ogrenci_id)

    def ogrenci_bilgilerini_goster(self, ogrenci_id):
        ogrenci = self.db.ogrenci_getir(ogrenci_id=ogrenci_id)
        if ogrenci:
            en_iyi = self.db.en_iyi_olcumler(ogrenci_id)
            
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
            
            self.ogrenci_bilgi_text.config(state='normal')
            self.ogrenci_bilgi_text.delete(1.0, tk.END)
            self.ogrenci_bilgi_text.insert(tk.END, bilgi_metni)
            self.ogrenci_bilgi_text.config(state='disabled')

    def olcum_gecmisini_goster(self, ogrenci_id):
        olcumler = self.db.ogrenci_olcumleri(ogrenci_id)
        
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

    def istatistikleri_guncelle(self):
        istatistik = self.db.istatistik_ozeti()
        
        self.istatistik_labels['Toplam Öğrenci:'].config(text=str(istatistik['toplam_ogrenci']))
        self.istatistik_labels['Toplam Ölçüm:'].config(text=str(istatistik['toplam_olcum']))
        self.istatistik_labels['Bugünkü Ölçümler:'].config(text=str(istatistik['bugunki_olcumler']))

    def ogrenci_ekle(self):
        def callback():
            self.ogrenci_listesini_yenile()
            self.istatistikleri_guncelle()
        
        form = OgrenciEkleFormu(self, self.db, callback)

    def ogrenci_duzenle(self):
        if not self.secili_ogrenci_id:
            messagebox.showwarning("Uyarı", "Lütfen düzenlemek için bir öğrenci seçin!")
            return
        
        def callback():
            self.ogrenci_listesini_yenile()
            self.istatistikleri_guncelle()
        
        form = OgrenciDuzenleFormu(self, self.db, self.secili_ogrenci_id, callback)

    def ogrenci_sil(self):
        if not self.secili_ogrenci_id:
            messagebox.showwarning("Uyarı", "Lütfen silmek için bir öğrenci seçin!")
            return
        
        if messagebox.askyesno("Onay", "Bu öğrenciyi silmek istediğinize emin misiniz? Tüm ölçüm kayıtları da silinecek!"):
            if self.db.ogrenci_sil(self.secili_ogrenci_id):
                messagebox.showinfo("Başarılı", "Öğrenci silindi!")
                self.ogrenci_listesini_yenile()
                self.istatistikleri_guncelle()
                self.ogrenci_bilgi_text.config(state='normal')
                self.ogrenci_bilgi_text.delete(1.0, tk.END)
                self.ogrenci_bilgi_text.config(state='disabled')
                self.olcum_agaci.delete(*self.olcum_agaci.get_children())
                self.secili_ogrenci_id = None
            else:
                messagebox.showerror("Hata", "Silme işlemi başarısız!")

    def toplu_ice_aktar(self):
        def callback():
            self.ogrenci_listesini_yenile()
            self.istatistikleri_guncelle()
        
        form = TopluOgrenciIçeAktarma(self, self.db, callback)

    def manuel_olcum_giris(self):
        if not self.secili_ogrenci_id:
            messagebox.showwarning("Uyarı", "Lütfen ölçüm girmek için bir öğrenci seçin!")
            return
        
        def callback():
            self.olcum_gecmisini_goster(self.secili_ogrenci_id)
            self.istatistikleri_guncelle()
            self.ogrenci_bilgilerini_goster(self.secili_ogrenci_id)
        
        form = ManuelOlcumGiris(self, self.db, self.secili_ogrenci_id, callback)

    def admin_paneli_ac(self):
        admin_panel = AdminPaneli(self, self.db)

    def istatistik_ekrani_ac(self):
        istatistik_ekrani = IstatistikEkrani(self, self.db)
