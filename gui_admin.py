import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
from database import Database


class AdminPaneli(tk.Toplevel):
    def __init__(self, parent, db: Database):
        super().__init__(parent)
        self.db = db
        self.title("Admin Paneli")
        self.geometry("900x700")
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

        self.create_toplu_islemler_tab(notebook)
        self.create_raporlar_tab(notebook)
        self.create_ayarlar_tab(notebook)

    def create_toplu_islemler_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Toplu İşlemler")

        ttk.Label(frame, text="Toplu İşlemler", font=('Arial', 14, 'bold')).pack(pady=(0, 20))

        buton_frame = ttk.Frame(frame)
        buton_frame.pack(fill=tk.X, pady=10)

        ttk.Button(buton_frame, text="Toplu Öğrenci Sil", command=self.toplu_ogrenci_sil).pack(fill=tk.X, pady=5)
        ttk.Button(buton_frame, text="Toplu Ölçüm Sil", command=self.toplu_olcum_sil).pack(fill=tk.X, pady=5)
        ttk.Button(buton_frame, text="Veritabanını Yedekle", command=self.yedekle).pack(fill=tk.X, pady=5)
        ttk.Button(buton_frame, text="Veritabanını Geri Yükle", command=self.geri_yukle).pack(fill=tk.X, pady=5)

        self.log_text = tk.Text(frame, height=20, width=80)
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=20)

    def create_raporlar_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Raporlar")

        ttk.Label(frame, text="Raporlar", font=('Arial', 14, 'bold')).pack(pady=(0, 20))

        rapor_frame = ttk.Frame(frame)
        rapor_frame.pack(fill=tk.X, pady=10)

        ttk.Button(rapor_frame, text="Öğrenci Listesi Raporu", command=self.ogrenci_listesi_raporu).pack(fill=tk.X, pady=5)
        ttk.Button(rapor_frame, text="Ölçüm Özeti Raporu", command=self.olcum_ozeti_raporu).pack(fill=tk.X, pady=5)
        ttk.Button(rapor_frame, text="En İyi Dereceler Raporu", command=self.en_iyi_dereceler_raporu).pack(fill=tk.X, pady=5)
        ttk.Button(rapor_frame, text="Tüm Verileri Dışa Aktar (CSV)", command=self.tum_verileri_disa_aktar).pack(fill=tk.X, pady=5)

        self.rapor_text = tk.Text(frame, height=20, width=80)
        self.rapor_text.pack(fill=tk.BOTH, expand=True, pady=20)

    def create_ayarlar_tab(self, notebook):
        frame = ttk.Frame(notebook, padding="20")
        notebook.add(frame, text="Ayarlar")

        ttk.Label(frame, text="Sistem Ayarları", font=('Arial', 14, 'bold')).pack(pady=(0, 20))

        ayar_frame = ttk.Frame(frame)
        ayar_frame.pack(fill=tk.X, pady=10)

        ttk.Label(ayar_frame, text="Server Port:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.server_port = ttk.Entry(ayar_frame, width=20)
        self.server_port.insert(0, "5000")
        self.server_port.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)

        ttk.Label(ayar_frame, text="Veritabanı Yolu:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.db_path = ttk.Entry(ayar_frame, width=40)
        self.db_path.insert(0, "voleybol.db")
        self.db_path.grid(row=1, column=1, sticky=tk.W, pady=5, padx=5)

        buton_frame = ttk.Frame(ayar_frame)
        buton_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        ttk.Button(buton_frame, text="Ayarları Kaydet", command=self.ayarlari_kaydet).pack(side=tk.LEFT, padx=5)
        ttk.Button(buton_frame, text="Veritabanını Sıfırla", command=self.veritabani_sifirla).pack(side=tk.LEFT, padx=5)

    def log_ekle(self, mesaj: str):
        self.log_text.insert(tk.END, f"{mesaj}\n")
        self.log_text.see(tk.END)

    def toplu_ogrenci_sil(self):
        if not messagebox.askyesno("Onay", "TÜM öğrencileri silmek istediğinize emin misiniz? Bu işlem geri alınamaz!"):
            return

        try:
            ogrenciler = self.db.tum_ogrenciler()
            silinen = 0
            
            for ogrenci in ogrenciler:
                if self.db.ogrenci_sil(ogrenci['id']):
                    silinen += 1
                    self.log_ekle(f"Silindi: {ogrenci['ad']} {ogrenci['soyad']} ({ogrenci['ogrenci_no']})")
            
            messagebox.showinfo("Tamamlandı", f"{silinen} öğrenci silindi!")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Silme hatası: {str(e)}")
            self.log_ekle(f"Hata: {str(e)}")

    def toplu_olcum_sil(self):
        if not messagebox.askyesno("Onay", "TÜM ölçüm kayıtlarını silmek istediğinize emin misiniz? Bu işlem geri alınamaz!"):
            return

        try:
            cursor = self.db.conn.cursor()
            cursor.execute("DELETE FROM olcumler")
            self.db.conn.commit()
            
            silinen = cursor.rowcount
            messagebox.showinfo("Tamamlandı", f"{silinen} ölçüm kaydı silindi!")
            self.log_ekle(f"{silinen} ölçüm kaydı silindi")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Silme hatası: {str(e)}")
            self.log_ekle(f"Hata: {str(e)}")

    def yedekle(self):
        dosya = filedialog.asksaveasfilename(
            title="Veritabanı Yedekle",
            defaultextension=".db",
            filetypes=[("Database Files", "*.db"), ("All Files", "*.*")]
        )
        
        if dosya:
            try:
                import shutil
                shutil.copy2(self.db.db_path, dosya)
                messagebox.showinfo("Başarılı", f"Veritabanı yedeklendi: {dosya}")
                self.log_ekle(f"Yedek oluşturuldu: {dosya}")
            except Exception as e:
                messagebox.showerror("Hata", f"Yedekleme hatası: {str(e)}")
                self.log_ekle(f"Yedekleme hatası: {str(e)}")

    def geri_yukle(self):
        dosya = filedialog.askopenfilename(
            title="Veritabanı Geri Yükle",
            filetypes=[("Database Files", "*.db"), ("All Files", "*.*")]
        )
        
        if dosya:
            if not messagebox.askyesno("Onay", "Mevcut veritabanı üzerine yazılacak. Devam etmek istiyor musunuz?"):
                return
            
            try:
                import shutil
                self.db.close()
                shutil.copy2(dosya, self.db.db_path)
                self.db.connect()
                
                messagebox.showinfo("Başarılı", "Veritabanı geri yüklendi!")
                self.log_ekle(f"Veritabanı geri yüklendi: {dosya}")
            except Exception as e:
                messagebox.showerror("Hata", f"Geri yükleme hatası: {str(e)}")
                self.log_ekle(f"Geri yükleme hatası: {str(e)}")

    def ogrenci_listesi_raporu(self):
        try:
            ogrenciler = self.db.tum_ogrenciler()
            
            rapor = "ÖĞRENCİ LİSTESİ RAPORU\n"
            rapor += "=" * 80 + "\n\n"
            
            for ogrenci in ogrenciler:
                rapor += f"Öğrenci No: {ogrenci['ogrenci_no']}\n"
                rapor += f"Ad: {ogrenci['ad']}\n"
                rapor += f"Soyad: {ogrenci['soyad']}\n"
                rapor += f"Doğum Tarihi: {ogrenci['dogum_tarihi'] or '-'}\n"
                rapor += f"Telefon: {ogrenci['telefon'] or '-'}\n"
                rapor += f"Veli: {ogrenci['veli_ad'] or '-'}\n"
                rapor += f"Kayıt Tarihi: {ogrenci['kayit_tarihi']}\n"
                rapor += "-" * 80 + "\n"
            
            self.rapor_text.delete(1.0, tk.END)
            self.rapor_text.insert(tk.END, rapor)
            
            self.raporu_kaydet(rapor, "ogrenci_listesi_raporu.txt")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Rapor oluşturma hatası: {str(e)}")

    def olcum_ozeti_raporu(self):
        try:
            istatistik = self.db.istatistik_ozeti()
            
            rapor = "ÖLÇÜM ÖZETİ RAPORU\n"
            rapor += "=" * 80 + "\n\n"
            rapor += f"Toplam Öğrenci: {istatistik['toplam_ogrenci']}\n"
            rapor += f"Toplam Ölçüm: {istatistik['toplam_olcum']}\n"
            rapor += f"Bugünkü Ölçümler: {istatistik['bugunki_olcumler']}\n"
            
            self.rapor_text.delete(1.0, tk.END)
            self.rapor_text.insert(tk.END, rapor)
            
            self.raporu_kaydet(rapor, "olcum_ozeti_raporu.txt")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Rapor oluşturma hatası: {str(e)}")

    def en_iyi_dereceler_raporu(self):
        try:
            ogrenciler = self.db.tum_ogrenciler()
            
            rapor = "EN İYİ DERECELER RAPORU\n"
            rapor += "=" * 80 + "\n\n"
            
            for ogrenci in ogrenciler:
                en_iyi = self.db.en_iyi_olcumler(ogrenci['id'])
                
                rapor += f"{ogrenci['ad']} {ogrenci['soyad']} ({ogrenci['ogrenci_no']})\n"
                rapor += f"  Boy: {en_iyi.get('boy', '-')} cm\n"
                rapor += f"  El Yüksekliği: {en_iyi.get('el_yuksekligi', '-')} cm\n"
                rapor += f"  Smaç Yüksekliği: {en_iyi.get('smac_yuksekligi', '-')} cm\n"
                rapor += "-" * 80 + "\n"
            
            self.rapor_text.delete(1.0, tk.END)
            self.rapor_text.insert(tk.END, rapor)
            
            self.raporu_kaydet(rapor, "en_iyi_dereceler_raporu.txt")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Rapor oluşturma hatası: {str(e)}")

    def tum_verileri_disa_aktar(self):
        dosya = filedialog.asksaveasfilename(
            title="Verileri Dışa Aktar",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        
        if dosya:
            try:
                import csv
                
                with open(dosya, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    
                    writer.writerow(['Öğrenci No', 'Ad', 'Soyad', 'Doğum Tarihi', 'Telefon', 
                                   'Veli Adı', 'Veli Telefonu', 'Adres', 'Kayıt Tarihi', 'Notlar'])
                    
                    ogrenciler = self.db.tum_ogrenciler()
                    for ogrenci in ogrenciler:
                        writer.writerow([
                            ogrenci['ogrenci_no'],
                            ogrenci['ad'],
                            ogrenci['soyad'],
                            ogrenci['dogum_tarihi'] or '',
                            ogrenci['telefon'] or '',
                            ogrenci['veli_ad'] or '',
                            ogrenci['veli_telefon'] or '',
                            ogrenci['adres'] or '',
                            ogrenci['kayit_tarihi'],
                            ogrenci['notlar'] or ''
                        ])
                    
                    writer.writerow([])
                    writer.writerow(['Öğrenci ID', 'Ölçüm Tipi', 'Değer', 'Tarih', 'Saat', 'Başarı Durumu'])
                    
                    for ogrenci in ogrenciler:
                        olcumler = self.db.ogrenci_olcumleri(ogrenci['id'])
                        for olcum in olcumler:
                            writer.writerow([
                                ogrenci['ogrenci_no'],
                                olcum['olcum_tipi'],
                                olcum['deger'],
                                olcum['olcum_tarihi'],
                                str(olcum['olcum_saati']),
                                olcum['basari_durumu']
                            ])
                
                messagebox.showinfo("Başarılı", f"Veriler dışa aktarıldı: {dosya}")
                self.log_ekle(f"Veriler dışa aktarıldı: {dosya}")
                
            except Exception as e:
                messagebox.showerror("Hata", f"Dışa aktarma hatası: {str(e)}")
                self.log_ekle(f"Dışa aktarma hatası: {str(e)}")

    def raporu_kaydet(self, rapor: str, varsayilan_adi: str):
        dosya = filedialog.asksaveasfilename(
            title="Raporu Kaydet",
            defaultextension=".txt",
            initialfile=varsayilan_adi,
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if dosya:
            try:
                with open(dosya, 'w', encoding='utf-8') as f:
                    f.write(rapor)
                messagebox.showinfo("Başarılı", f"Rapor kaydedildi: {dosya}")
            except Exception as e:
                messagebox.showerror("Hata", f"Kaydetme hatası: {str(e)}")

    def ayarlari_kaydet(self):
        messagebox.showinfo("Bilgi", "Ayarlar kaydedildi (Bu özellik geliştirilmekte)")

    def veritabani_sifirla(self):
        if not messagebox.askyesno("Onay", "Veritabanı tamamen silinecek ve yeniden oluşturulacak. Devam etmek istiyor musunuz?"):
            return
        
        try:
            self.db.close()
            import os
            if os.path.exists(self.db.db_path):
                os.remove(self.db.db_path)
            
            self.db.connect()
            self.db.create_tables()
            
            messagebox.showinfo("Başarılı", "Veritabanı sıfırlandı!")
            self.log_ekle("Veritabanı sıfırlandı")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Sıfırlama hatası: {str(e)}")
            self.log_ekle(f"Sıfırlama hatası: {str(e)}")
