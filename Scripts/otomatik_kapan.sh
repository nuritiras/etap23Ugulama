#!/bin/bash

clear
echo "🖥️ ETAP Tahta Kapatma Zamanlayıcısı"
echo "-----------------------------------------------"

# Geri alma seçeneği
read -p "Daha önce bu betikle yapılan systemd kapanma ayarlarını kaldırmak ister misiniz? (e/h): " geri_al
if [[ "$geri_al" =~ ^[eE]$ ]]; then
    echo "🔄 Kaldırma işlemi başlatılıyor..."

    # Zamanlayıcıyı durdur ve devre dışı bırak
    sudo systemctl stop tahta-kapat.timer 2>/dev/null
    sudo systemctl disable tahta-kapat.timer 2>/dev/null

    # enable ile oluşan symlink'i de sil
    sudo rm -f /etc/systemd/system/multi-user.target.wants/tahta-kapat.timer

    # Servis ve timer dosyalarını sil
    sudo rm -f /etc/systemd/system/tahta-kapat.timer /etc/systemd/system/tahta-kapat.service

    # systemd yeniden yükle
    sudo systemctl daemon-reload

    echo "✅ Systemd zamanlayıcı ve servis dosyaları tamamen kaldırıldı."
    echo ""
fi

# Yeni ayar isteği
read -p "Yeni bir kapanma süresi belirlemek ister misiniz? (e/h): " yeni_istek
if [[ "$yeni_istek" =~ ^[hH]$ ]]; then
    echo "ℹ️ Kapanma ayarı yapılmadı. Pencereyi kapatabilirsiniz."
    exit 0
fi

# Dakika al
read -p "Kaç dakika sonra tahta kapanmalı?: " dakika
if ! [[ "$dakika" =~ ^[0-9]+$ ]]; then
    echo "⛔ Geçersiz sayı girdiniz."
    exit 1
fi

# Servis dosyası (her durumda çalışır)
sudo tee /etc/systemd/system/tahta-kapat.service > /dev/null <<EOF
[Unit]
Description=Tahtayı kapat

[Service]
Type=oneshot
ExecStart=/usr/sbin/poweroff
EOF

# Zamanlayıcı dosyası
sudo tee /etc/systemd/system/tahta-kapat.timer > /dev/null <<EOF
[Unit]
Description=Tahta $dakika dakika sonra kapansın

[Timer]
OnActiveSec=${dakika}min
AccuracySec=1s
Unit=tahta-kapat.service

[Install]
WantedBy=multi-user.target
EOF

# Zamanlayıcıyı etkinleştir
sudo systemctl daemon-reexec
sudo systemctl daemon-reload
sudo systemctl start tahta-kapat.timer
sudo systemctl enable tahta-kapat.timer

echo ""
echo "✅ Tahta $dakika dakika sonra tamamen kapanacak şekilde ayarlandı."
echo "🗂️ Bu pencereyi kapatmanız sistemin çalışmasını etkilemez."
echo ""
read -p "Devam etmek için [Enter] tuşuna basın..."

