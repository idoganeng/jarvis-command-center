# J.A.R.V.I.S Command Center 3D

Windows için geliştirilmiş; sesli etkileşim, 3D holografik arayüz, sistem izleme, el hareketiyle kontrol ve Gemini tabanlı araç çağrılarını bir araya getiren kişisel masaüstü asistanı.

## Özellikler

- **Sesli ve Yazılı Asistan**: Google Gemini (`gemini-3.5-flash-lite`) ile Türkçe sohbet, `edge-tts` sesli yanıt ve uyandırma kelimesi desteği (`jarvis`).
- **3D Command Center Arayüzü**: `customtkinter` tabanlı, 15 farklı temaya sahip masaüstü paneli, 3D holografik küre ve canlı ses dalgası.
- **Sistem İzleme ve Sağlık Paneli**: CPU, RAM, disk, pil, ağ hızı ve 16 maddelik Windows sağlık/teşhis özeti.
- **Ek Özellikler**: Hava durumu, haber bülteni, canlı piyasalar, harcama takibi, ekran süresi takibi, veri analizi (`pandas`/`matplotlib`), notlar, canlı maç skorları ve MediaPipe el kontrolü.
- **İsteğe Bağlı Gmail Bildirimi**: IMAP üzerinden yalnızca okunmamış mail sayısını gösterir.

## Gereksinimler

- Windows 10/11 (Windows API ve WinRT medya kontrolleri nedeniyle)
- Python 3.10+
- Google Gemini API anahtarı

## Kurulum

```powershell
git clone https://github.com/idoganeng/jarvis-command-center.git
cd jarvis-command-center
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

`.env.example` dosyasını `.env` olarak kopyalayıp kendi Gemini API anahtarını gir:

```powershell
Copy-Item .env.example .env
```

```env
GEMINI_API_KEY=buraya_kendi_gemini_api_anahtarini_yaz
```

## Çalıştırma

Grafik arayüz (önerilen):

```powershell
python gui.py
```

Konsol / sesli mod:

```powershell
python main.py
```

> El kontrolü özelliği ilk çalıştırmada MediaPipe `hand_landmarker.task` model dosyasını otomatik indirir.

## Gizlilik ve Güvenlik Notları

- `.env` ve kişisel verilerin tutulduğu `ayarlar.json`, `hafiza.json`, `harcamalar.json`, `ekran_suresi.json`, `saglik_gecmisi.json`, `notlar.txt` ve `jarvis.log*` dosyaları `.gitignore` ile hariç tutulmuştur.
- Gmail bildirim özelliği için normal şifren yerine **Google Uygulama Şifresi** kullan ve `ayarlar.json` dosyasını hiçbir zaman paylaşma veya commit etme.
