from pathlib import Path

from PyQt5 import uic
from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import (QColor, QFont, QIcon, QLinearGradient, QPainter, QPainterPath,
                         QPen, QPixmap, QPolygonF, QRadialGradient)
from PyQt5.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QLabel, QProgressBar,
                             QStyledItemDelegate, QTableWidget, QTableWidgetItem, QWidget)

METIN = "#fff3f5"
SOLUK = "#dcb6c0"
PEMBE = "#e0668c"
KOYU = "#3a0e1c"
YESIL = "#8fe3a1"
SARI = "#ecd27a"
KIRMIZI = "#ff9aa6"

DURUM_RENKLERI = {
    "Kaydedildi": "#e9c6d6", "Başvurulacak": "#f2c4a0", "Başvuruldu": "#a9c8f5",
    "Teknik Test": "#d3b4f0", "Mülakat": "#ffb0d2", "Teklif": "#a6e8b8",
    "Reddedildi": "#f09aa6", "Vazgeçildi": "#cdbfc3",
}
HALKA_RENKLERI = {
    "Kaydedildi": "#f6b6cf", "Başvurulacak": "#f7c9a8", "Başvuruldu": "#ec7fa6",
    "Teknik Test": "#b877c9", "Mülakat": "#ffd98f", "Teklif": "#9fe0b0",
    "Reddedildi": "#c4486c", "Vazgeçildi": "#8e6a74",
}
MODEL_RENGI = "#e8dadd"


def uyum_rengi(puan):
    if puan is None:
        return "#cdbfc3"
    return YESIL if puan >= 70 else (SARI if puan >= 40 else KIRMIZI)


STIL = f"""
* {{ font-family: "Segoe UI", "Inter", Arial; font-size: 13px; color: {METIN}; outline: none; }}
QWidget#govde {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
    stop:0 #3b0d1b, stop:0.55 #641e33, stop:1 #2d0a16); }}
QScrollArea, QScrollArea > QWidget > QWidget, QStackedWidget {{ background: transparent; border: none; }}
QDialog, QMessageBox, QMenu {{ background: {KOYU}; }}
QMenu {{ border: 1px solid #7a3046; padding: 4px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 6px; }}
QMenu::item:selected {{ background: #8b2f4b; }}
QToolTip {{ background: {KOYU}; color: {METIN}; border: 1px solid #7a3046; padding: 5px; }}

QFrame#kenar {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4a1424, stop:1 #2a0914);
    border-right: 1px solid rgba(255,190,205,40); }}
QLabel {{ background: transparent; }}
QLabel#logo {{ font-size: 17px; font-weight: 700; }}
QPushButton[tur="menu"] {{ background: transparent; border: 1px solid transparent; border-radius: 11px;
    padding: 12px 14px; text-align: left; font-size: 14px; }}
QPushButton[tur="menu"]:hover {{ background: rgba(255,255,255,20); }}
QPushButton[tur="menu"]:checked {{ background: rgba(224,86,125,150); border-color: rgba(255,190,205,110);
    font-weight: 600; }}

QLabel[tur="baslik"] {{ font-size: 26px; font-weight: 700; }}
QLabel[tur="soluk"] {{ color: {SOLUK}; }}
QLabel[tur="kartBaslik"] {{ font-size: 15px; font-weight: 700; }}
QLabel[tur="sayi"] {{ font-size: 32px; font-weight: 700; }}
QFrame[tur="kart"] {{ background: rgba(255,255,255,20); border: 1px solid rgba(255,190,205,60);
    border-radius: 16px; }}

QPushButton {{ background: rgba(255,255,255,24); border: 1px solid rgba(255,190,205,75);
    border-radius: 10px; padding: 8px 14px; font-weight: 600; }}
QPushButton:hover {{ background: rgba(255,255,255,48); }}
QPushButton:disabled {{ color: #9c7a84; }}
QPushButton[tur="ana"] {{ background: #c9446a; border-color: #ee8cab; }}
QPushButton[tur="ana"]:hover {{ background: #dc5a80; }}
QPushButton[tur="ana"]:disabled {{ background: #7a3a4c; }}
QPushButton[tur="tehlike"] {{ color: {KIRMIZI}; }}
QPushButton[tur="link"] {{ background: transparent; border: none; padding: 2px; color: {SOLUK}; }}
QPushButton[tur="link"]:hover {{ color: white; }}
QPushButton[tur="sekme"] {{ padding: 9px 20px; }}
QPushButton[tur="sekme"]:checked {{ background: #c9446a; border-color: #ee8cab; }}

QLineEdit, QComboBox, QDateEdit, QDateTimeEdit, QTextEdit, QPlainTextEdit {{ background: rgba(20,2,8,110);
    border: 1px solid rgba(255,190,205,70); border-radius: 9px; padding: 7px 10px;
    selection-background-color: #c9446a; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QDateTimeEdit:focus, QTextEdit:focus {{
    border: 1px solid {PEMBE}; }}
QDateEdit:disabled, QDateTimeEdit:disabled {{ color: #8d6b74; }}
QComboBox QAbstractItemView {{ background: {KOYU}; selection-background-color: #8b2f4b; }}
QCalendarWidget QWidget {{ background: {KOYU}; alternate-background-color: #4d1627; }}
QCalendarWidget QAbstractItemView {{ selection-background-color: #c9446a; }}

QTableWidget {{ background: transparent; border: none; selection-background-color: transparent; }}
QHeaderView {{ background: transparent; border: none; }}
QHeaderView::section {{ background: transparent; color: {SOLUK}; border: none;
    border-bottom: 1px solid rgba(255,190,205,50); padding: 7px 8px; font-weight: 600; }}
QScrollBar:vertical {{ background: transparent; width: 8px; }}
QScrollBar::handle:vertical {{ background: rgba(255,190,205,80); border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ height: 0; background: none; }}
QProgressBar {{ background: rgba(255,255,255,30); border: none; border-radius: 5px;
    min-height: 10px; max-height: 10px; }}
QStatusBar {{ background: #2a0914; color: {SOLUK}; }}
"""


AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def ikon_resmi(ad, boyut=22, renk=METIN) -> QPixmap:
    resim = QPixmap(boyut * 2, boyut * 2)
    resim.fill(Qt.transparent)
    p = QPainter(resim)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(boyut * 2 / 24, boyut * 2 / 24)
    p.setPen(QPen(QColor(renk), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))

    def cizgi(*n):
        p.drawPolyline(QPolygonF([QPointF(n[i], n[i + 1]) for i in range(0, len(n), 2)]))

    def kutu(x, y, w, h, r=2):
        p.drawRoundedRect(QRectF(x, y, w, h), r, r)

    def daire(x, y, r):
        p.drawEllipse(QPointF(x, y), r, r)

    if ad == "ev":
        cizgi(3, 11, 12, 3, 21, 11)
        cizgi(5, 10, 5, 21, 10, 21, 10, 15, 14, 15, 14, 21, 19, 21, 19, 10)
    elif ad == "ara":
        daire(10, 10, 6.5)
        cizgi(15, 15, 21, 21)
    elif ad == "takvim":
        kutu(3, 5, 18, 16)
        cizgi(3, 10, 21, 10)
        cizgi(8, 3, 8, 7)
        cizgi(16, 3, 16, 7)
    elif ad == "grafik":
        for x, y in ((5, 13), (12, 8), (19, 4)):
            cizgi(x, 20, x, y)
    elif ad == "canta":
        kutu(3, 7, 18, 13)
        cizgi(9, 7, 9, 4, 15, 4, 15, 7)
        cizgi(3, 13, 21, 13)
    elif ad == "ucak":
        cizgi(21, 3, 3, 10, 10, 14, 14, 21, 21, 3, 10, 14)
    elif ad == "hedef":
        daire(12, 12, 9)
        daire(12, 12, 4.5)
        daire(12, 12, 0.8)
    elif ad == "zil":
        cizgi(5, 17, 19, 17, 17, 14, 17, 9)
        p.drawArc(QRectF(7, 4, 10, 10), 0, 180 * 16)
        cizgi(7, 9, 7, 14, 5, 17)
        cizgi(10, 20, 14, 20)
    elif ad == "ayar":
        daire(12, 12, 3.2)
        daire(12, 12, 7)
        for a, b, c, d in ((12, 2, 12, 5), (12, 19, 12, 22), (2, 12, 5, 12), (19, 12, 22, 12),
                           (5, 5, 7, 7), (17, 17, 19, 19), (19, 5, 17, 7), (5, 19, 7, 17)):
            cizgi(a, b, c, d)
    p.end()
    resim.setDevicePixelRatio(2)
    return resim


def ikon(ad, boyut=20):
    return QIcon(ikon_resmi(ad, boyut))


class HalkaGrafik(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.veriler = {}
        self.setMinimumSize(250, 170)

    def ayarla(self, veriler: dict):
        self.veriler = veriler
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        toplam = sum(self.veriler.values())
        cap = max(90, min(self.height() - 16, self.width() - 140))
        alan = QRectF(12, (self.height() - cap) / 2, cap, cap).adjusted(10, 10, -10, -10)
        aci = 90 * 16
        p.setPen(QPen(QColor(255, 255, 255, 35), 20, Qt.SolidLine, Qt.FlatCap))
        p.drawEllipse(alan)
        for durum, n in self.veriler.items():
            if not n:
                continue
            dilim = -round(n / toplam * 360 * 16)
            p.setPen(QPen(QColor(HALKA_RENKLERI[durum]), 20, Qt.SolidLine, Qt.FlatCap))
            p.drawArc(alan, aci, dilim)
            aci += dilim
        p.setPen(QColor(METIN))
        f = QFont(self.font())
        f.setPixelSize(26)
        f.setBold(True)
        p.setFont(f)
        p.drawText(alan.adjusted(0, -10, 0, -10), Qt.AlignCenter, str(toplam))
        f.setPixelSize(12)
        f.setBold(False)
        p.setFont(f)
        p.drawText(alan.adjusted(0, 32, 0, 32), Qt.AlignCenter, "ilan")

        x = cap + 28
        satir = min(21, self.height() / max(len(self.veriler), 1))
        y = (self.height() - satir * len(self.veriler)) / 2
        for durum, n in self.veriler.items():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(HALKA_RENKLERI[durum]))
            p.drawRoundedRect(QRectF(x, y + satir / 2 - 5, 10, 10), 3, 3)
            p.setPen(QColor(METIN))
            metin = QRectF(x + 16, y, self.width() - x - 20, satir)
            p.drawText(metin, Qt.AlignLeft | Qt.AlignVCenter, durum)
            p.drawText(metin, Qt.AlignRight | Qt.AlignVCenter, str(n))
            y += satir


class KarsilamaGorseli(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 170)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        kirp = QPainterPath()
        kirp.addRoundedRect(QRectF(0, 0, w, h), 16, 16)
        p.setClipPath(kirp)
        zemin = QLinearGradient(0, 0, w, h)
        zemin.setColorAt(0, QColor("#7b2a40"))
        zemin.setColorAt(1, QColor("#43101f"))
        p.fillRect(self.rect(), zemin)

        k = min(w * 0.58 / 250, h / 190)
        p.save()
        p.translate(0, h - 190 * k)
        p.scale(k, k)
        p.setPen(Qt.NoPen)
        isik = QRadialGradient(196, 75, 110)
        isik.setColorAt(0, QColor(255, 214, 170, 120))
        isik.setColorAt(1, QColor(255, 214, 170, 0))
        p.setBrush(isik)
        p.drawEllipse(QPointF(196, 75), 110, 110)
        p.setBrush(QColor("#2b0a13"))
        p.drawRect(QRectF(-10, 158, 520, 40))
        p.setPen(QPen(QColor("#1d060c"), 5, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(228, 158), QPointF(236, 100))
        p.drawLine(QPointF(236, 100), QPointF(205, 62))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#1d060c"))
        p.drawPolygon(QPolygonF([QPointF(212, 52), QPointF(178, 70), QPointF(204, 88)]))
        p.drawRoundedRect(QRectF(214, 153, 30, 7), 3, 3)
        p.setBrush(QColor("#4d6b4a"))
        for x, y, a in ((30, 92, -35), (45, 78, 0), (60, 92, 35), (34, 112, -55), (58, 110, 55)):
            p.save()
            p.translate(x, y)
            p.rotate(a)
            p.drawEllipse(QPointF(0, 0), 8, 24)
            p.restore()
        p.setBrush(QColor("#d99a8a"))
        p.drawPolygon(QPolygonF([QPointF(30, 122), QPointF(62, 122), QPointF(57, 158),
                                 QPointF(35, 158)]))
        p.setBrush(QColor("#c9a2ab"))
        p.drawRoundedRect(QRectF(78, 80, 106, 70), 6, 6)
        p.setBrush(QColor("#220810"))
        p.drawRoundedRect(QRectF(83, 85, 96, 60), 3, 3)
        for i, (x, uzunluk, renk) in enumerate(((90, 40, "#ee8cab"), (98, 55, "#a9c8f5"),
                                                (98, 34, "#ecd27a"), (98, 46, "#8fe3a1"),
                                                (90, 26, "#ee8cab"))):
            p.setBrush(QColor(renk))
            p.drawRoundedRect(QRectF(x, 94 + i * 9, uzunluk, 3.5), 1.5, 1.5)
        p.setBrush(QColor("#e3c2ca"))
        p.drawPolygon(QPolygonF([QPointF(78, 150), QPointF(184, 150), QPointF(200, 160),
                                 QPointF(62, 160)]))
        p.setBrush(QColor("#f4dce1"))
        p.drawRoundedRect(QRectF(192, 138, 20, 22), 5, 5)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#f4dce1"), 3))
        p.drawArc(QRectF(205, 141, 14, 13), -90 * 16, 180 * 16)
        p.restore()

        f = QFont("Segoe Script")
        f.setPixelSize(max(13, min(19, int(w / 24))))
        f.setItalic(True)
        p.setFont(f)
        p.setPen(QColor(METIN))
        p.drawText(QRectF(w * 0.59, 0, w * 0.4, h), Qt.AlignVCenter | Qt.AlignLeft,
                   "Kariyer\nhedeflerine\nbir adım daha\nyaklaş! 🚀")


ARAYUZ = Path(__file__).parent / "arayuz"


def tarih_tr(iso: str) -> str:
    if not iso:
        return "—"
    y, a, g = iso[:10].split("-")
    return f"{g}.{a}.{y}{iso[10:]}"


def tarih_kisa(iso: str) -> str:
    return f"{int(iso[8:10])} {AYLAR[int(iso[5:7]) - 1][:3]}" if iso else "—"


def etiket(metin="", tur=None, sar=False):
    lbl = QLabel(metin)
    lbl.setTextFormat(Qt.PlainText)
    lbl.setWordWrap(sar)
    if tur:
        lbl.setProperty("tur", tur)
    return lbl


def temizle(yerlesim):
    while yerlesim.count():
        oge = yerlesim.takeAt(0)
        w = oge.widget()
        if w:
            w.setParent(None)
            w.deleteLater()
        elif oge.layout():
            temizle(oge.layout())


def arayuz_yukle(dosya, nesne):
    uic.loadUi(str(ARAYUZ / dosya), nesne)


class Sayfa(QWidget):
    def __init__(self, pencere, ui_dosyasi):
        super().__init__()
        arayuz_yukle(ui_dosyasi, self)
        self.setStyleSheet("")
        self.pencere = pencere
        self.db = pencere.db

    def yenile(self):
        pass


class SatirCizici(QStyledItemDelegate):
    def __init__(self, tablo, turler):
        super().__init__(tablo)
        self.turler = turler

    def paint(self, p, secenek, indeks):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        tablo = self.parent()
        r = QRectF(secenek.rect)
        secili = tablo.selectionModel().isRowSelected(indeks.row(), indeks.parent())
        p.setClipRect(r)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(224, 86, 125, 140) if secili else QColor(255, 255, 255, 24))
        sol = 0 if indeks.column() == 0 else 14
        sag = 0 if indeks.column() == indeks.model().columnCount() - 1 else 14
        p.drawRoundedRect(r.adjusted(-sol, 3, sag, -3), 9, 9)

        metin = str(indeks.data() or "")
        tur = self.turler.get(indeks.column())
        f = QFont(secenek.font)
        ic = r.adjusted(8, 0, -6, 0)
        renk = None
        if tur == "durum":
            renk = DURUM_RENKLERI.get(metin)
        elif tur == "model":
            renk = MODEL_RENGI
        elif tur == "uyum" and metin.startswith("%"):
            renk = uyum_rengi(int(metin[1:]))
        if renk:
            f.setBold(True)
            f.setPixelSize(12)
            p.setFont(f)
            gen = min(p.fontMetrics().horizontalAdvance(metin) + 22, ic.width())
            hap = QRectF(ic.left(), r.center().y() - 11, gen, 22)
            p.setBrush(QColor(renk))
            p.drawRoundedRect(hap, 11, 11)
            p.setPen(QColor("#3a0e1c"))
            p.drawText(hap, Qt.AlignCenter, metin)
        else:
            if tur == "avatar" and metin:
                daire = QRectF(ic.left(), r.center().y() - 12, 24, 24)
                p.setBrush(QColor.fromHsv(sum(map(ord, metin)) * 37 % 360, 110, 215))
                p.drawRoundedRect(daire, 7, 7)
                p.setPen(QColor("#2b0a13"))
                f.setBold(True)
                p.setFont(f)
                p.drawText(daire, Qt.AlignCenter, metin[0].upper())
                ic.setLeft(ic.left() + 32)
                f.setBold(False)
            p.setFont(f)
            p.setPen(QColor(METIN))
            p.drawText(ic, Qt.AlignVCenter | Qt.AlignLeft,
                       p.fontMetrics().elidedText(metin, Qt.ElideRight, int(ic.width())))
        p.restore()


class Tablo(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

    def kur(self, turler=None, genislikler=None):
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(42)
        baslik = self.horizontalHeader()
        baslik.setSectionResizeMode(QHeaderView.Stretch)
        baslik.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        baslik.setHighlightSections(False)
        baslik.setMinimumSectionSize(30)
        for sutun, gen in (genislikler or {}).items():
            baslik.setSectionResizeMode(sutun, QHeaderView.Fixed)
            self.setColumnWidth(sutun, gen)
        self.setItemDelegate(SatirCizici(self, turler or {}))
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setShowGrid(False)

    def doldur(self, satirlar):
        self.setRowCount(0)
        for r, (kimlik, hucreler) in enumerate(satirlar):
            self.insertRow(r)
            for s, deger in enumerate(hucreler):
                oge = QTableWidgetItem(str(deger))
                oge.setData(Qt.UserRole, kimlik)
                oge.setToolTip(str(deger))
                self.setItem(r, s, oge)

    def secili_kimlik(self):
        satirlar = self.selectionModel().selectedRows()
        return self.item(satirlar[0].row(), 0).data(Qt.UserRole) if satirlar else None

    def sec(self, kimlik):
        for r in range(self.rowCount()):
            if self.item(r, 0).data(Qt.UserRole) == kimlik:
                self.selectRow(r)


def cubuk_satiri(ad, deger, en_buyuk, renk, sag_metin, rozet=True):
    w = QWidget()
    y = QHBoxLayout(w)
    y.setContentsMargins(0, 0, 0, 0)
    if rozet:
        harf = QLabel(ad[:2])
        harf.setFixedSize(28, 24)
        harf.setAlignment(Qt.AlignCenter)
        harf.setStyleSheet("background:rgba(255,255,255,40); border-radius:7px; font-weight:700;")
        y.addWidget(harf)
    isim = etiket(ad)
    isim.setFixedWidth(82)
    bar = QProgressBar()
    bar.setRange(0, max(en_buyuk, 1))
    bar.setValue(deger)
    bar.setTextVisible(False)
    bar.setStyleSheet(f"QProgressBar::chunk {{ background:{renk}; border-radius:5px; }}")
    sayi = etiket(sag_metin, "soluk")
    sayi.setFixedWidth(48)
    sayi.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
    y.addWidget(isim)
    y.addWidget(bar, 1)
    y.addWidget(sayi)
    return w
