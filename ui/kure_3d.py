import math
import random
import time
from datetime import datetime

from .tema import (
    BG_KART,
    CYAN,
    CYAN_KOYU,
    CYAN_PARLAK,
    FONT_ANA,
    KIRMIZI,
    MAVI,
    SARI,
    YAZI,
    YESIL,
    renk_karistir,
)


class Kure3DMixin:
    def _fibonacci_kure_olustur(self, adet: int) -> list[tuple[float, float, float]]:
        adet = min(adet, 64)
        noktalar = []
        altin_aci = math.pi * (3 - math.sqrt(5))
        for i in range(adet):
            y = 1 - (i / float(adet - 1)) * 2
            r = math.sqrt(max(0.0, 1 - y * y))
            theta = altin_aci * i
            x = math.cos(theta) * r
            z = math.sin(theta) * r
            noktalar.append((x, y, z))
        return noktalar

    def _kure_fare_takip(self, event) -> None:
        w = max(1, self.kure_canvas.winfo_width())
        h = max(1, self.kure_canvas.winfo_height())
        oran_y = (event.y / h) - 0.5
        oran_x = (event.x / w) - 0.5
        self.hedef_egim_x = 0.35 + oran_y * 1.25
        self.hedef_ofset_y = oran_x * 0.9

    def _durum_renkleri_al(self) -> tuple[str, str, str]:
        if self.aktif_renk in {KIRMIZI, "#5C1111"}:
            return self.aktif_renk, "#4A1010", "#FCA5A5"
        if self.aktif_renk == SARI:
            return SARI, "#6B4E0E", "#FEF08A"
        if self.aktif_renk == CYAN:
            return CYAN, "#4C2B8C", CYAN_PARLAK
        return YESIL, "#15523D", "#A7F3D0"

    def _hud_koseleri_ciz(self, c, w: int, h: int) -> None:
        pad = 10
        boy = 16
        golge_renk = renk_karistir(BG_KART, CYAN_KOYU, 0.45)
        parlak_renk = renk_karistir(CYAN_KOYU, CYAN, 0.6)

        for (kx, ky, dx, dy) in [
            (pad, pad, 1, 1),
            (w - pad, pad, -1, 1),
            (pad, h - pad, 1, -1),
            (w - pad, h - pad, -1, -1),
        ]:
            c.create_line(kx, ky, kx + boy * dx, ky, fill=golge_renk, width=4)
            c.create_line(kx, ky, kx, ky + boy * dy, fill=golge_renk, width=4)
            c.create_line(kx, ky, kx + boy * dx, ky, fill=parlak_renk, width=1.6)
            c.create_line(kx, ky, kx, ky + boy * dy, fill=parlak_renk, width=1.6)
            c.create_oval(kx - 2, ky - 2, kx + 2, ky + 2, fill=CYAN_PARLAK, outline="")

    def _aura_ve_radar_ciz(self, c, cx: float, cy: float, yaricap: float) -> None:
        nefes = 1.0 + math.sin(self.dalga_faz * 0.25) * 0.035
        r_dis_kadran = (yaricap + 34) * nefes

        c.create_oval(
            cx - r_dis_kadran - 4, cy - r_dis_kadran - 4,
            cx + r_dis_kadran + 4, cy + r_dis_kadran + 4,
            outline=renk_karistir(BG_KART, MAVI, 0.16), width=3,
        )
        c.create_oval(
            cx - r_dis_kadran, cy - r_dis_kadran,
            cx + r_dis_kadran, cy + r_dis_kadran,
            outline=renk_karistir(BG_KART, CYAN_KOYU, 0.7), width=1, dash=(3, 6),
        )
        c.create_oval(
            cx - yaricap - 25, cy - yaricap - 25,
            cx + yaricap + 25, cy + yaricap + 25,
            outline=renk_karistir(BG_KART, MAVI, 0.38), width=1.5,
        )

        for d in range(12):
            a = (d / 12.0) * 2 * math.pi + self.aci_y * 0.12
            r1 = yaricap + 27
            ana_mi = d % 3 == 0
            r2 = yaricap + (35 if ana_mi else 30)
            parlaklik = 0.5 + 0.5 * math.sin(a - self.dalga_faz * 0.24)
            renk = renk_karistir(CYAN_KOYU, CYAN_PARLAK if ana_mi else CYAN, parlaklik * 0.85)
            c.create_line(
                cx + math.cos(a) * r1, cy + math.sin(a) * r1,
                cx + math.cos(a) * r2, cy + math.sin(a) * r2,
                fill=renk, width=2 if ana_mi else 1,
            )

        radar_aci = self.dalga_faz * 0.24
        for idx in range(5):
            ra = radar_aci - idx * 0.09
            oran = 1.0 - (idx / 5.0)
            renk = renk_karistir(BG_KART, MAVI, 0.5 * oran)
            c.create_line(
                cx, cy,
                cx + math.cos(ra) * (yaricap + 25),
                cy + math.sin(ra) * (yaricap + 25),
                fill=renk, width=2 if idx == 0 else 1,
            )

    def _parcaciklari_ciz(self, c, cx: float, cy: float, yaricap: float) -> None:
        for p in self.parcaciklar[:12]:
            p[1] += p[2] * (1.0 + self.ses_seviyesi * 2.5)
            if p[1] > 1.56:
                p[0] = random.uniform(0, 2 * math.pi)
                p[1] = 0.92
            px = cx + math.cos(p[0]) * yaricap * p[1]
            py = cy + math.sin(p[0]) * yaricap * p[1]

            ilerleme = (p[1] - 0.92) / (1.56 - 0.92)
            parlak = math.sin(max(0.0, min(1.0, ilerleme)) * math.pi)
            renk = renk_karistir(BG_KART, CYAN, 0.25 + parlak * 0.7)
            boyut_p = 1.0 + parlak * 0.7
            c.create_oval(px - boyut_p, py - boyut_p, px + boyut_p, py + boyut_p, fill=renk, outline="")

    def _ses_dalgasi_ciz(self, c, cx: float, cy: float, yaricap: float) -> None:
        dis_poligon = []
        ic_poligon = []
        for i in range(36):
            aci = (i / 36.0) * 2 * math.pi - math.pi / 2 + self.aci_y * 0.15
            bant = self.ses_bantlari[i]
            rolanti = math.sin(self.dalga_faz * 0.55 + i * 0.45) * 2.4
            r_dis = yaricap + 16 + bant * 28 + rolanti
            r_ic = yaricap + 11 + bant * 17 + rolanti * 0.6
            dis_poligon.extend((cx + math.cos(aci) * r_dis, cy + math.sin(aci) * r_dis))
            ic_poligon.extend((cx + math.cos(aci) * r_ic, cy + math.sin(aci) * r_ic))

        c.create_polygon(dis_poligon, smooth=True, fill="#150B2E", outline=renk_karistir(BG_KART, MAVI, 0.45), width=6)
        c.create_polygon(dis_poligon, smooth=True, fill="", outline=renk_karistir(MAVI, CYAN, self.ses_seviyesi * 0.5), width=2.4)
        c.create_polygon(ic_poligon, smooth=True, fill="#0A0516", outline=renk_karistir(CYAN, CYAN_PARLAK, self.ses_seviyesi * 0.6), width=2)

    def _fibonacci_ag_ciz(self, c, yaricap: float, _projekte) -> None:
        ekrandaki_noktalar = []
        for x, y, z in self.kure_noktalari:
            px, py, z2, persp = _projekte(x, y, z)
            ekrandaki_noktalar.append((z2, px, py, persp))

        ekrandaki_noktalar.sort(key=lambda item: item[0], reverse=True)

        on_noktalar = [n for n in ekrandaki_noktalar if n[0] < 0.12]
        esik_kare = (yaricap * 0.48) ** 2
        for i in range(0, len(on_noktalar)):
            z1, x1, y1, _ = on_noktalar[i]
            for j in range(i + 1, min(i + 6, len(on_noktalar))):
                z2, x2, y2, _ = on_noktalar[j]
                if (x1 - x2) ** 2 + (y1 - y2) ** 2 < esik_kare:
                    derin_ort = (z1 + z2) * 0.5
                    yakinlik = max(0.0, min(1.0, (0.15 - derin_ort) / 1.15))
                    bag_renk = renk_karistir("#2B1759", CYAN, yakinlik * 0.75)
                    c.create_line(x1, y1, x2, y2, fill=bag_renk, width=1.3 if yakinlik > 0.65 else 1)

        for z2, px, py, persp in ekrandaki_noktalar:
            yakinlik = max(0.0, min(1.0, (1.0 - z2) * 0.5))
            boyut = max(1.1, (1.2 + yakinlik * 1.4) * persp * 0.85)
            if yakinlik < 0.38:
                renk = renk_karistir("#180D36", MAVI, yakinlik / 0.38)
            else:
                renk = renk_karistir(MAVI, CYAN_PARLAK, (yakinlik - 0.38) / 0.62)
            c.create_oval(px - boyut, py - boyut, px + boyut, py + boyut, fill=renk, outline="")

    def _jiroskop_halkalari_ciz(self, c, _projekte) -> None:
        for h_idx, (egim, yon) in enumerate([(0.44, 1), (-0.44, -1)]):
            ce, se = math.cos(egim), math.sin(egim)
            for k in range(36):
                t1 = (k / 36.0) * 2 * math.pi + self.aci_y * 0.55 * yon
                t2 = ((k + 1) / 36.0) * 2 * math.pi + self.aci_y * 0.55 * yon
                if k % 6 == 5:
                    continue
                x1, y1, z1 = 1.10 * math.cos(t1), 1.10 * math.sin(t1) * se, 1.10 * math.sin(t1) * ce
                x2, y2, z2 = 1.10 * math.cos(t2), 1.10 * math.sin(t2) * se, 1.10 * math.sin(t2) * ce
                px1, py1, pz1, _ = _projekte(x1, y1, z1)
                px2, py2, pz2, _ = _projekte(x2, y2, z2)
                derin = (pz1 + pz2) / 2
                yakinlik = max(0.0, min(1.0, (1.0 - derin) * 0.5))
                renk = renk_karistir("#221347", CYAN_PARLAK, yakinlik)
                if yakinlik > 0.65:
                    c.create_line(px1, py1, px2, py2, fill=renk_karistir(BG_KART, MAVI, 0.5), width=4)
                c.create_line(px1, py1, px2, py2, fill=renk, width=2.2 if yakinlik > 0.5 else 1)

            tb = self.aci_y * 1.4 * yon + h_idx * math.pi
            bx, by, bz, bp = _projekte(1.10 * math.cos(tb), 1.10 * math.sin(tb) * se, 1.10 * math.sin(tb) * ce)
            br = max(2.0, 3.2 * bp)
            on_yuz = bz < 0
            c.create_oval(bx - br - 2, by - br - 2, bx + br + 2, by + br + 2, fill="#2B1459" if on_yuz else "#180C33", outline="")
            c.create_oval(bx - br, by - br, bx + br, by + br, fill=CYAN_PARLAK if on_yuz else MAVI, outline="")

    def _durum_halkasi_ciz(self, c, _projekte, durum_renk: str, durum_arka: str, durum_parlak: str) -> None:
        halka_r = 0.72 * (1.0 + math.sin(self.dalga_faz * 0.35) * 0.015)
        egim_h = 0.22
        ch, sh = math.cos(egim_h), math.sin(egim_h)

        for k in range(36):
            if k % 12 in (10, 11):
                continue
            t1 = (k / 36.0) * 2 * math.pi + self.aci_y * 1.1
            t2 = ((k + 1) / 36.0) * 2 * math.pi + self.aci_y * 1.1
            ax1, ay1, az1 = halka_r * math.cos(t1), halka_r * math.sin(t1) * ch, halka_r * math.sin(t1) * sh
            ax2, ay2, az2 = halka_r * math.cos(t2), halka_r * math.sin(t2) * ch, halka_r * math.sin(t2) * sh
            px1, py1, pz1, _ = _projekte(ax1, ay1, az1)
            px2, py2, pz2, _ = _projekte(ax2, ay2, az2)
            derin = (pz1 + pz2) * 0.5
            yakinlik = max(0.0, min(1.0, (0.8 - derin) / 1.6))
            renk = renk_karistir(durum_arka, durum_parlak if yakinlik > 0.78 else durum_renk, yakinlik)
            if yakinlik > 0.65:
                c.create_line(px1, py1, px2, py2, fill=renk_karistir(BG_KART, durum_renk, 0.35), width=5, capstyle="round")
            c.create_line(px1, py1, px2, py2, fill=renk, width=3 if yakinlik > 0.5 else 1.2, capstyle="round")

        for k in range(24):
            t = (k / 24.0) * 2 * math.pi - self.aci_y * 0.9
            r_ic, r_dis = 0.61, 0.66
            px1, py1, pz1, _ = _projekte(r_ic * math.cos(t), r_ic * math.sin(t) * ch, -r_ic * math.sin(t) * sh)
            px2, py2, pz2, _ = _projekte(r_dis * math.cos(t), r_dis * math.sin(t) * ch, -r_dis * math.sin(t) * sh)
            yakinlik = max(0.0, min(1.0, (0.6 - pz1) / 1.2))
            renk = renk_karistir(durum_arka, durum_parlak if yakinlik > 0.8 else durum_renk, yakinlik)
            c.create_line(px1, py1, px2, py2, fill=renk, width=2 if yakinlik > 0.5 else 1)

    def _merkez_baslik_ciz(self, c, cx: float, cy: float, durum_renk: str, durum_parlak: str) -> None:
        c.create_oval(cx - 42, cy - 24, cx + 42, cy + 24, fill=renk_karistir(BG_KART, "#13092B", 0.7), outline="")
        c.create_text(cx + 2, cy - 6, text="J A R V I S", fill="#030107", font=(FONT_ANA, 15, "bold"))
        c.create_text(cx, cy - 8, text="J A R V I S", fill=YAZI, font=(FONT_ANA, 15, "bold"))
        c.create_text(cx, cy + 12, text="3D AI CORE", fill=renk_karistir(durum_renk, durum_parlak, 0.35), font=(FONT_ANA, 8, "bold"))

    def _kure_3d_ciz(self) -> None:
        c = self.kure_canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 20 or h < 20:
            return

        cx, cy = w // 2, h // 2
        temel_r = max(62, min(w, h) // 2 - 50)
        yaricap = temel_r * (1.0 + self.ses_seviyesi * 0.09)
        durum_renk, durum_arka, durum_parlak = self._durum_renkleri_al()

        self._hud_koseleri_ciz(c, w, h)
        self._aura_ve_radar_ciz(c, cx, cy, yaricap)
        self._parcaciklari_ciz(c, cx, cy, yaricap)
        self._ses_dalgasi_ciz(c, cx, cy, yaricap)

        aci_y_toplam = self.aci_y + getattr(self, "fare_ofset_y", 0.0)
        cos_y, sin_y = math.cos(aci_y_toplam), math.sin(aci_y_toplam)
        cos_x, sin_x = math.cos(self.aci_x), math.sin(self.aci_x)

        def _projekte(x: float, y: float, z: float) -> tuple[float, float, float, float]:
            x1 = x * cos_y - z * sin_y
            z1 = x * sin_y + z * cos_y
            y2 = y * cos_x - z1 * sin_x
            z2 = y * sin_x + z1 * cos_x
            p = 2.6 / (2.6 + z2)
            return cx + x1 * yaricap * p, cy + y2 * yaricap * p, z2, p

        self._fibonacci_ag_ciz(c, yaricap, _projekte)
        self._jiroskop_halkalari_ciz(c, _projekte)
        self._durum_halkasi_ciz(c, _projekte, durum_renk, durum_arka, durum_parlak)
        self._merkez_baslik_ciz(c, cx, cy, durum_renk, durum_parlak)

    def _animasyon_dongusu(self) -> None:
        if self.uykuda:
            self.after(500, self._animasyon_dongusu)
            return

        if time.time() < self.hata_bitis:
            self.aktif_renk = KIRMIZI if int(time.time() * 5) % 2 == 0 else "#5C1111"
        elif self.aktif_renk in {KIRMIZI, "#5C1111"}:
            self.aktif_renk = YESIL
            self.ses_durum_etiketi.configure(text="Hazır", text_color=YESIL)

        self.aci_y += 0.028 * self.hiz
        self.aci_x += (self.hedef_egim_x - self.aci_x) * 0.12
        self.fare_ofset_y = getattr(self, "fare_ofset_y", 0.0) + (getattr(self, "hedef_ofset_y", 0.0) - getattr(self, "fare_ofset_y", 0.0)) * 0.12
        self.dalga_faz += 0.25 * self.hiz

        self._kure_3d_ciz()

        for i, bar in enumerate(self.dalga_cubuklari):
            if self.hiz > 1:
                yukseklik = 4 + abs(math.sin(self.dalga_faz + i * 0.5)) * 12
            else:
                yukseklik = 2 + abs(math.sin(self.dalga_faz * 0.4 + i * 0.4)) * 4
            x = 12 + i * 10
            self.dalga_canvas.coords(bar, x, 14 - yukseklik, x, 14 + yukseklik)
            self.dalga_canvas.itemconfig(bar, fill=self.aktif_renk)

        nabiz_oran = (math.sin(time.time() * 3.2) + 1.0) * 0.5
        nabiz_renk = renk_karistir("#156B4B", YESIL, nabiz_oran)
        if hasattr(self, "status_dot_etiket"):
            self.status_dot_etiket.configure(text_color=nabiz_renk)
        if hasattr(self, "live_dot_etiket"):
            self.live_dot_etiket.configure(text_color=nabiz_renk)

        if hasattr(self, "header_scan_canvas"):
            sc = self.header_scan_canvas
            sw = sc.winfo_width()
            if sw > 40:
                sc.delete("all")
                pos = ((time.time() * 140) % (sw + 120)) - 60
                sc.create_line(0, 1, sw, 1, fill="#1C1138", width=1)
                sc.create_line(pos - 55, 1, pos + 55, 1, fill=MAVI, width=2)
                sc.create_line(pos - 20, 1, pos + 20, 1, fill=CYAN_PARLAK, width=2)

        simdi = datetime.now()
        self.saat_etiketi.configure(text=simdi.strftime("%H:%M:%S"))
        self.tarih_etiketi.configure(text=simdi.strftime("%d.%m.%Y"))
        self.after(40, self._animasyon_dongusu)