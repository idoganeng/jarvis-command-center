import threading
import time
from datetime import datetime, timedelta
import customtkinter as ctk

from voice import konus
from tools import (
    aktif_uygulama_bul,
    ekran_kural_kontrol,
    ekran_kurallari_kaydet,
    ekran_kurallari_yukle,
    ekran_limiti_ekle,
    ekran_saat_yasagi_ekle,
    ekran_suresi_ekle,
    ekran_suresi_kaydet,
    ekran_suresi_yukle,
    pencere_kontrol,
    sure_formatla,
)
from .tema import (
    BG_ANA,
    BG_IC,
    BG_KART,
    CYAN,
    CYAN_KOYU,
    FONT_ANA,
    KIRMIZI,
    MAVI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
)


class EkranPaneliMixin:
    def _ekran_tampon_kaydet(self) -> None:
        if self._ekran_tampon:
            ekran_suresi_ekle(self._ekran_tampon)
            self._ekran_tampon.clear()

    def _ekran_suresi_izle(self) -> None:
        if self._kapaniyor:
            return
        app = aktif_uygulama_bul()
        if app:
            self._ekran_tampon[app] = self._ekran_tampon.get(app, 0) + 5
            self._ekran_sayac += 1
            if self._ekran_sayac >= 6:
                self._ekran_tampon_kaydet()
                self._ekran_sayac = 0

            ihlal = ekran_kural_kontrol(app, self._ekran_tampon)
            if ihlal and (time.time() - self._son_limit_uyari.get(app, 0.0)) >= 20:
                self._son_limit_uyari[app] = time.time()
                aks = ihlal["kural"].get("aksiyon", "kucult")
                if aks == "kucult":
                    pencere_kontrol("kucult")
                elif aks == "kapat":
                    pencere_kontrol("kapat")

                self.uykuda = False
                self.deiconify()
                self.lift()
                self.focus_force()
                self.mesaj_ekle("DİJİTAL İRADE", ihlal["mesaj"], "sys", kaydet=False)
                if self.sesli_yanit_var.get():
                    threading.Thread(target=konus, args=(ihlal["mesaj"],), daemon=True).start()

        self.after(5000, self._ekran_suresi_izle)

    def _ekran_suresi_paneli_ac(self) -> None:
        self._ekran_tampon_kaydet()
        if self.ekran_penceresi is not None and self.ekran_penceresi.winfo_exists():
            self.ekran_penceresi.lift()
            self.ekran_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // EKRAN SÜRESİ & LİMİTLER")
        pencere.geometry("580x640")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.ekran_penceresi = pencere

        ctk.CTkLabel(
            pencere,
            text="EKRAN SÜRESİ & DİJİTAL İRADE",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(pady=(14, 8))

        ana_sekme = ctk.CTkFrame(pencere, fg_color="transparent")
        ana_sekme.pack(fill="x", padx=14, pady=(0, 8))
        ana_sekme.grid_columnconfigure(0, weight=1)
        ana_sekme.grid_columnconfigure(1, weight=1)

        govde = ctk.CTkFrame(pencere, fg_color="transparent")
        govde.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        sekme_btn = {}

        def sure_sekmesi_ciz() -> None:
            for w in govde.winfo_children():
                w.destroy()

            sekme_bar = ctk.CTkFrame(govde, fg_color="transparent")
            sekme_bar.pack(fill="x", pady=(0, 8))
            for i in range(3):
                sekme_bar.grid_columnconfigure(i, weight=1)

            toplam_lbl = ctk.CTkLabel(govde, text="Toplam: 0 dk", font=ctk.CTkFont(family=FONT_ANA, size=14, weight="bold"), text_color=YESIL)
            toplam_lbl.pack(pady=(0, 6))

            liste = ctk.CTkScrollableFrame(govde, fg_color=BG_KART, border_color=CYAN_KOYU, border_width=1, corner_radius=14)
            liste.pack(fill="both", expand=True, pady=(0, 10))

            secili_donem = {"ad": "bugun"}
            butonlar = {}

            def goster(donem: str | None = None) -> None:
                if donem:
                    secili_donem["ad"] = donem
                self._ekran_tampon_kaydet()
                veri = ekran_suresi_yukle()
                bugun = datetime.now().date()

                for k, btn in butonlar.items():
                    btn.configure(fg_color=MAVI if k == secili_donem["ad"] else BG_IC)

                if secili_donem["ad"] == "dun":
                    tarihler = [(bugun - timedelta(days=1)).strftime("%Y-%m-%d")]
                elif secili_donem["ad"] == "hafta":
                    hafta_basi = bugun - timedelta(days=bugun.weekday())
                    tarihler = [(hafta_basi + timedelta(days=i)).strftime("%Y-%m-%d") for i in range((bugun - hafta_basi).days + 1)]
                else:
                    tarihler = [bugun.strftime("%Y-%m-%d")]

                toplamlar: dict[str, int] = {}
                for t in tarihler:
                    for app, sn in veri.get(t, {}).items():
                        toplamlar[app] = toplamlar.get(app, 0) + int(sn)

                genel = sum(toplamlar.values())
                toplam_lbl.configure(text=f"Toplam Ekran Süresi: {sure_formatla(genel)}")

                for w in liste.winfo_children():
                    w.destroy()

                if not toplamlar:
                    ctk.CTkLabel(liste, text="Bu dönem için henüz kayıt yok.", font=ctk.CTkFont(family=FONT_ANA, size=12), text_color=YAZI_SOLUK).pack(pady=30)
                    return

                sirali = sorted(toplamlar.items(), key=lambda x: x[1], reverse=True)
                for app, sn in sirali:
                    oran = sn / max(1, genel)
                    kart = ctk.CTkFrame(liste, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=10)
                    kart.pack(fill="x", padx=6, pady=4)

                    ust = ctk.CTkFrame(kart, fg_color="transparent")
                    ust.pack(fill="x", padx=10, pady=(6, 2))
                    ctk.CTkLabel(ust, text=app, font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=YAZI).pack(side="left")
                    ctk.CTkLabel(ust, text=f"{sure_formatla(sn)}  •  %{int(oran * 100)}", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=CYAN).pack(side="right")

                    bar = ctk.CTkProgressBar(kart, height=6, progress_color=MAVI, fg_color=BG_ANA)
                    bar.set(oran)
                    bar.pack(fill="x", padx=10, pady=(2, 8))

            for idx, (k, yazi) in enumerate([("bugun", "BUGÜN"), ("dun", "DÜN"), ("hafta", "BU HAFTA")]):
                b = ctk.CTkButton(
                    sekme_bar,
                    text=yazi,
                    height=32,
                    corner_radius=10,
                    fg_color=MAVI if k == "bugun" else BG_IC,
                    hover_color="#9333EA",
                    font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                    command=lambda d=k: goster(d),
                )
                b.grid(row=0, column=idx, padx=4, sticky="ew")
                butonlar[k] = b

            alt_btn = ctk.CTkFrame(govde, fg_color="transparent")
            alt_btn.pack(fill="x")
            ctk.CTkButton(alt_btn, text="Yenile", width=110, height=32, corner_radius=10, fg_color=MAVI, hover_color="#9333EA", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), command=lambda: goster()).pack(side="left")

            def bugunu_sifirla() -> None:
                self._ekran_tampon.clear()
                v = ekran_suresi_yukle()
                v.pop(datetime.now().strftime("%Y-%m-%d"), None)
                ekran_suresi_kaydet(v)
                goster("bugun")

            ctk.CTkButton(alt_btn, text="Bugünü Sıfırla", width=120, height=32, corner_radius=10, fg_color="#3B1228", hover_color="#5C1A3D", text_color="#F9A8D4", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), command=bugunu_sifirla).pack(side="right")
            goster("bugun")

        def limit_sekmesi_ciz() -> None:
            for w in govde.winfo_children():
                w.destroy()

            ekle_kart = self._kart(govde)
            ekle_kart.pack(fill="x", pady=(0, 8))

            satir1 = ctk.CTkFrame(ekle_kart, fg_color="transparent")
            satir1.pack(fill="x", padx=10, pady=(10, 4))
            app_giris = ctk.CTkEntry(satir1, placeholder_text="Uygulama/Site (örn: YouTube, Steam, Instagram)", fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
            app_giris.pack(side="left", fill="x", expand=True, padx=(0, 6))

            aks_menu = ctk.CTkOptionMenu(
                satir1,
                values=["Küçült", "Kapat", "Sadece Uyar"],
                width=125,
                fg_color=BG_IC,
                button_color=MAVI,
                button_hover_color="#9333EA",
                font=ctk.CTkFont(family=FONT_ANA, size=11),
            )
            aks_menu.pack(side="right")

            satir2 = ctk.CTkFrame(ekle_kart, fg_color="transparent")
            satir2.pack(fill="x", padx=10, pady=(4, 10))

            tip_menu = ctk.CTkOptionMenu(
                satir2,
                values=["Günlük Süre (Dk)", "Saat Yasağı"],
                width=145,
                fg_color=BG_IC,
                button_color=MAVI,
                button_hover_color="#9333EA",
                font=ctk.CTkFont(family=FONT_ANA, size=11),
            )
            tip_menu.pack(side="left", padx=(0, 6))

            deger_giris = ctk.CTkEntry(satir2, placeholder_text="Dakika (örn: 60) veya 01:00-07:00", fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
            deger_giris.pack(side="left", fill="x", expand=True, padx=(0, 6))

            liste = ctk.CTkScrollableFrame(govde, fg_color=BG_KART, border_color=CYAN_KOYU, border_width=1, corner_radius=14)
            liste.pack(fill="both", expand=True)

            def kural_sil(kid: int) -> None:
                kurallar = [k for k in ekran_kurallari_yukle() if k.get("id") != kid]
                ekran_kurallari_kaydet(kurallar)
                listeyi_yenile()

            def listeyi_yenile() -> None:
                self._ekran_tampon_kaydet()
                for w in liste.winfo_children():
                    w.destroy()
                kurallar = ekran_kurallari_yukle()
                if not kurallar:
                    ctk.CTkLabel(liste, text="Henüz limit kuralı eklenmedi.", font=ctk.CTkFont(family=FONT_ANA, size=12), text_color=YAZI_SOLUK).pack(pady=30)
                    return

                bugun_veri = ekran_suresi_yukle().get(datetime.now().strftime("%Y-%m-%d"), {})
                for k in kurallar:
                    kart = ctk.CTkFrame(liste, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=10)
                    kart.pack(fill="x", padx=6, pady=4)

                    ust = ctk.CTkFrame(kart, fg_color="transparent")
                    ust.pack(fill="x", padx=10, pady=(6, 4))

                    aks_ad = {"kucult": "Küçült", "kapat": "Kapat", "uyar": "Uyar"}.get(k.get("aksiyon", "kucult"), "Küçült")
                    if k.get("tip") == "saat":
                        bilgi = f"Saat Yasağı: {k['baslangic']} - {k['bitis']}  •  {aks_ad}"
                    else:
                        kullanilan_sn = sum(int(sn) for ad, sn in bugun_veri.items() if k["uygulama"].lower() in ad.lower())
                        bilgi = f"{kullanilan_sn // 60} / {k['limit_dk']} dk  •  {aks_ad}"

                    sol = ctk.CTkFrame(ust, fg_color="transparent")
                    sol.pack(side="left", fill="x", expand=True)
                    ctk.CTkLabel(sol, text=k["uygulama"], anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=YAZI).pack(fill="x")
                    ctk.CTkLabel(sol, text=bilgi, anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=10), text_color=CYAN).pack(fill="x")

                    ctk.CTkButton(
                        ust,
                        text="Sil",
                        width=48,
                        height=28,
                        corner_radius=8,
                        fg_color="#3B1228",
                        hover_color="#5C1A3D",
                        text_color="#F9A8D4",
                        font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                        command=lambda kid=k["id"]: kural_sil(kid),
                    ).pack(side="right")

                    if k.get("tip") == "sure" and k.get("limit_dk", 0) > 0:
                        oran = min(1.0, (kullanilan_sn / 60.0) / k["limit_dk"])
                        bar = ctk.CTkProgressBar(kart, height=5, progress_color=KIRMIZI if oran >= 1.0 else MAVI, fg_color=BG_ANA)
                        bar.set(oran)
                        bar.pack(fill="x", padx=10, pady=(0, 8))

            def kural_ekle() -> None:
                app_ad = app_giris.get().strip()
                deg = deger_giris.get().strip()
                if not app_ad or not deg:
                    return
                aks_map = {"Küçült": "kucult", "Kapat": "kapat", "Sadece Uyar": "uyar"}
                aks = aks_map.get(aks_menu.get(), "kucult")

                if tip_menu.get() == "Saat Yasağı":
                    if "-" not in deg:
                        return
                    bas, bit = [p.strip() for p in deg.split("-", 1)]
                    ekran_saat_yasagi_ekle(app_ad, bas, bit, aks)
                else:
                    if not deg.isdigit():
                        return
                    ekran_limiti_ekle(app_ad, int(deg), aks)

                app_giris.delete(0, "end")
                deger_giris.delete(0, "end")
                listeyi_yenile()

            ctk.CTkButton(
                satir2,
                text="+ EKLE",
                width=78,
                corner_radius=8,
                fg_color=MAVI,
                hover_color="#9333EA",
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                command=kural_ekle,
            ).pack(side="right")

            deger_giris.bind("<Return>", lambda _e: kural_ekle())
            listeyi_yenile()

        def ana_sekme_degistir(secim: str) -> None:
            for k, b in sekme_btn.items():
                b.configure(fg_color=MAVI if k == secim else BG_IC)
            if secim == "sure":
                sure_sekmesi_ciz()
            else:
                limit_sekmesi_ciz()

        for idx, (k, yazi) in enumerate([("sure", "EKRAN SÜRESİ"), ("limit", "LİMİTLER & KURALLAR")]):
            b = ctk.CTkButton(
                ana_sekme,
                text=yazi,
                height=34,
                corner_radius=10,
                fg_color=MAVI if k == "sure" else BG_IC,
                hover_color="#9333EA",
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                command=lambda s=k: ana_sekme_degistir(s),
            )
            b.grid(row=0, column=idx, padx=4, sticky="ew")
            sekme_btn[k] = b

        sure_sekmesi_ciz()