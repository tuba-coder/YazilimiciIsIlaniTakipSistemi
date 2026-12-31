import sys
import traceback

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (QApplication, QDialog, QMainWindow, QMessageBox, QSystemTrayIcon)
from pymongo.errors import PyMongoError

from api_client import ANAHTARLI, sayfa_cozumle
from widgets import STIL, arayuz_yukle, ikon, ikon_resmi, tarih_tr
from database import VeritabaniYoneticisi
from sayfa_ana import AnaPanel
from sayfa_beceri import BeceriSayfasi
from sayfa_ilanlar import IlanSayfasi
from sayfa_rapor import RaporSayfasi
from sayfa_takip import TakipSayfasi


ADRES = {"lever": "jobs.lever.co", "ashby": "jobs.ashbyhq.com",
         "greenhouse": "job-boards.greenhouse.io", "workable": "apply.workable.com",
         "smartrecruiters": "jobs.smartrecruiters.com"}


class AyarlarPenceresi(QDialog):
    def __init__(self, pencere):
        super().__init__(pencere)
        arayuz_yukle("ayarlar.ui", self)
        self.setStyleSheet("")
        self.pencere, self.db = pencere, pencere.db
        profil = self.db.profil()
        self.ad.setText(profil["ad"])
        self.bolum.setText(profil["bolum"])
        baglanti = self.db.baglanti_ayarlari()
        self.anahtarlar = dict(zip(ANAHTARLI, (self.anahtar_jooble, self.anahtar_careerjet,
                                               self.anahtar_jsearch)))
        self.anahtarlar["CareerjetSite"] = self.careerjet_site
        for kaynak, kutu in self.anahtarlar.items():
            kutu.setText(baglanti["anahtarlar"].get(kaynak, ""))
        self.sayfalar.setPlainText("\n".join(
            f"https://{ADRES[s[0]]}/{s[1]}" for s in baglanti["sayfalar"]))
        self.btn_profil.clicked.connect(lambda _: self.kaydet())
        self.btn_kaynak.clicked.connect(lambda _: self.kaynak_kaydet())
        self.btn_onbellek.clicked.connect(lambda _: self.havuz_temizle())

    def kaydet(self):
        self.db.profil_kaydet(self.ad.text().strip() or "Tuba", self.bolum.text().strip())
        self.accept()

    def kaynak_kaydet(self):
        sayfalar, hatali = [], []
        for satir in filter(str.strip, self.sayfalar.toPlainText().splitlines()):
            sonuc = sayfa_cozumle(satir)
            sayfalar.append(list(sonuc)) if sonuc else hatali.append(satir)
        if hatali:
            QMessageBox.warning(self, "Tanınmayan adres", "\n".join(hatali))
            return
        self.db.baglanti_kaydet(
            {ad: k.text().strip() for ad, k in self.anahtarlar.items()}, sayfalar)
        self.db.cekim_sifirla()
        self.accept()

    def havuz_temizle(self):
        if QMessageBox.question(self, "Onay", "İnternetten çekilen ilanlar silinsin mi? "
                                "Kaydettiğin ilanlar kalır.") == QMessageBox.Yes:
            self.db.havuz_temizle()
            self.accept()


class AnaPencere(QMainWindow):
    def __init__(self, db):
        super().__init__()
        arayuz_yukle("ana_pencere.ui", self)
        self.setStyleSheet("")
        self.db = db
        self.setWindowIcon(ikon("canta", 32))
        self.lbl_simge.setPixmap(ikon_resmi("canta", 40))

        self.ana = AnaPanel(self)
        self.ilanlar = IlanSayfasi(self)
        self.takip = TakipSayfasi(self)
        self.beceri = BeceriSayfasi(self)
        self.rapor = RaporSayfasi(self)

        self.menu = {self.ana: (self.btn_ana, "ev"), self.ilanlar: (self.btn_ilanlar, "ara"),
                     self.takip: (self.btn_takip, "takvim"),
                     self.beceri: (self.btn_beceri, "hedef"),
                     self.rapor: (self.btn_rapor, "grafik")}
        for sayfa, (b, simge_adi) in self.menu.items():
            self.yigin.addWidget(sayfa)
            b.setIcon(ikon(simge_adi))
            b.clicked.connect(lambda _, s=sayfa: self.git(s))
        self.btn_ayarlar.setIcon(ikon("ayar"))
        self.btn_ayarlar.clicked.connect(lambda _: self.ayarlar())
        self.profili_goster()
        self.git(self.ana)
        self.tepsi = None
        self.bildirilen = set()
        self.zamanlayici = QTimer(self)
        self.zamanlayici.timeout.connect(self.hatirlat)
        self.zamanlayici.start(60 * 60 * 1000)

    def profili_goster(self):
        p = self.db.profil()
        self.lbl_profil.setText(f"👤  {p['ad']}\n{p['bolum']}")

    def git(self, sayfa):
        sayfa.yenile()
        self.yigin.setCurrentWidget(sayfa)
        self.menu[sayfa][0].setChecked(True)

    def ayarlar(self):
        if AyarlarPenceresi(self).exec_():
            self.profili_goster()
            self.ilanlar.kayitli.formu_temizle()
            self.git(self.yigin.currentWidget())

    def ilan_ac(self, ilan_id):
        self.git(self.ilanlar)
        self.ilanlar.goster(ilan_id=ilan_id)

    def ilan_ara(self, aranan):
        self.git(self.ilanlar)
        self.ilanlar.goster(aranan=aranan)

    def basvuru_ac(self, ilan_id):
        self.git(self.takip)
        self.takip.goster(ilan_id)

    def bildir(self, mesaj):
        self.statusBar().showMessage(mesaj, 5000)

    def hatirlat(self):
        yeni = [o for o in self.db.yaklasan_tarihler(3)
                if (o[0], o[1], o[2]["id"]) not in self.bildirilen]
        if not yeni:
            return
        self.bildirilen.update((o[0], o[1], o[2]["id"]) for o in yeni)
        metin = "\n".join(f"{tarih_tr(t)}  ·  {tur}  ·  {k['sirket']}" for t, tur, k in yeni)
        self.uyari = QMessageBox(QMessageBox.Information, "Yaklaşan tarihler", metin,
                                 QMessageBox.Ok, self)
        self.uyari.setModal(False)
        self.uyari.show()
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tepsi = self.tepsi or QSystemTrayIcon(ikon("canta", 32), self)
            self.tepsi.show()
            self.tepsi.showMessage(f"{len(yeni)} yaklaşan tarih", metin)

    def closeEvent(self, olay):
        if self.ilanlar.internet.isci:
            self.ilanlar.internet.isci.wait()
        if self.tepsi:
            self.tepsi.hide()
        super().closeEvent(olay)


def veritabanina_baglan():
    while True:
        try:
            return VeritabaniYoneticisi()
        except PyMongoError as hata:
            cevap = QMessageBox.critical(
                None, "MongoDB bağlantısı kurulamadı",
                "MongoDB sunucusunun çalıştığından emin ol (Hizmetler → MongoDB Server).\n\n"
                + str(hata)[:200], QMessageBox.Retry | QMessageBox.Close)
            if cevap != QMessageBox.Retry:
                return None


def beklenmeyen_hata(tur, hata, iz):
    traceback.print_exception(tur, hata, iz)
    mesaj = ("Veritabanına ulaşılamıyor. MongoDB hizmetinin çalıştığından emin ol."
             if issubclass(tur, PyMongoError) else f"Beklenmeyen bir hata oluştu:\n{hata}")
    QMessageBox.warning(None, "Hata", mesaj[:400])


def main():
    sys.excepthook = beklenmeyen_hata
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    uygulama.setStyleSheet(STIL)
    db = veritabanina_baglan()
    if db is None:
        sys.exit(1)
    pencere = AnaPencere(db)
    pencere.showMaximized()
    pencere.hatirlat()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
