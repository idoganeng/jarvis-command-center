import json
import os

SISTEM_TALIMATI = (
    "Senin adın Jarvis. Tony Stark'ın Command Center yapay zeka asistanısın. "
    "Türkçe konuş. Yanıtların sesli de okunabileceği için kısa, net ve teknolojik olsun; "
    "yıldız veya kare gibi Markdown işaretleri kullanma. "
    "Gerektiğinde elindeki araçları kullanarak kullanıcının istediği işlemleri yap."
)

UYANDIRMA_KELIMELERI = ("jarvis", "jarviz", "carvis", "yarvis", "cervis")
AKTIF_KALMA_SURESI = 15
MAX_DOSYA_ADET = 10
MAX_DOSYA_MB = 10
FONT_ANA = "Segoe UI"

TEMALAR = {
    "Lavanta Moru": {
        "BG_ANA": "#05020C",
        "BG_KART": "#0D071D",
        "BG_IC": "#160F2E",
        "BG_HOVER": "#281A57",
        "CYAN": "#CC94FF",
        "CYAN_PARLAK": "#E2C2FF",
        "CYAN_KOYU": "#422A85",
        "MAVI": "#7C3AED",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#F472B6",
        "YAZI": "#F5F3FF",
        "YAZI_SOLUK": "#9E92C2",
    },
    "Stark Mavi": {
        "BG_ANA": "#030712",
        "BG_KART": "#081021",
        "BG_IC": "#0F1B36",
        "BG_HOVER": "#1A2E59",
        "CYAN": "#38BDF8",
        "CYAN_PARLAK": "#BAE6FD",
        "CYAN_KOYU": "#1E4976",
        "MAVI": "#0284C7",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#60A5FA",
        "YAZI": "#F0F9FF",
        "YAZI_SOLUK": "#8AA4C8",
    },
    "Zümrüt Siber": {
        "BG_ANA": "#020A07",
        "BG_KART": "#071711",
        "BG_IC": "#0D261D",
        "BG_HOVER": "#163F30",
        "CYAN": "#34D399",
        "CYAN_PARLAK": "#A7F3D0",
        "CYAN_KOYU": "#185C43",
        "MAVI": "#059669",
        "YESIL": "#4ADE80",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#2DD4BF",
        "YAZI": "#ECFDF5",
        "YAZI_SOLUK": "#82B3A0",
    },
    "Kızıl Reaktör": {
        "BG_ANA": "#0B0306",
        "BG_KART": "#17070D",
        "BG_IC": "#260D17",
        "BG_HOVER": "#421627",
        "CYAN": "#FB7185",
        "CYAN_PARLAK": "#FECDD3",
        "CYAN_KOYU": "#6E1D34",
        "MAVI": "#E11D48",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#FF4D4D",
        "AMBER": "#F59E0B",
        "YAZI": "#FFF1F2",
        "YAZI_SOLUK": "#C28B99",
    },
    "Altın İmparator": {
        "BG_ANA": "#0A0803",
        "BG_KART": "#141006",
        "BG_IC": "#211A0B",
        "BG_HOVER": "#382C13",
        "CYAN": "#FBBF24",
        "CYAN_PARLAK": "#FDE68A",
        "CYAN_KOYU": "#6E5214",
        "MAVI": "#D97706",
        "YESIL": "#34D399",
        "SARI": "#FACC15",
        "KIRMIZI": "#EF4444",
        "AMBER": "#F59E0B",
        "YAZI": "#FFFBEB",
        "YAZI_SOLUK": "#BFA878",
    },
    "Siber Pembe": {
        "BG_ANA": "#0C030B",
        "BG_KART": "#170716",
        "BG_IC": "#270C25",
        "BG_HOVER": "#42153E",
        "CYAN": "#F472B6",
        "CYAN_PARLAK": "#FBCFE8",
        "CYAN_KOYU": "#701A68",
        "MAVI": "#DB2777",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#C084FC",
        "YAZI": "#FDF2F8",
        "YAZI_SOLUK": "#C48BB8",
    },
    "Buzul Kristal": {
        "BG_ANA": "#040A0E",
        "BG_KART": "#09151C",
        "BG_IC": "#10232E",
        "BG_HOVER": "#1A394A",
        "CYAN": "#22D3EE",
        "CYAN_PARLAK": "#A5F3FC",
        "CYAN_KOYU": "#16596B",
        "MAVI": "#0891B2",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#7DD3FC",
        "YAZI": "#ECFEFF",
        "YAZI_SOLUK": "#82B2BD",
    },
    "Gece Turuncusu": {
        "BG_ANA": "#0C0603",
        "BG_KART": "#170C06",
        "BG_IC": "#26140A",
        "BG_HOVER": "#402212",
        "CYAN": "#FB923C",
        "CYAN_PARLAK": "#FED7AA",
        "CYAN_KOYU": "#753614",
        "MAVI": "#EA580C",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#FBBF24",
        "YAZI": "#FFF7ED",
        "YAZI_SOLUK": "#C2997E",
    },
    "Elektrik İndigo": {
        "BG_ANA": "#040512",
        "BG_KART": "#0A0C24",
        "BG_IC": "#12163D",
        "BG_HOVER": "#1E2563",
        "CYAN": "#818CF8",
        "CYAN_PARLAK": "#C7D2FE",
        "CYAN_KOYU": "#313A8A",
        "MAVI": "#4F46E5",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#A78BFA",
        "YAZI": "#EEF2FF",
        "YAZI_SOLUK": "#8D95C7",
    },
    "Neon Limon": {
        "BG_ANA": "#060A03",
        "BG_KART": "#0D1407",
        "BG_IC": "#17240C",
        "BG_HOVER": "#283D15",
        "CYAN": "#A3E635",
        "CYAN_PARLAK": "#D9F99D",
        "CYAN_KOYU": "#426619",
        "MAVI": "#65A30D",
        "YESIL": "#4ADE80",
        "SARI": "#FACC15",
        "KIRMIZI": "#EF4444",
        "AMBER": "#BEF264",
        "YAZI": "#F7FEE7",
        "YAZI_SOLUK": "#9CB87B",
    },
    "Okyanus Derinliği": {
        "BG_ANA": "#020A0B",
        "BG_KART": "#061517",
        "BG_IC": "#0B2426",
        "BG_HOVER": "#133C40",
        "CYAN": "#2DD4BF",
        "CYAN_PARLAK": "#99F6E4",
        "CYAN_KOYU": "#145E56",
        "MAVI": "#0D9488",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#38BDF8",
        "YAZI": "#F0FDFA",
        "YAZI_SOLUK": "#7FB5AE",
    },
    "Karbon Gümüş": {
        "BG_ANA": "#070709",
        "BG_KART": "#111114",
        "BG_IC": "#1B1B20",
        "BG_HOVER": "#2A2A32",
        "CYAN": "#D4D4D8",
        "CYAN_PARLAK": "#FAFAFA",
        "CYAN_KOYU": "#45454F",
        "MAVI": "#52525B",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#A1A1AA",
        "YAZI": "#FAFAFA",
        "YAZI_SOLUK": "#9CA3AF",
    },
    "Vampir Yakut": {
        "BG_ANA": "#0D0204",
        "BG_KART": "#1A0509",
        "BG_IC": "#2B0910",
        "BG_HOVER": "#470F1B",
        "CYAN": "#F87171",
        "CYAN_PARLAK": "#FECACA",
        "CYAN_KOYU": "#7A1C24",
        "MAVI": "#DC2626",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#FF3B3B",
        "AMBER": "#FB923C",
        "YAZI": "#FEF2F2",
        "YAZI_SOLUK": "#C28A8E",
    },
    "Kuzey Işıkları": {
        "BG_ANA": "#040812",
        "BG_KART": "#081121",
        "BG_IC": "#0E1D33",
        "BG_HOVER": "#17304F",
        "CYAN": "#5EEAD4",
        "CYAN_PARLAK": "#CCFBF1",
        "CYAN_KOYU": "#1D5E63",
        "MAVI": "#0EA5E9",
        "YESIL": "#4ADE80",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#C084FC",
        "YAZI": "#F0FDFA",
        "YAZI_SOLUK": "#88B5BC",
    },
    "Gün Batımı": {
        "BG_ANA": "#0D050A",
        "BG_KART": "#180A12",
        "BG_IC": "#29111E",
        "BG_HOVER": "#421B30",
        "CYAN": "#FDA4AF",
        "CYAN_PARLAK": "#FFE4E6",
        "CYAN_KOYU": "#752A44",
        "MAVI": "#F43F5E",
        "YESIL": "#34D399",
        "SARI": "#FBBF24",
        "KIRMIZI": "#EF4444",
        "AMBER": "#FDBA74",
        "YAZI": "#FFF1F2",
        "YAZI_SOLUK": "#C28FA0",
    },
}


def _aktif_tema_yukle() -> str:
    if os.path.exists("ayarlar.json"):
        try:
            with open("ayarlar.json", "r", encoding="utf-8") as f:
                ad = json.load(f).get("tema", "Lavanta Moru")
                if ad in TEMALAR:
                    return ad
        except Exception:
            pass
    return "Lavanta Moru"


AKTIF_TEMA = _aktif_tema_yukle()
_P = TEMALAR[AKTIF_TEMA]

BG_ANA = _P["BG_ANA"]
BG_KART = _P["BG_KART"]
BG_IC = _P["BG_IC"]
BG_HOVER = _P["BG_HOVER"]
CYAN = _P["CYAN"]
CYAN_PARLAK = _P["CYAN_PARLAK"]
CYAN_KOYU = _P["CYAN_KOYU"]
MAVI = _P["MAVI"]
YESIL = _P["YESIL"]
SARI = _P["SARI"]
KIRMIZI = _P["KIRMIZI"]
AMBER = _P["AMBER"]
YAZI = _P["YAZI"]
YAZI_SOLUK = _P["YAZI_SOLUK"]


def renk_karistir(renk1: str, renk2: str, oran: float) -> str:
    """İki hex rengi 0.0 - 1.0 oranında yumuşakça harmanlar."""
    t = max(0.0, min(1.0, float(oran)))
    r1, g1, b1 = int(renk1[1:3], 16), int(renk1[3:5], 16), int(renk1[5:7], 16)
    r2, g2, b2 = int(renk2[1:3], 16), int(renk2[3:5], 16), int(renk2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"