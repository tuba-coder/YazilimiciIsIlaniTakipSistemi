from collections import Counter

import config
from models import BeceriUyumu, KullaniciBecerisi, normalize
from widgets import SARI, Sayfa, cubuk_satiri, etiket, temizle


class BeceriSayfasi(Sayfa):
    def __init__(self, pencere):
        super().__init__(pencere, "becerilerim.ui")
        self.seviye.addItems(config.YETKINLIKLER)
        self.ad.returnPressed.connect(self.ekle)
        self.btn_ekle.clicked.connect(lambda _: self.ekle())
        self.btn_sil.clicked.connect(lambda _: self.sil())
        self.tablo.kur()
        self.uyum_tablo.kur({0: "avatar", 4: "uyum"}, {2: 80, 4: 66})

    def yenile(self):
        beceriler = self.db.beceri_listesi()
        self.tablo.doldur([(b["ad"], [b["ad"], b["seviye"]]) for b in beceriler])

        uyum = BeceriUyumu(b["ad"] for b in beceriler)
        satirlar, eksikler, isimler = [], Counter(), {}
        for k in self.db.tum_kayitlar():
            p, var, yok = uyum.hesapla(k["teknolojiler"])
            for t in k["teknolojiler"]:
                isimler.setdefault(normalize(t), t)
            if k["durum"] not in config.KAPALI_DURUMLAR:
                eksikler.update(normalize(t) for t in yok)
            satirlar.append((p, (k["id"], [
                k["sirket"], k["pozisyon"],
                "—" if p is None else f"{len(var)} / {len(var) + len(yok)}",
                ", ".join(yok) or "—", "—" if p is None else f"%{p}"])))
        satirlar.sort(key=lambda s: -1 if s[0] is None else s[0], reverse=True)
        self.uyum_tablo.doldur([s[1] for s in satirlar])

        temizle(self.eksik_alani)
        en_cok = eksikler.most_common(6)
        if not en_cok:
            self.eksik_alani.addWidget(etiket("Eksik beceri görünmüyor.", "soluk"))
        for a, n in en_cok:
            self.eksik_alani.addWidget(cubuk_satiri(isimler[a], n, en_cok[0][1], SARI,
                                                    f"{n} ilan", rozet=False))

    def ekle(self):
        ad = self.ad.text().strip()
        if not ad or "," in ad:
            self.pencere.bildir("Tek bir beceri adı yaz.")
            return
        self.db.beceri_kaydet(KullaniciBecerisi(ad, self.seviye.currentText()))
        self.ad.clear()
        self.yenile()

    def sil(self):
        ad = self.tablo.secili_kimlik()
        if ad:
            self.db.beceri_sil(ad)
            self.yenile()
        else:
            self.pencere.bildir("Önce listeden bir beceri seç.")
