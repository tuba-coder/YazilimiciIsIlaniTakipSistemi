import webbrowser
from dataclasses import fields
from datetime import date

from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import QAbstractItemView, QMessageBox

import config
from api_client import (ANAHTARLI, ARAMA_SITELERI, KAYNAKLAR, SIRKETLER, VARSAYILAN_SAYFALAR,
                        ApiIscisi, arama_adresi)
from models import (ALANLAR, BeceriUyumu, Ilan, alanlari_bul, liste_yap, normalize, oncelik_puani,
                    parmak_izi, sade, tekillestir)
from widgets import Sayfa, tarih_kisa


def baglanti_ac(adres):
    if adres.lower().startswith(("http://", "https://")):
        webbrowser.open(adres)
        return True
    return False


class KayitliIlanlar:
    def __init__(self, sayfa):
        self.s, self.pencere, self.db, self.secili_id = sayfa, sayfa.pencere, sayfa.db, None
        s = sayfa
        s.f_durum.addItems(config.DURUMLAR)
        s.f_model.addItems(config.CALISMA_MODELLERI)
        s.f_seviye.addItems(config.SEVIYELER)
        s.model.addItems(config.CALISMA_MODELLERI)
        s.seviye.addItems(config.SEVIYELER)
        s.durum.addItems(config.DURUMLAR)
        s.ara.textChanged.connect(lambda _: self.yenile())
        for c in (s.f_durum, s.f_model, s.f_seviye, s.f_kaynak, s.f_uyum, s.f_sirala):
            c.currentIndexChanged.connect(lambda _: self.yenile())
        s.tablo.kur({0: "avatar", 2: "durum", 3: "uyum"}, {2: 112, 3: 66, 4: 76})
        s.tablo.itemSelectionChanged.connect(self.formu_doldur)
        s.tarih_var.toggled.connect(s.tarih.setEnabled)
        for dugme, islem in ((s.btn_temizle, self.filtre_temizle), (s.btn_yeni, self.formu_temizle),
                             (s.btn_kaydet, self.kaydet), (s.btn_sil, self.sil),
                             (s.btn_ac, self.ac), (s.btn_takip, self.takibe_git)):
            dugme.clicked.connect(lambda _, f=islem: f())
        self.formu_temizle()

    def filtre_temizle(self):
        self.s.ara.clear()
        for c in (self.s.f_durum, self.s.f_model, self.s.f_seviye, self.s.f_kaynak, self.s.f_uyum,
                  self.s.f_sirala):
            c.setCurrentIndex(0)

    def yenile(self):
        aranan = sade(self.s.ara.text())
        uyum = BeceriUyumu(self.db.beceri_adlari())
        kayitlar = self.db.tum_kayitlar()
        if self.secili_id and self.secili_id not in [k["id"] for k in kayitlar]:
            self.formu_temizle()

        secili_kaynak = self.s.f_kaynak.currentText()
        self.s.f_kaynak.blockSignals(True)
        self.s.f_kaynak.clear()
        self.s.f_kaynak.addItems(["Tüm kaynaklar"] + sorted({k["kaynak"] for k in kayitlar}))
        self.s.f_kaynak.setCurrentText(secili_kaynak)
        self.s.f_kaynak.blockSignals(False)

        esik = [0, 40, 70][self.s.f_uyum.currentIndex()]
        gorunen = []
        for k in kayitlar:
            metin = " ".join([k["sirket"], k["pozisyon"], k["konum"], *k["teknolojiler"]])
            if not all(kelime in sade(metin) for kelime in aranan.split()):
                continue
            if any(c.currentIndex() and k[anahtar] != c.currentText() for c, anahtar in (
                    (self.s.f_durum, "durum"), (self.s.f_model, "calisma_modeli"),
                    (self.s.f_seviye, "seviye"), (self.s.f_kaynak, "kaynak"))):
                continue
            p = uyum.hesapla(k["teknolojiler"])[0]
            if esik and (p is None or p < esik):
                continue
            gorunen.append((k, p))

        sira = self.s.f_sirala.currentIndex()
        if sira == 1:
            gorunen.sort(key=lambda x: oncelik_puani(x[1], x[0]["son_basvuru"], date.today())
                         - (1000 if x[0]["durum"] in config.KAPALI_DURUMLAR else 0),
                         reverse=True)
        elif sira == 2:
            gorunen.sort(key=lambda x: -1 if x[1] is None else x[1], reverse=True)
        elif sira == 3:
            gorunen.sort(key=lambda x: x[0]["son_basvuru"] or "9999")
        self.s.tablo.blockSignals(True)
        self.s.tablo.doldur([(k["id"], [k["sirket"], k["pozisyon"], k["durum"],
                                      "—" if p is None else f"%{p}",
                                      tarih_kisa(k["son_basvuru"])]) for k, p in gorunen])
        self.s.tablo.sec(self.secili_id)
        self.s.tablo.blockSignals(False)
        self.s.sayac.setText(f"{len(gorunen)} / {len(kayitlar)} ilan gösteriliyor")

    def formu_temizle(self):
        self.secili_id = None
        self.s.tablo.clearSelection()
        for w in (self.s.pozisyon, self.s.sirket, self.s.url, self.s.konum, self.s.teknoloji):
            w.clear()
        self.s.kaynak.setText("Manuel kayıt")
        self.s.aciklama.clear()
        self.s.model.setCurrentIndex(0)
        self.s.seviye.setCurrentText("Belirtilmemiş")
        self.s.durum.setCurrentIndex(0)
        self.s.tarih_var.setChecked(False)
        self.s.tarih.setEnabled(False)
        self.s.tarih.setDate(QDate.currentDate())

    def formu_doldur(self):
        kimlik = self.s.tablo.secili_kimlik() or self.secili_id
        k = self.db.kayit_getir(kimlik) if kimlik else None
        if not k:
            return
        self.secili_id = kimlik
        for w, anahtar in ((self.s.pozisyon, "pozisyon"), (self.s.sirket, "sirket"),
                           (self.s.url, "url"), (self.s.kaynak, "kaynak"), (self.s.konum, "konum")):
            w.setText(k[anahtar])
            w.setCursorPosition(0)
        self.s.teknoloji.setText(", ".join(k["teknolojiler"]))
        self.s.model.setCurrentText(k["calisma_modeli"])
        self.s.seviye.setCurrentText(k["seviye"])
        self.s.durum.setCurrentText(k["durum"])
        self.s.aciklama.setPlainText(k["aciklama"])
        self.s.tarih_var.setChecked(bool(k["son_basvuru"]))
        self.s.tarih.setEnabled(bool(k["son_basvuru"]))
        if k["son_basvuru"]:
            self.s.tarih.setDate(QDate.fromString(k["son_basvuru"], "yyyy-MM-dd"))

    def kaydet(self):
        ilan = Ilan(
            pozisyon=self.s.pozisyon.text().strip(), sirket=self.s.sirket.text().strip(),
            url=self.s.url.text().strip(), kaynak=self.s.kaynak.text().strip(),
            konum=self.s.konum.text().strip(), calisma_modeli=self.s.model.currentText(),
            seviye=self.s.seviye.currentText(),
            son_basvuru=self.s.tarih.date().toString("yyyy-MM-dd")
            if self.s.tarih_var.isChecked() else "",
            teknolojiler=liste_yap(self.s.teknoloji.text()),
            aciklama=self.s.aciklama.toPlainText().strip())
        hatalar = ilan.dogrula()
        if hatalar:
            QMessageBox.warning(self.s, "Eksik veya hatalı bilgi", "\n".join(hatalar))
            return
        benzer = self.db.ayni_ilani_bul(ilan, self.secili_id)
        if benzer and not self.secili_id:
            QMessageBox.warning(self.s, "Aynı ilan",
                                f"Bu ilan zaten kayıtlı: {benzer['sirket']} — {benzer['pozisyon']}")
            return
        self.secili_id = self.db.kayit_kaydet(self.secili_id, ilan, self.s.durum.currentText())
        self.yenile()
        self.pencere.bildir("İlan kaydedildi.")

    def sil(self):
        if not self.secili_id:
            self.pencere.bildir("Önce listeden bir ilan seç.")
            return
        if QMessageBox.question(self.s, "Silme onayı",
                                "İlan ve bağlı başvuru kaydı silinsin mi?") == QMessageBox.Yes:
            self.db.ilan_sil(self.secili_id)
            self.formu_temizle()
            self.yenile()
            self.pencere.bildir("İlan silindi.")

    def ac(self):
        if not baglanti_ac(self.s.url.text().strip()):
            self.pencere.bildir("Açılacak geçerli bir bağlantı yok.")

    def takibe_git(self):
        if self.secili_id:
            self.pencere.basvuru_ac(self.secili_id)
        else:
            self.pencere.bildir("Önce listeden bir ilan seç.")


class InternetIlanlari:

    def __init__(self, sayfa):
        self.s, self.pencere, self.db = sayfa, sayfa.pencere, sayfa.db
        self.sonuclar, self.gorunen, self.notlar = [], [], []
        self.isci, self.acildi, self.kelime_son = None, False, ""
        s = sayfa
        s.i_model.addItems(config.CALISMA_MODELLERI)
        s.i_sehir.addItems(config.ILLER)
        s.i_alan.addItems(list(ALANLAR))
        for kutu in (s.i_model, s.i_sehir, s.i_alan):
            kutu.currentIndexChanged.connect(lambda _: self.listele())
        s.kelime.textChanged.connect(lambda _: self.listele())
        s.kelime.returnPressed.connect(self.ara)
        self.kutular = dict(zip(KAYNAKLAR, (s.k_sirket, s.k_jooble, s.k_careerjet, s.k_jsearch,
                                            s.k_uzaktan)))
        s.i_tablo.kur({0: "avatar", 4: "uyum"}, {3: 110, 4: 66})
        s.i_tablo.setSelectionMode(QAbstractItemView.ExtendedSelection)
        s.i_tablo.itemSelectionChanged.connect(self.detay_goster)
        for dugme, site in zip((s.btn_kariyer, s.btn_linkedin, s.btn_indeed), ARAMA_SITELERI):
            dugme.clicked.connect(lambda _, x=site: self.sitede_ara(x))
        for dugme, islem in ((s.btn_getir, self.ara), (s.btn_listeye, self.kaydet),
                             (s.btn_tarayici, self.ac)):
            dugme.clicked.connect(lambda _, f=islem: f())
        self.detay_goster()

    def ilk_yukleme(self):
        if self.acildi:
            return
        self.acildi = True
        self.yukle()
        if not self.sonuclar:
            self.ara()

    def yukle(self):
        self.sonuclar = tekillestir(self.db.havuz_listesi())
        for i in self.sonuclar:
            i["_metin"] = sade(" ".join([i["pozisyon"], i["sirket"], i["konum"], i["aciklama"],
                                         *i["teknolojiler"], *i.get("aramalar", [])]))
        self.listele()

    def sitede_ara(self, site):
        webbrowser.open(arama_adresi(site, self.s.kelime.text().strip()))

    def _sayfalar(self):
        ek = [tuple(s) for s in self.db.baglanti_ayarlari()["sayfalar"]]
        tum = {(s[0], s[1].lower()): s for s in ek + VARSAYILAN_SAYFALAR}
        return list(tum.values())

    def _cekim_anahtari(self, kaynak):
        return f"{kaynak}|{'' if kaynak == SIRKETLER else sade(self.kelime_son)}"

    def ara(self):
        if self.isci and self.isci.isRunning():
            return
        self.kelime_son = self.s.kelime.text().strip()
        anahtarlar = self.db.baglanti_ayarlari()["anahtarlar"]
        istenen, anahtarsiz, bekleyen = [], [], []
        for kaynak, kutu in self.kutular.items():
            if not kutu.isChecked():
                continue
            if kaynak in ANAHTARLI and not anahtarlar.get(kaynak):
                anahtarsiz.append(kaynak)
            elif self.db.cekim_gerekli(self._cekim_anahtari(kaynak),
                                       config.BEKLEME_SANIYE[kaynak]):
                istenen.append(kaynak)
            else:
                bekleyen.append(kaynak)
        self.notlar = []
        if anahtarsiz:
            self.notlar.append(f"Anahtar girilmedi: {', '.join(anahtarsiz)}")
        if bekleyen:
            self.notlar.append(f"Yakın zamanda çekildi: {', '.join(bekleyen)}")
        if not istenen:
            self.yukle()
            return
        self.s.btn_getir.setEnabled(False)
        self.s.bilgi.setText("İlanlar getiriliyor… Bu işlem bir iki dakika sürebilir.")
        self.isci = ApiIscisi(istenen, self.kelime_son, anahtarlar, self._sayfalar(), self.s)
        self.isci.bitti.connect(self.geldi)
        self.isci.start()

    def geldi(self, ilanlar, hatalar, tamamlanan):
        self.s.btn_getir.setEnabled(True)
        yeni = self.db.havuza_ekle(tekillestir(ilanlar))
        for kaynak in tamamlanan:
            self.db.cekim_yaz(self._cekim_anahtari(kaynak))
        self.notlar = [f"{yeni} yeni ilan eklendi"] + self.notlar + hatalar
        self.yukle()

    def listele(self):
        kelimeler = sade(self.s.kelime.text()).split()
        model = self.s.i_model.currentText()
        sehir = self.s.i_sehir.currentText()
        alan = self.s.i_alan.currentText()
        uyum = BeceriUyumu(self.db.beceri_adlari())
        self.gorunen = [
            (i, uyum.hesapla(i["teknolojiler"])[0]) for i in self.sonuclar
            if all(k in i["_metin"] for k in kelimeler)
            and (not self.s.i_model.currentIndex() or i["calisma_modeli"] == model)
            and (not self.s.i_sehir.currentIndex() or sade(sehir) in sade(i["konum"]).split())
            and (not self.s.i_alan.currentIndex() or alan in alanlari_bul(i["pozisyon"]))]
        self.gorunen.sort(key=lambda x: (-1 if x[1] is None else x[1],
                                         x[0]["kaynak"] not in ("Himalayas", "Jobicy")),
                          reverse=True)
        self.s.i_tablo.blockSignals(True)
        self.s.i_tablo.doldur([(no, [i["sirket"], i["pozisyon"], i["konum"], i["kaynak"],
                                     "—" if p is None else f"%{p}"])
                               for no, (i, p) in enumerate(self.gorunen)])
        if self.gorunen:
            self.s.i_tablo.selectRow(0)
        self.s.i_tablo.blockSignals(False)
        self.detay_goster()
        ozet = f"{len(self.gorunen)} / {len(self.sonuclar)} ilan gösteriliyor"
        self.s.bilgi.setText("  |  ".join([ozet] + self.notlar))

    def secililer(self):
        satirlar = sorted(x.row() for x in self.s.i_tablo.selectionModel().selectedRows())
        return [self.gorunen[self.s.i_tablo.item(r, 0).data(Qt.UserRole)][0] for r in satirlar]

    def detay_goster(self):
        secililer = self.secililer()
        ilan = secililer[0] if secililer else None
        self.s.btn_listeye.setEnabled(bool(ilan))
        self.s.btn_tarayici.setEnabled(bool(ilan and ilan["url"]))
        if not ilan:
            self.s.ozet.setText("Listeden bir ilan seç.")
            self.s.beceri.clear()
            self.s.i_aciklama.clear()
            return
        seviyeler = {normalize(b["ad"]): b["seviye"] for b in self.db.beceri_listesi()}
        _, var, yok = BeceriUyumu(self.db.beceri_adlari()).hesapla(ilan["teknolojiler"])
        sahip = ", ".join(f"{t} ({seviyeler[normalize(t)]})" for t in var)
        self.s.ozet.setText(f"{ilan['pozisyon']}\n{ilan['sirket']} · {ilan['konum']} · "
                            f"{ilan['calisma_modeli']} · {ilan['seviye']}")
        self.s.beceri.setText(f"✓ Sende olan: {sahip or '—'}\n✗ Eksik: {', '.join(yok) or '—'}\n"
                              "Teknolojiler açıklamadan otomatik algılanır; kontrol et.")
        self.s.i_aciklama.setPlainText(ilan["aciklama"])

    def kaydet(self):
        secililer = self.secililer()
        eklenen = 0
        kayitlar = self.db.tum_kayitlar()
        adresler = {k["url"] for k in kayitlar if k["url"]}
        izler = {parmak_izi(k["sirket"], k["pozisyon"], k["konum"]) for k in kayitlar}
        for ilan in secililer:
            aday = Ilan(**{f.name: ilan[f.name] for f in fields(Ilan)})
            aday.pozisyon, aday.sirket = aday.pozisyon[:200], aday.sirket[:200]
            if aday.url and not aday.url.lower().startswith(("http://", "https://")):
                aday.url = ""
            iz = parmak_izi(aday.sirket, aday.pozisyon, aday.konum)
            if not aday.dogrula() and aday.url not in adresler and iz not in izler:
                self.db.ilan_ekle(aday)
                izler.add(iz)
                adresler.update([aday.url] if aday.url else [])
                eklenen += 1
        atlanan = len(secililer) - eklenen
        self.pencere.bildir(f"{eklenen} ilan listene kaydedildi."
                            + (f" {atlanan} ilan zaten vardı veya eksikti." if atlanan else ""))

    def ac(self):
        secililer = self.secililer()
        if secililer:
            baglanti_ac(secililer[0]["url"])


class IlanSayfasi(Sayfa):
    def __init__(self, pencere):
        super().__init__(pencere, "ilanlar.ui")
        self.kayitli = KayitliIlanlar(self)
        self.internet = InternetIlanlari(self)
        self.sekme_yigini.setCurrentIndex(0)
        self.sekme_kayitli.clicked.connect(lambda _: self.sekme(0))
        self.sekme_internet.clicked.connect(lambda _: self.sekme(1))

    def sekme(self, no):
        self.sekme_yigini.setCurrentIndex(no)
        (self.sekme_kayitli, self.sekme_internet)[no].setChecked(True)
        if no == 0:
            self.yenile()
        else:
            self.internet.ilk_yukleme()

    def yenile(self):
        self.kayitli.yenile()
        if self.kayitli.secili_id:
            self.kayitli.formu_doldur()
        if self.internet.acildi:
            self.internet.yukle()

    def goster(self, ilan_id=None, aranan=None):
        self.sekme(0)
        if aranan is not None:
            self.kayitli.filtre_temizle()
            self.ara.setText(aranan)
        if ilan_id:
            self.kayitli.filtre_temizle()
            self.kayitli.secili_id = ilan_id
            self.yenile()
