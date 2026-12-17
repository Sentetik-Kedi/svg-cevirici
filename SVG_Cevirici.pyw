# SVG Çevirici 2.1: resmi sade, düz renkli SVG dosyasına çeviren pencereli program.
# Lisans: MIT (LICENSE dosyasına bak)
#
# Kurulum (bir kere):  py -m pip install -r requirements.txt
# Açmak için bu dosyaya çift tıkla.

import heapq
import io
import json
import os
import queue
import re
import sys
import threading
import traceback
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

SURUM = "2.1"

# Programdaki bütün yazılar. Yeni dil eklemek için bir bölüm daha açıp aynı adları çevir.
METIN = {
    "tr": {
        "dil_adi": "Türkçe",
        "baslik": "SVG Çevirici",
        "eksik_baslik": "Eksik araç var",
        "eksik": "Eksik olan: {ad}\n\nPowerShell'i açıp şu komutu çalıştır, "
                 "sonra programı yeniden aç:\n\n{komut}",
        "sec": "1. Resim Seç",
        "cevir": "2. Çevir",
        "kaydet": "3. SVG Kaydet",
        "ac": "Kaydedileni Aç",
        "hazir_ayarlar": "Hazır ayarlar",
        "h_cizgi": "Çizgi Roman",
        "h_detay": "Detaylı",
        "h_sade": "Çok Sade",
        "h_logo": "Logo",
        "a_sadelik": "Sadelik",
        "a_sadelik_not": "Sağa: sade   Sola: detaylı",
        "a_renk": "Renk sayısı",
        "a_renk_not": "En fazla kaç renk olsun",
        "a_leke": "Leke temizleme",
        "a_leke_not": "Sağa: küçük noktalar silinir",
        "a_kenar": "Kenar temizleme",
        "a_kenar_not": "Tırtıklı kenarları düzeltir",
        "sigdir": "Tamamını Göster",
        "kutu": "Yüzü Koru",
        "kutu_acik": "Önce resmine kutu çiz",
        "kutu_sil": "Kutuları Sil",
        "once": "Önce",
        "sonra": "Sonra",
        "bos_once": "Resim burada görünecek",
        "bos_sonra": "Sonuç burada görünecek",
        "d_basla": "Başlamak için bir resim seç.",
        "d_hazir": "{ad} hazır. Şimdi Çevir düğmesine bas.",
        "d_hazirlik": "Resim hazırlanıyor, ilk seferde biraz sürer...",
        "d_kenar": "Kenarlar temizleniyor...",
        "d_inceleme": "Renkler inceleniyor...",
        "d_birlestirme": "Yakın tonlar birleştiriliyor...",
        "d_renk": "Renkler düzleştiriliyor...",
        "d_svg": "SVG hazırlanıyor...",
        "d_bitti": "Bitti: {sekil} şekil, {boyut}. Beğendiysen SVG Kaydet düğmesine bas.",
        "d_hata": "Bir hata oldu.",
        "d_kaydedildi": "Kaydedildi: {yol}",
        "d_kutu_modu": "Soldaki resimde, detaylı kalsın istediğin yerin (mesela yüzün) "
                       "üstüne fareyle kutu çiz.",
        "d_kutu_eklendi": "Kutu eklendi, orası detaylı kalacak. Çevir düğmesine bas.",
        "d_kutu_silindi": "Kutular silindi. Yeni sonuç için Çevir düğmesine bas.",
        "p_sec": "Çevrilecek resmi seç",
        "p_resimler": "Resimler",
        "p_hepsi": "Tüm dosyalar",
        "p_kaydet": "SVG dosyasını kaydet",
        "p_svg": "SVG dosyası",
        "ek": "_sade",
        "hata": "Hata",
        "acilmadi_baslik": "Resim açılamadı",
        "acilmadi": "Bu dosya resim olarak açılamadı.\n\n{hata}",
        "kaydedilemedi": "Kaydedilemedi",
        "dosya_acilmadi": "Açılamadı",
        "kapat_baslik": "Kaydedilmedi",
        "kapat": "Son çevirdiğin SVG'yi kaydetmedin.\nYine de kapatılsın mı?",
    },
    "en": {
        "dil_adi": "English",
        "baslik": "SVG Converter",
        "eksik_baslik": "Missing component",
        "eksik": "Missing: {ad}\n\nOpen PowerShell, run this command, "
                 "then start the program again:\n\n{komut}",
        "sec": "1. Open Image",
        "cevir": "2. Convert",
        "kaydet": "3. Save SVG",
        "ac": "Open Saved File",
        "hazir_ayarlar": "Presets",
        "h_cizgi": "Comic",
        "h_detay": "Detailed",
        "h_sade": "Very Simple",
        "h_logo": "Logo",
        "a_sadelik": "Simplicity",
        "a_sadelik_not": "Right: simpler   Left: more detail",
        "a_renk": "Colors",
        "a_renk_not": "Maximum number of colors",
        "a_leke": "Speck removal",
        "a_leke_not": "Right: removes small dots",
        "a_kenar": "Edge cleanup",
        "a_kenar_not": "Smooths jagged edges",
        "sigdir": "Show All",
        "kutu": "Protect Face",
        "kutu_acik": "Draw a box on Before",
        "kutu_sil": "Clear Boxes",
        "once": "Before",
        "sonra": "After",
        "bos_once": "Your image will appear here",
        "bos_sonra": "The result will appear here",
        "d_basla": "Open an image to start.",
        "d_hazir": "{ad} is ready. Now press Convert.",
        "d_hazirlik": "Preparing the image, the first run takes a while...",
        "d_kenar": "Cleaning edges...",
        "d_inceleme": "Analyzing colors...",
        "d_birlestirme": "Merging similar tones...",
        "d_renk": "Flattening colors...",
        "d_svg": "Building the SVG...",
        "d_bitti": "Done: {sekil} shapes, {boyut}. If you like it, press Save SVG.",
        "d_hata": "Something went wrong.",
        "d_kaydedildi": "Saved: {yol}",
        "d_kutu_modu": "On the left image, draw a box over the part that should keep "
                       "its detail (a face, for example).",
        "d_kutu_eklendi": "Box added, that area will keep its detail. Press Convert.",
        "d_kutu_silindi": "Boxes cleared. Press Convert for a new result.",
        "p_sec": "Choose an image to convert",
        "p_resimler": "Images",
        "p_hepsi": "All files",
        "p_kaydet": "Save the SVG file",
        "p_svg": "SVG file",
        "ek": "_simple",
        "hata": "Error",
        "acilmadi_baslik": "Could not open the image",
        "acilmadi": "This file could not be opened as an image.\n\n{hata}",
        "kaydedilemedi": "Could not save",
        "dosya_acilmadi": "Could not open",
        "kapat_baslik": "Not saved",
        "kapat": "You have not saved your last SVG.\nClose anyway?",
    },
}


def sistem_dili():
    """Windows'un dili ya da bölge ayarı Türkçe ise Türkçe, değilse İngilizce."""
    try:
        import ctypes
        pencere = ctypes.windll.kernel32
        kodlar = (pencere.GetUserDefaultUILanguage(), pencere.GetUserDefaultLCID())
        return "tr" if any(kod & 0x3FF == 0x1F for kod in kodlar) else "en"
    except (ImportError, AttributeError, OSError):
        return "tr" if os.environ.get("LANG", "").startswith("tr") else "en"


try:
    import cv2
    import numpy as np
    import vtracer
    from PIL import Image, ImageOps, ImageTk
except ImportError as hata:
    pencere = tk.Tk()
    pencere.withdraw()
    m = METIN[sistem_dili()]
    messagebox.showerror(m["eksik_baslik"], m["eksik"].format(
        ad=hata.name,
        komut="py -m pip install vtracer==1.0.0 pillow numpy opencv-python-headless"))
    sys.exit(1)

BIRLESTIRME = 9000.0
CALISMA_BOYU = 1024
BUYUTME = 3
AGIRLIK = np.float32([0.8, 1.3, 1.3])
OLCUT = (3, 40, 0.3)
KORUMA_ESIGI = BIRLESTIRME * 3.0 ** -2
VARSAYILAN = {"sadelik": 5, "renk": 40, "leke": 24, "kenar": 3}
SINIR = {"sadelik": (1, 10), "renk": (2, 64), "leke": (0, 150), "kenar": (0, 5)}
HAZIR_AYARLAR = {
    "cizgi": dict(VARSAYILAN),
    "detay": {"sadelik": 2, "renk": 64, "leke": 8, "kenar": 3},
    "sade": {"sadelik": 7, "renk": 32, "leke": 40, "kenar": 3},
    "logo": {"sadelik": 6, "renk": 12, "leke": 24, "kenar": 4},
}
AYAR_DOSYASI = Path(os.environ.get("APPDATA") or Path.home()) / "SVG Cevirici" / "ayarlar.json"


# ---------------------------------------------------------------- çevirme kısmı

def kenar_temizle(resim, tur):
    """Çizgi kenarındaki ara renkleri, yanındaki koyu ya da açık renge katar."""
    cekirdek = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    for _ in range(tur):
        isik = cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)
        koyu, acik = isik.copy(), isik.copy()
        koyu_renk, acik_renk = resim.copy(), resim.copy()
        boy, en = isik.shape
        for y, x in zip(*np.nonzero(cekirdek)):
            if y == 2 and x == 2:
                continue
            m = np.float32([[1, 0, x - 2], [0, 1, y - 2]])
            ayar = dict(flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
            k_isik = cv2.warpAffine(isik, m, (en, boy), **ayar)
            k_renk = cv2.warpAffine(resim, m, (en, boy), **ayar)
            sec = k_isik < koyu
            koyu[sec], koyu_renk[sec] = k_isik[sec], k_renk[sec]
            sec = k_isik > acik
            acik[sec], acik_renk[sec] = k_isik[sec], k_renk[sec]
        i, k, a = isik.astype(int), koyu.astype(int), acik.astype(int)
        yeni = np.where(((i - k) <= (a - i))[..., None], koyu_renk, acik_renk)
        resim = np.where(((a - k) > 14)[..., None], yeni, resim).astype(np.uint8)
    return resim


def en_yakin(noktalar, merkez):
    en_iyi = np.full(len(noktalar), 1e12, np.float32)
    no = np.zeros(len(noktalar), np.int32)
    for i, renk in enumerate(merkez):
        fark = ((noktalar - renk) ** 2).sum(1)
        sec = fark < en_iyi
        en_iyi[sec], no[sec] = fark[sec], i
    return no


def parcala(no):
    """Aynı renkte ve birbirine değen pikselleri tek bölge sayar."""
    bolge = np.zeros(no.shape, np.int32)
    son = 0
    for i in np.unique(no):
        adet, parca = cv2.connectedComponents((no == i).astype(np.uint8), connectivity=4)
        sec = parca > 0
        bolge[sec] = parca[sec] + son - 1
        son += adet - 1
    return bolge, son


def kirinti_topla(no, merkez, en_az=12):
    """Bir pikselden küçük kırıntıları rengi en yakın komşusuna katar (hız için)."""
    bolge, adet = parcala(no)
    kucuk = (np.bincount(bolge.ravel(), minlength=adet) < en_az)[bolge]
    if not kucuk.any() or kucuk.all():
        return bolge, adet
    uzaklik = ((merkez[:, None] - merkez[None]) ** 2).sum(2)
    no = no.copy()
    boy, en = no.shape
    while kucuk.any():
        y, x = np.nonzero(kucuk)
        kendi = no[y, x]
        en_iyi = np.full(len(y), np.inf)
        secim = kendi.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ky, kx = np.clip(y + dy, 0, boy - 1), np.clip(x + dx, 0, en - 1)
            fark = np.where(kucuk[ky, kx], np.inf, uzaklik[kendi, no[ky, kx]])
            sec = fark < en_iyi
            en_iyi[sec], secim[sec] = fark[sec], no[ky, kx][sec]
        dolan = np.isfinite(en_iyi)
        no[y[dolan], x[dolan]] = secim[dolan]
        kucuk[y[dolan], x[dolan]] = False
    return parcala(no)


def birlestir(bolge, adet, lab, esik, en_kucuk, korunan=None):
    """Yakın tonlu komşu bölgeleri birleştirir; zıt renkli ince çizgilere dokunmaz."""
    duz = bolge.ravel()
    alan = np.bincount(duz, minlength=adet).astype(float)
    renk = np.stack([np.bincount(duz, lab[..., k].ravel(), adet) / alan for k in range(3)], 1)
    ciftler = np.concatenate([
        np.stack([bolge[:, :-1].ravel(), bolge[:, 1:].ravel()], 1),
        np.stack([bolge[:-1].ravel(), bolge[1:].ravel()], 1)])
    ciftler = np.sort(ciftler[ciftler[:, 0] != ciftler[:, 1]], 1).astype(np.int64)
    kod, uzunluk = np.unique(ciftler[:, 0] * adet + ciftler[:, 1], return_counts=True)
    komsu = [dict() for _ in range(adet)]
    for k, u in zip(kod.tolist(), uzunluk.tolist()):
        a, b = divmod(k, adet)
        komsu[a][b] = komsu[b][a] = u
    alan, renk = alan.tolist(), renk.tolist()
    surum, ana = [0] * adet, list(range(adet))
    # Korunan yerde birleştirme eşiği en düşük sadelik ayarının da altında kalır
    korunan = [False] * adet if korunan is None else korunan.tolist()
    koruma_carpani = max(1.0, esik / KORUMA_ESIGI)

    def bedel(a, b):
        f = sum((x - y) ** 2 for x, y in zip(renk[a], renk[b]))
        kucuk = min(alan[a], alan[b])
        ozel = korunan[a] or korunan[b]
        if kucuk < (en_kucuk / 8 if ozel else en_kucuk):
            return f * 1e-6 * kucuk
        c = alan[a] * alan[b] / (alan[a] + alan[b]) * f / komsu[a][b]
        return c * koruma_carpani if ozel else c

    kuyruk = [(bedel(a, b), a, b, 0, 0) for a in range(adet) for b in komsu[a] if a < b]
    heapq.heapify(kuyruk)
    while kuyruk:
        c, a, b, sa, sb = heapq.heappop(kuyruk)
        if c > esik:
            break
        if surum[a] != sa or surum[b] != sb:
            continue
        if len(komsu[a]) < len(komsu[b]):
            a, b = b, a
        t = alan[a] + alan[b]
        renk[a] = [(x * alan[a] + y * alan[b]) / t for x, y in zip(renk[a], renk[b])]
        alan[a] = t
        ana[b] = a
        korunan[a] = korunan[a] or korunan[b]
        surum[a] += 1
        surum[b] = -1
        del komsu[a][b]
        for n, u in komsu[b].items():
            if n != a:
                del komsu[n][b]
                komsu[a][n] = komsu[n][a] = komsu[a].get(n, 0) + u
        komsu[b] = {}
        for n in komsu[a]:
            heapq.heappush(kuyruk, (bedel(a, n), a, n, surum[a], surum[n]))

    def kok(i):
        while ana[i] != i:
            ana[i] = ana[ana[i]]
            i = ana[i]
        return i

    _, yeni = np.unique([kok(i) for i in range(adet)], return_inverse=True)
    return yeni[bolge].astype(np.int32), int(yeni.max()) + 1


def palet_bul(renk, agirlik, sayi):
    """Bölge renklerini, kapladıkları alana göre en uygun birkaç renge toplar."""
    merkez = [renk[np.argmax(agirlik)]]
    uzak = ((renk - merkez[0]) ** 2).sum(1)
    while len(merkez) < sayi and uzak.max() > 0:
        merkez.append(renk[np.argmax(uzak * agirlik)])
        uzak = np.minimum(uzak, ((renk - merkez[-1]) ** 2).sum(1))
    merkez = np.array(merkez, np.float32)
    for _ in range(25):
        no = en_yakin(renk, merkez)
        toplam = np.bincount(no, agirlik, len(merkez))
        yeni = np.stack([np.bincount(no, agirlik * renk[:, k], len(merkez)) for k in range(3)], 1)
        dolu = toplam > 0
        yeni[dolu] /= toplam[dolu, None]
        yeni[~dolu] = merkez[~dolu]
        if np.abs(yeni - merkez).max() < 0.2:
            break
        merkez = yeni.astype(np.float32)
    return merkez


def resim_ac(yol):
    """Resmi açar; telefon fotoğrafını doğru çevirir, şeffaf yerleri beyaz yapar."""
    im = ImageOps.exif_transpose(Image.open(yol)).convert("RGBA")
    zemin = Image.new("RGBA", im.size, "white")
    return Image.alpha_composite(zemin, im).convert("RGB")


def hazirla(im, kenar, bildir):
    """Uzun süren ilk kısım. Sadece resim ya da kenar ayarı değişince tekrarlanır."""
    en, boy = im.size
    oran = min(1.0, CALISMA_BOYU / max(en, boy))
    kucuk = im.resize((max(1, round(en * oran)), max(1, round(boy * oran))), Image.LANCZOS)
    resim = cv2.cvtColor(np.array(kucuk), cv2.COLOR_RGB2BGR)
    resim = cv2.bilateralFilter(resim, 9, 30, 5)
    resim = cv2.resize(resim, None, fx=BUYUTME, fy=BUYUTME, interpolation=cv2.INTER_CUBIC)
    bildir("d_kenar")
    resim = kenar_temizle(resim, kenar)
    bildir("d_inceleme")
    lab = cv2.cvtColor(resim, cv2.COLOR_BGR2LAB).astype(np.float32) * AGIRLIK
    ornek = lab[::7, ::7].reshape(-1, 3).copy()
    cv2.setRNGSeed(1)
    _, _, merkez = cv2.kmeans(ornek, min(64, len(ornek)), None, OLCUT, 1, cv2.KMEANS_PP_CENTERS)
    merkez = merkez[np.argsort(merkez[:, 0])]
    no = en_yakin(lab.reshape(-1, 3), merkez).reshape(lab.shape[:2])
    no = cv2.medianBlur(no.astype(np.uint8), 7)
    bolge, adet = kirinti_topla(no, merkez)
    # En düşük sadelik ayarında bile birleşecek olanlar bir kere burada birleşir
    bolge, adet = birlestir(bolge, adet, lab, KORUMA_ESIGI, 0)
    return lab, bolge, adet


def korunan_bolgeler(bolge, adet, kutular):
    """Yarıdan fazlası koruma kutusunun içinde kalan bölgeleri işaretler."""
    boy, en = bolge.shape
    maske = np.zeros(bolge.shape, np.uint8)
    for x0, y0, x1, y1 in kutular:
        maske[int(y0 * boy):int(np.ceil(y1 * boy)), int(x0 * en):int(np.ceil(x1 * en))] = 1
    duz = bolge.ravel()
    return np.bincount(duz, maske.ravel(), adet) > 0.5 * np.bincount(duz, minlength=adet)


def cevir(boyut, hazir, ayar, kutular, bildir):
    """Bölgeleri birleştirir, renkleri azaltır; (svg yazısı, önizleme, şekil sayısı) verir."""
    lab, bolge, adet = hazir
    sadelik = 3.0 ** ((ayar["sadelik"] - 5) / 2)
    bildir("d_birlestirme")
    bolge, adet = birlestir(bolge, adet, lab, BIRLESTIRME * sadelik,
                            ayar["leke"] * BUYUTME ** 2,
                            korunan_bolgeler(bolge, adet, kutular))
    bildir("d_renk")
    sira = np.argsort(bolge.ravel(), kind="stable")
    sinir = np.r_[0, np.cumsum(np.bincount(bolge.ravel(), minlength=adet))]
    duz = lab.reshape(-1, 3)[sira]
    renk = np.array([np.median(duz[a:b], 0) for a, b in zip(sinir[:-1], sinir[1:])], np.float32)
    alan = np.diff(sinir)
    onem = np.sqrt(alan).clip(1, 60 * np.sqrt(alan.min()))
    onem[korunan_bolgeler(bolge, adet, kutular)] *= 4
    palet = palet_bul(renk, onem, ayar["renk"])
    boya = np.clip(np.rint(palet / AGIRLIK), 0, 255).astype(np.uint8)
    boya = cv2.cvtColor(boya[None], cv2.COLOR_LAB2RGB)[0]
    sonuc = Image.fromarray(boya[en_yakin(renk, palet)][bolge])
    bildir("d_svg")
    veri = io.BytesIO()
    sonuc.save(veri, "PNG", compress_level=1)
    v = vtracer.Config(filter_speckle=8, color_precision=8, layer_difference=0,
                       length_threshold=8.0, splice_threshold=60, path_precision=1, simplify=0.8)
    svg = vtracer.convert_bytes(veri.getvalue(), v, "png")
    svg = re.sub(r'width="\d+" height="\d+"( viewBox="[^"]*")?',
                 f'width="{boyut[0]}" height="{boyut[1]}" '
                 f'viewBox="0 0 {sonuc.width} {sonuc.height}"', svg, count=1)
    return svg, sonuc, svg.count("<path")


# ---------------------------------------------------------------- pencere kısmı

ZEMIN, PANEL, YAZI, SOLUK, MAVI = "#1b1e27", "#262a36", "#f2f4f8", "#b4bccb", "#2f6fed"
GRI, SARI = "#3a4050", "#ffd23f"


class Program:
    def __init__(self, kok):
        self.kok = kok
        self.kuyruk = queue.Queue()
        self.yol = self.resim = self.sonuc = self.svg = None
        self.hazir = self.hazir_kenar = None
        self.kayitli = None
        self.mesgul = False
        self.cizim_isi = None
        self.kutular = []          # koruma kutuları: 0-1 arası (sol, üst, sağ, alt)
        self.kutu_modu = False
        self.surukle = None
        self.yeni_kutu = None
        self.klasor = ""
        self.dil = sistem_dili()
        self.yazilar = []          # (pencere parçası, yazının adı): dil değişince yenilenir
        self.son_durum = ("d_basla", {})
        self.gorunumu_sifirla()

        kok.configure(bg=ZEMIN)
        en = min(1500, kok.winfo_screenwidth() - 60)
        boy = min(920, kok.winfo_screenheight() - 110)
        kok.geometry(f"{en}x{boy}+30+20")
        kok.minsize(1080, 640)
        kok.protocol("WM_DELETE_WINDOW", self.kapat)

        stil = ttk.Style()
        stil.theme_use("clam")
        stil.configure("TProgressbar", background=MAVI, troughcolor=PANEL, borderwidth=0)

        ust = tk.Frame(kok, bg=ZEMIN)
        ust.pack(fill="x", padx=16, pady=(12, 8))
        self.d_sec = self.dugme(ust, "sec", self.sec)
        self.d_cevir = self.dugme(ust, "cevir", self.baslat)
        self.d_kaydet = self.dugme(ust, "kaydet", self.kaydet)
        self.d_ac = self.dugme(ust, "ac", self.ac)
        self.d_dil = self.dugme(ust, "", self.dil_degis)
        self.d_dil.pack_configure(side="right", padx=0)

        alt = tk.Frame(kok, bg=ZEMIN)
        alt.pack(side="bottom", fill="x", padx=16, pady=(6, 12))
        self.cubuk = ttk.Progressbar(alt, mode="indeterminate", length=220)
        self.durum = tk.Label(alt, bg=ZEMIN, fg=YAZI,
                              font=("Segoe UI", 14), anchor="w")
        self.durum.pack(side="left", fill="x", expand=True)

        orta = tk.Frame(kok, bg=ZEMIN)
        orta.pack(fill="both", expand=True, padx=16)
        self.ayar_paneli(orta)
        self.resim_paneli(orta)

        self.ayarlari_yukle()
        self.yazilari_yenile()
        kok.after(100, self.dinle)

    # ---- pencerenin parçaları

    def y(self, adi, /, **bilgi):
        """Seçili dildeki yazıyı verir."""
        return METIN[self.dil][adi].format(**bilgi)

    def yazili(self, parca, ad):
        """Parçayı, dil değişince yazısı yenilenecekler listesine ekler."""
        self.yazilar.append((parca, ad))
        return parca

    def durum_yaz(self, adi, /, **bilgi):
        self.son_durum = (adi, bilgi)
        if adi == "d_bitti":
            bilgi = self.sonuc_bilgisi(**bilgi)
        self.durum.config(text=self.y(adi, **bilgi))

    def sonuc_bilgisi(self, sekil, bayt):
        sekil = f"{sekil:,}"
        boyut = f"{bayt / 1e6:.2f} MB" if bayt >= 1e5 else f"{max(1, round(bayt / 1000))} KB"
        if self.dil == "tr":
            sekil, boyut = sekil.replace(",", "."), boyut.replace(".", ",")
        return {"sekil": sekil, "boyut": boyut}

    def dil_degis(self):
        diller = list(METIN)
        self.dil = diller[(diller.index(self.dil) + 1) % len(diller)]
        self.yazilari_yenile()
        self.ayarlari_sakla()

    def yazilari_yenile(self):
        self.kok.title(f"{self.y('baslik')} {SURUM}")
        for parca, ad in self.yazilar:
            parca.config(text=self.y(ad))
        diller = list(METIN)
        siradaki = diller[(diller.index(self.dil) + 1) % len(diller)]
        self.d_dil.config(text=METIN[siradaki]["dil_adi"])
        self.durum_yaz(self.son_durum[0], **self.son_durum[1])
        self.dugmeler()
        self.ciz_sonra(15)

    def dugme(self, ana, ad, komut, boyut=14):
        d = tk.Button(ana, text=ad, command=komut, font=("Segoe UI", boyut, "bold"), bg=MAVI,
                      fg="white", activebackground="#4b86f5", activeforeground="white",
                      disabledforeground="#8a92a3", relief="flat", bd=0, highlightthickness=0,
                      padx=boyut + 2, pady=boyut // 2)
        d.pack(side="left", padx=(0, 8))
        return self.yazili(d, ad) if ad in METIN["tr"] else d

    def ayar_paneli(self, ana):
        panel = tk.Frame(ana, bg=PANEL, padx=14, pady=8)
        panel.pack(side="left", fill="y", padx=(0, 12))
        self.yazili(tk.Label(panel, bg=PANEL, fg=YAZI, font=("Segoe UI", 14, "bold")),
                    "hazir_ayarlar").pack(anchor="w", pady=(0, 4))
        izgara = tk.Frame(panel, bg=PANEL)
        izgara.pack(fill="x")
        self.hazir_dugmeler = {}
        for i, ad in enumerate(HAZIR_AYARLAR):
            izgara.columnconfigure(i % 2, weight=1, uniform="hazir")
            d = tk.Button(izgara, font=("Segoe UI", 12, "bold"), fg="white", bg=GRI,
                          activebackground="#4b86f5", activeforeground="white", relief="flat",
                          bd=0, highlightthickness=0, pady=6,
                          command=lambda ad=ad: self.ayar_koy(HAZIR_AYARLAR[ad]))
            d.grid(row=i // 2, column=i % 2, sticky="ew", padx=3, pady=3)
            self.hazir_dugmeler[ad] = self.yazili(d, "h_" + ad)

        self.ayar = {}
        for ad in SINIR:
            self.kaydirac(panel, ad)

    def kaydirac(self, ana, ad):
        self.ayar[ad] = tk.IntVar(value=VARSAYILAN[ad])
        self.ayar[ad].trace_add("write", lambda *_: self.hazirlari_boya())
        self.yazili(tk.Label(ana, bg=PANEL, fg=YAZI, font=("Segoe UI", 14, "bold")),
                    "a_" + ad).pack(anchor="w", pady=(8, 0))
        tk.Scale(ana, from_=SINIR[ad][0], to=SINIR[ad][1], orient="horizontal",
                 variable=self.ayar[ad], length=260, width=18, bg=PANEL, fg=YAZI,
                 troughcolor=ZEMIN, activebackground=MAVI, highlightthickness=0, bd=0,
                 font=("Segoe UI", 12)).pack(anchor="w")
        self.yazili(tk.Label(ana, bg=PANEL, fg=SOLUK, font=("Segoe UI", 11)),
                    f"a_{ad}_not").pack(anchor="w")

    def resim_paneli(self, ana):
        sag = tk.Frame(ana, bg=ZEMIN)
        sag.pack(side="left", fill="both", expand=True)
        arac = tk.Frame(sag, bg=ZEMIN)
        arac.pack(fill="x", padx=5, pady=(0, 4))
        self.d_uzak = self.dugme(arac, "−", lambda: self.yakinlastir(1 / 1.5), 13)
        self.d_yakin = self.dugme(arac, "+", lambda: self.yakinlastir(1.5), 13)
        self.d_sigdir = self.dugme(arac, "sigdir", self.sigdir, 12)
        self.d_kutu = self.dugme(arac, "kutu", self.kutu_modu_degis, 12)
        self.d_kutu_sil = self.dugme(arac, "kutu_sil", self.kutulari_sil, 12)

        resimler = tk.Frame(sag, bg=ZEMIN)
        resimler.pack(fill="both", expand=True)
        resimler.rowconfigure(1, weight=1)
        self.tuval = []
        for i, ad in enumerate(("once", "sonra")):
            resimler.columnconfigure(i, weight=1, uniform="resim")
            self.yazili(tk.Label(resimler, bg=ZEMIN, fg=YAZI, font=("Segoe UI", 14, "bold")),
                        ad).grid(row=0, column=i)
            t = tk.Canvas(resimler, bg=PANEL, highlightthickness=0, width=200, height=200)
            t.grid(row=1, column=i, sticky="nsew", padx=5)
            t.bind("<Configure>", lambda _o: self.ciz_sonra(120))
            t.bind("<MouseWheel>", self.tekerlek)
            t.bind("<Button-4>", self.tekerlek)
            t.bind("<Button-5>", self.tekerlek)
            t.bind("<ButtonPress-1>", self.fare_bas)
            t.bind("<B1-Motion>", self.fare_cek)
            t.bind("<ButtonRelease-1>", self.fare_birak)
            self.tuval.append(t)

    def dugmeler(self):
        def ayarla(d, acik):
            d.config(state="normal" if acik else "disabled", bg=MAVI if acik else GRI)
        bos = not self.mesgul
        var = self.resim is not None
        ayarla(self.d_sec, bos)
        ayarla(self.d_cevir, bos and var)
        ayarla(self.d_kaydet, bos and self.svg is not None)
        ayarla(self.d_ac, bos and self.kayitli is not None)
        for d in (self.d_uzak, self.d_yakin, self.d_sigdir):
            ayarla(d, var)
        ayarla(self.d_kutu, var and bos)
        ayarla(self.d_kutu_sil, bool(self.kutular) and bos)
        if self.kutu_modu:
            self.d_kutu.config(bg=SARI, fg="#1b1e27", text=self.y("kutu_acik"))
        else:
            self.d_kutu.config(fg="white", text=self.y("kutu"))
        for t in getattr(self, "tuval", []):
            t.config(cursor="crosshair" if self.kutu_modu and t is self.tuval[0] else "")

    # ---- ayarlar

    def ayar_koy(self, degerler):
        for ad, (en_az, en_cok) in SINIR.items():
            deger = degerler.get(ad, VARSAYILAN[ad])
            if not isinstance(deger, (int, float)):
                deger = VARSAYILAN[ad]
            self.ayar[ad].set(int(min(max(deger, en_az), en_cok)))

    def hazirlari_boya(self):
        """Şu anki ayarlara uyan hazır ayar düğmesini maviye boyar."""
        if len(self.ayar) < len(SINIR):
            return
        simdi = {ad: d.get() for ad, d in self.ayar.items()}
        for ad, d in self.hazir_dugmeler.items():
            d.config(bg=MAVI if HAZIR_AYARLAR[ad] == simdi else GRI)

    def ayarlari_yukle(self):
        veri = {}
        try:
            veri = json.loads(AYAR_DOSYASI.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        if not isinstance(veri, dict):
            veri = {}
        self.ayar_koy(veri)
        if veri:  # 2.0 sürümünde dil seçimi yoktu ve program hep Türkçeydi
            dil = veri.get("dil", "tr")
            self.dil = dil if isinstance(dil, str) and dil in METIN else self.dil
        self.klasor = str(veri.get("klasor", ""))
        self.hazirlari_boya()

    def ayarlari_sakla(self):
        veri = {ad: d.get() for ad, d in self.ayar.items()}
        veri["klasor"], veri["dil"] = self.klasor, self.dil
        try:
            AYAR_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
            AYAR_DOSYASI.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass

    def kapat(self):
        if self.svg is not None and self.kayitli is None and not messagebox.askyesno(
                self.y("kapat_baslik"), self.y("kapat")):
            return
        self.ayarlari_sakla()
        self.kok.destroy()

    # ---- resim açma, çevirme, kaydetme

    def sec(self):
        yol = filedialog.askopenfilename(
            title=self.y("p_sec"),
            initialdir=self.klasor if os.path.isdir(self.klasor) else None,
            filetypes=[(self.y("p_resimler"), "*.png *.jpg *.jpeg *.webp *.bmp"),
                       (self.y("p_hepsi"), "*.*")])
        if yol:
            self.yukle(yol)

    def yukle(self, yol):
        try:
            resim = resim_ac(yol)
        except Exception as hata:
            messagebox.showerror(self.y("acilmadi_baslik"), self.y("acilmadi", hata=hata))
            return
        self.yol, self.resim = Path(yol), resim
        self.klasor = str(self.yol.parent)
        self.sonuc = self.svg = self.hazir = self.kayitli = None
        self.kutular, self.kutu_modu = [], False
        self.gorunumu_sifirla()
        self.durum_yaz("d_hazir", ad=self.yol.name)
        self.dugmeler()
        self.ciz()

    def baslat(self):
        ayar = {ad: d.get() for ad, d in self.ayar.items()}
        self.ayarlari_sakla()
        self.mesgul, self.kutu_modu = True, False
        self.dugmeler()
        self.cubuk.pack(side="right")
        self.cubuk.start(15)
        threading.Thread(target=self.calis, args=(self.resim, ayar, list(self.kutular)),
                         daemon=True).start()

    def calis(self, resim, ayar, kutular):
        """Ağır iş burada, pencere donmasın diye ayrı yürür."""
        def bildir(yazi):
            self.kuyruk.put(("durum", yazi))
        try:
            if self.hazir is None or self.hazir_kenar != ayar["kenar"]:
                bildir("d_hazirlik")
                self.hazir = hazirla(resim, ayar["kenar"], bildir)
                self.hazir_kenar = ayar["kenar"]
            self.kuyruk.put(("bitti", cevir(resim.size, self.hazir, ayar, kutular, bildir)))
        except Exception:
            self.kuyruk.put(("hata", traceback.format_exc()))

    def dinle(self):
        try:
            while True:
                tur, veri = self.kuyruk.get_nowait()
                if tur == "durum":
                    self.durum_yaz(veri)
                    continue
                self.mesgul = False
                self.cubuk.stop()
                self.cubuk.pack_forget()
                if tur == "bitti":
                    self.svg, self.sonuc, sekil = veri
                    self.kayitli = None
                    self.durum_yaz("d_bitti", sekil=sekil, bayt=len(self.svg.encode("utf-8")))
                    self.ciz()
                else:
                    self.durum_yaz("d_hata")
                    messagebox.showerror(self.y("hata"), veri[-1500:])
                self.dugmeler()
        except queue.Empty:
            pass
        self.kok.after(100, self.dinle)

    def kaydet(self):
        hedef = filedialog.asksaveasfilename(
            title=self.y("p_kaydet"), defaultextension=".svg",
            initialdir=self.yol.parent, initialfile=self.yol.stem + self.y("ek") + ".svg",
            filetypes=[(self.y("p_svg"), "*.svg")])
        if not hedef:
            return
        try:
            Path(hedef).write_text(self.svg, encoding="utf-8")
        except OSError as hata:
            messagebox.showerror(self.y("kaydedilemedi"), str(hata))
            return
        self.kayitli = hedef
        self.durum_yaz("d_kaydedildi", yol=hedef)
        self.dugmeler()

    def ac(self):
        try:
            os.startfile(self.kayitli)
        except (OSError, AttributeError) as hata:
            messagebox.showerror(self.y("dosya_acilmadi"), str(hata))

    # ---- koruma kutuları

    def kutu_modu_degis(self):
        self.kutu_modu = not self.kutu_modu
        if self.kutu_modu:
            self.durum_yaz("d_kutu_modu")
        self.dugmeler()

    def kutulari_sil(self):
        self.kutular = []
        self.durum_yaz("d_kutu_silindi")
        self.dugmeler()
        self.ciz()

    # ---- yakınlaştırma ve çizim

    def gorunumu_sifirla(self):
        self.buyutec, self.mx, self.my = 1.0, 0.5, 0.5

    def sigdir(self):
        self.gorunumu_sifirla()
        self.ciz()

    def olcek(self, t):
        """Resmin ekrandaki tam boyu (o anki yakınlaştırma ile)."""
        oran = min(t.winfo_width() / self.resim.width, t.winfo_height() / self.resim.height)
        return (max(1.0, self.resim.width * oran * self.buyutec),
                max(1.0, self.resim.height * oran * self.buyutec))

    def ekrandan(self, t, x, y):
        en, boy = self.olcek(t)
        return (self.mx + (x - t.winfo_width() / 2) / en,
                self.my + (y - t.winfo_height() / 2) / boy)

    def ekrana(self, t, u, v):
        en, boy = self.olcek(t)
        return ((u - self.mx) * en + t.winfo_width() / 2,
                (v - self.my) * boy + t.winfo_height() / 2)

    def ortala(self):
        """Resmin pencerenin dışına kaçmasını önler."""
        t = self.tuval[0]
        en, boy = self.olcek(t)
        for ad, tam, pencere in (("mx", en, t.winfo_width()), ("my", boy, t.winfo_height())):
            yari = pencere / tam / 2
            deger = 0.5 if yari >= 0.5 else min(max(getattr(self, ad), yari), 1 - yari)
            setattr(self, ad, deger)

    def yakinlastir(self, kat, t=None, x=None, y=None):
        if self.resim is None:
            return
        t = t or self.tuval[0]
        x = t.winfo_width() / 2 if x is None else x
        y = t.winfo_height() / 2 if y is None else y
        u, v = self.ekrandan(t, x, y)
        self.buyutec = min(max(self.buyutec * kat, 1.0), 16.0)
        en, boy = self.olcek(t)
        self.mx = u - (x - t.winfo_width() / 2) / en
        self.my = v - (y - t.winfo_height() / 2) / boy
        self.ciz_sonra(15)

    def tekerlek(self, olay):
        yukari = olay.num == 4 or getattr(olay, "delta", 0) > 0
        self.yakinlastir(1.25 if yukari else 0.8, olay.widget, olay.x, olay.y)

    def fare_bas(self, olay):
        if self.resim is None:
            return
        t = olay.widget
        if self.kutu_modu and t is self.tuval[0]:
            u, v = self.ekrandan(t, olay.x, olay.y)
            self.surukle = ("kutu", u, v)
        else:
            self.surukle = ("gez", olay.x, olay.y, self.mx, self.my)

    def fare_cek(self, olay):
        if not self.surukle or self.resim is None:
            return
        t = olay.widget
        if self.surukle[0] == "kutu":
            u, v = self.ekrandan(t, olay.x, olay.y)
            _, u0, v0 = self.surukle
            sinirla = lambda d: min(max(d, 0.0), 1.0)
            self.yeni_kutu = (sinirla(min(u, u0)), sinirla(min(v, v0)),
                              sinirla(max(u, u0)), sinirla(max(v, v0)))
            t.delete("kutu")
            self.kutulari_ciz(t)
        else:
            _, x0, y0, mx, my = self.surukle
            en, boy = self.olcek(t)
            self.mx, self.my = mx - (olay.x - x0) / en, my - (olay.y - y0) / boy
            self.ciz_sonra(15)

    def fare_birak(self, _olay):
        kutu, self.yeni_kutu, self.surukle = self.yeni_kutu, None, None
        if kutu is None:
            return
        if kutu[2] - kutu[0] > 0.01 and kutu[3] - kutu[1] > 0.01:
            self.kutular.append(kutu)
            self.kutu_modu = False
            self.durum_yaz("d_kutu_eklendi")
        self.dugmeler()
        self.ciz()

    def kutulari_ciz(self, t):
        for u0, v0, u1, v1 in self.kutular + ([self.yeni_kutu] if self.yeni_kutu else []):
            t.create_rectangle(*self.ekrana(t, u0, v0), *self.ekrana(t, u1, v1),
                               outline=SARI, width=3, tags="kutu")

    def ciz_sonra(self, sure):
        if self.cizim_isi is None:
            self.cizim_isi = self.kok.after(sure, self.ciz)

    def ciz(self):
        if self.cizim_isi is not None:
            self.kok.after_cancel(self.cizim_isi)
            self.cizim_isi = None
        self.fotolar = []
        if self.resim is not None:
            self.ortala()
        bos_yazi = (self.y("bos_once"), self.y("bos_sonra"))
        for t, im, yazi in zip(self.tuval, (self.resim, self.sonuc), bos_yazi):
            en, boy = t.winfo_width(), t.winfo_height()
            t.delete("all")
            if im is None:
                t.create_text(en // 2, boy // 2, text=yazi, fill=SOLUK, font=("Segoe UI", 14))
                continue
            # Sadece ekranda görünen parça işlenir, böylece yakınken de hızlı kalır
            u0, v0 = (max(0.0, d) for d in self.ekrandan(t, 0, 0))
            u1, v1 = (min(1.0, d) for d in self.ekrandan(t, en, boy))
            x0, y0 = self.ekrana(t, u0, v0)
            x1, y1 = self.ekrana(t, u1, v1)
            boyut = (max(1, round(x1 - x0)), max(1, round(y1 - y0)))
            parca = im.resize(boyut, Image.BILINEAR, reducing_gap=2.0,
                              box=(u0 * im.width, v0 * im.height, u1 * im.width, v1 * im.height))
            foto = ImageTk.PhotoImage(parca)
            self.fotolar.append(foto)
            t.create_image(round(x0), round(y0), image=foto, anchor="nw")
        if self.resim is not None:
            self.kutulari_ciz(self.tuval[0])


def main():
    try:  # Windows'ta yazılar bulanık olmasın
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    kok = tk.Tk()
    program = Program(kok)
    if len(sys.argv) > 1:
        kok.after(200, lambda: program.yukle(sys.argv[1]))
    kok.mainloop()


if __name__ == "__main__":
    main()
