from PyQt5.QtCore import QDate, QDateTime, QTime, Qt
from PyQt5.QtWidgets import QListWidgetItem, QMessageBox

import config
from models import Basvuru, Hatirlatma
from widgets import Sayfa, tarih_tr


class TakipSayfasi(Sayfa):
    def __init__(self, pencere):
        super().__init__(pencere, "basvuru_takibi.ui")
        self.secili_id, self.filtre = None, "Tümü"
        self.cipler = {}
        for no, durum in enumerate(["Tümü"] + config.DURUMLAR):
            b = getattr(self, f"cip_{no}")
            b.clicked.connect(lambda _, d=durum: self.filtrele(d))
            self.cipler[durum] = b
        self.durum.addItems(config.DURUMLAR)
        self.ara.textChanged.connect(lambda _: self.yenile())
        self.tablo.kur({0: "avatar", 2: "durum"}, {2: 112, 3: 128})
        self.tablo.itemSelectionChanged.connect(lambda: self.sec(self.tablo.secili_kimlik()))
        self.b_tarih.setDate(QDate.currentDate())
        self.m_tarih.setDateTime(QDateTime(QDate.currentDate(), QTime(14, 0)))
        self.h_tarih.setDate(QDate.currentDate().addDays(1))
        self.b_var.toggled.connect(self.b_tarih.setEnabled)
        self.m_var.toggled.connect(self.m_tarih.setEnabled)
        self.h_liste.itemDoubleClicked.connect(self.hatirlatma_sil)
        for dugme, islem in ((self.btn_kaydet, self.kaydet), (self.btn_ilan, self.ilana_git),
                             (self.btn_sil, self.sil), (self.btn_hatirlat, self.hatirlat)):
            dugme.clicked.connect(lambda _, f=islem: f())

    def filtrele(self, durum):
        self.filtre = durum
        self.yenile()

    def yenile(self):
        kayitlar = self.db.tum_kayitlar()
        for durum, b in self.cipler.items():
            n = len(kayitlar) if durum == "Tümü" else sum(k["durum"] == durum for k in kayitlar)
            b.setText(f"{n}\n{durum}")
            b.setChecked(durum == self.filtre)
        aranan = self.ara.text().strip().lower()
        gorunen = [k for k in kayitlar
                   if aranan in f"{k['sirket']} {k['pozisyon']}".lower()
                   and self.filtre in ("Tümü", k["durum"])]
        kimlikler = [k["id"] for k in gorunen]
        hedef = self.secili_id if self.secili_id in kimlikler else \
            (kimlikler[0] if kimlikler else None)
        self.tablo.blockSignals(True)
        self.tablo.doldur([(k["id"], [k["sirket"], k["pozisyon"], k["durum"],
                                      tarih_tr(k["mulakat_tarihi"])]) for k in gorunen])
        self.tablo.sec(hedef)
        self.tablo.blockSignals(False)
        self.sec(hedef)

    def sec(self, ilan_id):
        k = self.db.kayit_getir(ilan_id) if ilan_id else None
        self.secili_id = k["id"] if k else None
        self.secili_baslik.setText(f"{k['sirket']} — {k['pozisyon']}\nSon güncelleme: "
                            f"{tarih_tr(k['guncelleme'])}" if k
                            else "Gösterilecek başvuru yok. Önce bir ilan kaydet.")
        self.durum.setCurrentText(k["durum"] if k else config.DURUMLAR[0])
        self.notlar.setPlainText(k["notlar"] if k else "")
        self.b_var.setChecked(bool(k and k["basvuru_tarihi"]))
        self.m_var.setChecked(bool(k and k["mulakat_tarihi"]))
        if k and k["basvuru_tarihi"]:
            self.b_tarih.setDate(QDate.fromString(k["basvuru_tarihi"], "yyyy-MM-dd"))
        if k and k["mulakat_tarihi"]:
            self.m_tarih.setDateTime(
                QDateTime.fromString(k["mulakat_tarihi"], "yyyy-MM-dd HH:mm"))
        self.g_liste.clear()
        for g in reversed(self.db.gecmis_listesi(self.secili_id) if k else []):
            self.g_liste.addItem(f"{tarih_tr(g['tarih'])}  →  {g['durum']}")
        self.hatirlatmalari_goster()

    def hatirlatmalari_goster(self):
        self.h_liste.clear()
        for h in self.db.hatirlatma_listesi(self.secili_id) if self.secili_id else []:
            oge = QListWidgetItem(f"{tarih_tr(h['tarih'])}  ·  {h['aciklama']}")
            oge.setData(Qt.UserRole, h["_id"])
            self.h_liste.addItem(oge)

    def goster(self, ilan_id):
        self.ara.clear()
        self.filtre = "Tümü"
        self.secili_id = ilan_id
        self.yenile()

    def kaydet(self):
        if not self.secili_id:
            self.pencere.bildir("Önce listeden bir ilan seç.")
            return
        if self.b_var.isChecked() and self.m_var.isChecked() \
                and self.m_tarih.date() < self.b_tarih.date():
            QMessageBox.warning(self, "Hatalı tarih",
                                "Mülakat tarihi başvuru tarihinden önce olamaz.")
            return
        self.db.basvuru_kaydet(Basvuru(
            self.secili_id, self.durum.currentText(),
            self.b_tarih.date().toString("yyyy-MM-dd") if self.b_var.isChecked() else "",
            self.m_tarih.dateTime().toString("yyyy-MM-dd HH:mm")
            if self.m_var.isChecked() else "",
            self.notlar.toPlainText().strip()))
        self.yenile()
        self.pencere.bildir("Başvuru güncellendi.")

    def hatirlat(self):
        if not self.secili_id or not self.h_metin.text().strip():
            self.pencere.bildir("Bir ilan seç ve hatırlatma notu yaz.")
            return
        self.db.hatirlatma_ekle(Hatirlatma(
            self.secili_id, self.h_tarih.date().toString("yyyy-MM-dd"),
            self.h_metin.text().strip()))
        self.h_metin.clear()
        self.hatirlatmalari_goster()

    def hatirlatma_sil(self, oge):
        if QMessageBox.question(self, "Silme onayı", "Hatırlatma silinsin mi?") == QMessageBox.Yes:
            self.db.hatirlatma_sil(oge.data(Qt.UserRole))
            self.hatirlatmalari_goster()

    def sil(self):
        if not self.secili_id:
            return
        if QMessageBox.question(self, "Silme onayı",
                                "İlan ve başvuru kaydı silinsin mi?") == QMessageBox.Yes:
            self.db.ilan_sil(self.secili_id)
            self.yenile()
            self.pencere.bildir("Kayıt silindi.")

    def ilana_git(self):
        if self.secili_id:
            self.pencere.ilan_ac(self.secili_id)
