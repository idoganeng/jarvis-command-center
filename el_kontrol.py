import math
import os
import threading
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
import pyautogui

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_DOSYASI = "hand_landmarker.task"
PENCERE_ADI = "JARVIS // EL KONTROL"

EL_BAGLANTILARI = (
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (0, 17), (17, 18), (18, 19), (19, 20),
)
PARMAK_UCLARI = {4, 8, 12, 16, 20}


class ElKontrolYoneticisi:
    def __init__(self) -> None:
        self.calisiyor = False
        self._thread: threading.Thread | None = None

    def aktif_mi(self) -> bool:
        return self.calisiyor

    def baslat(self, bilgi_callback=None) -> None:
        if self.calisiyor:
            return
        self.calisiyor = True
        self._thread = threading.Thread(target=self._dongu, args=(bilgi_callback,), daemon=True)
        self._thread.start()

    def durdur(self) -> None:
        self.calisiyor = False

    def _model_hazirla(self, bilgi_callback=None) -> str | None:
        if os.path.exists(MODEL_DOSYASI):
            return MODEL_DOSYASI
        try:
            if bilgi_callback:
                bilgi_callback("El takip modeli indiriliyor (7.5 MB, tek seferlik)...")
            urllib.request.urlretrieve(MODEL_URL, MODEL_DOSYASI)
            return MODEL_DOSYASI
        except Exception as e:
            if bilgi_callback:
                bilgi_callback(f"Model indirilemedi: {e}")
            return None

    def _iskelet_ciz(self, kare, el, w: int, h: int, ana_el: bool = True) -> None:
        cizgi_renk = (237, 58, 124) if ana_el else (160, 120, 80)
        nokta_renk = (252, 132, 192) if ana_el else (200, 180, 120)

        for a, b in EL_BAGLANTILARI:
            x1, y1 = int(el[a].x * w), int(el[a].y * h)
            x2, y2 = int(el[b].x * w), int(el[b].y * h)
            cv2.line(kare, (x1, y1), (x2, y2), cizgi_renk, 2)

        for idx, nokta in enumerate(el):
            cx, cy = int(nokta.x * w), int(nokta.y * h)
            yaricap = 8 if idx in PARMAK_UCLARI else 4
            renk = (255, 243, 245) if idx in PARMAK_UCLARI else nokta_renk
            cv2.circle(kare, (cx, cy), yaricap, renk, -1)

    def _dongu(self, bilgi_callback=None) -> None:
        model_yolu = self._model_hazirla(bilgi_callback)
        if not model_yolu or not self.calisiyor:
            self.calisiyor = False
            return

        kamera = cv2.VideoCapture(0)
        if not kamera.isOpened():
            if bilgi_callback:
                bilgi_callback("Kamera açılamadı!")
            self.calisiyor = False
            return

        kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        secenekler = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=model_yolu),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        dedektor = vision.HandLandmarker.create_from_options(secenekler)

        cv2.namedWindow(PENCERE_ADI, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(PENCERE_ADI, 960, 540)

        ekran_w, ekran_h = pyautogui.size()
        onceki_x, onceki_y = ekran_w / 2, ekran_h / 2
        onceki_scroll_y = None
        son_tik = 0.0
        yumusatma = 2.8

        if bilgi_callback:
            bilgi_callback("Çift El Takibi aktif! İşaret: Fare | Çimdik: Tıkla | 2 Parmak: Kaydır.")

        try:
            while self.calisiyor:
                ok, kare = kamera.read()
                if not ok:
                    time.sleep(0.02)
                    continue

                kare = cv2.flip(kare, 1)
                h, w, _ = kare.shape
                rgb = cv2.cvtColor(kare, cv2.COLOR_BGR2RGB)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                sonuc = dedektor.detect_for_video(mp_img, int(time.monotonic() * 1000))

                durum = "EL ARANIYOR"
                renk = (184, 137, 149)

                cv2.rectangle(kare, (int(w * 0.16), int(h * 0.14)), (int(w * 0.84), int(h * 0.80)), (252, 132, 192), 2)

                if sonuc.hand_landmarks:
                    for idx, el_noktalari in enumerate(sonuc.hand_landmarks):
                        self._iskelet_ciz(kare, el_noktalari, w, h, ana_el=(idx == 0))

                    el = sonuc.hand_landmarks[0]
                    isaret_acik = el[8].y < el[6].y
                    orta_acik = el[12].y < el[10].y
                    yuzuk_acik = el[16].y < el[14].y

                    bx, by = int(el[4].x * w), int(el[4].y * h)
                    ix, iy = int(el[8].x * w), int(el[8].y * h)
                    cimdik_mesafe = math.hypot(el[4].x - el[8].x, el[4].y - el[8].y)
                    cimdik_renk = (153, 211, 52) if cimdik_mesafe < 0.06 else (252, 132, 192)
                    cv2.line(kare, (bx, by), (ix, iy), cimdik_renk, 3)

                    if cimdik_mesafe < 0.06:
                        durum = "SOL TIK!"
                        renk = (153, 211, 52)
                        onceki_scroll_y = None
                        if time.time() - son_tik > 0.45:
                            pyautogui.click()
                            son_tik = time.time()
                    elif isaret_acik and orta_acik and not yuzuk_acik:
                        durum = "KAYDIRMA"
                        renk = (246, 114, 244)
                        if onceki_scroll_y is not None:
                            dy = onceki_scroll_y - el[8].y
                            if abs(dy) > 0.008:
                                pyautogui.scroll(int(dy * 1400))
                        onceki_scroll_y = el[8].y
                    elif isaret_acik and not orta_acik:
                        durum = "FARE"
                        renk = (252, 132, 192)
                        onceki_scroll_y = None
                        nx = max(0.0, min(1.0, (el[8].x - 0.16) / 0.68))
                        ny = max(0.0, min(1.0, (el[8].y - 0.14) / 0.66))
                        hedef_x, hedef_y = nx * ekran_w, ny * ekran_h
                        onceki_x += (hedef_x - onceki_x) / yumusatma
                        onceki_y += (hedef_y - onceki_y) / yumusatma
                        pyautogui.moveTo(int(onceki_x), int(onceki_y))
                    else:
                        durum = "BEKLEME"
                        onceki_scroll_y = None

                    el_sayisi = len(sonuc.hand_landmarks)
                    cv2.putText(kare, f"{durum} ({el_sayisi} EL)", (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.1, renk, 3)
                else:
                    cv2.putText(kare, durum, (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.1, renk, 3)

                cv2.imshow(PENCERE_ADI, kare)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    self.calisiyor = False
                    break
        finally:
            kamera.release()
            cv2.destroyAllWindows()
            dedektor.close()
            self.calisiyor = False