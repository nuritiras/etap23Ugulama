#!/bin/bash

# Betiği çalıştırmadan önce root yetkisini kontrol et
if [ "$(id -u)" -ne 0 ]; then
    echo "Hata: Bu betiği çalıştırmak için root yetkisi gereklidir."
    echo "Lütfen 'sudo ./hostname_degistir.sh' şeklinde çalıştırın."
    exit 1
fi

# Mevcut cihaz adını al
MEVCUT_HOSTNAME=$(hostname)
echo "---------------------------------------------------"
echo "Mevcut Cihaz Adınız: $MEVCUT_HOSTNAME"
echo "---------------------------------------------------"

# Kullanıcıdan yeni cihaz adını iste
read -p "Lütfen yeni cihaz adını (hostname) girin: " YENI_HOSTNAME

# Girilen adın boş olup olmadığını kontrol et
if [ -z "$YENI_HOSTNAME" ]; then
    echo "Hata: Cihaz adı boş bırakılamaz. İşlem iptal edildi."
    exit 1
fi

# 1. /etc/hostname dosyasını güncelle
echo -n "Hostname dosyası güncelleniyor (/etc/hostname)... "
echo "$YENI_HOSTNAME" > /etc/hostname
echo "Tamamlandı."

# 2. /etc/hosts dosyasını güncelle
echo -n "Hosts dosyası güncelleniyor (/etc/hosts)... "

# hosts dosyasında eski adı yeni adla değiştir
# sed ile sadece 127.0.0.1 ile başlayan satırlardaki eski adı değiştiriyoruz.
sed -i "s/127.0.0.1\t$MEVCUT_HOSTNAME/127.0.0.1\t$YENI_HOSTNAME/g" /etc/hosts
sed -i "s/127.0.0.1 $MEVCUT_HOSTNAME/127.0.0.1 $YENI_HOSTNAME/g" /etc/hosts # Bazı sistemlerde tab yerine boşluk olabilir
echo "Tamamlandı."

# 3. hostnamectl ile hemen geçerli yap
echo -n "Sistemdeki hostname hemen uygulanıyor... "
hostnamectl set-hostname "$YENI_HOSTNAME"
echo "Tamamlandı."

# Kontrol ve bilgilendirme
echo "---------------------------------------------------"
echo "Başarılı! Cihaz adı $MEVCUT_HOSTNAME iken $YENI_HOSTNAME olarak değiştirildi."
echo "Yeni Cihaz Adınız: $(hostname)"
echo "---------------------------------------------------"
echo "ÖNEMLİ: Bu değişikliğin terminal oturumunuzda tamamen geçerli olması için"
echo "lütfen yeni bir terminal oturumu açın veya sisteminizi yeniden başlatın."
echo "---------------------------------------------------"
echo "ÖNEMLİ: Değişikliğin tam olarak geçerli olması için lütfen sistemi yeniden başlatın."

# Kullanıcı Enter'a basana kadar terminali açık tut
read -p "İşlem bitti. Çıkmak için ENTER tuşuna basın..."
