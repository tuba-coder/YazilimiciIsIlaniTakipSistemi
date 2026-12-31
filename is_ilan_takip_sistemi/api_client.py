import html
import re
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from urllib.parse import quote_plus, urlparse

import requests
from PyQt5.QtCore import QThread, pyqtSignal

import config
from models import sade, teknik_mi

SIRKETLER = "Şirket Kariyer Sayfaları"
ANAHTARLI = ["Jooble", "Careerjet", "JSearch"]
UZAKTAN = "Uzaktan İlanlar"
KAYNAKLAR = [SIRKETLER] + ANAHTARLI + [UZAKTAN]
TURKIYEYE_ACIK = r"anywhere|worldwide|global|emea|europe|turkey|turkiye"
HATALAR = (requests.RequestException, ValueError, KeyError, TypeError, AttributeError)

SAYFA_LISTESI = {
    "lever": {
        "trendyol": "Trendyol", "trendyol-go": "Trendyol Go", "iyzico": "iyzico",
        "dreamgames": "Dream Games", "getmidas": "Midas", "insiderone": "Insider One",
        "spyke-games": "Spyke Games", "cypher-games": "Cypher Games",
        "ciceksepeti": "Çiçeksepeti", "commencis": "Commencis", "grand": "Grand Games",
        "picus": "Picus",
    },
    "ashby": {
        "codeway": "Codeway", "agavegames": "Agave Games", "biggergames": "Bigger Games",
        "circlegames": "Circle Games", "appnation": "AppNation", "voodoo": "Voodoo",
        "good-job-games": "Good Job Games",
    },
    "greenhouse": {
        "goodjobgames": "Good Job Games", "medsien": "Medsien", "appier": "Appier",
        "zyngacareers": "Zynga", "udemybedi": "Udemy", "okx": "OKX", "gostudent": "GoStudent",
    },
    "workable": {
        "oredata": "Oredata", "lucida-ai": "Lucida AI", "wingieenuygun": "Wingie Enuygun",
        "feraset": "Feraset", "huawei-telekomunikasyon-dis-ticaret-ltd": "Huawei Türkiye",
        "newmindai": "NewMind AI", "vertigogames": "Vertigo Games", "loomgames": "Loom Games",
    },
    "smartrecruiters": {"BoschGroup": "Bosch", "Visa": "Visa"},
}
VARSAYILAN_SAYFALAR = [(platform, ad, sirket)
                       for platform, sirketler in SAYFA_LISTESI.items()
                       for ad, sirket in sirketler.items()]
SAYFA_ADRESLERI = {
    "lever": "https://api.lever.co/v0/postings/{}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{}",
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true",
    "workable": "https://apply.workable.com/api/v1/widget/accounts/{}?details=true",
    "smartrecruiters": "https://api.smartrecruiters.com/v1/companies/{}/postings",
}
SAYFA_SITELERI = {
    "jobs.lever.co": "lever", "jobs.ashbyhq.com": "ashby",
    "job-boards.greenhouse.io": "greenhouse", "boards.greenhouse.io": "greenhouse",
    "apply.workable.com": "workable", "jobs.smartrecruiters.com": "smartrecruiters",
    "careers.smartrecruiters.com": "smartrecruiters",
}
ARAMA_SITELERI = {
    "Kariyer.net": "https://www.kariyer.net/is-ilanlari/{}",
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords={}&location=Turkey",
    "Indeed": "https://tr.indeed.com/jobs?q={}",
}

TEKNOLOJILER = {
    "Python": r"python", "Java": r"java(?!script)", "JavaScript": r"javascript",
    "TypeScript": r"typescript", "C#": r"c#", "C++": r"c\+\+", ".NET": r"\.net",
    "PHP": r"php", "Go": r"golang", "Rust": r"rust", "Ruby": r"ruby",
    "Kotlin": r"kotlin", "Swift": r"swift", "SQL": r"sql", "PostgreSQL": r"postgres(?:ql)?",
    "MySQL": r"mysql", "MongoDB": r"mongo(?:db)?", "Redis": r"redis",
    "React": r"react(?:\.js|js)?", "Angular": r"angular", "Vue": r"vue(?:\.js|js)?",
    "Node.js": r"node(?:\.js|js)", "Django": r"django", "Flask": r"flask",
    "FastAPI": r"fastapi", "Spring": r"spring boot", "Flutter": r"flutter",
    "Docker": r"docker", "Kubernetes": r"kubernetes|k8s", "AWS": r"aws",
    "Azure": r"azure", "Git": r"git(?:hub|lab)?", "Linux": r"linux",
    "Unity": r"unity", "REST": r"rest(?:ful)? apis?",
}
DIGER_YERLER = ["Turkey", "Türkiye", "Afyon", "Antep", "Urfa", "Maraş", "İzmit", "İçel",
                "Maslak", "Levent", "Ataşehir"]
TURKIYE_KELIMELERI = {sade(ad) for ad in config.ILLER + DIGER_YERLER}
KESIN_TURKIYE = {"turkey", "turkiye", "istanbul", "ankara", "izmir"}


def turkiyede_mi(konum: str, ulke: str = "") -> bool:
    kelimeler = set(sade(konum or "").split())
    ulke = sade(ulke or "")
    if ulke in ("tr", "tur", "turkey", "turkiye"):
        return True
    return bool(kelimeler & (KESIN_TURKIYE if ulke else TURKIYE_KELIMELERI))


def metne_cevir(ham: str) -> str:
    metin = re.sub(r"<(br|/p|/li|/h\d)[^>]*>", "\n", ham or "", flags=re.I)
    metin = html.unescape(re.sub(r"<[^>]+>", " ", metin))
    metin = re.sub(r"[ \t\xa0]+", " ", metin)
    return re.sub(r"\n\s*\n+", "\n\n", metin).strip()


def teknoloji_bul(metin: str) -> list:
    return [ad for ad, kalip in TEKNOLOJILER.items()
            if re.search(rf"(?<![\w])(?:{kalip})(?![\w+#])", metin, re.I)]


def seviye_bul(metin: str) -> str:
    m = metin.lower()
    if re.search(r"\bintern(ship)?\b|\bstaj", m):
        return "Stajyer"
    if re.search(r"\bjunior\b|\bjr\b|entry|graduate|yeni mezun", m):
        return "Başlangıç"
    if re.search(r"\bsenior\b|\bsr\b|\blead\b|principal|\bstaff\b|kıdemli", m):
        return "Kıdemli"
    if re.search(r"\bmid\b|mid-level", m):
        return "Orta"
    return "Belirtilmemiş"


def model_bul(metin: str, uzaktan=False) -> str:
    m = (metin or "").lower()
    if "hybrid" in m or "hibrit" in m:
        return "Hibrit"
    return "Uzaktan" if uzaktan or "remote" in m or "uzaktan" in m else "Ofiste"


def _ilan(baslik, sirket, url, kaynak, konum, model, aciklama_html, arama=""):
    aciklama = metne_cevir(aciklama_html)
    baslik = metne_cevir(baslik)
    return {
        "pozisyon": baslik, "sirket": metne_cevir(sirket) or "Belirtilmemiş", "url": url or "",
        "kaynak": kaynak, "konum": metne_cevir(konum), "calisma_modeli": model,
        "seviye": seviye_bul(baslik), "son_basvuru": "",
        "teknolojiler": teknoloji_bul(f"{baslik}\n{aciklama}"),
        "aciklama": aciklama[:4000], "arama": arama,
    }


def sayfa_cozumle(adres: str):
    parca = urlparse(adres.strip() if "//" in adres else "https://" + adres.strip())
    platform = SAYFA_SITELERI.get(parca.netloc.lower())
    ad = parca.path.strip("/").split("/")[0]
    if not platform or not re.fullmatch(r"[\w.-]+", ad):
        return None
    return platform, ad, ad.replace("-", " ").title()


def _json_al(adres, sure=20, **secenekler):
    yanit = requests.get(adres, timeout=sure, **secenekler)
    yanit.raise_for_status()
    return yanit.json()


def _lever(j):
    kat = j.get("categories") or {}
    konum = ", ".join(kat.get("allLocations") or [kat.get("location") or ""])
    metin = " ".join([j.get("descriptionPlain") or ""] + [
        f"{b.get('text', '')} {b.get('content', '')}" for b in j.get("lists", [])])
    return (j.get("text", ""), j.get("hostedUrl"), konum, j.get("country"),
            model_bul(f"{j.get('workplaceType')} {konum}"), metin)


def _ashby(j):
    konum = ", ".join([j.get("location") or ""] + [
        s.get("location", "") for s in j.get("secondaryLocations") or []])
    ulke = ((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry")
    return (j.get("title", ""), j.get("jobUrl"), konum, ulke,
            model_bul(f"{j.get('workplaceType')} {konum}", j.get("isRemote")),
            j.get("descriptionHtml") or j.get("descriptionPlain") or "")


def _greenhouse(j):
    konum = (j.get("location") or {}).get("name", "")
    return (j.get("title", ""), j.get("absolute_url"), konum, "", model_bul(konum),
            html.unescape(j.get("content") or ""))


def _workable(j):
    yerler = j.get("locations") or [j]
    konum = ", ".join(dict.fromkeys(y.get("city") or "" for y in yerler if y.get("city")))
    ulkeler = [y.get("country") or y.get("countryCode") or "" for y in yerler]
    turkiye = [u for u in ulkeler if sade(u) in ("tr", "turkey", "turkiye")]
    ulke = turkiye[0] if turkiye else next((u for u in ulkeler if u), "")
    return (j.get("title", ""), j.get("url"), konum or ulke, ulke,
            model_bul(konum, j.get("telecommuting")), j.get("description") or "")


def _smartrecruiters(j):
    yer = j.get("location") or {}
    model = "Hibrit" if yer.get("hybrid") else model_bul("", yer.get("remote"))
    sirket = (j.get("company") or {}).get("identifier", "")
    return (j.get("name", ""), f"https://jobs.smartrecruiters.com/{sirket}/{j.get('id')}",
            yer.get("city") or "", yer.get("country"), model, "")


COZUCULER = {"lever": _lever, "ashby": _ashby, "greenhouse": _greenhouse,
             "workable": _workable, "smartrecruiters": _smartrecruiters}


def _sayfa_verisi(platform, ad) -> list:
    adres = SAYFA_ADRESLERI[platform].format(ad)
    if platform != "smartrecruiters":
        veri = _json_al(adres)
        return veri if platform == "lever" else veri.get("jobs", [])
    ilanlar = []
    for sira in range(5):
        veri = _json_al(adres, params={"country": "tr", "limit": 100, "offset": sira * 100})
        ilanlar += veri.get("content", [])
        if len(ilanlar) >= veri.get("totalFound", 0):
            break
    return ilanlar


def sayfa_cek(platform, ad, sirket) -> list:
    sonuc = []
    for j in _sayfa_verisi(platform, ad):
        baslik, url, konum, ulke, model, metin = COZUCULER[platform](j)
        if turkiyede_mi(konum, ulke) and teknik_mi(baslik):
            sonuc.append(_ilan(baslik, sirket, url, sirket, konum, model, metin))
    return sonuc


def sirketler_cek(sayfalar):
    def tek(sayfa):
        try:
            return sayfa_cek(*sayfa), None
        except HATALAR:
            return [], sayfa[2]

    with ThreadPoolExecutor(max_workers=8) as havuz:
        sonuclar = list(havuz.map(tek, sayfalar))
    return ([i for ilanlar, _ in sonuclar for i in ilanlar],
            [hata for _, hata in sonuclar if hata])


def _jooble_istek(anahtar, govde):
    for sunucu in ("jooble.org", "tr.jooble.org"):
        yanit = requests.post(f"https://{sunucu}/api/{anahtar}", json=govde, timeout=30)
        if yanit.status_code != 403:
            break
    yanit.raise_for_status()
    return yanit.json()


def _jooble_sorgu(anahtar, kelime):
    toplanan = 0
    for sayfa in range(1, config.JOOBLE_SAYFA + 1):
        veri = _jooble_istek(anahtar, {"keywords": kelime, "location": "Türkiye",
                                       "page": str(sayfa), "ResultOnPage": 50})
        isler = veri.get("jobs", [])
        yield [_ilan(j.get("title"), j.get("company"), j.get("link"), "Jooble",
                     j.get("location"),
                     model_bul(f"{j.get('title')} {j.get('type')} {j.get('location')}"),
                     j.get("snippet"), kelime)
               for j in isler]
        toplanan += len(isler)
        if not isler or toplanan >= veri.get("totalCount", 0):
            return


def _careerjet_sorgu(anahtar, kelime, ip, site):
    for sayfa in range(1, config.CAREERJET_SAYFA + 1):
        veri = _json_al(
            "https://search.api.careerjet.net/v4/query", auth=(anahtar, ""),
            headers={"Referer": site} if site else {},
            params={"locale_code": "tr_TR", "keywords": kelime, "page_size": 100,
                    "page": sayfa, "location": "Türkiye", "user_ip": ip,
                    "user_agent": "IlanTakip/1.0"})
        isler = veri.get("jobs", [])
        yield [_ilan(j.get("title"), j.get("company"), j.get("url"), "Careerjet",
                     j.get("locations"), model_bul(f"{j.get('title')} {j.get('locations')}"),
                     j.get("description"), kelime)
               for j in isler]
        if len(isler) < 100 or sayfa >= veri.get("pages", sayfa + 1):
            return


def _jsearch_baglantisi(anahtar):
    if "msh" in anahtar:
        sunucu = "jsearch.p.rapidapi.com"
        return f"https://{sunucu}/search-v2", {"X-RapidAPI-Key": anahtar, "X-RapidAPI-Host": sunucu}
    return "https://api.openwebninja.com/jsearch/search-v2", {"x-api-key": anahtar}


def _jsearch_sorgu(anahtar, kelime):
    adres, basliklar = _jsearch_baglantisi(anahtar)
    imlec = None
    for _ in range(config.JSEARCH_SAYFA):
        parametreler = {"query": f"{kelime} jobs in Turkey", "country": "tr"}
        if imlec:
            parametreler["cursor"] = imlec
        yanit = _json_al(adres, sure=60, headers=basliklar, params=parametreler)
        veri = yanit.get("data") or []
        imlec = yanit.get("cursor")
        if isinstance(veri, dict):
            imlec = veri.get("cursor")
            veri = veri.get("jobs", [])
        yield [_ilan(j.get("job_title"), j.get("employer_name"), j.get("job_apply_link"),
                     "JSearch", j.get("job_city") or j.get("job_location"),
                     model_bul(j.get("work_arrangement"), j.get("job_is_remote")),
                     j.get("job_description"), kelime)
               for j in veri if j.get("job_country") in ("TR", "", None)]
        if not imlec:
            return


def _himalayas_sorgu(kelime):
    for sayfa in range(1, config.HIMALAYAS_SAYFA + 1):
        isler = _json_al("https://himalayas.app/jobs/api/search",
                         params={"country": "TR", "q": kelime, "page": sayfa}).get("jobs", [])
        if not isler:
            return
        yield [_ilan(j.get("title"), j.get("companyName"),
                     j.get("applicationLink") or j.get("guid"), "Himalayas",
                     "Uzaktan (Türkiye'ye açık)" if j.get("locationRestrictions")
                     else "Uzaktan (dünya geneli)",
                     "Uzaktan", j.get("description") or j.get("excerpt"), kelime)
               for j in isler]


def _jobicy_sorgu(kelime):
    imlec = None
    for _ in range(config.JOBICY_SAYFA):
        parametreler = {"count": 100}
        if imlec:
            parametreler["cursor"] = imlec
        veri = _json_al("https://jobicy.com/api/jobs", params=parametreler)
        yield [_ilan(j.get("jobTitle"), j.get("companyName"), j.get("url"), "Jobicy",
                     f"Uzaktan ({j.get('jobGeo')})", "Uzaktan",
                     j.get("jobDescription") or j.get("jobExcerpt"), kelime)
               for j in veri.get("jobs", [])
               if re.search(TURKIYEYE_ACIK, sade(j.get("jobGeo") or ""))]
        imlec = veri.get("nextCursor")
        if not imlec:
            return


def uzaktan_cek(kelime):
    ilanlar, hatalar = [], []
    kelimeler = [kelime] if kelime else config.UZAKTAN_KELIMELERI
    siteler = [("Himalayas", _himalayas_sorgu, kelimeler), ("Jobicy", _jobicy_sorgu, [""])]
    for ad, sorgu, liste in siteler:
        try:
            for k in liste:
                for sayfa in sorgu(k):
                    ilanlar += [i for i in sayfa if (
                        sade(kelime) in sade(f"{i['pozisyon']} {i['aciklama']}") if kelime
                        else teknik_mi(i["pozisyon"]))]
        except HATALAR as hata:
            hatalar.append(f"{ad}: {hata_metni(hata)}")
    return ilanlar, " | ".join(hatalar) or None


def anahtarli_cek(kaynak, anahtar, kelime, site=""):
    ilanlar = []
    try:
        if kaynak == "JSearch":
            kelimeler = [kelime] if kelime else config.JSEARCH_KELIMELERI
            sorgu = _jsearch_sorgu
        elif kaynak == "Jooble":
            kelimeler = [kelime] if kelime else config.ARAMA_KELIMELERI
            sorgu = _jooble_sorgu
        else:
            kelimeler = [kelime] if kelime else config.ARAMA_KELIMELERI
            ip = requests.get("https://api.ipify.org", timeout=10).text.strip()
            sorgu = partial(_careerjet_sorgu, ip=ip, site=site)
        for k in kelimeler:
            for sayfa in sorgu(anahtar, k):
                ilanlar += sayfa if kelime else [i for i in sayfa if teknik_mi(i["pozisyon"])]
    except HATALAR as hata:
        return ilanlar, f"{kaynak}: {hata_metni(hata)}"
    return ilanlar, None


def arama_adresi(site, kelime) -> str:
    return ARAMA_SITELERI[site].format(quote_plus(kelime or "yazılım geliştirici"))


def hata_metni(hata) -> str:
    kod = getattr(getattr(hata, "response", None), "status_code", None)
    if kod in (401, 403):
        return "anahtar kabul edilmedi"
    if kod == 429:
        return "istek sınırı doldu"
    if kod:
        return f"HTTP {kod}"
    if isinstance(hata, requests.Timeout):
        return "sunucu zamanında cevap vermedi"
    if isinstance(hata, requests.exceptions.SSLError):
        return "güvenli bağlantı (SSL) kurulamadı"
    if isinstance(hata, requests.ConnectionError):
        return "sunucuya bağlanılamadı"
    return f"cevap okunamadı ({type(hata).__name__})"


class ApiIscisi(QThread):
    bitti = pyqtSignal(list, list, list)

    def __init__(self, kaynaklar, kelime, anahtarlar, sayfalar, parent=None):
        super().__init__(parent)
        self.kaynaklar, self.kelime = kaynaklar, kelime
        self.anahtarlar, self.sayfalar = anahtarlar, sayfalar

    def _tek(self, kaynak):
        if kaynak != SIRKETLER:
            if kaynak == UZAKTAN:
                ilanlar, hata = uzaktan_cek(self.kelime)
            else:
                ilanlar, hata = anahtarli_cek(kaynak, self.anahtarlar[kaynak], self.kelime,
                                              self.anahtarlar.get("CareerjetSite", ""))
            return ilanlar, hata, bool(ilanlar) or not hata
        ilanlar, acilmayan = sirketler_cek(self.sayfalar)
        hata = None
        if acilmayan:
            adlar = ", ".join(acilmayan[:4]) + ("…" if len(acilmayan) > 4 else "")
            hata = f"{len(acilmayan)} şirket sayfası açılamadı: {adlar}"
        return ilanlar, hata, len(acilmayan) * 2 < len(self.sayfalar)

    def run(self):
        ilanlar, hatalar, tamamlanan = [], [], []
        with ThreadPoolExecutor(max_workers=5) as havuz:
            for kaynak, (yeni, hata, tamam) in zip(self.kaynaklar,
                                                   havuz.map(self._tek, self.kaynaklar)):
                ilanlar += yeni
                hatalar += [hata] if hata else []
                tamamlanan += [kaynak] if tamam else []
        self.bitti.emit(ilanlar, hatalar, tamamlanan)
