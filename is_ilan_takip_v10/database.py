from datetime import date, datetime, timedelta

from bson import ObjectId
from pymongo import MongoClient

import config
from models import Basvuru, normalize, parmak_izi, url_sade


class VeritabaniYoneticisi:
    def __init__(self, client=None):
        self.client = client or MongoClient(config.MONGO_URI, serverSelectionTimeoutMS=3000)
        self.client.server_info()
        db = self.client[config.DB_ADI]
        self.ilanlar = db["ilanlar"]
        self.basvurular = db["basvurular"]
        self.beceriler = db["beceriler"]
        self.hatirlatmalar = db["hatirlatmalar"]
        self.havuz = db["ilan_havuzu"]
        self.cekimler = db["cekimler"]
        self.ayarlar = db["ayarlar"]
        self.gecmis = db["basvuru_gecmisi"]

    def ilan_ekle(self, ilan, durum="Kaydedildi") -> str:
        if ilan.dogrula():
            raise ValueError(" ".join(ilan.dogrula()))
        ilan_id = str(self.ilanlar.insert_one(
            {**ilan.sozluk(), "eklenme": datetime.now().isoformat()}).inserted_id)
        self.basvuru_kaydet(Basvuru(ilan_id=ilan_id, durum=durum))
        return ilan_id

    def ilan_guncelle(self, ilan_id, ilan):
        self.ilanlar.update_one({"_id": ObjectId(ilan_id)}, {"$set": ilan.sozluk()})

    def ilan_sil(self, ilan_id):
        self.ilanlar.delete_one({"_id": ObjectId(ilan_id)})
        self.basvurular.delete_many({"ilan_id": ilan_id})
        self.hatirlatmalar.delete_many({"ilan_id": ilan_id})
        self.gecmis.delete_many({"ilan_id": ilan_id})

    def ayni_ilani_bul(self, ilan, haric_id=None):
        iz = parmak_izi(ilan.sirket, ilan.pozisyon, ilan.konum)
        for k in self.tum_kayitlar():
            if k["id"] != haric_id and (
                    (ilan.url and k["url"] == ilan.url)
                    or parmak_izi(k["sirket"], k["pozisyon"], k["konum"]) == iz):
                return k
        return None

    def tum_kayitlar(self) -> list:
        basvurular = {b["ilan_id"]: b for b in self.basvurular.find()}
        kayitlar = []
        for ilan in self.ilanlar.find().sort("eklenme", -1):
            ilan["id"] = str(ilan.pop("_id"))
            b = basvurular.get(ilan["id"], {})
            for alan in ("durum", "basvuru_tarihi", "mulakat_tarihi", "notlar", "guncelleme"):
                ilan[alan] = b.get(alan, "Kaydedildi" if alan == "durum" else "")
            kayitlar.append(ilan)
        return kayitlar

    def kayit_getir(self, ilan_id):
        return next((k for k in self.tum_kayitlar() if k["id"] == ilan_id), None)

    def basvuru_kaydet(self, basvuru):
        veri = basvuru.sozluk()
        veri["guncelleme"] = date.today().isoformat()
        if veri["durum"] in config.BASVURULMUS_DURUMLAR and not veri["basvuru_tarihi"]:
            veri["basvuru_tarihi"] = date.today().isoformat()
        eski = self.basvurular.find_one({"ilan_id": veri["ilan_id"]})
        if not eski or eski["durum"] != veri["durum"]:
            if eski and not self.gecmis.find_one({"ilan_id": veri["ilan_id"]}):
                self._gecmise_yaz(veri["ilan_id"], eski["durum"], eski.get("guncelleme", ""))
            self._gecmise_yaz(veri["ilan_id"], veri["durum"],
                              datetime.now().isoformat(sep=" ", timespec="minutes"))
        self.basvurular.update_one({"ilan_id": veri["ilan_id"]}, {"$set": veri}, upsert=True)

    def _gecmise_yaz(self, ilan_id, durum, tarih):
        self.gecmis.insert_one({"ilan_id": ilan_id, "durum": durum, "tarih": tarih,
                                "sira": datetime.now().isoformat()})

    def gecmis_listesi(self, ilan_id) -> list:
        return list(self.gecmis.find({"ilan_id": ilan_id}).sort("sira", 1))

    def ulasilan_durumlar(self) -> dict:
        sonuc = {}
        for g in self.gecmis.find():
            sonuc.setdefault(g["ilan_id"], set()).add(g["durum"])
        return sonuc

    def kayit_kaydet(self, ilan_id, ilan, durum) -> str:
        if not ilan_id:
            return self.ilan_ekle(ilan, durum)
        eski = self.kayit_getir(ilan_id)
        self.ilan_guncelle(ilan_id, ilan)
        self.basvuru_kaydet(Basvuru(ilan_id, durum, eski["basvuru_tarihi"],
                                    eski["mulakat_tarihi"], eski["notlar"]))
        return ilan_id

    def baglanti_ayarlari(self) -> dict:
        kayit = self.ayarlar.find_one({"anahtar": "kaynaklar"}) or {}
        return {"anahtarlar": kayit.get("anahtarlar", {}), "sayfalar": kayit.get("sayfalar", [])}

    def baglanti_kaydet(self, anahtarlar, sayfalar):
        self.ayarlar.update_one(
            {"anahtar": "kaynaklar"},
            {"$set": {"anahtarlar": anahtarlar, "sayfalar": sayfalar}}, upsert=True)

    def profil(self) -> dict:
        kayit = self.ayarlar.find_one({"anahtar": "profil"}) or {}
        return {"ad": kayit.get("ad", "Tuba"),
                "bolum": kayit.get("bolum", "Yazılım Mühendisliği")}

    def profil_kaydet(self, ad, bolum):
        self.ayarlar.update_one({"anahtar": "profil"},
                                {"$set": {"ad": ad, "bolum": bolum}}, upsert=True)

    def beceri_listesi(self) -> list:
        return list(self.beceriler.find().sort("ad", 1))

    def beceri_adlari(self) -> list:
        return [b["ad"] for b in self.beceri_listesi()]

    def beceri_kaydet(self, beceri):
        self.beceriler.update_one({"anahtar": normalize(beceri.ad)},
                                  {"$set": {**beceri.sozluk(), "anahtar": normalize(beceri.ad)}},
                                  upsert=True)

    def beceri_sil(self, ad):
        self.beceriler.delete_one({"anahtar": normalize(ad)})

    def hatirlatma_ekle(self, h):
        self.hatirlatmalar.insert_one(h.sozluk())

    def hatirlatma_listesi(self, ilan_id) -> list:
        return list(self.hatirlatmalar.find({"ilan_id": ilan_id}).sort("tarih", 1))

    def hatirlatma_sil(self, hatirlatma_id):
        self.hatirlatmalar.delete_one({"_id": hatirlatma_id})

    def yaklasan_tarihler(self, gun=7) -> list:
        bas = date.today().isoformat()
        son = (date.today() + timedelta(days=gun)).isoformat()
        olaylar = []
        kayitlar = {k["id"]: k for k in self.tum_kayitlar()}
        for k in kayitlar.values():
            if k["durum"] in ("Reddedildi", "Vazgeçildi"):
                continue
            if k["mulakat_tarihi"] and bas <= k["mulakat_tarihi"][:10] <= son:
                olaylar.append((k["mulakat_tarihi"], "Mülakat", k))
            if k["durum"] in ("Kaydedildi", "Başvurulacak") and k["son_basvuru"] \
                    and bas <= k["son_basvuru"] <= son:
                olaylar.append((k["son_basvuru"], "Son başvuru", k))
        for h in self.hatirlatmalar.find():
            if h["ilan_id"] in kayitlar and bas <= h["tarih"] <= son:
                olaylar.append((h["tarih"], h["aciklama"], kayitlar[h["ilan_id"]]))
        return sorted(olaylar, key=lambda o: o[0])

    def havuza_ekle(self, ilanlar) -> int:
        simdi = datetime.now().isoformat()
        yeni = 0
        for ilan in ilanlar:
            veri = dict(ilan)
            arama = veri.pop("arama", "")
            anahtar = url_sade(veri["url"]) or parmak_izi(
                veri["sirket"], veri["pozisyon"], veri["konum"])
            sonuc = self.havuz.update_one(
                {"anahtar": anahtar},
                {"$set": {**veri, "son_gorulme": simdi},
                 "$setOnInsert": {"ilk_gorulme": simdi},
                 "$addToSet": {"aramalar": arama}},
                upsert=True)
            yeni += 1 if sonuc.upserted_id else 0
        sinir = (datetime.now() - timedelta(days=config.HAVUZ_GUN)).isoformat()
        self.havuz.delete_many({"son_gorulme": {"$lt": sinir}})
        return yeni

    def havuz_listesi(self) -> list:
        return list(self.havuz.find({}, {"_id": 0}).sort("ilk_gorulme", -1))

    def havuz_temizle(self):
        self.havuz.delete_many({})
        self.cekim_sifirla()

    def cekim_gerekli(self, anahtar, sure) -> bool:
        kayit = self.cekimler.find_one({"anahtar": anahtar})
        if not kayit:
            return True
        return (datetime.now() - datetime.fromisoformat(kayit["zaman"])).total_seconds() >= sure

    def cekim_yaz(self, anahtar):
        self.cekimler.update_one(
            {"anahtar": anahtar}, {"$set": {"zaman": datetime.now().isoformat()}}, upsert=True)

    def cekim_sifirla(self):
        self.cekimler.delete_many({})
