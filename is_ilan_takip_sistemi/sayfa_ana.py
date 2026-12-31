import webbrowser
from collections import Counter
from datetime import date

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QCursor
from PyQt5.QtWidgets import QLineEdit, QMenu, QMessageBox

import config
from widgets import SARI, YESIL, Sayfa, cubuk_satiri, etiket, ikon, tarih_kisa, tarih_tr, temizle
from models import BeceriUyumu, normalize


def kalan(iso):
    n = (date.fromisoformat(iso[:10]) - date.today()).days
    return "Bugün" if n == 0 else ("Yarın" if n == 1 else f"{n} gün sonra")


class AnaPanel(Sayfa):
    def __init__(self, pencere):
        super().__init__(pencere, "ana_panel.ui")
        self.arama.addAction(ikon("ara", 16), QLineEdit.LeadingPosition)
        self.arama.returnPressed.connect(self.ara)
        self.zil.setIcon(ikon("zil", 20))
        self.zil.clicked.connect(self.bildirimler)
        self.btn_tum_tarihler.clicked.connect(lambda _: self.bildirimler())
        self.btn_tum_ilanlar.clicked.connect(lambda _: pencere.ilan_ara(""))
        self.tablo.kur({0: "avatar", 2: "durum", 3: "model", 4: "uyum"},
                       {2: 112, 3: 92, 4: 66, 5: 78, 6: 46})
        self.tablo.cellClicked.connect(self.hucre)
        self.tablo.cellDoubleClicked.connect(
            lambda r, _: pencere.ilan_ac(self.tablo.item(r, 0).data(Qt.UserRole)))
        self.olaylar = []

    def yenile(self):
        kayitlar = self.db.tum_kayitlar()
        adlar = self.db.beceri_adlari()
        uyum = BeceriUyumu(adlar)
        puanlar = [uyum.hesapla(k["teknolojiler"])[0] for k in kayitlar]
        self.olaylar = self.db.yaklasan_tarihler(30)

        self.selam.setText(f"Hoş geldin, {self.db.profil()['ad']} 👋")
        self.zil.setText(str(len(self.olaylar)) if self.olaylar else "")
        self.halka.ayarla({d: sum(1 for k in kayitlar if k["durum"] == d)
                           for d in config.DURUMLAR})

        temizle(self.tarih_alani)
        if not self.olaylar:
            self.tarih_alani.addWidget(etiket(
                "Yaklaşan tarih yok. Başvurular ekranından mülakat veya hatırlatma ekle.",
                "soluk", True))
        for t, tur, k in self.olaylar[:3]:
            metin = etiket(f"{tur} – {k['sirket']}\n{tarih_tr(t)}  ·  {kalan(t)}")
            metin.setStyleSheet("background:rgba(255,255,255,24); border-radius:10px; padding:7px;")
            metin.setMinimumWidth(10)
            self.tarih_alani.addWidget(metin)

        self.tablo.doldur(
            [(k["id"], [k["sirket"], k["pozisyon"], k["durum"], k["calisma_modeli"],
                        "—" if p is None else f"%{p}", tarih_kisa(k["son_basvuru"]), "•••"])
             for k, p in list(zip(kayitlar, puanlar))[:5]])

        temizle(self.beceri_alani)
        sayac, isimler = Counter(), {}
        for k in kayitlar:
            for t in k["teknolojiler"]:
                sayac[normalize(t)] += 1
                isimler.setdefault(normalize(t), t)
        if not sayac:
            self.beceri_alani.addWidget(etiket(
                "İlan kaydettikçe burada görünecek. İlanlar ekranından ilan getirebilirsin.",
                "soluk", True))
        for a, n in sayac.most_common(5):
            oran = round(n / len(kayitlar) * 100)
            self.beceri_alani.addWidget(cubuk_satiri(
                isimler[a], oran, 100, YESIL if a in uyum.beceriler else SARI,
                f"%{oran}"))

    def ara(self):
        self.pencere.ilan_ara(self.arama.text().strip())
        self.arama.clear()

    def bildirimler(self):
        metin = "\n".join(f"{tarih_tr(t)}  ·  {tur}  ·  {k['sirket']}"
                          for t, tur, k in self.olaylar)
        QMessageBox.information(self, "Önümüzdeki 30 gün", metin or "Yaklaşan tarih yok.")

    def hucre(self, satir, sutun):
        if sutun != 6:
            return
        kimlik = self.tablo.item(satir, 0).data(Qt.UserRole)
        kayit = self.db.kayit_getir(kimlik)
        menu = QMenu(self)
        menu.addAction("Düzenle", lambda: self.pencere.ilan_ac(kimlik))
        menu.addAction("Başvuruyu takip et", lambda: self.pencere.basvuru_ac(kimlik))
        if kayit["url"].startswith(("http://", "https://")):
            menu.addAction("Bağlantıyı aç", lambda: webbrowser.open(kayit["url"]))
        menu.exec_(QCursor.pos())
