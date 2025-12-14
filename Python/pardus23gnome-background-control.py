#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gtk, Gdk, Gio, GLib
import os
import subprocess
import shutil
import tempfile
from pathlib import Path

class BackgroundControlApp:
    def __init__(self):
        # Uygulama penceresi oluşturma
        self.window = Gtk.Window(title="TSOMTAL Masaüstü Arkaplan Kontrolü")
        self.window.set_border_width(20)
        self.window.set_default_size(500, 450)
        self.window.set_position(Gtk.WindowPosition.CENTER)
        self.window.connect("destroy", Gtk.main_quit)
        
        # Yollar
        self.background_path = "/usr/share/backgrounds/tsomtal-background.jpg"
        self.lock_file = "/etc/dconf/db/local.d/locks/00-background-lock"
        self.helper_script = "/usr/share/tsomtal-background-control/tsomtal-background-helper"
        
        # Ana düzen
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.window.add(main_box)
        
        # Başlık
        title_label = Gtk.Label()
        title_label.set_markup("<span size='x-large' weight='bold'>TSOMTAL Masaüstü Kontrolü</span>")
        main_box.pack_start(title_label, False, False, 0)
        
        # Okul bilgisi
        school_label = Gtk.Label()
        school_label.set_markup("<span size='large'>TSOMTAL - Ticaret ve Sanayi Odası MTAL</span>")
        main_box.pack_start(school_label, False, False, 0)
        
        # Web sitesi bağlantısı
        website_button = Gtk.LinkButton(uri="https://tsomtal.meb.k12.tr", label="Okul Web Sitesini Ziyaret Et")
        main_box.pack_start(website_button, False, False, 0)
        
        # Ayırıcı
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        main_box.pack_start(separator, False, False, 10)
        
        # Arkaplan seçim bölümü
        bg_frame = Gtk.Frame(label="Arkaplan Resmi Seçimi")
        bg_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        bg_frame.add(bg_box)
        main_box.pack_start(bg_frame, False, False, 0)
        
        # Mevcut arkaplan bilgisi
        self.current_bg_label = Gtk.Label(label="Mevcut arkaplan: Ayarlanmamış")
        bg_box.pack_start(self.current_bg_label, False, False, 0)
        
        # Resim seçme butonu
        bg_select_button = Gtk.Button(label="Arkaplan Resmi Seç")
        bg_select_button.connect("clicked", self.on_bg_select_clicked)
        bg_box.pack_start(bg_select_button, False, False, 0)
        
        # Önizleme alanı
        self.preview_image = Gtk.Image()
        self.preview_image.set_size_request(300, 150)
        bg_box.pack_start(self.preview_image, False, False, 0)
        
        # Kontrol butonları
        buttons_box = Gtk.Box(spacing=10)
        main_box.pack_start(buttons_box, False, False, 0)
        
        # Kilitle butonu
        self.lock_button = Gtk.Button(label="Kilitle")
        self.lock_button.connect("clicked", self.on_lock_clicked)
        buttons_box.pack_start(self.lock_button, True, True, 0)
        
        # Kilidi kaldır butonu
        self.unlock_button = Gtk.Button(label="Kilidi Kaldır")
        self.unlock_button.connect("clicked", self.on_unlock_clicked)
        buttons_box.pack_start(self.unlock_button, True, True, 0)
        
        # Durum bilgisi
        self.status_label = Gtk.Label()
        main_box.pack_start(self.status_label, False, False, 10)
        
        # Açıklama
        desc_label = Gtk.Label()
        desc_label.set_markup("<span style='italic'>Kilitle: Öğrencilerin masaüstü arkaplanını değiştirmesini engeller\nKilidi Kaldır: Öğrencilerin masaüstü arkaplanını değiştirmesine izin verir</span>")
        desc_label.set_line_wrap(True)
        main_box.pack_start(desc_label, False, False, 0)
        
        # Uyarı
        warning_label = Gtk.Label()
        warning_label.set_markup("<span color='red' weight='bold'>NOT: Kilitleme işlemi sistem genelinde uygulanır ve tüm kullanıcıları etkiler.</span>")
        warning_label.set_line_wrap(True)
        main_box.pack_start(warning_label, False, False, 0)
        
        # Başlangıç durumunu kontrol et
        self.check_status()
        
    def check_status(self):
        # Kilit durumunu kontrol et
        if os.path.exists(self.lock_file):
            self.status_label.set_markup("<span weight='bold' color='red'>Durum: SİSTEM KİLİTLİ - Öğrenciler arkaplanı değiştiremez</span>")
        else:
            self.status_label.set_markup("<span weight='bold' color='green'>Durum: Kilitli Değil - Öğrenciler arkaplanı değiştirebilir</span>")
            
        # Arkaplan durumunu kontrol et
        if os.path.exists(self.background_path):
            self.current_bg_label.set_text(f"Mevcut arkaplan: {os.path.basename(self.background_path)}")
            try:
                from gi.repository import GdkPixbuf
                pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(self.background_path, 300, 150)
                self.preview_image.set_from_pixbuf(pixbuf)
            except Exception as e:
                print(f"Önizleme yüklenirken hata: {e}")
    
    def run_helper_command(self, action, background_file=None):
        """Yardımcı scripti PolicyKit ile çalıştır"""
        try:
            if action == "copy-background" and background_file:
                cmd = [
                    'pkexec', 
                    self.helper_script,
                    action,
                    self.background_path,
                    background_file
                ]
            else:
                cmd = [
                    'pkexec', 
                    self.helper_script,
                    action,
                    self.background_path
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return result.returncode == 0, result.stdout, result.stderr
            
        except subprocess.TimeoutExpired:
            return False, "", "İşlem zaman aşımına uğradı"
        except Exception as e:
            return False, "", str(e)
    
    def on_bg_select_clicked(self, widget):
        # Dosya seçme diyaloğu
        dialog = Gtk.FileChooserDialog(
            title="Arkaplan Resmi Seçin",
            parent=self.window,
            action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            "Seç", Gtk.ResponseType.OK
        )
        
        # Resim filtreleri
        filter_image = Gtk.FileFilter()
        filter_image.set_name("Resim dosyaları")
        filter_image.add_mime_type("image/jpeg")
        filter_image.add_mime_type("image/png")
        filter_image.add_mime_type("image/bmp")
        filter_image.add_pattern("*.jpg")
        filter_image.add_pattern("*.jpeg")
        filter_image.add_pattern("*.png")
        filter_image.add_pattern("*.bmp")
        filter_image.add_pattern("*.webp")
        dialog.add_filter(filter_image)
        
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            
            # Yardımcı script ile resmi kopyala
            success, stdout, stderr = self.run_helper_command("copy-background", filename)
            
            if success:
                self.current_bg_label.set_text(f"Mevcut arkaplan: {os.path.basename(filename)}")
                
                # Önizleme göster
                try:
                    from gi.repository import GdkPixbuf
                    pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(self.background_path, 300, 150)
                    self.preview_image.set_from_pixbuf(pixbuf)
                except Exception as e:
                    print(f"Önizleme yüklenirken hata: {e}")
                
                # Eğer kilitliyse arkaplanı güncelle
                if os.path.exists(self.lock_file):
                    self.update_locked_background()
                    
            else:
                self.show_error(f"Arkaplan kaydedilemedi:\n{stderr}")
        
        dialog.destroy()
    
    def update_locked_background(self):
        """Kilitli durumdayken arkaplanı güncelle"""
        # Sadece dconf update çalıştır
        try:
            subprocess.run(['pkexec', 'dconf', 'update'], check=True)
        except Exception as e:
            print(f"Dconf güncelleme hatası: {e}")
    
    def on_lock_clicked(self, widget):
        # Arkaplan dosyası kontrolü
        if not os.path.exists(self.background_path):
            self.show_error("Lütfen önce bir arkaplan resmi seçin!")
            return
        
        # Onay diyaloğu
        dialog = Gtk.MessageDialog(
            transient_for=self.window,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Masaüstü arkaplanı kilitlemek üzeresiniz. Bu işlem:\n\n• Tüm kullanıcıların arkaplanı değiştirmesini engeller\n• Sistem genelinde uygulanır\n\nDevam etmek istiyor musunuz?"
        )
        response = dialog.run()
        dialog.destroy()
        
        if response != Gtk.ResponseType.YES:
            return
        
        # Tek PolicyKit çağrısı ile kilitle
        success, stdout, stderr = self.run_helper_command("lock")
        
        if success:
            self.status_label.set_markup("<span weight='bold' color='red'>Durum: SİSTEM KİLİTLİ - Öğrenciler arkaplanı değiştiremez</span>")
            self.show_info("Masaüstü arkaplanı başarıyla kilitlendi!\n\nÖğrenciler artık arkaplanı değiştiremez.")
        else:
            self.show_error(f"Kilitleme işlemi başarısız oldu:\n{stderr}")
    
    def on_unlock_clicked(self, widget):
        # Onay diyaloğu
        dialog = Gtk.MessageDialog(
            transient_for=self.window,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Masaüstü arkaplan kilidini kaldırmak üzeresiniz. Bu işlem:\n\n• Tüm kullanıcıların arkaplanı değiştirmesine izin verir\n• Sistem genelinde uygulanır\n\nDevam etmek istiyor musunuz?"
        )
        response = dialog.run()
        dialog.destroy()
        
        if response != Gtk.ResponseType.YES:
            return
        
        # Tek PolicyKit çağrısı ile kilidi kaldır
        success, stdout, stderr = self.run_helper_command("unlock")
        
        if success:
            self.status_label.set_markup("<span weight='bold' color='green'>Durum: Kilitli Değil - Öğrenciler arkaplanı değiştirebilir</span>")
            self.show_info("Masaüstü arkaplan kilidi başarıyla kaldırıldı!\n\nÖğrenciler artık arkaplanı değiştirebilir.")
        else:
            self.show_error(f"Kilidi kaldırma işlemi başarısız oldu:\n{stderr}")
    
    def show_error(self, message):
        dialog = Gtk.MessageDialog(
            transient_for=self.window,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()
    
    def show_info(self, message):
        dialog = Gtk.MessageDialog(
            transient_for=self.window,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()

def main():
    app = BackgroundControlApp()
    app.window.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
