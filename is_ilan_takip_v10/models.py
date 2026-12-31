import re
from dataclasses import dataclass, field, asdict
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ES_ANLAMLILAR = {
    "js": "javascript", "ts": "typescript", "postgres": "postgresql",
    "mongo": "mongodb", "reactjs": "react", "react.js": "react",
    "nodejs": "node.js", "node": "node.js", "golang": "go",
    "k8s": "kubernetes", "vuejs": "vue", "vue.js": "vue",
}


def normalize(beceri: str) -> str:
    ad = beceri.strip().lower()
    return ES_ANLAMLILAR.get(ad, ad)


def sade(metin: str) -> str:
    cevrim = str.maketrans("çğıöşüÇĞİÖŞÜI", "cgiosucgiosui")
    return " ".join("".join(c if c.isalnum() else " "
                            for c in metin.translate(cevrim).lower()).split())


def parmak_izi(sirket, pozisyon, konum="") -> str:
    sehir = sade(konum).split()
    return "|".join([sade(sirket), sade(pozisyon), sehir[0] if sehir else ""])


ALANLAR = {
    "Yazılım": r"software|developer|back ?end|front ?end|full ?stack|yazilim|gelistirici|"
               r"programmer|programci|mobile|android|\bios\b|devops|\bqa\b|\bweb\b",
    "Yapay Zeka": r"\bai\b|artificial intelligence|yapay zeka|machine learning|\bml\b|"
                  r"deep learning|\bnlp\b|\bllm\b|computer vision|makine ogrenmesi",
    "Veri": r"\bdata\b|\bveri\b|analytics|business intelligence|database|\bdba\b",
    "Siber Güvenlik": r"cyber|siber|security|\bsoc\b|penetration|pentest|bilgi guvenligi|"
                      r"guvenlik (uzmani|muhendisi)",
    "Ağ ve Sistem": r"network|systems? (engineer|admin|specialist)|sistem|\bsre\b|"
                    r"site reliability|cloud|\bit\b|bilgi islem|infrastructure",
    "Staj": r"\bintern\b|internship|\bstaj",
    "Junior / Yeni Mezun": r"\bjunior\b|\bjr\b|entry level|graduate|new grad|yeni mezun",
}
TEKNIK_ALANLAR = ["Yazılım", "Yapay Zeka", "Veri", "Siber Güvenlik", "Ağ ve Sistem"]
GENEL_TEKNIK = (r"engineer|muhendis|(intern(ship)?|graduate|new grad|staj|yetenek) program|"
                r"long term intern")
TEKNIK_DISI = (r"mechanical|civil|electrical|industrial|chemical|sales|marketing|purchasing|"
               r"makine muhendis|insaat|endustri|satis|pazarlama")


def alanlari_bul(baslik: str) -> list:
    metin = sade(baslik)
    return [ad for ad, kalip in ALANLAR.items() if re.search(kalip, metin)]


def teknik_mi(baslik: str) -> bool:
    if set(alanlari_bul(baslik)) & set(TEKNIK_ALANLAR):
        return True
    metin = sade(baslik)
    return bool(re.search(GENEL_TEKNIK, metin)) and not re.search(TEKNIK_DISI, metin)


def url_sade(adres: str) -> str:
    if not adres:
        return ""
    p = urlsplit(adres)
    sorgu = urlencode([(a, d) for a, d in parse_qsl(p.query, keep_blank_values=True)
                       if not a.lower().startswith(("utm_", "lever-"))])
    return urlunsplit((p.scheme, p.netloc.lower(), p.path.rstrip("/"), sorgu, ""))


def tekillestir(ilanlar: list) -> list:
    gorulen, sonuc = set(), []
    for i in ilanlar:
        iz = parmak_izi(i["sirket"], i["pozisyon"], i["konum"])
        adres = url_sade(i["url"])
        if iz in gorulen or (adres and adres in gorulen):
            continue
        gorulen.update({iz, adres})
        sonuc.append(i)
    return sonuc


def oncelik_puani(uyum, son_basvuru, bugun) -> int:
    puan = uyum or 0
    if son_basvuru:
        kalan = (date.fromisoformat(son_basvuru) - bugun).days
        puan += -100 if kalan < 0 else max(0, 14 - kalan) * 3
    return puan


def liste_yap(metin: str) -> list:
    sonuc, gorulen = [], set()
    for parca in metin.split(","):
        parca = parca.strip()
        if parca and normalize(parca) not in gorulen:
            gorulen.add(normalize(parca))
            sonuc.append(parca)
    return sonuc


@dataclass
class Ilan:
    pozisyon: str
    sirket: str
    url: str = ""
    kaynak: str = "Manuel kayıt"
    konum: str = ""
    calisma_modeli: str = "Uzaktan"
    seviye: str = "Belirtilmemiş"
    son_basvuru: str = ""
    teknolojiler: list = field(default_factory=list)
    aciklama: str = ""

    def dogrula(self) -> list:
        hatalar = []
        if not self.pozisyon.strip():
            hatalar.append("Pozisyon adı boş bırakılamaz.")
        if not self.sirket.strip():
            hatalar.append("Şirket adı boş bırakılamaz.")
        if self.url and not self.url.lower().startswith(("http://", "https://")):
            hatalar.append("İlan bağlantısı http:// veya https:// ile başlamalı.")
        if len(self.pozisyon) > 200 or len(self.sirket) > 200:
            hatalar.append("Pozisyon ve şirket adı en fazla 200 karakter olabilir.")
        if self.son_basvuru:
            try:
                date.fromisoformat(self.son_basvuru)
            except ValueError:
                hatalar.append("Son başvuru tarihi geçersiz.")
        return hatalar

    def sozluk(self) -> dict:
        return asdict(self)


@dataclass
class Basvuru:
    ilan_id: str
    durum: str = "Kaydedildi"
    basvuru_tarihi: str = ""
    mulakat_tarihi: str = ""
    notlar: str = ""
    guncelleme: str = ""

    def sozluk(self) -> dict:
        return asdict(self)


@dataclass
class KullaniciBecerisi:
    ad: str
    seviye: str = "Orta"

    def sozluk(self) -> dict:
        return asdict(self)


@dataclass
class Hatirlatma:
    ilan_id: str
    tarih: str
    aciklama: str

    def sozluk(self) -> dict:
        return asdict(self)


class BeceriUyumu:
    def __init__(self, beceri_adlari):
        self.beceriler = {normalize(b) for b in beceri_adlari}

    def hesapla(self, gerekli: list):
        if not gerekli:
            return None, [], []
        eslesen = [t for t in gerekli if normalize(t) in self.beceriler]
        eksik = [t for t in gerekli if normalize(t) not in self.beceriler]
        return round(len(eslesen) / len(gerekli) * 100), eslesen, eksik
