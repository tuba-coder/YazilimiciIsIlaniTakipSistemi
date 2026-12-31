import os

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB_ADI = "is_ilan_takip"

DURUMLAR = ["Kaydedildi", "Başvurulacak", "Başvuruldu", "Teknik Test",
            "Mülakat", "Teklif", "Reddedildi", "Vazgeçildi"]
BASVURULMUS_DURUMLAR = {"Başvuruldu", "Teknik Test", "Mülakat", "Teklif", "Reddedildi"}
CALISMA_MODELLERI = ["Uzaktan", "Hibrit", "Ofiste"]
SEVIYELER = ["Stajyer", "Başlangıç", "Orta", "Kıdemli", "Belirtilmemiş"]
YETKINLIKLER = ["Başlangıç", "Orta", "İleri"]

BEKLEME_SANIYE = {
    "Şirket Kariyer Sayfaları": 3600,
    "Jooble": 6 * 3600,
    "Careerjet": 3600,
    "JSearch": 24 * 3600,
    "Uzaktan İlanlar": 6 * 3600,
}
HAVUZ_GUN = 45

ARAMA_KELIMELERI = [
    "Software Engineer", "Developer", "yazılım", "Backend", "Frontend", "Full Stack",
    "AI Engineer", "Machine Learning", "Data Scientist", "Data Analyst", "Data Engineer",
    "Cyber Security", "SOC Analyst", "Network Engineer", "System Engineer",
    "Software Intern", "stajyer yazılım", "Junior Developer", "New Graduate",
]
JSEARCH_KELIMELERI = [
    "software developer", "data and AI engineer", "cyber security",
    "software intern", "junior developer",
]
UZAKTAN_KELIMELERI = [
    "software", "developer", "data", "machine learning", "cyber security",
    "devops", "intern", "junior",
]
HIMALAYAS_SAYFA = 5
JOBICY_SAYFA = 5
JOOBLE_SAYFA = 2
CAREERJET_SAYFA = 3
JSEARCH_SAYFA = 2

KAPALI_DURUMLAR = {"Reddedildi", "Vazgeçildi"}

ILLER = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara",
    "Antalya", "Ardahan", "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman",
    "Bayburt", "Bilecik", "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa",
    "Çanakkale", "Çankırı", "Çorum", "Denizli", "Diyarbakır", "Düzce", "Edirne",
    "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun", "Gümüşhane",
    "Hakkari", "Hatay", "Iğdır", "Isparta", "İstanbul", "İzmir", "Kahramanmaraş",
    "Karabük", "Karaman", "Kars", "Kastamonu", "Kayseri", "Kilis", "Kırıkkale",
    "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya", "Manisa",
    "Mardin", "Mersin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu",
    "Osmaniye", "Rize", "Sakarya", "Samsun", "Siirt", "Sinop", "Sivas",
    "Şanlıurfa", "Şırnak", "Tekirdağ", "Tokat", "Trabzon", "Tunceli", "Uşak",
    "Van", "Yalova", "Yozgat", "Zonguldak",
]
