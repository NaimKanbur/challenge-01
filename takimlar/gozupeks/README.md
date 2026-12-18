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

*(Not: Geliştirme, test ve ölçüm süreçlerinin tamamı uzaktan erişimli T3-GEM-01 kartı üzerinde SSH bağlantısı ile gerçekleştirildiği için fiziksel düzenek fotoğrafı bulunmamaktadır. Kartın yerleşik sensör ve LED arayüzlerinin canlı doğrulaması aşağıdaki demo videosunda gösterilmiştir.)*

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
- **Model biçimi:** `joblib` (`scikit-learn` Pipeline)
- **Model dosyaları:** `model/trained_model.joblib`
- **Görev türü:** İkili sınıflandırma / Anomali tespiti (`0: NORMAL`, `1: ANOMALY`)
- **Başarım metriği:** F1-Score (weighted)
- **Eğitim verisi:** Sentetik çok-sensörlü zaman serisi verisi
- **Test verisi:** `test-seti/` (200 etiketli örnek)
- **Eğitim süreci:** T3-GEM-01 üzerinde `src/edge_model.py` (`max_iter=300`, `random_state=42`)
- **Hızlandırıcı:** `t3-gem-o1-edgeai` ve `arm-tidl-j722s` kurulu; MLP CPU üzerinde 3.17 ms gecikmeyle çalışmaktadır
- **Hazır model:** Kullanılmadı (sıfırdan eğitildi)

## Sonuçlar

| Metrik | Değer |
|---|---|
| F1-Score (weighted) | 1.0 |
| FPS | 315.29 |
| Gecikme ort / p95 (ms) | 3.17 / 3.36 |

RandomForest (20.43 FPS, 48.94 ms) -> MLP (315.29 FPS, 3.17 ms): 15.4x hızlanma.

## Demo videosu

https://youtu.be/SXwqf_rGNeo

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir.

## Kullanılan yapay zekâ araçları

HAL sürücü entegrasyonu, model optimizasyonu (`RandomForest` -> `MLPClassifier`) ve dokümantasyon için Gemini kullanılmıştır.

## Takım ve lisans

- **Takım:** gozupeks
- **Takım Kaptanı:** naimov61
- **Üyeler:** naimov61
- **Danışman:** yok
- **Lisans:** [LICENSE](LICENSE)
- **Üçüncü taraf kütüphaneler:** `scikit-learn`, `numpy`, `joblib`, `onnxruntime-tidl`