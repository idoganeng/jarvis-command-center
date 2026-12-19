import math
import threading
import time

try:
    import psutil
except ImportError:
    psutil = None

from tools import okunmamis_mail_sayisi
from .tema import (
    AMBER,
    BG_IC,
    CYAN,
    CYAN_KOYU,
    CYAN_PARLAK,
    FONT_ANA,
    KIRMIZI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
)


class SistemMonitorMixin:
    def _sistem_monitor_ciz(self) -> None:
        c = self.mon_canvas
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 60 or h < 30:
            return

        c.delete("all")
        v = self.son_sistem_veri
        cy = h // 2
        r = 28 if w < 680 else 34
        adim = min(108, max(68, int(w * 0.088)))
        x0 = 14 + r

        halkalar = [
            ("CPU", v["cpu"], AMBER if v["cpu"] > 80 else CYAN, f"{int(v['cpu'])}%"),
            ("RAM", v["ram"], AMBER if v["ram"] > 80 else CYAN, f"{int(v['ram'])}%"),
            ("DISK", v["disk"], AMBER if v["disk"] > 80 else CYAN, f"{int(v['disk'])}%"),
            ("PİL ⚡" if v["sarj"] else "PİL", v["pil"], KIRMIZI if (v["pil"] < 20 and not v["sarj"] and v["pil_yazi"] != "AC") else YESIL, v["pil_yazi"]),
        ]
        for idx, (etiket, yuzde, renk, metin) in enumerate(halkalar):
            cx = x0 + idx * adim
            oran = min(100.0, max(0.0, yuzde)) / 100.0
            aci = -max(5, int(oran * 359))

            # 3D Dış Kadran Çentikleri
            for t in range(24):
                ta = (t / 24.0) * 2 * math.pi
                tr1 = r + 5
                tr2 = r + (8 if t % 6 == 0 else 6)
                c.create_line(
                    cx + math.cos(ta) * tr1, cy + math.sin(ta) * tr1,
                    cx + math.cos(ta) * tr2, cy + math.sin(ta) * tr2,
                    fill="#322063" if t % 6 == 0 else "#1E133D", width=1,
                )

            # 3D Gölge Halkası + Ana Neon Yay
            c.create_arc(cx - r + 2, cy - r + 2, cx + r + 2, cy + r + 2, start=0, extent=359, style="arc", width=7, outline="#05020A")
            c.create_arc(cx - r, cy - r, cx + r, cy + r, start=0, extent=359, style="arc", width=6, outline=BG_IC)
            c.create_arc(cx - r, cy - r, cx + r, cy + r, start=90, extent=aci, style="arc", width=6, outline=renk)

            # Yayın Ucundaki Parlak Enerji Noktası
            uc_aci = math.radians(90 + aci)
            ux = cx + math.cos(uc_aci) * r
            uy = cy - math.sin(uc_aci) * r
            c.create_oval(ux - 3, uy - 3, ux + 3, uy + 3, fill=YAZI, outline=renk, width=1)

            c.create_text(cx + 1, cy - 3, text=metin, fill="#040208", font=(FONT_ANA, 11 if r == 28 else 12, "bold"))
            c.create_text(cx, cy - 4, text=metin, fill=YAZI, font=(FONT_ANA, 11 if r == 28 else 12, "bold"))
            c.create_text(cx, cy + 14, text=etiket, fill=YAZI_SOLUK, font=(FONT_ANA, 9))

        # 3D Ağ Hızı Kutusu
        y1, y2 = 6, h - 6
        ag_x = x0 + 3 * adim + r + 14
        ag_w = 136 if w >= 720 else 112
        c.create_rectangle(ag_x + 2, y1 + 2, ag_x + ag_w + 2, y2 + 2, fill="#040209", outline="")
        c.create_rectangle(ag_x, y1, ag_x + ag_w, y2, fill=BG_IC, outline=CYAN_KOYU, width=1)
        c.create_line(ag_x + 1, y1 + 1, ag_x + ag_w - 1, y1 + 1, fill="#3E287D", width=1)
        c.create_text(ag_x + ag_w // 2, y1 + 14, text="AĞ HIZI", fill=YAZI_SOLUK, font=(FONT_ANA, 9, "bold"))
        c.create_text(ag_x + 12, cy - 1, text=f"↓  {v['in']}", anchor="w", fill=YESIL, font=(FONT_ANA, 10 if ag_w < 120 else 11, "bold"))
        c.create_text(ag_x + 12, cy + 21, text=f"↑  {v['out']}", anchor="w", fill=CYAN, font=(FONT_ANA, 10 if ag_w < 120 else 11, "bold"))

        # 3D Canlı Performans Grafiği
        gx1 = ag_x + ag_w + 12
        gx2 = w - 8
        if gx2 - gx1 > 60:
            c.create_rectangle(gx1 + 2, y1 + 2, gx2 + 2, y2 + 2, fill="#040209", outline="")
            c.create_rectangle(gx1, y1, gx2, y2, fill=BG_IC, outline=CYAN_KOYU, width=1)
            c.create_line(gx1 + 1, y1 + 1, gx2 - 1, y1 + 1, fill="#3E287D", width=1)
            c.create_text(gx1 + 10, y1 + 13, text="CANLI PERFORMANS", anchor="w", fill=YAZI_SOLUK, font=(FONT_ANA, 9, "bold"))
            c.create_text(gx2 - 10, y1 + 13, text=f"● RAM {int(v['ram'])}%", anchor="e", fill=AMBER, font=(FONT_ANA, 9, "bold"))
            c.create_text(gx2 - 82, y1 + 13, text=f"● CPU {int(v['cpu'])}%", anchor="e", fill=CYAN, font=(FONT_ANA, 9, "bold"))

            gy_ust = y1 + 26
            gy_alt = y2 - 8
            gy_boy = max(10, gy_alt - gy_ust)
            for oran in (0.25, 0.5, 0.75):
                gy = gy_alt - gy_boy * oran
                c.create_line(gx1 + 6, gy, gx2 - 6, gy, fill="#251A4A", width=1, dash=(2, 4))

            adet = len(self.cpu_gecmis)
            gw = max(10, (gx2 - gx1) - 16)
            cpu_nokta, ram_nokta = [], []
            for i in range(adet):
                px = (gx1 + 8) + (i / max(1, adet - 1)) * gw
                py_cpu = gy_alt - (min(100.0, max(0.0, self.cpu_gecmis[i])) / 100.0) * gy_boy
                py_ram = gy_alt - (min(100.0, max(0.0, self.ram_gecmis[i])) / 100.0) * gy_boy
                cpu_nokta.extend((px, py_cpu))
                ram_nokta.extend((px, py_ram))

            dolgu_cpu = [gx1 + 8, gy_alt, *cpu_nokta, gx1 + 8 + gw, gy_alt]
            c.create_polygon(dolgu_cpu, fill="#231447", outline="")
            c.create_line(ram_nokta, fill=AMBER, width=2, smooth=True)
            c.create_line(cpu_nokta, fill=CYAN, width=2, smooth=True)

            # Son Noktalarda Parlayan Canlı İndikatörler
            c.create_oval(ram_nokta[-2] - 3, ram_nokta[-1] - 3, ram_nokta[-2] + 3, ram_nokta[-1] + 3, fill=AMBER, outline=YAZI, width=1)
            c.create_oval(cpu_nokta[-2] - 3, cpu_nokta[-1] - 3, cpu_nokta[-2] + 3, cpu_nokta[-1] + 3, fill=CYAN_PARLAK, outline=YAZI, width=1)

    def _sistem_izle(self) -> None:
        if getattr(self, "_sistem_isci_aktif", False):
            return
        self._sistem_isci_aktif = True

        def _isci() -> None:
            while not getattr(self, "_kapaniyor", False):
                if self.uykuda:
                    time.sleep(3.0)
                    continue

                if psutil:
                    try:
                        cpu = psutil.cpu_percent(interval=None)
                        ram = psutil.virtual_memory().percent
                        disk = psutil.disk_usage("C:\\").percent

                        pil_obj = psutil.sensors_battery()
                        if pil_obj is not None:
                            pil_yuzde = float(pil_obj.percent)
                            pil_yazi = f"{int(pil_yuzde)}%"
                            sarj = bool(pil_obj.power_plugged)
                        else:
                            pil_yuzde, pil_yazi, sarj = 100.0, "AC", False

                        yeni_ag = psutil.net_io_counters()
                        simdi = time.time()
                        dt = max(0.5, simdi - self.son_ag_zaman)
                        if self.son_ag_veri is not None:
                            in_bps = max(0.0, (yeni_ag.bytes_recv - self.son_ag_veri.bytes_recv) / dt)
                            out_bps = max(0.0, (yeni_ag.bytes_sent - self.son_ag_veri.bytes_sent) / dt)
                        else:
                            in_bps = out_bps = 0.0
                        self.son_ag_veri = yeni_ag
                        self.son_ag_zaman = simdi

                        def _fmt(bps: float) -> str:
                            kb = bps / 1024.0
                            return f"{kb / 1024.0:.1f} MB/s" if kb >= 1024.0 else f"{int(kb)} KB/s"

                        in_str, out_str = _fmt(in_bps), _fmt(out_bps)
                    except Exception:
                        time.sleep(2.0)
                        continue
                else:
                    cpu, ram, disk = 15.0, 48.0, 40.0
                    pil_yuzde, pil_yazi, sarj = 100.0, "AC", False
                    in_str, out_str = "0 KB/s", "0 KB/s"

                def _uygula() -> None:
                    if getattr(self, "_kapaniyor", False):
                        return
                    self.cpu_gecmis.append(cpu)
                    self.cpu_gecmis.pop(0)
                    self.ram_gecmis.append(ram)
                    self.ram_gecmis.pop(0)
                    self.son_sistem_veri = {
                        "cpu": cpu,
                        "ram": ram,
                        "disk": disk,
                        "pil": pil_yuzde,
                        "pil_yazi": pil_yazi,
                        "sarj": sarj,
                        "in": in_str,
                        "out": out_str,
                    }
                    self._sistem_monitor_ciz()

                self.after(0, _uygula)
                time.sleep(2.0)

        threading.Thread(target=_isci, daemon=True).start()

    def _mail_kontrol_et(self) -> None:
        adres = self.ayarlar.get("mail_adresi", "")
        sifre = self.ayarlar.get("mail_sifre", "")
        if not adres or not sifre:
            self.after(0, lambda: self.mail_rozet.place_forget())
            return

        def _cek() -> None:
            sayi = okunmamis_mail_sayisi(adres, sifre)

            def _ui() -> None:
                if sayi and sayi > 0:
                    yazi = "+999" if sayi >= 999 else f"+{sayi}"
                    self.mail_rozet.configure(text=f" {yazi} ")
                    self.mail_rozet.place(relx=1.0, rely=0.0, anchor="ne")
                    self.mail_rozet.lift()
                else:
                    self.mail_rozet.place_forget()

            self.after(0, _ui)

        threading.Thread(target=_cek, daemon=True).start()

    def _mail_guncelle_baslat(self) -> None:
        if not self.uykuda:
            self._mail_kontrol_et()
        self.after(60_000, self._mail_guncelle_baslat)