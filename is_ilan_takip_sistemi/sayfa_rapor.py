import csv
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from PyQt5.QtWidgets import QFileDialog, QMessageBox

import config
from models import normalize
from widgets import METIN, PEMBE, SOLUK, Sayfa, ikon_resmi


def guvenli(deger: str) -> str:
    return "'" + deger if deger.startswith(("=", "+", "-", "@")) else deger


def yaz(yol, basliklar, satirlar):
    with open(yol, "w", newline="", encoding="utf-8-sig") as dosya:
        yazici = csv.writer(dosya, delimiter=";")
        yazici.writerow(basliklar)
        for satir in satirlar:
            yazici.writerow([guvenli(str(h)) for h in satir])


class CubukGrafik(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        self.figur = Figure(figsize=(4, 2.6), dpi=80)
        super().__init__(self.figur)
        self.setParent(parent)
        self.figur.patch.set_alpha(0)
        self.setStyleSheet("background: transparent;")

    def ciz(self, adlar, sayilar, yatay=False):
        self.figur.clear()
        eksen = self.figur.add_subplot(111)
        eksen.patch.set_alpha(0)
        if not sum(sayilar):
            eksen.text(0.5, 0.5, "Henüz veri yok", ha="center", color=SOLUK)
            eksen.axis("off")
        else:
            if yatay:
                eksen.barh(adlar[::-1], sayilar[::-1], color=PEMBE, height=0.55)
                eksen.xaxis.set_major_locator(MaxNLocator(integer=True))
            else:
                eksen.bar(adlar, sayilar, color=PEMBE, width=0.55)
                eksen.yaxis.set_major_locator(MaxNLocator(integer=True))
            for kenar in eksen.spines.values():
                kenar.set_visible(False)
            eksen.tick_params(colors=METIN, length=0, labelsize=10)
            self.figur.tight_layout()
        self.draw()


class RaporSayfasi(Sayfa):
    def __init__(self, pencere):
        super().__init__(pencere, "raporlar.ui")
        for kod, simge in (("basvuru", "ucak"), ("mulakat", "takvim"), ("teklif", "hedef")):
            getattr(self, f"simge_{kod}").setPixmap(ikon_resmi(simge, 30))
        self.btn_csv.clicked.connect(lambda _: self.disa_aktar())

    def kart_yaz(self, kod, sayi, alt):
        getattr(self, f"sayi_{kod}").setText(str(sayi))
        getattr(self, f"alt_{kod}").setText(alt)

    def yenile(self):
        kayitlar = self.db.tum_kayitlar()
        ulasilan = self.db.ulasilan_durumlar()
        asama = lambda k: ulasilan.get(k["id"], set()) | {k["durum"]}
        basvuru = [k for k in kayitlar
                   if k["basvuru_tarihi"] or asama(k) & config.BASVURULMUS_DURUMLAR]
        mulakat = [k for k in basvuru
                   if k["mulakat_tarihi"] or asama(k) & {"Mülakat", "Teklif"}]
        teklif = sum(1 for k in mulakat if "Teklif" in asama(k))
        oran = lambda n, payda: f"%{round(n / payda * 100)}" if payda else "—"
        self.kart_yaz("basvuru", len(basvuru), f"{len(kayitlar)} kayıtlı ilandan")
        self.kart_yaz("mulakat", oran(len(mulakat), len(basvuru)), f"{len(mulakat)} mülakat")
        self.kart_yaz("teklif", oran(teklif, len(mulakat)), f"{teklif} teklif")

        talep, isimler = Counter(), {}
        for k in kayitlar:
            for t in k["teknolojiler"]:
                talep[normalize(t)] += 1
                isimler.setdefault(normalize(t), t)

        bu_hafta = date.today() - timedelta(days=date.today().weekday())
        haftalar = [bu_hafta - timedelta(weeks=i) for i in range(5, -1, -1)]
        sayilar = [sum(1 for k in basvuru if h.isoformat() <= k["basvuru_tarihi"]
                       < (h + timedelta(weeks=1)).isoformat()) for h in haftalar]
        self.g_durum.ayarla({d: sum(1 for k in kayitlar if k["durum"] == d)
                             for d in config.DURUMLAR})
        self.g_hafta.ciz([h.strftime("%d.%m") for h in haftalar], sayilar)
        ilk = talep.most_common(8)
        self.g_tek.ciz([isimler[a] for a, _ in ilk], [n for _, n in ilk], yatay=True)

    def disa_aktar(self):
        yol, _ = QFileDialog.getSaveFileName(self, "CSV kaydet", "ilanlarim.csv", "CSV (*.csv)")
        if not yol:
            return
        alanlar = ["sirket", "pozisyon", "konum", "calisma_modeli", "seviye", "durum",
                   "basvuru_tarihi", "mulakat_tarihi", "son_basvuru", "teknolojiler", "url"]
        taban = Path(yol).with_suffix("")
        ek_beceri, ek_gecmis = f"{taban}_beceriler.csv", f"{taban}_gecmis.csv"
        kayitlar = self.db.tum_kayitlar()
        try:
            yaz(yol, alanlar, ([", ".join(k[a]) if a == "teknolojiler" else k[a]
                                for a in alanlar] for k in kayitlar))
            yaz(ek_beceri, ["beceri", "yetkinlik"],
                ([b["ad"], b["seviye"]] for b in self.db.beceri_listesi()))
            yaz(ek_gecmis, ["sirket", "pozisyon", "tarih", "durum"],
                ([k["sirket"], k["pozisyon"], g["tarih"], g["durum"]]
                 for k in kayitlar for g in self.db.gecmis_listesi(k["id"])))
        except OSError as hata:
            QMessageBox.warning(self, "Kaydedilemedi", str(hata))
            return
        self.pencere.bildir(f"3 rapor kaydedildi: {yol} (+ beceriler ve geçmiş)")
