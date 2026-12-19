import os
import threading
from datetime import datetime
from tkinter import filedialog
import customtkinter as ctk

from tools import pc_dns_temizle, pc_saglik_verileri, pc_temp_temizle
from .tema import (
    AMBER,
    BG_ANA,
    BG_HOVER,
    BG_IC,
    BG_KART,
    CYAN,
    CYAN_KOYU,
    FONT_ANA,
    KIRMIZI,
    MAVI,
    SARI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
)


class SaglikPaneliMixin:
    def _saglik_paneli_ac(self) -> None:
        if self.saglik_penceresi is not None and self.saglik_penceresi.winfo_exists():
            self.saglik_penceresi.lift()
            self.saglik_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // PC SAĞLIK KARNESİ")
        pencere.geometry("700x730")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.saglik_penceresi = pencere

        ctk.CTkLabel(
            pencere,
            text="PC SAĞLIK, GÜVENLİK & TEŞHİS KARNESİ",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(pady=(12, 6))

        ust_sabit = ctk.CTkFrame(pencere, fg_color="transparent")
        ust_sabit.pack(fill="x", padx=14, pady=(0, 6))

        sekme_bar = ctk.CTkFrame(pencere, fg_color="transparent")
        sekme_bar.pack(fill="x", padx=14, pady=(0, 6))
        for i in range(3):
            sekme_bar.grid_columnconfigure(i, weight=1)

        icerik = ctk.CTkScrollableFrame(pencere, fg_color=BG_KART, border_color=CYAN_KOYU, border_width=1, corner_radius=14)
        icerik.pack(fill="both", expand=True, padx=14, pady=(0, 6))

        durum_lbl = ctk.CTkLabel(pencere, text="", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YESIL)
        durum_lbl.pack(pady=(0, 4))

        alt_bar = ctk.CTkFrame(pencere, fg_color="transparent")
        alt_bar.pack(fill="x", padx=14, pady=(0, 12))
        for i in range(3):
            alt_bar.grid_columnconfigure(i, weight=1)

        son_veri = {"veri": None}
        secili_sekme = {"ad": "genel"}
        sekme_butonlari = {}

        def sekme_ciz(sekme_ad: str | None = None) -> None:
            if sekme_ad:
                secili_sekme["ad"] = sekme_ad
            for k, b in sekme_butonlari.items():
                b.configure(fg_color=MAVI if k == secili_sekme["ad"] else BG_IC)

            v = son_veri["veri"]
            for w in icerik.winfo_children():
                w.destroy()
            if not v:
                ctk.CTkLabel(icerik, text="Sistem taranıyor, lütfen bekleyin...", font=ctk.CTkFont(family=FONT_ANA, size=12), text_color=YAZI_SOLUK).pack(pady=40)
                return

            if secili_sekme["ad"] == "genel":
                don_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                don_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(don_kart, text="DONANIM & PERFORMANS", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                for s in [
                    f"İşlemci: {v['cpu_model']}  (%{int(v['cpu_yuzde'])} • {v['cpu_ghz']})",
                    f"Kapasite: {v['cpu_cekirdek']}  •  Sıcaklık: {v['sicaklik']}",
                    f"Bellek (RAM): {v['ram_kullanilan_gb']:.1f} / {v['ram_toplam_gb']:.1f} GB (%{int(v['ram'])})  •  {v['ram_slot_bilgi']}",
                    f"Ekran Kartı: {v['gpu_model']}  •  Ekran: {v['ekran_bilgi']}",
                    f"Anakart: {v['anakart']}  •  BIOS: {v['bios_tarih']}  •  TPM: {v['tpm_durum']}",
                ]:
                    ctk.CTkLabel(don_kart, text=s, anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=1)
                ctk.CTkLabel(don_kart, text="", height=6).pack()

                sis_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                sis_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(sis_kart, text="SİSTEM, GÜÇ & SÜRÜCÜ DURUMU", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                for s in [
                    f"İşletim Sistemi: {v['os_bilgi']}",
                    f"Açık Kalma Süresi: {v['acik_sure']}  •  Son Açılış: {v['son_acilis']}",
                    f"Güç Planı: {v['guc_plani']}  •  Batarya: {v['pil_bilgi']}",
                ]:
                    ctk.CTkLabel(sis_kart, text=s, anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=1)

                reb_yazi = "Bekleyen yeniden başlatma VAR (Windows Güncellemesi)" if v["bekleyen_reboot"] else "Güncelleme durumu normal (bekleyen yeniden başlatma yok)"
                ctk.CTkLabel(sis_kart, text=reb_yazi, anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=SARI if v["bekleyen_reboot"] else YESIL).pack(fill="x", padx=12, pady=1)

                if v["hatali_suruculer"]:
                    ctk.CTkLabel(sis_kart, text=f"Sorunlu Sürücüler: {', '.join(v['hatali_suruculer'])}", anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=KIRMIZI).pack(fill="x", padx=12, pady=(1, 8))
                else:
                    ctk.CTkLabel(sis_kart, text="Aygıt Yöneticisi: Tüm sürücüler sorunsuz çalışıyor.", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YESIL).pack(fill="x", padx=12, pady=(1, 8))

            elif secili_sekme["ad"] == "guvenlik":
                guv_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                guv_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(guv_kart, text="GÜVENLİK KALKANLARI", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                imza_str = f" (Veritabanı {v['guvenlik']['imza_gun']} günlük)" if v["guvenlik"]["imza_gun"] is not None else ""
                ctk.CTkLabel(guv_kart, text=f"Windows Defender: {v['guvenlik']['defender']}{imza_str}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YESIL if v["guvenlik"]["defender"] == "Aktif" else KIRMIZI).pack(fill="x", padx=12, pady=1)
                ctk.CTkLabel(guv_kart, text=f"Güvenlik Duvarı (Firewall): {v['guvenlik']['firewall']}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YESIL if v["guvenlik"]["firewall"] == "Aktif" else KIRMIZI).pack(fill="x", padx=12, pady=1)
                ctk.CTkLabel(guv_kart, text=f"Güvenlik Çipi (TPM): {v['tpm_durum']}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=(1, 8))

                olay_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                olay_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(olay_kart, text="OLAY GÜNLÜĞÜ (SON 7 GÜN) & SÜREÇ KONTROLÜ", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                ctk.CTkLabel(olay_kart, text=f"Kritik Sistem Olayı: {v['olaylar']['kritik']}   •   Sistem Hatası: {v['olaylar']['hata']}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=1)
                ctk.CTkLabel(olay_kart, text=f"Ani Kapanma / Güç Kesintisi (Kernel-Power 41): {v['olaylar']['ani_kapanma']}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=KIRMIZI if v["olaylar"]["ani_kapanma"] > 0 else YESIL).pack(fill="x", padx=12, pady=1)
                donmus_yazi = ", ".join(v["donmus_uygulamalar"]) if v["donmus_uygulamalar"] else "Yok (tüm pencereler yanıt veriyor)"
                ctk.CTkLabel(olay_kart, text=f"Yanıt Vermeyen Uygulamalar: {donmus_yazi}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=KIRMIZI if v["donmus_uygulamalar"] else YESIL).pack(fill="x", padx=12, pady=(1, 8))

                ag_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                ag_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(ag_kart, text="AĞ & İNTERNET KALİTESİ", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                ping_str = f"{v['ping_ms']} ms" if v["ping_ms"] is not None else "Bağlantı yok"
                ping_renk = YESIL if (v["ping_ms"] or 999) < 60 else (SARI if (v["ping_ms"] or 999) < 150 else KIRMIZI)
                ctk.CTkLabel(ag_kart, text=f"İnternet Gecikmesi (1.1.1.1): {ping_str}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=ping_renk).pack(fill="x", padx=12, pady=1)
                ctk.CTkLabel(ag_kart, text=f"Aktif Adaptör: {v['ag_adaptor']}", anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=1)
                ctk.CTkLabel(ag_kart, text=f"Yerel IP: {v['yerel_ip']}  •  DNS: {v['dns']}  •  Aktif Bağlantı: {v['ag_baglanti']}", anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI_SOLUK).pack(fill="x", padx=12, pady=(1, 8))

            else:
                disk_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                disk_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(disk_kart, text="DİSKLER, S.M.A.R.T. SAĞLIĞI & ALAN HARİTASI", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                for d in v["diskler"]:
                    ctk.CTkLabel(disk_kart, text=f"{d['ad']}   •   {d['bos_gb']:.1f} GB boş / {d['toplam_gb']:.1f} GB (%{int(d['yuzde'])} dolu)", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=1)
                    bar = ctk.CTkProgressBar(disk_kart, height=6, progress_color=AMBER if d["yuzde"] > 80 else MAVI, fg_color=BG_ANA)
                    bar.set(d["yuzde"] / 100.0)
                    bar.pack(fill="x", padx=12, pady=(2, 6))
                for fd in v["fiziksel_diskler"]:
                    f_renk = YESIL if fd["saglik"].lower() in {"healthy", "sağlıklı"} else SARI
                    ctk.CTkLabel(disk_kart, text=f"S.M.A.R.T.: {fd['ad']} ({fd['tip']})  •  Durum: {fd['saglik']}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"), text_color=f_renk).pack(fill="x", padx=12, pady=1)
                harita_str = "   •   ".join(f"{k}: {val:.2f} GB" for k, val in v["klasor_haritasi"].items())
                ctk.CTkLabel(disk_kart, text=harita_str, anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=10), text_color=YAZI_SOLUK).pack(fill="x", padx=12, pady=(4, 8))

                dev_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                dev_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(dev_kart, text="DEV DOSYA AVCISI (100 MB ÜSTÜ İLK 5)", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                if v["dev_dosyalar"]:
                    for dd in v["dev_dosyalar"]:
                        boyut_str = f"{dd['gb']:.2f} GB" if dd["gb"] >= 1 else f"{int(dd['gb'] * 1024)} MB"
                        ctk.CTkLabel(dev_kart, text=f"• {dd['ad']}  ({dd['klasor']})  —  {boyut_str}", anchor="w", wraplength=610, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=1)
                else:
                    ctk.CTkLabel(dev_kart, text="Kullanıcı klasörlerinde 100 MB üstü dosya bulunmadı.", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI_SOLUK).pack(fill="x", padx=12, pady=2)
                ctk.CTkLabel(dev_kart, text="", height=6).pack()

                top_satir = ctk.CTkFrame(icerik, fg_color="transparent")
                top_satir.pack(fill="x", padx=6, pady=6)
                top_satir.grid_columnconfigure(0, weight=1)
                top_satir.grid_columnconfigure(1, weight=1)

                ram_kart = ctk.CTkFrame(top_satir, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                ram_kart.grid(row=0, column=0, padx=(0, 4), sticky="nsew")
                ctk.CTkLabel(ram_kart, text="EN ÇOK RAM (TOP 5)", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                for ad, mb in v["ram_top5"]:
                    boyut_str = f"{mb / 1024:.2f} GB" if mb >= 1024 else f"{int(mb)} MB"
                    ctk.CTkLabel(ram_kart, text=f"• {ad}: {boyut_str}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=2)
                ctk.CTkLabel(ram_kart, text="", height=6).pack()

                cpu_kart = ctk.CTkFrame(top_satir, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                cpu_kart.grid(row=0, column=1, padx=(4, 0), sticky="nsew")
                ctk.CTkLabel(cpu_kart, text="EN ÇOK CPU (TOP 5)", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                if v["cpu_top5"]:
                    for ad, yuzde in v["cpu_top5"]:
                        ctk.CTkLabel(cpu_kart, text=f"• {ad}: %{yuzde:.1f}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=12, pady=2)
                else:
                    ctk.CTkLabel(cpu_kart, text="Anlık yoğun CPU yükü yok.", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI_SOLUK).pack(fill="x", padx=12, pady=2)
                ctk.CTkLabel(cpu_kart, text="", height=6).pack()

                bas_kart = ctk.CTkFrame(icerik, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=12)
                bas_kart.pack(fill="x", padx=6, pady=6)
                ctk.CTkLabel(bas_kart, text=f"BAŞLANGIÇ PROGRAMLARI ({len(v['baslangic'])} adet)", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(fill="x", padx=12, pady=(8, 4))
                if v["baslangic"]:
                    for item in v["baslangic"]:
                        ctk.CTkLabel(bas_kart, text=f"• {item['ad']}  ({item['kaynak']})", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI).pack(fill="x", padx=14, pady=1)
                else:
                    ctk.CTkLabel(bas_kart, text="Başlangıçta kayıtlı ek program yok.", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI_SOLUK).pack(fill="x", padx=12, pady=2)
                ctk.CTkLabel(bas_kart, text="", height=6).pack()

        for idx, (k, yazi) in enumerate([("genel", "GENEL & DONANIM"), ("guvenlik", "GÜVENLİK & AĞ"), ("depolama", "DEPOLAMA & SÜREÇLER")]):
            b = ctk.CTkButton(
                sekme_bar,
                text=yazi,
                height=32,
                corner_radius=10,
                fg_color=MAVI if k == "genel" else BG_IC,
                hover_color="#9333EA",
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                command=lambda s=k: sekme_ciz(s),
            )
            b.grid(row=0, column=idx, padx=3, sticky="ew")
            sekme_butonlari[k] = b

        def indirilenleri_ac() -> None:
            v = son_veri["veri"]
            if v and v.get("indirilenler_yol") and os.path.isdir(v["indirilenler_yol"]):
                os.startfile(v["indirilenler_yol"])

        def temp_temizle() -> None:
            durum_lbl.configure(text="Temp temizleniyor...", text_color=SARI)

            def _is() -> None:
                msg = pc_temp_temizle()
                self.after(0, lambda: [durum_lbl.configure(text=msg, text_color=YESIL), yukle()])

            threading.Thread(target=_is, daemon=True).start()

        def dns_temizle() -> None:
            def _is() -> None:
                msg = pc_dns_temizle()
                self.after(0, lambda: durum_lbl.configure(text=msg, text_color=YESIL))

            threading.Thread(target=_is, daemon=True).start()

        def jarvise_yorumlat() -> None:
            v = son_veri["veri"]
            if not v:
                return
            ozet_istek = (
                f"Az önce yaptığım PC sağlık taraması sonuçlarını değerlendir ve bana en önemli 2-3 aksiyon önerisini ver: "
                f"Puan {v['puan']}/100 ({v['durum']}), {v['trend']}. CPU %{int(v['cpu_yuzde'])}, RAM %{int(v['ram'])}, "
                f"Güç planı {v['guc_plani']}, başlangıçta {len(v['baslangic'])} program, Temp {v['temp_gb']:.1f} GB, "
                f"uyarılar: {', '.join(v['uyarilar'])}."
            )
            self.mesaj_ekle("SİSTEM", "PC Sağlık Karnesi Jarvis'e yorumlatılıyor...", "sys", kaydet=False)
            threading.Thread(target=self._jarvis_yanitla, args=(ozet_istek,), daemon=True).start()
            durum_lbl.configure(text="Jarvis ana ekranda yorumluyor...", text_color=CYAN)

        def raporu_kaydet() -> None:
            v = son_veri["veri"]
            if not v:
                return
            yol = filedialog.asksaveasfilename(
                parent=pencere,
                title="Sağlık Raporunu Kaydet",
                defaultextension=".txt",
                initialfile=f"Jarvis_PC_Karne_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                filetypes=[("Metin Dosyası", "*.txt")],
            )
            if not yol:
                return
            satirlar = [
                f"J.A.R.V.I.S PC SAĞLIK KARNESİ ({datetime.now().strftime('%d.%m.%Y %H:%M')})",
                f"Puan: {v['puan']}/100 ({v['durum']}) | {v['trend']}",
                f"Sistem: {v['os_bilgi']} | Açık Süre: {v['acik_sure']} | Son Açılış: {v['son_acilis']}",
                f"CPU: {v['cpu_model']} (%{int(v['cpu_yuzde'])}, {v['cpu_ghz']}) | Sıcaklık: {v['sicaklik']}",
                f"RAM: {v['ram_kullanilan_gb']:.1f}/{v['ram_toplam_gb']:.1f} GB (%{int(v['ram'])}) | {v['ram_slot_bilgi']}",
                f"GPU: {v['gpu_model']} | Ekran: {v['ekran_bilgi']} | Anakart: {v['anakart']}",
                f"Güç Planı: {v['guc_plani']} | Batarya: {v['pil_bilgi']}",
                f"Güvenlik: Defender={v['guvenlik']['defender']} | Firewall={v['guvenlik']['firewall']} | TPM={v['tpm_durum']}",
                f"Olaylar (7G): Kritik={v['olaylar']['kritik']}, Hata={v['olaylar']['hata']}, Ani Kapanma={v['olaylar']['ani_kapanma']}",
                f"Ağ: {v['ag_adaptor']} | IP={v['yerel_ip']} | DNS={v['dns']} | Ping={v['ping_ms']} ms",
                "",
                "TEŞHİS:",
                *[f"- {u}" for u in v["uyarilar"]],
                "",
                "DİSKLER:",
                *[f"- {d['ad']}: {d['bos_gb']:.1f} GB boş / {d['toplam_gb']:.1f} GB (%{int(d['yuzde'])})" for d in v["diskler"]],
                "",
                "BAŞLANGIÇ PROGRAMLARI:",
                *[f"- {b['ad']} ({b['kaynak']})" for b in v["baslangic"]],
            ]
            with open(yol, "w", encoding="utf-8") as f:
                f.write("\n".join(satirlar))
            durum_lbl.configure(text=f"Rapor kaydedildi: {os.path.basename(yol)}", text_color=YESIL)

        def yukle() -> None:
            for w in ust_sabit.winfo_children():
                w.destroy()
            son_veri["veri"] = None
            sekme_ciz()

            def _cek() -> None:
                v = pc_saglik_verileri()
                son_veri["veri"] = v

                def _ciz_ust() -> None:
                    for w in ust_sabit.winfo_children():
                        w.destroy()

                    puan = v["puan"]
                    puan_renk = YESIL if puan >= 70 else (SARI if puan >= 50 else KIRMIZI)

                    skor_kart = ctk.CTkFrame(ust_sabit, fg_color=BG_IC, border_color=puan_renk, border_width=1, corner_radius=12)
                    skor_kart.pack(fill="x", pady=(0, 6))

                    skor_bas = ctk.CTkFrame(skor_kart, fg_color="transparent")
                    skor_bas.pack(fill="x", padx=14, pady=(8, 4))
                    ctk.CTkLabel(skor_bas, text=f"{puan} / 100  •  {v['durum']}", font=ctk.CTkFont(family=FONT_ANA, size=20, weight="bold"), text_color=puan_renk).pack(side="left")
                    ctk.CTkLabel(skor_bas, text=v["trend"], font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(side="right")

                    for u in v["uyarilar"][:4]:
                        u_renk = YESIL if len(v["uyarilar"]) == 1 and puan >= 85 else SARI
                        ikon = "✓" if u_renk == YESIL else "⚠"
                        ctk.CTkLabel(skor_kart, text=f"{ikon}  {u}", anchor="w", justify="left", wraplength=630, font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=u_renk).pack(fill="x", padx=14, pady=1)
                    ctk.CTkLabel(skor_kart, text="", height=4).pack()

                    mini_bar = ctk.CTkFrame(ust_sabit, fg_color="transparent")
                    mini_bar.pack(fill="x")
                    for idx in range(4):
                        mini_bar.grid_columnconfigure(idx, weight=1)

                    c_disk = v["diskler"][0] if v["diskler"] else {"ad": "Disk", "yuzde": 0, "bos_gb": 0}
                    guv_ok = v["guvenlik"]["defender"] == "Aktif" and v["guvenlik"]["firewall"] == "Aktif"
                    ozetler = [
                        ("CPU", f"%{int(v['cpu_yuzde'])}", v["cpu_ghz"], AMBER if v["cpu_yuzde"] > 80 else CYAN),
                        ("RAM", f"%{int(v['ram'])}", f"{v['ram_kullanilan_gb']:.1f}/{v['ram_toplam_gb']:.0f} GB", AMBER if v["ram"] > 80 else CYAN),
                        (f"DİSK ({c_disk['ad']})", f"%{int(c_disk['yuzde'])}", f"{c_disk['bos_gb']:.0f} GB boş", AMBER if c_disk["yuzde"] > 85 else CYAN),
                        ("GÜVENLİK", "AKTİF" if guv_ok else "DİKKAT", f"Ping: {v['ping_ms'] or '--'} ms", YESIL if guv_ok else KIRMIZI),
                    ]
                    for idx, (baslik, ana, alt, rnk) in enumerate(ozetler):
                        kutu = ctk.CTkFrame(mini_bar, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=10)
                        kutu.grid(row=0, column=idx, padx=3, sticky="nsew")
                        ctk.CTkLabel(kutu, text=baslik, font=ctk.CTkFont(family=FONT_ANA, size=9, weight="bold"), text_color=YAZI_SOLUK).pack(pady=(5, 0))
                        ctk.CTkLabel(kutu, text=ana, font=ctk.CTkFont(family=FONT_ANA, size=14, weight="bold"), text_color=rnk).pack()
                        ctk.CTkLabel(kutu, text=alt, font=ctk.CTkFont(family=FONT_ANA, size=9), text_color=YAZI_SOLUK).pack(pady=(0, 5))

                    sekme_ciz()

                self.after(0, _ciz_ust)

            threading.Thread(target=_cek, daemon=True).start()

        buton_list = [
            ("Yenile", MAVI, YAZI, yukle),
            ("Jarvis'e Yorumlat", BG_IC, CYAN, jarvise_yorumlat),
            ("Temp Temizle", BG_IC, CYAN, temp_temizle),
            ("DNS Temizle", BG_IC, CYAN, dns_temizle),
            ("İndirilenler Aç", BG_IC, CYAN, indirilenleri_ac),
            ("Raporu Kaydet", BG_IC, YESIL, raporu_kaydet),
        ]
        for idx, (metin, bg, fg, cmd) in enumerate(buton_list):
            ctk.CTkButton(
                alt_bar,
                text=metin,
                height=30,
                corner_radius=8,
                fg_color=bg,
                hover_color="#9333EA" if bg == MAVI else BG_HOVER,
                border_color=CYAN_KOYU,
                border_width=1,
                text_color=fg,
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                command=cmd,
            ).grid(row=idx // 3, column=idx % 3, padx=3, pady=2, sticky="ew")

        yukle()