#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys

class AutoShutdownGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ETAP Tahta Kapatma Zamanlayıcısı")
        self.root.geometry("500x350")
        self.root.resizable(False, False)
        
        # Pencereyi ortala
        self.center_window()
        
        # Stil ayarları
        self.setup_styles()
        
        # GUI bileşenlerini oluştur
        self.create_widgets()
        
        # Mevcut zamanlayıcı durumunu kontrol et
        self.check_timer_status()
    
    def center_window(self):
        """Pencereyi ekranın ortasına yerleştir"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """TTK stil ayarları"""
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Success.TLabel', foreground='green')
        style.configure('Warning.TLabel', foreground='orange')
        style.configure('Error.TLabel', foreground='red')
    
    def create_widgets(self):
        """GUI bileşenlerini oluştur"""
        # Başlık
        title_label = ttk.Label(self.root, text="🖥️ ETAP Tahta Kapatma Zamanlayıcısı", style='Title.TLabel')
        title_label.pack(pady=10)
        
        # Ayırıcı
        ttk.Separator(self.root, orient='horizontal').pack(fill='x', padx=20, pady=5)
        
        # Mevcut ayar bilgisi
        self.status_frame = ttk.Frame(self.root)
        self.status_frame.pack(pady=10, padx=20, fill='x')
        
        self.status_label = ttk.Label(self.status_frame, text="Sistem kontrol ediliyor...")
        self.status_label.pack()
        
        # Ayırıcı
        ttk.Separator(self.root, orient='horizontal').pack(fill='x', padx=20, pady=5)
        
        # Geri alma butonu
        self.remove_button = ttk.Button(self.root, text="❌ Mevcut Zamanlayıcıyı Kaldır", command=self.remove_timer)
        self.remove_button.pack(pady=5)
        
        # Ayırıcı
        ttk.Separator(self.root, orient='horizontal').pack(fill='x', padx=20, pady=10)
        
        # Yeni zamanlayıcı ayarları
        settings_frame = ttk.LabelFrame(self.root, text="Yeni Kapanma Zamanlayıcısı Ayarla")
        settings_frame.pack(pady=10, padx=20, fill='x')
        
        # Dakika girişi
        time_frame = ttk.Frame(settings_frame)
        time_frame.pack(pady=10, padx=10, fill='x')
        
        ttk.Label(time_frame, text="Kapanma süresi (dakika):").pack(side='left')
        
        self.minutes_var = tk.StringVar()
        self.minutes_entry = ttk.Entry(time_frame, textvariable=self.minutes_var, width=10)
        self.minutes_entry.pack(side='left', padx=5)
        
        # Butonlar
        button_frame = ttk.Frame(settings_frame)
        button_frame.pack(pady=10)
        
        self.set_button = ttk.Button(button_frame, text="✅ Zamanlayıcıyı Ayarla", command=self.set_timer)
        self.set_button.pack(side='left', padx=5)
        
        ttk.Button(button_frame, text="🔄 Yenile", command=self.check_timer_status).pack(side='left', padx=5)
        
        # Bilgi alanı
        info_frame = ttk.LabelFrame(self.root, text="Bilgi")
        info_frame.pack(pady=10, padx=20, fill='x')
        
        info_text = """• Sistem belirtilen süre sonunda tamamen kapanacaktır
• Zamanlayıcıyı istediğiniz zaman kaldırabilirsiniz
• Bu pencereyi kapatmanız zamanlayıcıyı etkilemez
• İşlemler için yönetici şifresi gerekebilir"""
        
        info_label = ttk.Label(info_frame, text=info_text, justify='left')
        info_label.pack(pady=10, padx=10)
    
    def run_command(self, command, sudo=False):
        """Komut çalıştırma"""
        try:
            if sudo:
                command = ['sudo'] + command
            
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            return True, result.stdout
        except subprocess.CalledProcessError as e:
            return False, e.stderr
    
    def check_timer_status(self):
        """Zamanlayıcı durumunu kontrol et"""
        success, output = self.run_command(['systemctl', 'is-active', 'tahta-kapat.timer'])
        
        if success and 'active' in output:
            # Zamanlayıcı aktif, detayları al
            success, timer_info = self.run_command(['systemctl', 'list-timers', 'tahta-kapat.timer', '--no-pager'])
            
            if success:
                lines = timer_info.strip().split('\n')
                if len(lines) >= 3:
                    next_time = lines[2].split()[2] + " " + lines[2].split()[3]
                    left_time = lines[2].split()[4] + " " + lines[2].split()[5]
                    status_text = f"✅ Aktif - Sonraki çalışma: {next_time} ({left_time} kaldı)"
                else:
                    status_text = "✅ Zamanlayıcı aktif"
            else:
                status_text = "✅ Zamanlayıcı aktif"
            
            self.status_label.config(text=status_text, style='Success.TLabel')
            self.remove_button.config(state='normal')
        else:
            self.status_label.config(text="❌ Zamanlayıcı aktif değil", style='Error.TLabel')
            self.remove_button.config(state='normal')
    
    def remove_timer(self):
        """Zamanlayıcıyı kaldır"""
        result = messagebox.askyesno("Onay", "Mevcut zamanlayıcıyı kaldırmak istediğinizden emin misiniz?")
        
        if not result:
            return
        
        commands = [
            ['systemctl', 'stop', 'tahta-kapat.timer'],
            ['systemctl', 'disable', 'tahta-kapat.timer'],
            ['rm', '-f', '/etc/systemd/system/multi-user.target.wants/tahta-kapat.timer'],
            ['rm', '-f', '/etc/systemd/system/tahta-kapat.timer'],
            ['rm', '-f', '/etc/systemd/system/tahta-kapat.service'],
            ['systemctl', 'daemon-reload']
        ]
        
        for cmd in commands:
            success, output = self.run_command(cmd, sudo=True)
            if not success:
                messagebox.showerror("Hata", f"Kaldırma işlemi sırasında hata:\n{output}")
                return
        
        messagebox.showinfo("Başarılı", "Zamanlayıcı başarıyla kaldırıldı!")
        self.check_timer_status()
    
    def set_timer(self):
        """Yeni zamanlayıcı ayarla"""
        minutes = self.minutes_var.get().strip()
        
        if not minutes:
            messagebox.showerror("Hata", "Lütfen bir dakika değeri girin!")
            return
        
        if not minutes.isdigit():
            messagedown.showerror("Hata", "Lütfen geçerli bir sayı girin!")
            return
        
        minutes_int = int(minutes)
        if minutes_int <= 0:
            messagebox.showerror("Hata", "Lütfen 0'dan büyük bir değer girin!")
            return
        
        result = messagebox.askyesno("Onay", 
            f"Tahta {minutes} dakika sonra kapanacak şekilde ayarlansın mı?\n\n"
            "Bu işlem sistemin tamamen kapanmasına neden olacaktır!")
        
        if not result:
            return
        
        # Servis dosyasını oluştur
        service_content = """[Unit]
Description=Tahtayı kapat

[Service]
Type=oneshot
ExecStart=/usr/sbin/poweroff
"""
        
        success, output = self.run_command(['tee', '/etc/systemd/system/tahta-kapat.service'], sudo=True)
        if success:
            subprocess.run(['echo', service_content], stdout=subprocess.PIPE, input=service_content.encode())
        
        # Timer dosyasını oluştur
        timer_content = f"""[Unit]
Description=Tahta {minutes} dakika sonra kapansın

[Timer]
OnActiveSec={minutes}min
AccuracySec=1s
Unit=tahta-kapat.service

[Install]
WantedBy=multi-user.target
"""
        
        success, output = self.run_command(['tee', '/etc/systemd/system/tahta-kapat.timer'], sudo=True)
        if success:
            subprocess.run(['echo', timer_content], stdout=subprocess.PIPE, input=timer_content.encode())
        
        # Zamanlayıcıyı etkinleştir
        commands = [
            ['systemctl', 'daemon-reload'],
            ['systemctl', 'start', 'tahta-kapat.timer'],
            ['systemctl', 'enable', 'tahta-kapat.timer']
        ]
        
        for cmd in commands:
            success, output = self.run_command(cmd, sudo=True)
            if not success:
                messagebox.showerror("Hata", f"Zamanlayıcı ayarlanırken hata:\n{output}")
                return
        
        messagebox.showinfo("Başarılı", 
            f"✅ Tahta {minutes} dakika sonra tamamen kapanacak şekilde ayarlandı!\n\n"
            "🗂️ Bu pencereyi kapatmanız sistemin çalışmasını etkilemez.")
        
        self.minutes_var.set("")
        self.check_timer_status()

def main():
    # Root kontrolü
    if os.geteuid() != 0:
        # GUI ile sudo şifresi isteme
        subprocess.run(['sudo', '-k'])  # Önbelleği temizle
        
        # Python dosyasını sudo ile yeniden başlat
        try:
            subprocess.run(['sudo', sys.executable] + sys.argv, check=True)
            sys.exit(0)
        except subprocess.CalledProcessError:
            print("İptal edildi veya hata oluştu!")
            sys.exit(1)
    
    root = tk.Tk()
    app = AutoShutdownGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()