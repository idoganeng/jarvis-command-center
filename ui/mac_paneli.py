import threading
import webbrowser
import customtkinter as ctk

from tools import gunun_maclarini_getir
from .tema import (
    BG_ANA,
    BG_HOVER,
    BG_IC,
    CYAN,
    CYAN_KOYU,
    FONT_ANA,
    MAVI,
    SARI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
)


class MacPaneliMixin:
    def _mac_filtre_degistir(self, yeni_filtre: str) -> None:
        self.mac_filtre = yeni_filtre
        for ad, btn in self.mac_filtre_butonlari.items():
            btn.configure(fg_color=MAVI if ad == yeni_filtre else BG_IC)
        self._mac_listesini_ciz()

    def _mac_listesini_ciz(self) -> None:
        for w in self.mac_liste_frame.winfo_children():
            w.destroy()

        maclar = [
            m for m in self.son_mac_verisi
            if self.mac_filtre == "TÜMÜ" or m["bolge"] == self.mac_filtre
        ]
        if not maclar:
            ctk.CTkLabel(
                self.mac_liste_frame,
                text="Şu an canlı veya 1 saat içinde\nbaşlayacak maç bulunmuyor.",
                font=ctk.CTkFont(family=FONT_ANA, size=11),
                text_color=YAZI_SOLUK,
            ).pack(pady=35)
            return

        for m in maclar:
            canli_mi = m["state"] == "in"
            renk = YESIL if canli_mi else (SARI if m["state"] == "pre" else YAZI_SOLUK)
            normal_border = YESIL if canli_mi else CYAN_KOYU
            kart = ctk.CTkFrame(
                self.mac_liste_frame,
                fg_color=BG_IC,
                border_color=normal_border,
                border_width=1,
                corner_radius=12,
                cursor="hand2",
            )
            kart.pack(fill="x", padx=4, pady=3)

            ust = ctk.CTkFrame(kart, fg_color="transparent")
            ust.pack(fill="x", padx=8, pady=(5, 2))
            l1 = ctk.CTkLabel(ust, text=f"{m['bolge']} • {m['lig']}", font=ctk.CTkFont(family=FONT_ANA, size=9, weight="bold"), text_color=CYAN, cursor="hand2")
            l1.pack(side="left")
            l2 = ctk.CTkLabel(ust, text=m["durum"], font=ctk.CTkFont(family=FONT_ANA, size=9, weight="bold"), text_color=renk, cursor="hand2")
            l2.pack(side="right")

            alt = ctk.CTkFrame(kart, fg_color="transparent")
            alt.pack(fill="x", padx=8, pady=(0, 6))

            l3 = ctk.CTkLabel(
                alt,
                text=f"{m['ev']}  -  {m['deplasman']}",
                anchor="w",
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                text_color=YAZI,
                cursor="hand2",
            )
            l3.pack(side="left", fill="x", expand=True)

            skor_bg = "#113A2A" if canli_mi else BG_ANA
            l_skor = ctk.CTkLabel(
                alt,
                text=f" {m['skor']} ",
                fg_color=skor_bg,
                corner_radius=7,
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                text_color=YESIL if canli_mi else CYAN,
                cursor="hand2",
            )
            l_skor.pack(side="right", padx=(4, 0))

            for w in (kart, ust, alt, l1, l2, l3, l_skor):
                w.bind("<Button-1>", lambda _e: webbrowser.open("https://www.mackolik.com/canli-sonuclar"))

            self._hover_kart_bagla(kart, BG_IC, BG_HOVER, normal_border, CYAN, (ust, alt, l1, l2, l3, l_skor))

    def _mac_verisi_cek(self) -> None:
        self.son_mac_verisi = gunun_maclarini_getir()
        self.after(0, self._mac_listesini_ciz)

    def _maclari_guncelle_baslat(self) -> None:
        if not self.uykuda:
            threading.Thread(target=self._mac_verisi_cek, daemon=True).start()
        self.after(60_000, self._maclari_guncelle_baslat)