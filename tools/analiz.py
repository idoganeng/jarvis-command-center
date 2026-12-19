import os
from .finans_ve_zaman import ekran_suresi_yukle, harcamalari_yukle

RAPOR_KLASORU = os.path.join(os.path.dirname(os.path.dirname(__file__)), "raporlar")
_grafik_goster_cb = None


def analiz_grafik_bagla(callback) -> None:
    global _grafik_goster_cb
    _grafik_goster_cb = callback


def _grafik_stili_uygula(fig, axes) -> None:
    fig.patch.set_facecolor("#0B0719")
    for ax in axes:
        ax.set_facecolor("#130C2B")
        ax.tick_params(colors="#CBD5E1", labelsize=9)
        ax.xaxis.label.set_color("#94A3B8")
        ax.yaxis.label.set_color("#94A3B8")
        ax.title.set_color("#38BDF8")
        for kenar in ax.spines.values():
            kenar.set_color("#2E1C59")
        ax.grid(True, linestyle="--", alpha=0.2, color="#7C3AED")


def ekran_suresi_analiz(gun_sayisi: int = 7, grafik_olustur: bool = False) -> str:
    """
    Son N günlük ekran süresi verilerini Pandas ve NumPy ile analiz eder,
    trend ve uygulama dağılımını çıkarır. İstenirse temalı grafik penceresi açar.
    """
    veri = ekran_suresi_yukle()
    if not veri:
        return "Analiz edilecek ekran süresi verisi henüz bulunmuyor."

    import numpy as np
    import pandas as pd

    df = pd.DataFrame.from_dict(veri, orient="index").fillna(0.0)
    df.index = pd.to_datetime(df.index, errors="coerce")
    df = df[df.index.notna()].sort_index()

    if df.empty:
        return "Geçerli tarihli ekran süresi kaydı bulunamadı."

    gun_sayisi = max(1, int(gun_sayisi))
    df_son = df.tail(gun_sayisi) / 60.0

    gunluk_dk = df_son.sum(axis=1)
    toplam_dk = float(gunluk_dk.sum())
    ort_dk = float(np.mean(gunluk_dk.values))
    en_yogun_gun = gunluk_dk.idxmax().strftime("%d.%m.%Y")
    en_yogun_dk = float(gunluk_dk.max())

    uyg_toplam = df_son.sum(axis=0)
    uyg_toplam = uyg_toplam[uyg_toplam > 0].sort_values(ascending=False)
    ilk_bes = uyg_toplam.head(5)

    satirlar = [
        f"Son {len(df_son)} Günlük Ekran Süresi Analizi:",
        f"- Toplam süre: {toplam_dk / 60:.1f} saat ({toplam_dk:.0f} dk)",
        f"- Günlük ortalama: {ort_dk / 60:.1f} saat ({ort_dk:.0f} dk)",
        f"- En yoğun gün: {en_yogun_gun} ({en_yogun_dk / 60:.1f} saat)",
    ]

    if len(gunluk_dk) >= 2:
        son_gun_dk = float(gunluk_dk.iloc[-1])
        fark_yuzde = ((son_gun_dk - ort_dk) / ort_dk * 100) if ort_dk > 0 else 0.0
        yon = "artış" if fark_yuzde >= 0 else "düşüş"
        satirlar.append(
            f"- Son gün ({gunluk_dk.index[-1].strftime('%d.%m')}): ortalamaya göre %{abs(fark_yuzde):.1f} {yon}"
        )

    satirlar.append("- En çok kullanılan uygulamalar:")
    for ad, dk in ilk_bes.items():
        pay = (dk / toplam_dk * 100) if toplam_dk > 0 else 0.0
        satirlar.append(f"  • {ad}: {dk:.0f} dk (%{pay:.1f})")

    if grafik_olustur:
        if _grafik_goster_cb is not None:
            _grafik_goster_cb("ekran", gun_sayisi)
            satirlar.append("\nGrafik Jarvis analiz penceresinde açıldı.")
        else:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            os.makedirs(RAPOR_KLASORU, exist_ok=True)
            grafik_yolu = os.path.join(RAPOR_KLASORU, "ekran_analiz.png")

            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), dpi=130)
            _grafik_stili_uygula(fig, [ax1, ax2])

            tarih_etiketleri = [t.strftime("%d.%m") for t in gunluk_dk.index]
            ax1.bar(tarih_etiketleri, gunluk_dk.values / 60.0, color="#00E5FF", alpha=0.85, width=0.55)
            ax1.axhline(ort_dk / 60.0, color="#FACC15", linestyle="--", linewidth=1.5, label=f"Ort: {ort_dk/60:.1f} sa")
            ax1.set_title(f"Günlük Ekran Süresi (Son {len(df_son)} Gün)")
            ax1.set_ylabel("Saat")
            ax1.legend(facecolor="#130C2B", edgecolor="#2E1C59", labelcolor="#E2E8F0")

            top_apps = uyg_toplam.head(6).iloc[::-1]
            ax2.barh(top_apps.index, top_apps.values, color="#8B5CF6", alpha=0.9)
            ax2.set_title("En Çok Kullanılan Uygulamalar (dk)")
            ax2.set_xlabel("Dakika")

            fig.tight_layout(pad=2.0)
            fig.savefig(grafik_yolu, facecolor=fig.get_facecolor())
            plt.close(fig)

            try:
                os.startfile(grafik_yolu)
            except Exception:
                pass
            satirlar.append(f"\nGrafik oluşturuldu ve açıldı: {grafik_yolu}")

    return "\n".join(satirlar)


def harcama_analiz(gun_sayisi: int = 30, grafik_olustur: bool = False) -> str:
    """
    Harcama kayıtlarını Pandas ve NumPy ile analiz eder, kategori bazlı dağılım çıkarır.
    İstenirse temalı grafik penceresi açar.
    """
    kayitlar = harcamalari_yukle()
    if not kayitlar:
        return "Analiz edilecek harcama kaydı henüz bulunmuyor."

    import numpy as np
    import pandas as pd

    df = pd.DataFrame(kayitlar)
    tutar_kol = next((k for k in ("tutar", "miktar", "fiyat", "amount") if k in df.columns), None)
    if not tutar_kol:
        return "Harcama kayıtlarında tutar alanı bulunamadı."

    df[tutar_kol] = pd.to_numeric(df[tutar_kol], errors="coerce").fillna(0.0)
    tarih_kol = next((k for k in ("tarih", "date", "zaman") if k in df.columns), None)
    if tarih_kol:
        df["_tarih"] = pd.to_datetime(df[tarih_kol], errors="coerce", dayfirst=True)
        gecerli = df[df["_tarih"].notna()]
        if not gecerli.empty:
            sinir = pd.Timestamp.now() - pd.Timedelta(days=max(1, int(gun_sayisi)))
            df = gecerli[gecerli["_tarih"] >= sinir]

    if df.empty:
        return f"Son {gun_sayisi} gün içinde harcama kaydı bulunamadı."

    tutarlar = df[tutar_kol].values
    toplam = float(np.sum(tutarlar))
    ortalama = float(np.mean(tutarlar))
    medyan = float(np.median(tutarlar))

    satirlar = [
        f"Son {gun_sayisi} Günlük Harcama Analizi ({len(df)} işlem):",
        f"- Toplam harcama: {toplam:,.2f} TL",
        f"- İşlem ortalaması: {ortalama:,.2f} TL (Medyan: {medyan:,.2f} TL)",
    ]

    kat_kol = next((k for k in ("kategori", "tur", "category") if k in df.columns), None)
    kat_ozet = None
    if kat_kol:
        kat_ozet = df.groupby(kat_kol)[tutar_kol].sum().sort_values(ascending=False)
        satirlar.append("- Kategori dağılımı:")
        for kat, val in kat_ozet.head(6).items():
            pay = (val / toplam * 100) if toplam > 0 else 0.0
            satirlar.append(f"  • {kat}: {val:,.2f} TL (%{pay:.1f})")

    if grafik_olustur and kat_ozet is not None and not kat_ozet.empty:
        if _grafik_goster_cb is not None:
            _grafik_goster_cb("harcama", gun_sayisi)
            satirlar.append("\nGrafik Jarvis analiz penceresinde açıldı.")
        else:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            os.makedirs(RAPOR_KLASORU, exist_ok=True)
            grafik_yolu = os.path.join(RAPOR_KLASORU, "harcama_analiz.png")

            fig, ax = plt.subplots(figsize=(8, 5), dpi=130)
            _grafik_stili_uygula(fig, [ax])

            top_kat = kat_ozet.head(8).iloc[::-1]
            ax.barh(top_kat.index.astype(str), top_kat.values, color="#10B981", alpha=0.9)
            ax.set_title(f"Kategoriye Göre Harcamalar (Son {gun_sayisi} Gün)")
            ax.set_xlabel("TL")

            fig.tight_layout(pad=2.0)
            fig.savefig(grafik_yolu, facecolor=fig.get_facecolor())
            plt.close(fig)

            try:
                os.startfile(grafik_yolu)
            except Exception:
                pass
            satirlar.append(f"\nGrafik oluşturuldu ve açıldı: {grafik_yolu}")

    return "\n".join(satirlar)