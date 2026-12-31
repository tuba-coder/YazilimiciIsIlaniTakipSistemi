# Yazılımcı İş İlanı Takip Sistemi

Yazılım alanındaki iş ilanlarını farklı kaynaklardan toplayan; ilanları, başvuruları ve kişisel becerileri takip etmeyi sağlayan masaüstü uygulaması.

Bu proje, Kütahya Dumlupınar Üniversitesi Yazılım Mühendisliği bölümü Görsel Programlama dersi dönem projesi kapsamında geliştirilmiştir.

## Teknolojiler

- **Python:** Uygulama mantığı ve veri işlemleri
- **PyQt5:** Masaüstü arayüzü
- **Qt Designer:** Arayüz tasarımı
- **MongoDB:** Verilerin kalıcı olarak saklanması
- **Matplotlib:** Grafik ve görselleştirme
- **Requests:** API istekleri ve internetten veri çekme

## Özellikler

| Ekran | Özellikler |
|---|---|
| Ana Panel | Özet bilgiler, yaklaşan tarihler, son ilanlar ve başvuru durum grafiği |
| İlanlar | İlan ekleme, düzenleme, silme, filtreleme ve internetten ilan arama |
| Başvuru Takibi | Başvuru durumu, mülakat tarihi, notlar, hatırlatmalar ve durum geçmişi |
| Becerilerim | Beceri ekleme ve silme, ilanlara göre beceri uyumu ve eksik becerileri görüntüleme |
| Raporlar | Başvuru istatistikleri, grafikler ve CSV dışa aktarma |

### İlan arama ve beceri eşleştirme

- Birden fazla kaynaktan ilan çekme
- İlanları anahtar kelime ve kategorilere göre filtreleme
- İlanları kişisel listeye kaydetme
- Aynı ilanların tekrar gösterilmesini önleme
- İlan açıklamalarından teknolojileri ve becerileri algılama
- İlanın gerektirdiği becerilerle kullanıcının becerilerini karşılaştırma
- Beceri uyumunu yüzde olarak gösterme

## Proje Yapısı

```text
YazilimiciIsIlaniTakipSistemi/
│
├── arayuz/
│   ├── ana_panel.ui
│   ├── ana_pencere.ui
│   ├── ayarlar.ui
│   ├── basvuru_takibi.ui
│   ├── becerilerim.ui
│   ├── ilanlar.ui
│   └── raporlar.ui
│
├── .gitignore
├── api_client.py
├── config.py
├── database.py
├── main.py
├── models.py
├── widgets.py
├── sayfa_ana.py
├── sayfa_beceri.py
├── sayfa_ilanlar.py
├── sayfa_rapor.py
├── sayfa_takip.py
├── README.md
└── requirements.txt
```

### Dosyaların görevleri

- `main.py`: Uygulamanın başlangıç noktası, ana pencere ve ayarlar işlemleri
- `config.py`: Sabitler, arama sorguları ve API çekim ayarları
- `api_client.py`: İlan kaynaklarına istek gönderme, sonuçları işleme ve ilanları çekme
- `database.py`: MongoDB bağlantısı ve veri tabanı işlemleri
- `models.py`: İlan ve başvuru modelleri, beceri uyumu ve veri işlemleri
- `widgets.py`: Tema, özel ikon ve çizimler, arayüz bileşenleri
- `sayfa_ana.py`: Ana panel ekranı
- `sayfa_ilanlar.py`: İlan yönetimi ve internetten ilan arama ekranı
- `sayfa_takip.py`: Başvuru takip ekranı
- `sayfa_beceri.py`: Beceri yönetimi ve eşleştirme ekranı
- `sayfa_rapor.py`: Raporlama ve grafik ekranı
- `arayuz/`: Qt Designer ile oluşturulan `.ui` dosyaları

## Kurulum

### Gereksinimler

- Python 3.9 veya üzeri
- MongoDB Community Server
- İnternet bağlantısı
- İlan kaynakları için gerekli API anahtarları (isteğe bağlı)

### 1. Projeyi indirme

```bash
git clone https://github.com/tuba-coder/YazilimiciIsIlaniTakipSistemi.git
cd YazilimiciIsIlaniTakipSistemi
```

### 2. Sanal ortam oluşturma

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

### 3. Gerekli paketleri yükleme

```bash
python -m pip install -r requirements.txt
```

### 4. MongoDB bağlantısı

MongoDB Community Server çalışır durumda olmalıdır.

Varsayılan bağlantı:

```text
mongodb://localhost:27017
```

### 5. Uygulamayı çalıştırma

```bash
python main.py
```

## Kullanım

1. Uygulamayı çalıştır.
2. Ayarlar ekranından profil bilgilerini düzenle.
3. Kullanmak istediğin ilan kaynaklarının API anahtarlarını ekle.
4. İlanlar ekranından internet ilanlarını getir.
5. İlgilendiğin ilanları kişisel ilan listene kaydet.
6. Başvuru Takibi ekranından başvuru durumlarını güncelle.
7. Becerilerim ekranından kişisel becerilerini ekle ve ilanlarla uyumunu incele.
8. Raporlar ekranından başvuru istatistiklerini ve grafiklerini görüntüle.

## İlan Kaynakları

| Kaynak | API anahtarı | Açıklama |
|---|---|---|
| Jooble | Gerekli | İş ilanlarını API üzerinden arar |
| Careerjet | Gerekli | İş ilanlarını API üzerinden arar |
| JSearch | Gerekli | Farklı iş ilanı kaynaklarından sonuçlar getirir |
| Şirket kariyer sayfaları | Gerekmez | Lever, Ashby, Greenhouse, Workable ve SmartRecruiters altyapılarını kullanan kariyer sayfalarından ilanları alır |
| Himalayas ve Jobicy | Gerekmez | Türkiye'den başvurulabilen yurt dışı uzaktan ilanları getirir |

API anahtarları kaynakların kendi platformlarından alınır.

- Jooble: https://jooble.org/api/about
- Careerjet: https://www.careerjet.com/partners/api
- JSearch: https://www.openwebninja.com/api/jsearch veya https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch

Careerjet için Ayarlar ekranına, yayıncı hesabında kayıtlı site adresi de yazılır.

Uzaktan ilanlar istenmiyorsa **Uzaktan (yurt dışı)** kutusu kapatılabilir. Kaynaklar: [Himalayas](https://himalayas.app), [Jobicy](https://jobicy.com)

İlan sayısı kaynakların erişilebilirliğine, API anahtarlarına, kullanım kotalarına ve arama sonuçlarına göre değişebilir.

## Veritabanı

Uygulama MongoDB kullanarak verileri kalıcı olarak saklar.

Veritabanı adı:

```text
is_ilan_takip
```

Veri tabanında kullanılan koleksiyonlar:

| Koleksiyon | İçerik |
|---|---|
| `ilanlar` | Kullanıcının kaydettiği ilanlar |
| `basvurular` | Başvuru kayıtları |
| `basvuru_gecmisi` | Başvuru durum değişiklikleri |
| `beceriler` | Kullanıcının kişisel becerileri |
| `hatirlatmalar` | Başvuru ve mülakat hatırlatmaları |
| `ilan_havuzu` | İnternetten çekilen ilanlar |
| `cekimler` | Kaynakların son çekilme bilgileri |
| `ayarlar` | Profil bilgileri, API anahtarları ve kaynak ayarları |

Veriler MongoDB üzerinde saklandığı için uygulama kapatılıp yeniden açıldığında kayıtlar korunur.

## API Anahtarları ve Güvenlik

- API anahtarları Python kaynak kodlarına doğrudan yazılmaz.
- Anahtarlar uygulamanın Ayarlar ekranından girilir.
- Anahtarlar yerel MongoDB üzerinde saklanır.
- `.env` dosyaları, sanal ortamlar ve gereksiz geçici dosyalar `.gitignore` ile Git dışında tutulur.
- API anahtarlarının GitHub üzerinde paylaşılmaması gerekir.

