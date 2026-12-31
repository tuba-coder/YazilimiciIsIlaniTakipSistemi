# Yazılımcı İş İlanı Takip Sistemi

Türkiye'deki yazılım, yapay zeka, veri, siber güvenlik ve ağ ilanlarını birden fazla kaynaktan toplayan, başvuru aşamalarını ve beceri uyumunu takip eden masaüstü uygulaması. Kütahya Dumlupınar Üniversitesi, Görsel Programlama dersi dönem projesidir.

**Teknolojiler:** Python, PyQt5 (Qt Designer), MongoDB, Matplotlib, requests

## İçindekiler
- [Özellikler](#özellikler)
- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [API anahtarı alma](#api-anahtarı-alma)
- [Çalışma mantığı](#çalışma-mantığı)
- [İlan kaynakları](#ilan-kaynakları)
- [API anahtarları ve güvenlik](#api-anahtarları-ve-güvenlik)
- [Proje yapısı](#proje-yapısı)
- [Veritabanı](#veritabanı)
- [Sorun giderme](#sorun-giderme)

## Özellikler
| Ekran | Yapılabilenler |
|---|---|
| Ana Panel | Yaklaşan tarihler, durum grafiği, son ilanlar |
| İlanlar | İlan ekleme, düzenleme, silme, filtreleme; internetten ilan çekme ve toplu kaydetme |
| Başvuru Takibi | Durum, mülakat tarihi, notlar, hatırlatmalar, durum geçmişi |
| Becerilerim | Beceri listesi, eksik beceriler, ilanlara göre uyum yüzdesi |
| Raporlar | Başvuru istatistikleri, grafikler, CSV dışa aktarma |

İnternetten çekilen ilanlar alana (Yazılım, Yapay Zeka, Veri, Siber Güvenlik, Ağ ve Sistem, Staj, Junior / Yeni Mezun), 81 ilden birine, çalışma modeline ve anahtar kelimeye göre süzülebilir.

Uyum yüzdesi: `eşleşen beceri sayısı / ilanda algılanan beceri sayısı x 100`

## Kurulum
Gereksinimler: Python 3.9+ ve çalışır durumda MongoDB Community Server (`localhost:27017`).

```bash
git clone <depo-adresi>
cd <depo-klasörü>
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Farklı bir MongoDB sunucusu için `MONGO_URI` ortam değişkeni tanımlanabilir.

## Kullanım
1. **Ayarlar** penceresinden adını ve (varsa) API anahtarlarını gir.
2. **İlanlar > İnternette İlan Bul** sekmesini aç. İlk açılışta ilanlar kendiliğinden çekilir.
3. Kelime kutusu boşken **İlanları Getir**, hazır kategori sorgularının tümünü arar. Kelime yazılıysa yalnızca o kelime aranır.
4. Beğendiğin satırları seç (Ctrl veya Shift ile çoklu, Ctrl+A ile tümü) ve **Seçilenleri Listeme Kaydet** düğmesine bas.
5. Kaydedilen ilanları **Başvuru Takibi** ekranından ilerlet.

Çekilen ilanlar MongoDB'deki ilan havuzunda saklanır: program kapatılıp açıldığında yeniden istek atılmadan listelenir. 45 gün boyunca tekrar görülmeyen ilanlar, bir sonraki çekimde havuzdan silinir.

## API anahtarı alma
Anahtarlar isteğe bağlıdır; ne kadar çok kaynak açılırsa o kadar çok ilan gelir.

| Kaynak | Nereden alınır |
|---|---|
| Jooble | [jooble.org/api/about](https://jooble.org/api/about) formunu doldur, anahtar e-postayla gelir |
| Careerjet | [careerjet.com/partners](https://www.careerjet.com/partners/api) üzerinden yayıncı hesabı aç |
| JSearch | [RapidAPI](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch) veya [OpenWeb Ninja](https://www.openwebninja.com/api/jsearch) üzerinden abone ol |

Anahtarı **Ayarlar** penceresindeki ilgili kutuya yapıştırıp **Kaynakları Kaydet** düğmesine bas. JSearch için iki sağlayıcının anahtarı da kabul edilir.

## Çalışma mantığı
```mermaid
flowchart LR
    A[İlanları Getir] --> B[Arka plan iş parçacığı]
    B --> C[Şirket sayfaları]
    B --> D[Jooble / Careerjet / JSearch]
    C --> E[Türkiye ve alan filtresi]
    D --> E
    E --> F[Tekrarları ayıklama]
    F --> G[(MongoDB ilan havuzu)]
    G --> H[Tablo ve uyum puanı]
    H --> I[Listeye kaydet ve başvuru takibi]
```

## İlan kaynakları
| Kaynak | Anahtar | Bir çekimde en fazla istek (kelime boşken) | Yeniden çekme aralığı |
|---|---|---|---|
| Uzaktan ilanlar: [Himalayas](https://himalayas.app) ve [Jobicy](https://jobicy.com) | Gerekmez | 45 | 6 saat |
| Şirket kariyer sayfaları (36 sayfa) | Gerekmez | Sayfa başına 1 (SmartRecruiters en fazla 5) | 1 saat |
| [Jooble](https://jooble.org/api/about) | Gerekir | 38 (19 sorgu x 2 sayfa) | 6 saat |
| [Careerjet](https://www.careerjet.com/partners/api) | Gerekir | 57 (19 sorgu x 3 sayfa, sayfada 100 ilan) | 1 saat |
| [JSearch](https://www.openwebninja.com/api/jsearch) | Gerekir | 10 (5 sorgu x 2 sayfa) | 24 saat |

- Kariyer sayfaları Lever, Ashby, Greenhouse, Workable ve SmartRecruiters altyapılarının herkese açık ilan adreslerinden okunur. Ayarlar'dan yeni sayfa eklenebilir.
- Uzaktan ilanlar yurt dışı şirketlerine aittir ve Türkiye'den başvuruya açık görünenlerdir. İstenmezse **Uzaktan (yurt dışı)** kutusu kapatılır. Bağlantılar ilanın kendi sitesine gider.
- Careerjet için Ayarlar'a, yayıncı hesabında kaydettiğin site adresini de yaz.
- Jooble'ın ücretsiz planı günde 100 istektir. JSearch her sayfayı bir istek sayar; güncel ücretsiz kotanı kendi panelinden kontrol et.
- Sorgu listeleri ve sayfa sayıları `config.py` dosyasından değiştirilebilir.
- Aynı bağlantıya veya aynı şirket, pozisyon ve şehre sahip ilanlar bir kez gösterilir.
- **İlan sayısı garanti değildir.** Anahtarlara, kotalara ve o gün yayında olan ilanlara bağlıdır. Anahtar girilmezse yalnızca şirket sayfaları kullanılır ve sayı belirgin biçimde düşük kalır.
- Kariyer.net, LinkedIn ve Indeed için arama tarayıcıda açılır; bu sitelerden veri çekilmez.
- Teknolojiler ilan metninden otomatik algılanır. SmartRecruiters listesi açıklama metni içermediği için bu ilanlarda yalnızca başlıktan algılanır.

## API anahtarları ve güvenlik
- API adreslerinin kodda bulunması gizli bilgi paylaşımı değildir; bu adresler herkese açık belgelerde yer alır.
- **Gizli olan API anahtarlarıdır.** Anahtarlar koda yazılmaz; Ayarlar penceresinden girilip yalnızca yerel MongoDB'de saklanır.
- `config.py` veya başka bir dosyaya anahtar ya da parolalı `MONGO_URI` yazıp yükleme.
- Her servis kendi kullanım koşullarına tabidir. Careerjet anahtarı yayıncı (publisher) hesabıyla verilir.
- Careerjet isteklerinde kullanıcı IP adresi zorunlu olduğundan IP, `api.ipify.org` üzerinden alınır.

## Proje yapısı
```
main.py            Giriş noktası, ana pencere, ayarlar
config.py          Sabitler, iller, arama sorguları
models.py          İlan, Başvuru sınıfları, uyum hesabı, alan sınıflandırma, tekilleştirme
database.py        MongoDB işlemleri
api_client.py      İlan kaynakları ve arka plan iş parçacığı
widgets.py         Tema, çizimler, özel tablo
sayfa_*.py         Her ekranın davranışı
arayuz/*.ui        Qt Designer ekran tasarımları
```
Arayüz yerleşimi `.ui` dosyalarında, davranış Python dosyalarındadır. `.ui` içindeki stil Designer önizlemesi içindir; uygulama `widgets.py` içindeki stili kullanır.

## Veritabanı
Veritabanı adı `is_ilan_takip`.

| Koleksiyon | İçerik |
|---|---|
| `ilanlar` | Listeye kaydedilen ilanlar |
| `basvurular`, `basvuru_gecmisi` | Başvuru durumu ve geçmişi |
| `beceriler` | Kullanıcı becerileri |
| `hatirlatmalar` | Hatırlatmalar |
| `ilan_havuzu` | İnternetten çekilen ilanlar |
| `cekimler` | Kaynakların son çekilme zamanı |
| `ayarlar` | Profil, API anahtarları, ek sayfalar |

## Sorun giderme
| Belirti | Çözüm |
|---|---|
| "MongoDB bağlantısı kurulamadı" | MongoDB Server hizmetini başlat |
| `ModuleNotFoundError` | `python -m pip install -r requirements.txt` |
| "anahtar kabul edilmedi" | Ayarlar'daki anahtarı kontrol et |
| "istek sınırı doldu" | Kota yenilenene kadar bekle |
| "şirket sayfası açılamadı" | Şirket sayfasını kapatmış veya taşımış olabilir; diğerleri çalışmaya devam eder |
| "Yakın zamanda çekildi" | Bekleme süresi dolmamış; kayıtlı ilanlar gösterilir |

## Not
Proje geliştirilirken yapay zeka aracından destek alınmıştır.
