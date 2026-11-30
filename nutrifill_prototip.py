"""
NutriFill – Bütçe-Besin Motoru prototipi (v0.1)

Bu prototip üç şeyi gösterir:
  1) Fiş satırını kanonik yemeğe eşleştirme (kısaltma sözlüğü + bulanık eşleştirme)
  2) Tarif şablonu + Monte Carlo ile belirsizlik aralıklı besin tahmini
  3) Fiyat güncelliğini de hesaba katan, risk farkında öneri sıralaması

UYARI: BESIN tablosundaki değerler 100 g başına YAKLAŞIK genel değerlerdir.
TürKomp (turkomp.tarimorman.gov.tr) değerleriyle değiştirilmelidir.
Tarif şablonlarındaki gram aralıkları da temsilîdir; diyetisyenle gözden geçirilecektir.
Bilinen sınırlılık: bileşen gramajları birbirinden bağımsız çekiliyor; gerçekte
büyük porsiyonda tüm bileşenler birlikte artar (ileride korelasyon eklenecek).
"""
from difflib import SequenceMatcher

import numpy as np

rng = np.random.default_rng(42)
N = 10_000  # simülasyon sayısı

# 100 g başına (kcal, protein g) – YAKLAŞIK, TürKomp ile değiştirilecek
BESIN = {
    "pirinc_pilav_pismis": (130, 2.7),
    "tavuk_eti_pismis": (165, 31.0),
    "nohut_haslanmis": (164, 8.9),
    "tereyagi": (717, 0.9),
    "aycicek_yagi": (884, 0.0),
    "kirmizi_mercimek_pismis": (116, 9.0),
    "sogan": (40, 1.1),
    "beyaz_ekmek": (265, 9.0),
    "dana_doner_pismis": (250, 20.0),
    "lavas": (275, 9.0),
    "domates": (18, 0.9),
    "marul": (15, 1.4),
    "lahmacun_hamuru": (270, 9.0),
    "dana_kiyma_pismis": (250, 26.0),
    "patates_kizartmasi": (312, 3.4),
    "mayonez": (680, 1.0),
}

# Tarif şablonu: bileşen -> (en az, en olası, en çok) gram
SABLON = {
    "Tavuk pilav": {
        "pirinc_pilav_pismis": (180, 220, 280),
        "tavuk_eti_pismis": (50, 80, 120),
        "nohut_haslanmis": (0, 20, 40),
        "tereyagi": (8, 12, 20),
    },
    "Mercimek çorbası": {  # yanında ekmekle
        "kirmizi_mercimek_pismis": (60, 80, 110),
        "sogan": (10, 15, 25),
        "aycicek_yagi": (5, 8, 12),
        "beyaz_ekmek": (50, 75, 100),
    },
    "Et döner dürüm": {
        "dana_doner_pismis": (80, 110, 150),
        "lavas": (70, 90, 110),
        "domates": (10, 20, 30),
        "marul": (5, 10, 20),
    },
    "Lahmacun": {
        "lahmacun_hamuru": (70, 90, 110),
        "dana_kiyma_pismis": (25, 40, 55),
        "domates": (20, 30, 45),
    },
    "Hamburger menü": {
        "dana_kiyma_pismis": (90, 110, 140),
        "beyaz_ekmek": (60, 75, 90),
        "patates_kizartmasi": (100, 130, 180),
        "mayonez": (10, 20, 30),
    },
}

# Menü: yemek -> (son görülen fiyat TL, kaç gün önce görüldü) – temsilî
MENU = {
    "Tavuk pilav": (150, 30),
    "Mercimek çorbası": (90, 10),
    "Et döner dürüm": (190, 60),
    "Lahmacun": (110, 45),
    "Hamburger menü": (180, 20),
}

# ---------------------------------------------------------------- 1) Eşleştirme
KISALTMA = {
    "tvk": "tavuk", "plv": "pilav", "mrcmk": "mercimek", "crb": "corbasi",
    "dnr": "doner", "drm": "durum", "lhmcn": "lahmacun", "hmbrgr": "hamburger",
    "mn": "menu",
}
TR = str.maketrans("İIıÇçĞğÖöŞşÜü", "iiiccggoossuu")


def normalize(metin: str) -> str:
    kelimeler = metin.translate(TR).lower().split()
    return " ".join(KISALTMA.get(k, k) for k in kelimeler)


def eslestir(fis_satiri: str, esik: float = 0.6):
    aday = normalize(fis_satiri)
    skorlar = {y: SequenceMatcher(None, aday, normalize(y)).ratio() for y in SABLON}
    en_iyi = max(skorlar, key=skorlar.get)
    if skorlar[en_iyi] < esik:
        return None, skorlar[en_iyi]  # kullanıcıya teyit ettirilecek
    return en_iyi, skorlar[en_iyi]


# ------------------------------------------------- 2) Monte Carlo besin tahmini
def besin_dagilimi(yemek: str):
    kcal, protein = np.zeros(N), np.zeros(N)
    for bilesen, (a, m, b) in SABLON[yemek].items():
        gram = rng.triangular(a, m, b, N)
        k100, p100 = BESIN[bilesen]
        kcal += gram * k100 / 100
        protein += gram * p100 / 100
    return kcal, protein


# --------------------------------------------- 3) Fiyat güncelliği belirsizliği
def fiyat_dagilimi(son_fiyat: float, gun: int):
    # Aylık artış 0–%4 arası, en olası ~%2 (yıllık gıda enflasyonu ~%27,7 varsayımı).
    # Alt sınır 0: mekân fiyatı hiç değiştirmemiş olabilir.
    aylik = rng.triangular(0.0, 0.02, 0.04, N)
    return son_fiyat * (1 + aylik) ** (gun / 30)


def aralik(x):
    p10, p50, p90 = np.percentile(x, [10, 50, 90])
    return f"{p50:6.0f} ({p10:.0f}–{p90:.0f})"


if __name__ == "__main__":
    print("1) Fiş satırı eşleştirme")
    for satir in ["TVK PLV", "MRCMK CRB", "ET DNR DRM", "LHMCN", "HMBRGR MN", "KUNEFE"]:
        yemek, skor = eslestir(satir)
        sonuc = yemek if yemek else "eşleşme yok → kullanıcı teyidi"
        print(f"   {satir:12s} → {sonuc}  (benzerlik {skor:.2f})")

    BUTCE, PROTEIN_HEDEF = 200, 25
    print(f"\n2–3) Kullanıcı: bütçe {BUTCE} TL, protein hedefi ≥{PROTEIN_HEDEF} g")
    print(f"{'Yemek':18s}{'kcal (P10–P90)':>20s}{'protein g':>18s}{'fiyat TL':>18s}"
          f"{'ort.prot/TL':>13s}{'P(bütçe&hedef)':>16s}")
    sonuclar = []
    for yemek, (fiyat, gun) in MENU.items():
        kcal, prot = besin_dagilimi(yemek)
        f = fiyat_dagilimi(fiyat, gun)
        naif = prot.mean() / f.mean()
        olasilik = np.mean((f <= BUTCE) & (prot >= PROTEIN_HEDEF))
        sonuclar.append((yemek, naif, olasilik))
        print(f"{yemek:18s}{aralik(kcal):>20s}{aralik(prot):>18s}{aralik(f):>18s}"
              f"{naif:13.3f}{olasilik:16.2f}")

    print("\nNaif sıralama (ortalama protein/TL):",
          " > ".join(y for y, n, _ in sorted(sonuclar, key=lambda r: -r[1])))
    print("Risk farkında sıralama (bütçe ve hedefi birlikte tutturma olasılığı):",
          " > ".join(y for y, _, o in sorted(sonuclar, key=lambda r: -r[2])))
