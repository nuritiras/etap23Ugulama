#!/bin/bash

clear
echo "🖥️ ETAP Tahta Belirli Saatte Kapatma Zamanlayıcısı"
echo "--------------------------------------------------"

# Geri alma seçeneği
read -p "Daha önce bu betikle yapılan systemd kapanma ayarlarını kaldırmak ister misiniz? (e/h): " geri_al
if [[ "$geri_al" =~ ^[eE]$ ]]; then
    echo "🔄 Kaldırma işlemi başlatılıyor..."

    sudo systemctl stop tahta-kapat.timer 2>/dev/null
    sudo systemctl disable tahta-kapat.timer 2>/dev/null
    sudo rm -f /etc/systemd/system/multi-user.target.wants/tahta-kapat.timer
    sudo rm -f /etc/systemd/system/tahta-kapat.timer /etc/systemd/system/tahta-kapat.service
    sudo systemctl daemon-reload

    echo "✅ Systemd zamanlayıcı ve servis dosyaları tamamen kaldırıldı."
    echo ""
fi

# Yeni ayar isteği
read -p "Yeni bir kapanma saati belirlemek ister misiniz? (e/h): " yeni_istek
if [[ "$yeni_istek" =~ ^[hH]$ ]]; then
    echo "ℹ️ Kapanma ayarı yapılmadı. Pencereyi kapatabilirsiniz."
    exit 0
fi

# Saat ve dakika al
read -p "Kaçta kapanmalı? (örnek: 17:12): " saat_dakika
if ! [[ "$saat_dakika" =~ ^([01]?[0-9]|2[0-3]):[0-5][0-9]$ ]]; then
    echo "⛔ Geçersiz saat formatı girdiniz. Örnek: 17:12"
    exit 1
fi

# Servis dosyası
sudo tee /etc/systemd/system/tahta-kapat.service > /dev/null <<EOF
[Unit]
Description=Tahtayı kapat

[Service]
Type=oneshot
ExecStart=/usr/sbin/poweroff
EOF

# Zamanlayıcı dosyası (belirli saatte tetiklenir)
sudo tee /etc/systemd/system/tahta-kapat.timer > /dev/null <<EOF
[Unit]
Description=Tahta her gün saat $saat_dakika'de kapansın

[Timer]
OnCalendar=*-*-* $saat_dakika:00
AccuracySec=1s
Unit=tahta-kapat.service

[Install]
WantedBy=timers.target
EOF

# Zamanlayıcıyı etkinleştir
sudo systemctl daemon-reexec
sudo systemctl daemon-reload
sudo systemctl start tahta-kapat.timer
sudo systemctl enable tahta-kapat.timer

echo ""
echo "✅ Tahta her gün saat $saat_dakika'de tamamen kapanacak şekilde ayarlandı."
echo "🗂️ Bu pencereyi kapatmanız sistemin çalışmasını etkilemez."
echo ""
read -p "Devam etmek için [Enter] tuşuna basın..."

