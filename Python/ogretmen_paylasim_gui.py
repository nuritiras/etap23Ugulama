#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import shutil
import subprocess
from datetime import datetime

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

OKUL_ADI = "Ticaret Mesleki ve Teknik Anadolu Lisesi"  # Burayı okula göre düzenleyebilirsin
LOGO_YOLU = "/usr/share/pixmaps/okul-logo.png"        # Okul logosunu buraya koyarsan görüntülenir


class OgretmenPaylasimPenceresi(Gtk.Window):
    def __init__(self):
        super().__init__(title=f"Öğretmen Paylaşımı Kurucu - {OKUL_ADI}")
        self.set_default_size(650, 420)
        self.set_border_width(10)

        # Root kontrolü
        if os.geteuid() != 0:
            self.hata_mesaji(
                "Bu uygulama sistem ayarlarını değiştirdiği için\n"
                "yönetici (root) yetkisiyle çalıştırılmalıdır.\n\n"
                "Örnek:\n  sudo /usr/local/sbin/ogretmen_paylasim_gui.py"
            )
            Gtk.main_quit()

        self.css_yukle()
        self.arayuz_olustur()

    def css_yukle(self):
        css = b"""
        window {
            background-color: #f5f5f5;
        }
        .banner-box {
            background: #004d7a;
            padding: 16px;
        }
        .banner-title {
            color: #ffffff;
            font-weight: bold;
            font-size: 18px;
        }
        .banner-subtitle {
            color: #e0e0e0;
            font-size: 11px;
        }
        .form-label {
            font-weight: 600;
        }
        .apply-button {
            font-weight: bold;
        }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def arayuz_olustur(self):
        ana_kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(ana_kutu)

        # ÜST BANNER (Kurumsal Alan)
        banner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        banner.get_style_context().add_class("banner-box")

        if os.path.exists(LOGO_YOLU):
            logo = Gtk.Image.new_from_file(LOGO_YOLU)
            logo.set_pixel_size(64)
            banner.pack_start(logo, False, False, 0)

        yazi_kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        baslik = Gtk.Label(label=f"{OKUL_ADI}")
        baslik.get_style_context().add_class("banner-title")
        baslik.set_xalign(0.0)

        alt_yazi = Gtk.Label(label="Windows Sunucudaki 'öğretmen' Paylaşımını Otomatik Bağlama ve Kısayol Oluşturma Aracı")
        alt_yazi.get_style_context().add_class("banner-subtitle")
        alt_yazi.set_xalign(0.0)

        yazi_kutu.pack_start(baslik, False, False, 0)
        yazi_kutu.pack_start(alt_yazi, False, False, 0)

        banner.pack_start(yazi_kutu, True, True, 0)
        ana_kutu.pack_start(banner, False, False, 0)

        # FORM ALANI
        form_kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        form_kutu.set_margin_top(10)
        form_kutu.set_margin_bottom(10)
        form_kutu.set_margin_start(10)
        form_kutu.set_margin_end(10)

        grid = Gtk.Grid(column_spacing=8, row_spacing=6)
        form_kutu.pack_start(grid, True, True, 0)

        satir = 0

        def etiket_ekle(text):
            lbl = Gtk.Label(label=text)
            lbl.set_xalign(1.0)
            lbl.get_style_context().add_class("form-label")
            return lbl

        # Sunucu IP / Ad
        self.entry_server = Gtk.Entry()
        self.entry_server.set_text("10.10.10.5")

        grid.attach(etiket_ekle("Sunucu IP / Ad:"), 0, satir, 1, 1)
        grid.attach(self.entry_server,              1, satir, 2, 1)
        satir += 1

        # Paylaşım adı
        self.entry_share = Gtk.Entry()
        self.entry_share.set_text("ogretmen")

        grid.attach(etiket_ekle("Paylaşım Adı:"), 0, satir, 1, 1)
        grid.attach(self.entry_share,             1, satir, 2, 1)
        satir += 1

        # Mount noktası
        self.entry_mount = Gtk.Entry()
        self.entry_mount.set_text("/mnt/ogretmen")

        grid.attach(etiket_ekle("Mount Noktası:"), 0, satir, 1, 1)
        grid.attach(self.entry_mount,              1, satir, 2, 1)
        satir += 1

        # Windows kullanıcı adı
        self.entry_user = Gtk.Entry()
        self.entry_user.set_text("ogrt")

        grid.attach(etiket_ekle("Windows Kullanıcı Adı:"), 0, satir, 1, 1)
        grid.attach(self.entry_user,                      1, satir, 2, 1)
        satir += 1

        # Windows şifre
        self.entry_pass = Gtk.Entry()
        self.entry_pass.set_visibility(False)
        self.entry_pass.set_invisible_char("•")

        grid.attach(etiket_ekle("Windows Şifre:"), 0, satir, 1, 1)
        grid.attach(self.entry_pass,             1, satir, 2, 1)
        satir += 1

        # Domain / Workgroup
        self.entry_domain = Gtk.Entry()
        self.entry_domain.set_text("WORKGROUP")

        grid.attach(etiket_ekle("Domain / Workgroup:"), 0, satir, 1, 1)
        grid.attach(self.entry_domain,                 1, satir, 2, 1)
        satir += 1

        # Açıklama notu
        not_label = Gtk.Label(
            label="Not: Bu ayarlar, tüm öğretmen kullanıcılarında Windows paylaşımını\n"
                  "otomatik bağlar ve masaüstünde 'Öğretmen Paylaşımı' kısayolunu oluşturur."
        )
        not_label.set_xalign(0.0)
        form_kutu.pack_start(not_label, False, False, 8)

        ana_kutu.pack_start(form_kutu, True, True, 0)

        # ALT BUTONLAR
        buton_kutu = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        buton_kutu.set_halign(Gtk.Align.END)

        self.btn_uygula = Gtk.Button(label="Ayarları Uygula")
        self.btn_uygula.get_style_context().add_class("apply-button")
        self.btn_uygula.connect("clicked", self.ayarlar_uygula)

        btn_kapat = Gtk.Button(label="Kapat")
        btn_kapat.connect("clicked", lambda w: Gtk.main_quit())

        buton_kutu.pack_start(self.btn_uygula, False, False, 0)
        buton_kutu.pack_start(btn_kapat,       False, False, 0)

        ana_kutu.pack_start(buton_kutu, False, False, 0)

    # Yardımcı mesaj pencereleri
    def hata_mesaji(self, mesaj):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Hata",
        )
        dialog.format_secondary_text(mesaj)
        dialog.run()
        dialog.destroy()

    def bilgi_mesaji(self, baslik, mesaj):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=baslik,
        )
        dialog.format_secondary_text(mesaj)
        dialog.run()
        dialog.destroy()

    def onay_sor(self, mesaj):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Onay",
        )
        dialog.format_secondary_text(mesaj)
        cevap = dialog.run()
        dialog.destroy()
        return cevap == Gtk.ResponseType.YES

    def ayarlar_uygula(self, widget):
        server = self.entry_server.get_text().strip()
        share = self.entry_share.get_text().strip()
        mount = self.entry_mount.get_text().strip()
        user = self.entry_user.get_text().strip()
        passwd = self.entry_pass.get_text().strip()
        domain = self.entry_domain.get_text().strip() or "WORKGROUP"

        if not all([server, share, mount, user, passwd]):
            self.hata_mesaji("Lütfen tüm alanları eksiksiz doldurun.")
            return

        if not self.onay_sor(
            f"Aşağıdaki ayarlar uygulanacak:\n\n"
            f"Sunucu   : {server}\n"
            f"Paylaşım : {share}\n"
            f"Mount    : {mount}\n"
            f"Kullanıcı: {user}\n"
            f"Domain   : {domain}\n\n"
            f"Devam etmek istiyor musunuz?"
        ):
            return

        try:
            self.btn_uygula.set_sensitive(False)
            self.sistem_ayarlari_uygula(server, share, mount, user, passwd, domain)
            self.bilgi_mesaji(
                "İşlem Tamamlandı",
                "Öğretmen paylaşımı başarıyla yapılandırıldı.\n\n"
                "• Paylaşım otomatik bağlanacak.\n"
                "• Öğretmenler tekrar giriş yaptıklarında\n"
                "  masaüstlerinde 'Öğretmen Paylaşımı' kısayolunu görecekler."
            )
        except Exception as e:
            self.hata_mesaji(f"İşlem sırasında bir hata oluştu:\n\n{e}")
        finally:
            self.btn_uygula.set_sensitive(True)

    def sistem_ayarlari_uygula(self, server, share, mount, user, passwd, domain):
        # 1) Mount klasörü
        os.makedirs(mount, exist_ok=True)

        # 2) Kimlik dosyası
        cred_path = f"/etc/samba/creds-{share}"
        with open(cred_path, "w", encoding="utf-8") as f:
            f.write(f"username={user}\npassword={passwd}\ndomain={domain}\n")
        os.chmod(cred_path, 0o600)

        # 3) fstab yedeği
        backup_name = f"/etc/fstab.{datetime.now().strftime('%Y%m%d-%H%M%S')}.bak"
        shutil.copy("/etc/fstab", backup_name)

        # 4) fstab içinden eski blokları temizle
        marker_start = "# OGRETMEN_PAYLASIM_BASLA"
        marker_end   = "# OGRETMEN_PAYLASIM_BITIR"
        new_lines = []
        with open("/etc/fstab", "r", encoding="utf-8") as f:
            skip = False
            for line in f:
                if marker_start in line:
                    skip = True
                    continue
                if marker_end in line:
                    skip = False
                    continue
                if not skip:
                    new_lines.append(line)

        # 5) Yeni blok ekle
        new_lines.append("\n")
        new_lines.append(f"{marker_start}\n")
        new_lines.append(f"//{server}/{share}  {mount}  cifs  credentials={cred_path},"
                         f"iocharset=utf8,uid=1000,gid=1000,file_mode=0777,dir_mode=0777,"
                         f"noperm,nofail  0  0\n")
        new_lines.append(f"{marker_end}\n")

        with open("/etc/fstab", "w", encoding="utf-8") as f:
            f.writelines(new_lines)

        # 6) mount -a test
        sonuc = subprocess.run(
            ["mount", "-a"],
            text=True,
            capture_output=True
        )
        if sonuc.returncode != 0:
            raise RuntimeError(
                f"mount -a komutu başarısız oldu.\n\nSTDOUT:\n{sonuc.stdout}\n\nSTDERR:\n{sonuc.stderr}\n"
                f"Yedek fstab: {backup_name}"
            )

        # 7) Tüm kullanıcılar için kısayol scripti
        kisayol_script = "/usr/local/bin/ogretmen-kisayol.sh"
        script_icerik = f"""#!/bin/bash
MOUNT_DIR="{mount}"

DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null)"

if [ -z "$DESKTOP_DIR" ]; then
    if [ -d "$HOME/Masaüstü" ]; then
        DESKTOP_DIR="$HOME/Masaüstü"
    elif [ -d "$HOME/Desktop" ]; then
        DESKTOP_DIR="$HOME/Desktop"
    else
        DESKTOP_DIR="$HOME/Masaüstü"
        mkdir -p "$DESKTOP_DIR"
    fi
fi

mkdir -p "$DESKTOP_DIR"

SHORTCUT="$DESKTOP_DIR/ogretmen-paylasim.desktop"

cat <<EOD > "$SHORTCUT"
[Desktop Entry]
Type=Application
Name=Öğretmen Paylaşımı
Icon=folder-remote
Exec=xdg-open "$mount"
Terminal=false
EOD

chmod +x "$SHORTCUT"
"""
        with open(kisayol_script, "w", encoding="utf-8") as f:
            f.write(script_icerik)
        os.chmod(kisayol_script, 0o755)

        # 8) Autostart kaydı (GNOME + Cinnamon)
        autostart_dir = "/etc/xdg/autostart"
        os.makedirs(autostart_dir, exist_ok=True)
        autostart_file = os.path.join(autostart_dir, "ogretmen-kisayol.desktop")
        desktop_icerik = f"""[Desktop Entry]
Type=Application
Name=Öğretmen Paylaşımı Kısayol Oluşturucu
Exec=/usr/local/bin/ogretmen-kisayol.sh
OnlyShowIn=GNOME;X-Cinnamon;
NoDisplay=true
"""
        with open(autostart_file, "w", encoding="utf-8") as f:
            f.write(desktop_icerik)
        os.chmod(autostart_file, 0o644)


def main():
    win = OgretmenPaylasimPenceresi()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()

