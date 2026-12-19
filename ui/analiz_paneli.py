import os
import customtkinter as ctk

from tools.analiz import RAPOR_KLASORU
from tools.finans_ve_zaman import ekran_suresi_yukle, harcamalari_yukle
from .tema import (
    BG_ANA,
    BG_HOVER,
    BG_IC,
    BG_KART,
    CYAN,
    CYAN_KOYU,
    FONT_ANA,
    MAVI,
    SARI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
)


class AnalizPaneliMixin:
    def _analiz_penceresi_ac(self, tur: str = "ekran", gun_sayisi: int = 7) -> None:
        if getattr(self, "analiz_penceresi", None) is not None:
            try:
                if self.analiz_penceresi.winfo_exists():
                    self.analiz_penceresi.destroy()
            except Exception:
                pass

        pencere = ctk.CTkToplevel(self)
        self.analiz_penceresi = pencere
        baslik = "EKRAN SÜRESİ ANALİZİ" if tur == "ekran" else "HARCAMA ANALİZİ"
        pencere.title(f"J.A.R.V.I.S // {baslik}")
        pencere.geometry("980x540")
        pencere.minsize(780, 440)
        pencere.configure(fg_color=BG_ANA)
        pencere.after(50, lambda: pencere.lift())

        ust = ctk.CTkFrame(
            pencere,
            fg_color=BG_KART,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=14,
            height=52,
        )
        ust.pack(fill="x", padx=14, pady=(14, 8))
        ust.pack_propagate(False)

        ctk.CTkLabel(
            ust,
            text=f"✦  {baslik}  (Son {gun_sayisi} Gün)",
            font=ctk.CTkFont(family=FONT_ANA, size=14, weight="bold"),
            text_color=CYAN,
        ).pack(side="left", padx=16)

        durum_etiket = ctk.CTkLabel(
            ust,
            text="",
            font=ctk.CTkFont(family=FONT_ANA, size=11),
            text_color=YESIL,
        )
        durum_etiket.pack(side="right", padx=(0, 12))

        grafik_kutu = ctk.CTkFrame(
            pencere,
            fg_color=BG_KART,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=16,
        )
        grafik_kutu.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        fig = self._analiz_figuru_olustur(tur, gun_sayisi)
        if fig is None:
            ctk.CTkLabel(
                grafik_kutu,
                text="Grafik oluşturmak için yeterli veri bulunamadı.",
                font=ctk.CTkFont(family=FONT_ANA, size=13),
                text_color=YAZI_SOLUK,
            ).pack(expand=True)
            return

        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        canvas = FigureCanvasTkAgg(fig, master=grafik_kutu)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        def _png_kaydet() -> None:
            os.makedirs(RAPOR_KLASORU, exist_ok=True)
            dosya = "ekran_analiz.png" if tur == "ekran" else "harcama_analiz.png"
            yol = os.path.join(RAPOR_KLASORU, dosya)
            fig.savefig(yol, facecolor=fig.get_facecolor(), dpi=150)
            durum_etiket.configure(text=f"Kaydedildi: raporlar/{dosya}")

        ctk.CTkButton(
            ust,
            text="PNG Kaydet",
            width=105,
            height=30,
            corner_radius=8,
            fg_color=BG_IC,
            hover_color=BG_HOVER,
            border_color=CYAN_KOYU,
            border_width=1,
            text_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            command=_png_kaydet,
        ).pack(side="right", padx=12)

    def _analiz_tema_uygula(self, fig, axes) -> None:
        fig.patch.set_facecolor(BG_KART)
        for ax in axes:
            ax.set_facecolor(BG_IC)
            ax.tick_params(colors=YAZI, labelsize=9)
            ax.xaxis.label.set_color(YAZI_SOLUK)
            ax.yaxis.label.set_color(YAZI_SOLUK)
            ax.title.set_color(CYAN)
            for kenar in ax.spines.values():
                kenar.set_color(CYAN_KOYU)
            ax.grid(True, linestyle="--", alpha=0.22, color=CYAN_KOYU)

    def _analiz_figuru_olustur(self, tur: str, gun_sayisi: int):
        import numpy as np
        import pandas as pd
        from matplotlib.figure import Figure

        if tur == "ekran":
            veri = ekran_suresi_yukle()
            if not veri:
                return None
            df = pd.DataFrame.from_dict(veri, orient="index").fillna(0.0)
            df.index = pd.to_datetime(df.index, errors="coerce")
            df = df[df.index.notna()].sort_index()
            if df.empty:
                return None

            df_son = df.tail(max(1, int(gun_sayisi))) / 60.0
            gunluk_dk = df_son.sum(axis=1)
            ort_saat = float(np.mean(gunluk_dk.values)) / 60.0
            uyg_toplam = df_son.sum(axis=0)
            uyg_toplam = uyg_toplam[uyg_toplam > 0].sort_values(ascending=False)

            fig = Figure(figsize=(9.5, 4.4), dpi=105)
            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)
            self._analiz_tema_uygula(fig, [ax1, ax2])

            tarihler = [t.strftime("%d.%m") for t in gunluk_dk.index]
            ax1.bar(tarihler, gunluk_dk.values / 60.0, color=CYAN, alpha=0.88, width=0.55)
            ax1.axhline(
                ort_saat,
                color=SARI,
                linestyle="--",
                linewidth=1.5,
                label=f"Ort: {ort_saat:.1f} sa",
            )
            ax1.set_title(f"Günlük Ekran Süresi (Son {len(df_son)} Gün)")
            ax1.set_ylabel("Saat")
            ax1.legend(facecolor=BG_ANA, edgecolor=CYAN_KOYU, labelcolor=YAZI)

            top_apps = uyg_toplam.head(6).iloc[::-1]
            ax2.barh(top_apps.index, top_apps.values, color=MAVI, alpha=0.92)
            ax2.set_title("En Çok Kullanılan Uygulamalar (dk)")
            ax2.set_xlabel("Dakika")

            fig.tight_layout(pad=2.0)
            return fig

        kayitlar = harcamalari_yukle()
        if not kayitlar:
            return None
        df = pd.DataFrame(kayitlar)
        tutar_kol = next((k for k in ("tutar", "miktar", "fiyat", "amount") if k in df.columns), None)
        kat_kol = next((k for k in ("kategori", "tur", "category") if k in df.columns), None)
        if not tutar_kol or not kat_kol:
            return None

        df[tutar_kol] = pd.to_numeric(df[tutar_kol], errors="coerce").fillna(0.0)
        kat_ozet = df.groupby(kat_kol)[tutar_kol].sum().sort_values(ascending=False)
        if kat_ozet.empty:
            return None

        fig = Figure(figsize=(8.5, 4.4), dpi=105)
        ax = fig.add_subplot(111)
        self._analiz_tema_uygula(fig, [ax])

        top_kat = kat_ozet.head(8).iloc[::-1]
        ax.barh(top_kat.index.astype(str), top_kat.values, color=YESIL, alpha=0.9)
        ax.set_title(f"Kategoriye Göre Harcamalar (Son {gun_sayisi} Gün)")
        ax.set_xlabel("TL")

        fig.tight_layout(pad=2.0)
        return fig