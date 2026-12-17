# Kart İçi Çok-Sensörlü Kestirimci Bakım Sistemi

T3-GEM-01 üzerinde hiçbir harici donanım kullanmadan, yerleşik sensör ve fiziksel LED'ler ile çalışan düşük gecikmeli (3.17 ms) Edge AI kestirimci bakım uygulaması.

## Problem ve kullanım senaryosu

Endüstriyel motorlar, pompalar ve dönen makinelerde oluşan titreşim, aşırı ısınma ve nem anomalilerinin erken tespiti beklenmedik duruşları ve bakım maliyetlerini önler. Bu uygulamanın bulut ya da harici bilgisayar yerine doğrudan kart üzerinde (uçta) çalışması; internet bağlantısına ihtiyaç duymadan anlık karar alınmasını, veri gizliliğini ve düşük güç tüketimiyle 7/24 kesintisiz çalışmayı sağlar.

**Neden Raspberry Pi değil de T3-GEM-01?**
- **Sıfır Harici Donanım:** Raspberry Pi üzerinde dahili sıcaklık/nem, IMU veya basınç sensörü bulunmaz; harici kablo ve modül gerektirir. T3-GEM-01 üzerinde yerleşik TI HDC2010 ve kullanıcı LED'leri doğrudan PCB'ye entegre gelir.
- **Uçta Yapay Zekâ Mimarisi:** T3-GEM-01 (TI J722S SoC) dahili donanımsal hızlandırıcı (TIDL / NPU) ve resmi `t3-gem-o1-edgeai` ekosistemiyle endüstriyel ürünleşmeye doğrudan uygundur.

## Donanım düzeneği

Projede **hiçbir harici donanım (USB kamera, mikrofon, breadboard vb.) kullanılmamıştır.** Tüm işlemler doğrudan T3-GEM-01 kartının kendi bileşenleriyle gerçekleştirilir:
- **Sıcaklık ve Nem Sensörü:** Yerleşik **TI HDC2010** (`I2C-3`, adres `0x41`, Linux IIO arayüzü: `/sys/bus/iio/devices/iio:device0`)
- **Durum Göstergesi:** Kart üstü fiziksel **GREEN** (Normal) ve **RED** (Anomali) kullanıcı LED'leri (`/sys/class/leds/GREEN`, `/sys/class/leds/RED`)
- **Hibrit Veri Akışı:** Linux IIO üzerinden canlı HDC2010 verisi okunabilmekte, IMU tarafı ise simülasyon arayüzü (`IMUSim`) ile desteklenmektedir.

*(Not: Düzenek fotoğrafı `docs/duzenek.jpg` olarak teslim öncesi eklenecektir.)*

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + `t3-gem-o1-edgeai` 11.0.

Kurulum tamamlandıktan sonra uygulama internet bağlantısı olmadan çalışır.

```bash
# 1. Edge AI paketlerinin kurulumu (uzaktan erişim kartları için)
sudo apt-get update && sudo apt-get install -y t3-gem-o1-edgeai t3-edgeai-firmware arm-tidl-j722s
sudo reboot

# 2. Python bağımlılıkları
pip install -r takimlar/gozupeks/requirements.txt

# 3. Uygulamayı simülasyon modunda çalıştırma
cd ~/gem_project/takimlar/gozupeks/src
python3 main.py --simulate 200

# 4. test-seti/ ile resmi değerlendirme (repo kök dizininden)
cd ~/gem_project
sudo python3 olcum/calistir.py --takim gozupeks
```

## Model

- **Mimari:** StandardScaler + MLPClassifier (32 -> 16, ReLU)
- **Model bicimi:** joblib (scikit-learn Pipeline)
- **Model dosyalari:** model/trained_model.joblib
- **Gorev turu:** Ikili siniflandirma / Anomali tespiti
- **Basarim metrigi:** F1-Score (weighted)
- **Egitim verisi:** Sentetik cok-sensorlu zaman serisi verisi
- **Test verisi:** test-seti/ (200 etiketli ornek)
- **Egitim sureci:** T3-GEM-01 uzerinde src/edge_model.py (max_iter=300)
- **Hizlandirici:** t3-gem-o1-edgeai ve arm-tidl-j722s kurulu; MLP CPU uzerinde 3.17 ms
- **Hazir model:** Kullanilmadi

## Sonuçlar

| Metrik | Deger |
|---|---|
| F1-Score (weighted) | 1.0 |
| FPS | 315.29 |
| Gecikme ort / p95 (ms) | 3.17 / 3.36 |

RandomForest (20.43 FPS, 48.94 ms) -> MLP (315.29 FPS, 3.17 ms): 15.4x hizlanma.

## Demo videosu

Teslim oncesi YouTube baglantisi eklenecektir.

## Bu yarışmadaki katkı

Proje bu yarisma icin gelistirilmistir.

## Kullanılan yapay zekâ araçları

HAL, model optimizasyonu ve dokumantasyon icin Gemini kullanilmistir.

## Takım ve lisans

- **Takim:** gozupeks
- **Takim Kaptani:** naimov61
- **Uyeler:** naimov61
- **Danisman:** yok
- **Lisans:** [LICENSE](LICENSE)
- **Ucuncu taraf kutuphaneler:** scikit-learn, numpy, joblib, onnxruntime-tidl
