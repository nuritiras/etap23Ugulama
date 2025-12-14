#!/bin/bash

# Betik Adı: Kablolu_Hotspot_Yonetici_Betigi (Geliştirilmiş)
# Amacı: Kullanıcıya menü sunarak Hotspot yönetimi yapar.
# Güvenlik Kontrolü: WPA/WPA2 standardı gereği en az 8 karakterli şifre ister.

# --- FONKSİYONLAR ---

# 1. MEVCUT HOTSPOT'LARI SİLME FONKSİYONU
sil_hotspotlar() {
    echo "### MEVCUT HOTSPOT BAĞLANTILARI SİLİNİYOR... ###"
    
    # [Önceki kodlar (Hotspot silme ve arayüz koparma) buraya kadar aynı kalacak]
    
    # ... (Önceki kodlar devam ediyor) ...
    
    # 2. Kablosuz Arayüzü (wlp2s0 gibi) Her Türlü Bağlantıdan Koparma
    IFACE_KABLOSUZ=$(nmcli device status | grep wifi | awk '{print $1}' | head -n 1)
    if [ -n "$IFACE_KABLOSUZ" ]; then
         echo "Kablosuz Arayüz ($IFACE_KABLOSUZ) tüm bağlantılardan koparılıyor..."
         nmcli device disconnect "$IFACE_KABLOSUZ" > /dev/null 2>&1
    fi
    
    echo "Kablosuz ağ bağdaştırıcısı artık serbest modda."

    # EN KESİN ÇÖZÜM: NetworkManager Servisini Yeniden Başlatma
    echo "GUI listesini temizlemek için NetworkManager servisi yeniden başlatılıyor..."
    systemctl restart NetworkManager

    echo "TÜM TEMİZLİK İŞLEMLERİ TAMAMLANDI."
}

# 2. YENİ HOTSPOT OLUŞTURMA FONKSİYONU
olustur_hotspot() {
    echo "### YENİ HOTSPOT OLUŞTURMA İŞLEMİ BAŞLATILIYOR... ###"

    # --- KULLANICIDAN GİRİŞ ALMA ---
    read -r -p "Lütfen Hotspot için bir Ağ Adı (SSID) girin: " SSID
    if [ -z "$SSID" ]; then
        echo "HATA: Ağ Adı boş bırakılamaz. İşlem iptal edildi."
        return 1
    fi

    # Parola (PSK) Kontrol Döngüsü
    while true; do
        read -r -s -p "Lütfen Hotspot için EN AZ 8 KARAKTERLİ bir Parola (PSK) girin: " SIFRE
        echo "" 

        if [ -z "$SIFRE" ]; then
            echo "HATA: Parola boş bırakılamaz. WPA/WPA2 için gereklidir."
        elif [ ${#SIFRE} -lt 8 ]; then
            echo "HATA: Parola en az 8 karakter olmalıdır. Lütfen tekrar girin."
        else
            break # 8 karakter ve üzeri girildiyse döngüden çık
        fi
    done

    # Hotspot Bağlantısının NetworkManager'daki adı
    BAGLANTI_ADI="Hotspot_$SSID" 

    # 1. Kablolu ve Kablosuz Arayüzleri Otomatik Tespit Etme
    echo "1. Kablolu (Ethernet) ve Kablosuz (Wi-Fi) Arayüzler Tespit Ediliyor..."
    IFACE_KABLOLU=$(nmcli device status | grep ethernet | awk '{print $1}' | head -n 1)
    IFACE_KABLOSUZ=$(nmcli device status | grep wifi | awk '{print $1}' | head -n 1)

    if [ -z "$IFACE_KABLOLU" ] || [ -z "$IFACE_KABLOSUZ" ]; then
        echo "HATA: Gerekli arayüzler bulunamadı. Kablolu ve kablosuz bağdaştırıcıların aktif olduğundan emin olun."
        echo "Bulunan Kablolu: $IFACE_KABLOLU, Bulunan Kablosuz: $IFACE_KABLOSUZ"
        return 1
    fi

    echo "   -> Giriş Arayüzü (İnternet): $IFACE_KABLOLU"
    echo "   -> Çıkış Arayüzü (Hotspot): $IFACE_KABLOSUZ"

    # Kullanıcıdan onay alma
    read -r -p "Bu arayüzler doğru mu? (e/h): " onay
    if [[ "$onay" != "e" ]]; then
        echo "İşlem iptal edildi."
        return 1
    fi

    # 2. Wi-Fi Radyo Durumunu Aç
    echo "2. Wi-Fi Radyo Durumu Açılıyor..."
    sudo nmcli radio wifi on

    # 3. Eski Bağlantıyı Sil (Temizlik)
    nmcli connection delete "$BAGLANTI_ADI" > /dev/null 2>&1

    # 4. Hotspot Bağlantısını Oluşturma (Access Point Modu)
    echo "4. Yeni Hotspot Bağlantısı Oluşturuluyor ($SSID)..."
    nmcli device wifi hotspot ifname "$IFACE_KABLOSUZ" con-name "$BAGLANTI_ADI" ssid "$SSID"

    # 5. Şifre ve Güvenlik Ayarlarını Yapma (Artık şifrenin geçerli olduğundan eminiz)
    echo "5. Şifre (WPA/WPA2) Ayarları Yapılıyor..."
    nmcli connection modify "$BAGLANTI_ADI" wifi-sec.key-mgmt wpa-psk
    nmcli connection modify "$BAGLANTI_ADI" wifi-sec.psk "$SIFRE"

    # 6. Hotspot'u Etkinleştirme
    echo "6. Hotspot Ağı Etkinleştiriliyor..."
    nmcli connection up "$BAGLANTI_ADI"

    echo "### Hotspot Başarıyla Kuruldu! ###"
    echo "Ağ Adı (SSID): $SSID"
    echo "Parola: (Gizli) - Güvenlik ayarı WPA/WPA2."
}

# --- ANA MENÜ ---

# Sudo yetkisi kontrolü
if [ "$EUID" -ne 0 ]; then
    echo "HATA: Lütfen bu betiği 'sudo' ile çalıştırın. (Örn: sudo ./hotspot-yonetici.sh)"
    exit 1
fi

echo "==============================================="
echo "       HOTSPOT YÖNETİCİ MENÜSÜ"
echo "==============================================="
echo "1 - Yeni Hotspot Oluştur (Kablolu İnterneti Paylaş)"
echo "2 - Mevcut Hotspot Bağlantılarını Sil/Kapat"
echo "3 - Çıkış"
echo "-----------------------------------------------"

read -r -p "Seçiminizi yapın (1/2/3): " SECIM

case $SECIM in
    1)
        olustur_hotspot
        ;;
    2)
        sil_hotspotlar
        ;;
    3)
        echo "İşlem sonlandırıldı."
        ;;
    *)
        echo "Geçersiz seçim. Lütfen 1, 2 veya 3 girin."
        ;;
esac

echo "==============================================="