import math
import tkinter as tk

from .tema import (
    BG_KART,
    CYAN,
    CYAN_KOYU,
    CYAN_PARLAK,
    FONT_ANA,
    YAZI,
    YAZI_SOLUK,
    renk_karistir,
)


def _pill_noktalari(x1: float, y1: float, x2: float, y2: float, r: float) -> list[float]:
    r = max(2.0, min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0))
    noktalar: list[float] = []
    adim = 6
    # Sağ üst, sağ alt, sol alt, sol üst yaylar
    merkezler = [
        (x2 - r, y1 + r, -math.pi / 2, 0.0),
        (x2 - r, y2 - r, 0.0, math.pi / 2),
        (x1 + r, y2 - r, math.pi / 2, math.pi),
        (x1 + r, y1 + r, math.pi, 3 * math.pi / 2),
    ]
    for cx, cy, bas, bit in merkezler:
        for i in range(adim + 1):
            a = bas + (bit - bas) * (i / adim)
            noktalar.extend((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return noktalar


class Buton3D(tk.Canvas):
    def __init__(
        self,
        parent,
        text: str,
        command=None,
        hover_text: str | None = None,
        width: int | None = None,
        height: int = 34,
        bg_parent: str = BG_KART,
        ust_bg: str = "#160F2E",
        hover_bg: str = "#2A1B5C",
        kenar_renk: str = CYAN_KOYU,
        metin_renk: str = YAZI_SOLUK,
        hover_metin_renk: str = YAZI,
        anchor: str = "center",
        font_size: int = 12,
    ) -> None:
        kwargs = {"height": height, "bg": bg_parent, "highlightthickness": 0, "cursor": "hand2"}
        if width is not None:
            kwargs["width"] = width
        super().__init__(parent, **kwargs)

        self._text = text
        self._hover_text = hover_text or text
        self._command = command
        self._ust_bg = ust_bg
        self._hover_bg = hover_bg
        self._kenar_renk = kenar_renk
        self._metin_renk = metin_renk
        self._hover_metin_renk = hover_metin_renk
        self._anchor = anchor
        self._font_size = font_size

        self._hover_oran = 0.0
        self._hedef_oran = 0.0
        self._parlama_pos = -0.3
        self._basili = False
        self._anim_id = None

        self.bind("<Configure>", lambda _e: self._ciz())
        self.bind("<Enter>", self._fare_gir)
        self.bind("<Leave>", self._fare_cik)
        self.bind("<Button-1>", self._tikla_bas)
        self.bind("<ButtonRelease-1>", self._tikla_birak)

    def _fare_gir(self, _e) -> None:
        self._hedef_oran = 1.0
        self._parlama_pos = -0.25
        self._animasyon_adim()

    def _fare_cik(self, _e) -> None:
        self._hedef_oran = 0.0
        self._basili = False
        self._animasyon_adim()

    def _tikla_bas(self, _e) -> None:
        self._basili = True
        self._ciz()

    def _tikla_birak(self, event) -> None:
        icinde = 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        self._basili = False
        self._ciz()
        if icinde and self._command:
            self._command()

    def _animasyon_adim(self) -> None:
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except Exception:
                pass
            self._anim_id = None

        fark = self._hedef_oran - self._hover_oran
        if abs(fark) < 0.04:
            self._hover_oran = self._hedef_oran
        else:
            self._hover_oran += fark * 0.34

        if self._hedef_oran > 0.5 and self._parlama_pos < 1.35:
            self._parlama_pos += 0.11

        self._ciz()

        if abs(self._hedef_oran - self._hover_oran) >= 0.02 or (self._hedef_oran > 0.5 and self._parlama_pos < 1.35):
            self._anim_id = self.after(20, self._animasyon_adim)

    def _yildiz_ciz(self, cx: float, cy: float, r: float, renk: str) -> None:
        nokta = [
            cx, cy - r,
            cx + r * 0.28, cy - r * 0.28,
            cx + r, cy,
            cx + r * 0.28, cy + r * 0.28,
            cx, cy + r,
            cx - r * 0.28, cy + r * 0.28,
            cx - r, cy,
            cx - r * 0.28, cy - r * 0.28,
        ]
        self.create_polygon(nokta, fill=renk, outline="")

    def _ciz(self) -> None:
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 16 or h < 16:
            return

        t = self._hover_oran
        derinlik = 4
        basma = derinlik if self._basili else (1 if t > 0.5 else 0)

        x1, x2 = 3, w - 4
        y1_taban, y2_taban = 2 + derinlik, h - 2
        y1_ust, y2_ust = 2 + basma, h - 2 - derinlik + basma
        r = max(6.0, (y2_ust - y1_ust) / 2.0)

        taban_bg = renk_karistir(self._ust_bg, "#020105", 0.62)
        taban_kenar = renk_karistir(self._kenar_renk, CYAN, t * 0.7)
        ust_renk = renk_karistir(self._ust_bg, self._hover_bg, t)
        ust_kenar = renk_karistir(self._kenar_renk, CYAN_PARLAK, t)
        yazi_renk = renk_karistir(self._metin_renk, self._hover_metin_renk, t)

        # 1. 3D Alt Taban (Ekstrüzyon Derinliği)
        self.create_polygon(
            _pill_noktalari(x1, y1_taban, x2, y2_taban, r),
            fill=taban_bg,
            outline=taban_kenar,
            width=1.5,
        )

        # 2. 3D Üst Yüzey
        self.create_polygon(
            _pill_noktalari(x1, y1_ust, x2, y2_ust, r),
            fill=ust_renk,
            outline=ust_kenar,
            width=1.8 if t > 0.3 else 1.2,
        )

        # 3. Üst Kenar Parlaklık Çizgisi (Specular Bevel)
        parlak_ust = renk_karistir(ust_renk, CYAN_PARLAK, 0.28 + t * 0.32)
        self.create_line(x1 + r, y1_ust + 1.5, x2 - r, y1_ust + 1.5, fill=parlak_ust, width=1.4)

        # 4. Hover Çapraz Işık Parlaması (Shine Sweep)
        if 0.0 < self._parlama_pos < 1.25 and t > 0.1:
            gen = x2 - x1
            sx = x1 + self._parlama_pos * gen
            serit_renk = renk_karistir(ust_renk, YAZI, 0.35 * t)
            sx1 = max(x1 + r * 0.4, sx - 16)
            sx2 = min(x2 - r * 0.4, sx + 8)
            if sx2 > sx1:
                self.create_polygon(
                    sx1, y2_ust - 2,
                    sx2, y2_ust - 2,
                    min(x2 - r * 0.3, sx2 + 12), y1_ust + 2,
                    max(x1 + r * 0.3, sx1 + 12), y1_ust + 2,
                    fill=serit_renk,
                    outline="",
                )

        # 5. Hover Yıldız Parıltıları (✦)
        if t > 0.35:
            yildiz_renk = renk_karistir(ust_renk, CYAN_PARLAK, t)
            self._yildiz_ciz(x2 - 12, y1_ust + 6, 4.5 * t, yildiz_renk)
            self._yildiz_ciz(x1 + 14, y2_ust - 5, 3.2 * t, yildiz_renk)

        # 6. Metin + 3D Gölge
        gosterilen = self._hover_text if t > 0.35 else self._text
        cy = (y1_ust + y2_ust) / 2.0
        if self._anchor == "w":
            tx, ank = x1 + 14, "w"
        else:
            tx, ank = (x1 + x2) / 2.0, "center"

        self.create_text(tx + 1, cy + 1, text=gosterilen, anchor=ank, fill="#040208", font=(FONT_ANA, self._font_size, "bold"))
        self.create_text(tx, cy, text=gosterilen, anchor=ank, fill=yazi_renk, font=(FONT_ANA, self._font_size, "bold"))