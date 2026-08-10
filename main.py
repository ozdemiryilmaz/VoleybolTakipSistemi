import tkinter as tk
from tkinter import messagebox
import sys
import signal
from database import Database
from server import start_server_thread
from gui_main import AnaPencere


class VoleybolTakipSistemi:
    def __init__(self):
        self.db = None
        self.server_thread = None
        self.root = None
        
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)

    def signal_handler(self, signum, frame):
        print("\nKapanma sinyali alındı...")
        self.kapat()
        sys.exit(0)

    def baslat(self):
        try:
            print("Voleybol Takip Sistemi başlatılıyor...")
            
            self.db = Database()
            print("Veritabanı başlatıldı.")
            
            self.server_thread = start_server_thread(host='0.0.0.0', port=5000, db=self.db)
            print("Server başlatıldı (Port: 5000)")
            
            self.root = AnaPencere(self.db)
            print("GUI başlatıldı.")
            
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            print("Sistem hazır!")
            self.root.mainloop()
            
        except Exception as e:
            messagebox.showerror("Başlatma Hatası", f"Sistem başlatılamadı:\n{str(e)}")
            print(f"Hata: {str(e)}")
            self.kapat()
            sys.exit(1)

    def on_closing(self):
        if messagebox.askokcancel("Çıkış", "Programı kapatmak istiyor musunuz?"):
            self.kapat()
            self.root.destroy()

    def kapat(self):
        print("Sistem kapatılıyor...")
        
        if self.root:
            try:
                self.root.quit()
            except:
                pass
        
        if self.db:
            try:
                self.db.close()
                print("Veritabanı kapatıldı.")
            except:
                pass


def main():
    try:
        sistem = VoleybolTakipSistemi()
        sistem.baslat()
    except KeyboardInterrupt:
        print("\nProgram kullanıcı tarafından durduruldu.")
    except Exception as e:
        print(f"Kritik hata: {str(e)}")
        messagebox.showerror("Kritik Hata", f"Program kapatılıyor:\n{str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
