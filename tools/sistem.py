import ctypes
import json
import os
import re
import subprocess
from datetime import datetime


def saat_ve_tarih() -> str:
    """Anlık yerel saat ve tarih bilgisini döndürür."""
    simdi = datetime.now()
    return simdi.strftime("%d.%m.%Y %H:%M:%S")


def uygulama_ac(uygulama_adi: str) -> str:
    """Windows üzerinde bilinen bir uygulamayı açar.

    Desteklenen örnekler: notepad, not defteri, calc, hesap makinesi, paint, cmd, terminal, powershell, explorer.
    """
    uygulamalar = {
        "notepad": "notepad.exe",
        "not defteri": "notepad.exe",
        "calc": "calc.exe",
        "hesap makinesi": "calc.exe",
        "paint": "mspaint.exe",
        "cmd": "cmd.exe",
        "terminal": "cmd.exe",
        "powershell": "powershell.exe",
        "dosya gezgini": "explorer.exe",
        "explorer": "explorer.exe",
    }

    hedef = uygulamalar.get(uygulama_adi.lower().strip())
    if not hedef:
        return f"'{uygulama_adi}' için tanımlı bir uygulama bulunamadı."

    subprocess.Popen(hedef)
    return f"{uygulama_adi} açıldı."


def ses_kontrol(islem: str, adim: int = 5) -> str:
    """Windows bilgisayar sesini kontrol eder.

    islem değerleri: 'artir' (sesi aç), 'azalt' (sesi kıs), 'sustur' (sesi kapat/aç).
    """
    VK_VOLUME_MUTE = 0xAD
    VK_VOLUME_DOWN = 0xAE
    VK_VOLUME_UP = 0xAF

    hedef = islem.lower().strip()
    if hedef in {"sustur", "sessiz", "kapat", "mute"}:
        ctypes.windll.user32.keybd_event(VK_VOLUME_MUTE, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_VOLUME_MUTE, 0, 2, 0)
        return "Ses durumu değiştirildi (sustur/aç)."

    if hedef in {"artir", "artır", "ac", "aç", "yukselt", "yükselt"}:
        tus = VK_VOLUME_UP
        mesaj = "Ses artırıldı."
    elif hedef in {"azalt", "kis", "kıs", "dusur", "düşür"}:
        tus = VK_VOLUME_DOWN
        mesaj = "Ses azaltıldı."
    else:
        return "Geçersiz ses komutu. 'artir', 'azalt' veya 'sustur' kullanın."

    tekrar = max(1, min(adim, 25))
    for _ in range(tekrar):
        ctypes.windll.user32.keybd_event(tus, 0, 0, 0)
        ctypes.windll.user32.keybd_event(tus, 0, 2, 0)
    return mesaj


def ses_duzeyi_ayarla(yuzde: int) -> str:
    """Bilgisayarın ses seviyesini doğrudan 0 ile 100 arasında belirtilen yüzdeye ayarlar."""
    VK_VOLUME_DOWN = 0xAE
    VK_VOLUME_UP = 0xAF

    hedef = max(0, min(int(yuzde), 100))

    # Önce sesi sıfırla (50 adım x %2 = %100 azaltma)
    for _ in range(50):
        ctypes.windll.user32.keybd_event(VK_VOLUME_DOWN, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_VOLUME_DOWN, 0, 2, 0)

    # Hedef yüzdeye çıkar
    adim = round(hedef / 2)
    for _ in range(adim):
        ctypes.windll.user32.keybd_event(VK_VOLUME_UP, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_VOLUME_UP, 0, 2, 0)

    return f"Bilgisayarın ses seviyesi %{hedef} olarak ayarlandı."


def bilgisayari_kilitle() -> str:
    """Windows oturumunu güvenli şekilde kilitler."""
    ctypes.windll.user32.LockWorkStation()
    return "Bilgisayar kilitlendi."


# ================= WINDOWS HIZLI KONTROLLER (İZİNLİ FONKSİYONLAR) =================


def parlaklik_ayarla(yuzde: int) -> str:
    """Dizüstü bilgisayar ekran parlaklığını 0 ile 100 arasında ayarlar."""
    hedef = max(0, min(100, int(yuzde)))
    komut = f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{hedef})"
    try:
        sonuc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", komut],
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=0x08000000,
        )
        if sonuc.returncode == 0:
            return f"Ekran parlaklığı %{hedef} olarak ayarlandı."
        return "Bu ekranda parlaklık ayarı desteklenmiyor (masaüstü monitör olabilir)."
    except Exception:
        return "Ekran parlaklığı ayarlanamadı."


def ekran_goruntusu_al() -> str:
    """Anlık ekran görüntüsü alıp Masaüstü klasörüne PNG olarak kaydeder."""
    try:
        from PIL import ImageGrab

        olasi_yollar = [
            os.path.join(os.path.expanduser("~"), "OneDrive", "Masaüstü"),
            os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
            os.path.join(os.path.expanduser("~"), "Desktop"),
            os.path.join(os.path.expanduser("~"), "Masaüstü"),
        ]
        hedef_klasor = next((y for y in olasi_yollar if os.path.isdir(y)), os.getcwd())
        dosya_adi = f"Jarvis_Ekran_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        tam_yol = os.path.join(hedef_klasor, dosya_adi)
        ImageGrab.grab().save(tam_yol)
        return f"Ekran görüntüsü kaydedildi: {dosya_adi}"
    except Exception as e:
        return f"Ekran görüntüsü alınamadı: {e}"


def cop_kutusunu_bosalt() -> str:
    """Windows Geri Dönüşüm Kutusu'nu onay penceresi olmadan temizler."""
    try:
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x07)
        return "Çöp kutusu tamamen boşaltıldı."
    except Exception:
        return "Çöp kutusu boşaltılamadı veya zaten boş."


def guc_kontrol(islem: str, dakika: int = 0) -> str:
    """Bilgisayar güç işlemlerini yönetir: 'uyku', 'kapat', 'yeniden_baslat', 'iptal'."""
    hedef = islem.lower().strip()
    if hedef in {"uyku", "sleep", "uyut"}:
        subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
        return "Bilgisayar uyku moduna alınıyor."
    if hedef in {"iptal", "kapatma_iptal", "cancel"}:
        subprocess.run(["shutdown", "/a"], creationflags=0x08000000)
        return "Planlanmış kapatma veya yeniden başlatma iptal edildi."
    if hedef in {"kapat", "shutdown"}:
        sn = max(5, int(dakika) * 60)
        subprocess.run(["shutdown", "/s", "/t", str(sn)], creationflags=0x08000000)
        return (
            f"Bilgisayar {dakika} dakika sonra kapatılacak."
            if dakika > 0
            else "Bilgisayar 5 saniye içinde kapatılıyor."
        )
    if hedef in {"yeniden_baslat", "restart", "reboot"}:
        sn = max(5, int(dakika) * 60)
        subprocess.run(["shutdown", "/r", "/t", str(sn)], creationflags=0x08000000)
        return (
            f"Bilgisayar {dakika} dakika sonra yeniden başlatılacak."
            if dakika > 0
            else "Bilgisayar 5 saniye içinde yeniden başlatılıyor."
        )
    return (
        "Geçersiz güç komutu. 'uyku', 'kapat', 'yeniden_baslat' veya 'iptal' kullanın."
    )


def masaustunu_goster() -> str:
    """Açık tüm pencereleri küçülterek masaüstünü gösterir."""
    VK_LWIN = 0x5B
    VK_D = 0x44
    user32 = ctypes.windll.user32
    user32.keybd_event(VK_LWIN, 0, 0, 0)
    user32.keybd_event(VK_D, 0, 0, 0)
    user32.keybd_event(VK_D, 0, 2, 0)
    user32.keybd_event(VK_LWIN, 0, 2, 0)
    return "Masaüstü gösterildi."


def pencere_kontrol(islem: str) -> str:
    """Öndeki aktif pencereyi kontrol eder: 'kucult', 'tam_ekran', 'normal', 'kapat'."""
    user32 = ctypes.windll.user32
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return "Aktif pencere bulunamadı."

    hedef = islem.lower().strip()
    if hedef in {"kucult", "küçült", "minimize", "indir"}:
        user32.ShowWindow(hwnd, 6)
        return "Aktif pencere küçültüldü."
    if hedef in {"tam_ekran", "buyut", "büyüt", "maximize"}:
        user32.ShowWindow(hwnd, 3)
        return "Aktif pencere tam ekran yapıldı."
    if hedef in {"normal", "geri_al", "restore"}:
        user32.ShowWindow(hwnd, 9)
        return "Pencere normal boyuta döndürüldü."
    if hedef in {"kapat", "close"}:
        user32.PostMessageW(hwnd, 0x0010, 0, 0)
        return "Aktif pencere kapatıldı."
    return "Geçersiz pencere komutu. 'kucult', 'tam_ekran', 'normal' veya 'kapat' kullanın."


def windows_ayar_ac(sayfa: str) -> str:
    """Belirli Windows 11 ayar sayfalarını açar: 'wifi', 'bluetooth', 'ekran', 'gece_isigi', 'ses', 'guc', 'uygulamalar', 'guncelleme', 'gorev_yoneticisi', 'ayarlar'."""
    sayfalar = {
        "wifi": "ms-settings:network-wifi",
        "bluetooth": "ms-settings:bluetooth",
        "ekran": "ms-settings:display",
        "gece_isigi": "ms-settings:nightlight",
        "ses": "ms-settings:sound",
        "guc": "ms-settings:powersleep",
        "uygulamalar": "ms-settings:appsfeatures",
        "guncelleme": "ms-settings:windowsupdate",
        "ayarlar": "ms-settings:",
    }
    hedef = sayfa.lower().strip().replace(" ", "_")
    if hedef in {"gorev_yoneticisi", "görev_yöneticisi", "taskmgr"}:
        subprocess.Popen(["taskmgr.exe"])
        return "Görev Yöneticisi açıldı."

    uri = sayfalar.get(hedef)
    if not uri:
        return "Bu ayar sayfası tanımlı değil. Mevcutlar: wifi, bluetooth, ekran, gece_isigi, ses, guc, gorev_yoneticisi."
    os.startfile(uri)
    return f"Windows {sayfa} ayarları açıldı."


def sistem_ozeti() -> str:
    """Bilgisayarın çalışma süresi, CPU, RAM, pil ve yerel IP bilgilerini döndürür."""
    import socket

    try:
        import psutil

        cpu = psutil.cpu_percent(interval=0.2)
        ram = psutil.virtual_memory().percent
        acilis = datetime.fromtimestamp(psutil.boot_time())
        fark = datetime.now() - acilis
        saat = int(fark.total_seconds() // 3600)
        dakika = int((fark.total_seconds() % 3600) // 60)
        pil = psutil.sensors_battery()
        pil_metin = (
            f", Pil %{int(pil.percent)} ({'şarjda' if pil.power_plugged else 'pilde'})"
            if pil
            else ""
        )
        sure_metin = f"Çalışma süresi {saat} saat {dakika} dakika, CPU %{int(cpu)}, RAM %{int(ram)}{pil_metin}"
    except Exception:
        sure_metin = "Sistem metrikleri alınamadı"

    try:
        ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        ip = "Bilinmiyor"
    return f"{sure_metin}. Yerel IP adresi {ip}."


SAGLIK_GECMISI_DOSYASI = "saglik_gecmisi.json"


def pc_temp_temizle() -> str:
    """Kullanıcının Windows Temp klasöründeki kilitli olmayan geçici dosyaları temizler."""
    import shutil
    import tempfile

    temp_yol = tempfile.gettempdir()
    silinen_byte = 0
    silinen_adet = 0

    for oge in os.listdir(temp_yol):
        tam_yol = os.path.join(temp_yol, oge)
        try:
            if os.path.isfile(tam_yol) or os.path.islink(tam_yol):
                boyut = os.path.getsize(tam_yol)
                os.remove(tam_yol)
                silinen_byte += boyut
                silinen_adet += 1
            elif os.path.isdir(tam_yol):
                boyut = 0
                for kok, _k, dosyalar in os.walk(tam_yol):
                    for d in dosyalar:
                        try:
                            boyut += os.path.getsize(os.path.join(kok, d))
                        except Exception:
                            pass
                shutil.rmtree(tam_yol, ignore_errors=False)
                silinen_byte += boyut
                silinen_adet += 1
        except Exception:
            continue

    mb = silinen_byte / (1024**2)
    return f"Temp temizlendi: {silinen_adet} öğe silindi, {mb:.1f} MB yer açıldı."


def pc_dns_temizle() -> str:
    """Windows DNS önbelleğini temizler."""
    try:
        subprocess.run(
            ["ipconfig", "/flushdns"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
            creationflags=0x08000000,
        )
        return "DNS önbelleği başarıyla temizlendi."
    except Exception:
        return "DNS önbelleği temizlenemedi."


def pc_saglik_verileri() -> dict:
    """16 maddelik kapsamlı donanım, S.M.A.R.T., sürücü, güvenlik, olay günlüğü, ağ ve depolama analizi."""
    import platform
    import socket
    import tempfile
    import time
    import winreg

    try:
        import psutil
    except ImportError:
        psutil = None

    if psutil is None:
        return {
            "puan": 0,
            "durum": "psutil yüklü değil",
            "trend": "psutil kurulu değil",
            "uyarilar": ["psutil kütüphanesi bulunamadı."],
            "acik_sure": "Bilinmiyor",
            "son_acilis": "Bilinmiyor",
            "cpu_model": platform.processor() or "Bilinmiyor",
            "cpu_yuzde": 0.0,
            "cpu_cekirdek": "0 / 0",
            "cpu_ghz": "--",
            "gpu_model": "Bilinmiyor",
            "ekran_bilgi": "Bilinmiyor",
            "anakart": "Bilinmiyor",
            "bios_tarih": "Bilinmiyor",
            "tpm_durum": "Bilinmiyor",
            "ram_slot_bilgi": "Bilinmiyor",
            "guc_plani": "Bilinmiyor",
            "os_bilgi": platform.platform(),
            "sicaklik": "Sensör yok",
            "ram": 0.0,
            "ram_kullanilan_gb": 0.0,
            "ram_toplam_gb": 0.0,
            "pil_bilgi": "Bilinmiyor",
            "bekleyen_reboot": False,
            "hatali_suruculer": [],
            "donmus_uygulamalar": [],
            "diskler": [],
            "fiziksel_diskler": [],
            "klasor_haritasi": {},
            "dev_dosyalar": [],
            "indirilenler_yol": "",
            "temp_gb": 0.0,
            "guvenlik": {
                "defender": "Bilinmiyor",
                "imza_gun": None,
                "firewall": "Bilinmiyor",
            },
            "olaylar": {"kritik": 0, "hata": 0, "ani_kapanma": 0},
            "ram_top5": [],
            "cpu_top5": [],
            "baslangic": [],
            "yerel_ip": "Bilinmiyor",
            "ping_ms": None,
            "ag_adaptor": "Bilinmiyor",
            "dns": "Bilinmiyor",
            "ag_baglanti": 0,
        }

    # 1. CPU, RAM & Açık Kalma Süresi
    mem = psutil.virtual_memory()
    ram_yuzde = float(mem.percent)
    ram_kullanilan = mem.used / (1024**3)
    ram_toplam = mem.total / (1024**3)

    fiziksel = psutil.cpu_count(logical=False) or 0
    mantiksal = psutil.cpu_count(logical=True) or 1
    cpu_cekirdek = f"{fiziksel} Çekirdek / {mantiksal} İş Parçacığı"
    frekans = psutil.cpu_freq()
    cpu_ghz = (
        f"{(frekans.current / 1000):.2f} GHz" if frekans and frekans.current else "--"
    )

    acik_sn = max(0, int(time.time() - psutil.boot_time()))
    gun, kalan = divmod(acik_sn, 86400)
    saat, kalan = divmod(kalan, 3600)
    dk = kalan // 60
    if gun > 0:
        acik_sure = f"{gun} gün {saat} sa {dk} dk"
    elif saat > 0:
        acik_sure = f"{saat} sa {dk} dk"
    else:
        acik_sure = f"{dk} dk"

    # 2. Güç Planı
    guc_plani = "Bilinmiyor"
    try:
        pc_cikti = subprocess.check_output(
            ["powercfg", "/getactivescheme"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
            creationflags=0x08000000,
        ).strip()
        eslesme = re.search(r"\(([^)]+)\)\s*$", pc_cikti)
        if eslesme:
            guc_plani = eslesme.group(1).strip()
    except Exception:
        pass

    # 3. Bekleyen Windows Güncellemesi / Yeniden Başlatma (Registry)
    bekleyen_reboot = False
    reboot_yollari = [
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired",
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending",
    ]
    for ry in reboot_yollari:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, ry):
                bekleyen_reboot = True
                break
        except OSError:
            pass

    # 4. Tek PowerShell Çağrısı: Donanım, RAM Slot, Anakart, BIOS, TPM, Sürücüler, S.M.A.R.T., Güvenlik, EventLog, Ağ
    cpu_model = platform.processor() or "Bilinmiyor"
    gpu_model = "Bilinmiyor"
    ekran_bilgi = "Bilinmiyor"
    anakart = "Bilinmiyor"
    bios_tarih = "Bilinmiyor"
    tpm_durum = "Bilinmiyor"
    ram_slot_bilgi = "Bilinmiyor"
    pil_saglik = None
    sicaklik = "Sensör korumalı"
    fiziksel_diskler = []
    hatali_suruculer = []
    donmus_uygulamalar = []
    cop_gb = 0.0
    guvenlik = {"defender": "Bilinmiyor", "imza_gun": None, "firewall": "Bilinmiyor"}
    olaylar = {"kritik": 0, "hata": 0, "ani_kapanma": 0}
    son_acilis = "Kayıt yok"
    ag_adaptor = "Bilinmiyor"
    dns = "Otomatik"

    try:
        ps_komut = (
            "$ErrorActionPreference='SilentlyContinue';"
            "$c=Get-CimInstance Win32_Processor | Select-Object -First 1;"
            "$g=Get-CimInstance Win32_VideoController | Select-Object -First 1;"
            "$mb=Get-CimInstance Win32_BaseBoard | Select-Object -First 1;"
            "$bi=Get-CimInstance Win32_BIOS | Select-Object -First 1;"
            "$ma=(Get-CimInstance Win32_PhysicalMemoryArray | Select-Object -First 1).MemoryDevices;"
            "$pm=@(Get-CimInstance Win32_PhysicalMemory | Select-Object ConfiguredClockSpeed,Speed);"
            "$tpm=Get-CimInstance -Namespace root\\cimv2\\security\\microsofttpm -ClassName Win32_Tpm | Select-Object -First 1;"
            "$pnp=@(Get-CimInstance Win32_PnPEntity | Where-Object {$_.ConfigManagerErrorCode -ne 0} | Select-Object -First 6 Name,ConfigManagerErrorCode);"
            "$d=(Get-CimInstance -Namespace root\\wmi -ClassName BatteryStaticData | Select-Object -First 1).DesignedCapacity;"
            "$f=(Get-CimInstance -Namespace root\\wmi -ClassName BatteryFullChargedCapacity | Select-Object -First 1).FullChargedCapacity;"
            "$t=(Get-CimInstance -Namespace root\\wmi -ClassName MSAcpi_ThermalZoneTemperature | Select-Object -First 1).CurrentTemperature;"
            "$pd=@(Get-PhysicalDisk | Select-Object FriendlyName,MediaType,HealthStatus);"
            "$mp=Get-MpComputerStatus;"
            "$fw=@(Get-NetFirewallProfile | Where-Object {$_.Enabled}).Count;"
            "$ev=@(Get-WinEvent -FilterHashtable @{LogName='System';Level=1,2;StartTime=(Get-Date).AddDays(-7)} -MaxEvents 100);"
            "$kr=@($ev | Where-Object {$_.Level -eq 1}).Count;"
            "$ht=@($ev | Where-Object {$_.Level -eq 2}).Count;"
            "$kp=@($ev | Where-Object {$_.Id -eq 41}).Count;"
            "$bt=$null;"
            "$be=Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Diagnostics-Performance/Operational';Id=100} -MaxEvents 1;"
            "if($be){$x=[xml]$be.ToXml();$bt=($x.Event.EventData.Data | Where-Object {$_.Name -eq 'BootTime'}).'#text'};"
            "$na=Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | Select-Object -First 1;"
            "$dn=(Get-DnsClientServerAddress -AddressFamily IPv4 | Where-Object {$_.ServerAddresses} | Select-Object -First 1).ServerAddresses -join ', ';"
            "$nr=@(Get-Process | Where-Object {$_.MainWindowHandle -ne 0 -and -not $_.Responding} | Select-Object -First 5 -ExpandProperty ProcessName);"
            "$rb=0; try{$rb=((New-Object -ComObject Shell.Application).NameSpace(0xA).Items() | Measure-Object -Property Size -Sum).Sum}catch{};"
            "@{cpu=$c.Name;gpu=$g.Name;w=$g.CurrentHorizontalResolution;h=$g.CurrentVerticalResolution;hz=$g.CurrentRefreshRate;"
            "mbMan=$mb.Manufacturer;mbProd=$mb.Product;biosVer=$bi.SMBIOSBIOSVersion;biosDate=$bi.ReleaseDate;"
            "ramSlots=$ma;ramUsedSlots=$pm.Count;ramMhz=($pm[0].ConfiguredClockSpeed);ramSpd=($pm[0].Speed);"
            "tpmEn=$tpm.IsEnabled_InitialValue;tpmVer=$tpm.SpecVersion;pnp=$pnp;"
            "des=$d;full=$f;temp=$t;pd=$pd;def=$mp.RealTimeProtectionEnabled;age=$mp.AntivirusSignatureAge;fw=$fw;"
            "kr=$kr;ht=$ht;kp=$kp;bt=$bt;naName=$na.Name;naSpd=$na.LinkSpeed;dns=$dn;nr=$nr;rb=$rb} | ConvertTo-Json -Depth 3 -Compress"
        )
        cikti = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", ps_komut],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=9,
            creationflags=0x08000000,
        ).strip()
        if cikti:
            w = json.loads(cikti)
            if w.get("cpu"):
                cpu_model = str(w["cpu"]).strip()
            if w.get("gpu"):
                gpu_model = str(w["gpu"]).strip()
            if w.get("w") and w.get("h"):
                hz_str = f" @ {w['hz']}Hz" if w.get("hz") else ""
                ekran_bilgi = f"{w['w']}x{w['h']}{hz_str}"

            mb_man = str(w.get("mbMan") or "").strip()
            mb_prod = str(w.get("mbProd") or "").strip()
            if mb_man or mb_prod:
                anakart = f"{mb_man} {mb_prod}".strip()

            b_date = str(w.get("biosDate") or "")
            m_dt = re.search(r"(\d+)", b_date)
            if b_date and "-" in b_date[:10]:
                bios_tarih = b_date[:10]
            elif m_dt and len(m_dt.group(1)) >= 10:
                dt_obj = datetime.fromtimestamp(int(m_dt.group(1)) / 1000.0)
                bios_tarih = dt_obj.strftime("%d.%m.%Y")
            elif w.get("biosVer"):
                bios_tarih = str(w["biosVer"]).strip()

            used_slots = w.get("ramUsedSlots")
            tot_slots = w.get("ramSlots")
            mhz = w.get("ramMhz") or w.get("ramSpd")
            parcalar_ram = []
            if used_slots and tot_slots:
                parcalar_ram.append(f"{used_slots}/{tot_slots} Slot")
            elif used_slots:
                parcalar_ram.append(f"{used_slots} Modül")
            if mhz:
                parcalar_ram.append(f"{mhz} MHz")
            if parcalar_ram:
                ram_slot_bilgi = " • ".join(parcalar_ram)

            if w.get("tpmEn") is True:
                t_ver = str(w.get("tpmVer") or "2.0").split(",")[0].strip()
                tpm_durum = f"Aktif (v{t_ver})"
            elif w.get("tpmEn") is False:
                tpm_durum = "Devre Dışı"

            pnp_list = w.get("pnp") or []
            if isinstance(pnp_list, dict):
                pnp_list = [pnp_list]
            for item in pnp_list:
                if isinstance(item, dict) and item.get("Name"):
                    hatali_suruculer.append(
                        f"{item['Name']} (Kod {item.get('ConfigManagerErrorCode')})"
                    )

            des, full = w.get("des"), w.get("full")
            if (
                isinstance(des, (int, float))
                and isinstance(full, (int, float))
                and des > 0
                and full > 0
            ):
                pil_saglik = min(100, int((full / des) * 100))

            temp_raw = w.get("temp")
            if isinstance(temp_raw, (int, float)) and temp_raw > 0:
                c_deg = (temp_raw / 10.0) - 273.15
                if 10 < c_deg < 115:
                    sicaklik = f"{c_deg:.1f} °C"

            pd_list = w.get("pd") or []
            if isinstance(pd_list, dict):
                pd_list = [pd_list]
            for d_item in pd_list:
                if isinstance(d_item, dict) and d_item.get("FriendlyName"):
                    fiziksel_diskler.append(
                        {
                            "ad": str(d_item.get("FriendlyName", "Disk")).strip(),
                            "tip": str(d_item.get("MediaType", "SSD/HDD")).strip(),
                            "saglik": str(
                                d_item.get("HealthStatus", "Bilinmiyor")
                            ).strip(),
                        }
                    )

            if w.get("def") is True:
                guvenlik["defender"] = "Aktif"
            elif w.get("def") is False:
                guvenlik["defender"] = "Kapalı!"
            if isinstance(w.get("age"), (int, float)):
                guvenlik["imza_gun"] = int(w["age"])
            if isinstance(w.get("fw"), int):
                guvenlik["firewall"] = "Aktif" if w["fw"] > 0 else "Kapalı!"

            olaylar = {
                "kritik": int(w.get("kr") or 0),
                "hata": int(w.get("ht") or 0),
                "ani_kapanma": int(w.get("kp") or 0),
            }
            if w.get("bt") and str(w["bt"]).isdigit():
                son_acilis = f"{int(w['bt']) / 1000.0:.1f} sn"

            if w.get("naName"):
                spd = f" ({w['naSpd']})" if w.get("naSpd") else ""
                ag_adaptor = f"{w['naName']}{spd}"
            if w.get("dns"):
                dns = str(w["dns"]).strip()

            nr_list = w.get("nr") or []
            if isinstance(nr_list, str):
                nr_list = [nr_list]
            donmus_uygulamalar = [str(x) for x in nr_list if x]

            if isinstance(w.get("rb"), (int, float)) and w["rb"] > 0:
                cop_gb = float(w["rb"]) / (1024**3)
    except Exception:
        pass

    # 5. Pil Durumu
    pil = psutil.sensors_battery()
    if pil is None:
        pil_bilgi = "Masaüstü / AC Güç"
    else:
        durum_str = "Şarjda" if pil.power_plugged else "Pilde"
        pil_bilgi = f"%{int(pil.percent)} ({durum_str})"
        if pil_saglik is not None:
            pil_bilgi += f" • Sağlık %{pil_saglik}"

    # 6. Mantıksal Diskler
    diskler = []
    for p in psutil.disk_partitions(all=False):
        if "cdrom" in p.opts.lower() or not p.fstype:
            continue
        try:
            u = psutil.disk_usage(p.mountpoint)
            diskler.append(
                {
                    "ad": p.device.rstrip("\\"),
                    "bos_gb": u.free / (1024**3),
                    "toplam_gb": u.total / (1024**3),
                    "yuzde": float(u.percent),
                }
            )
        except Exception:
            continue

    # 7. Klasör Alan Haritası + Dev Dosya Avcısı (> 100 MB)
    dev_adaylar = []

    def _klasor_tara(yol: str, etiket: str, dev_tara: bool = True) -> float:
        toplam = 0
        dosya_say = 0
        bas = time.time()
        esik = 100 * 1024 * 1024
        if os.path.isdir(yol):
            for kok, _klasorler, dosyalar in os.walk(yol):
                for d in dosyalar:
                    tam = os.path.join(kok, d)
                    try:
                        b = os.path.getsize(tam)
                        toplam += b
                        if dev_tara and b >= esik:
                            dev_adaylar.append(
                                {"ad": d, "klasor": etiket, "gb": b / (1024**3)}
                            )
                    except Exception:
                        pass
                    dosya_say += 1
                    if dosya_say > 15000 or (time.time() - bas) > 0.8:
                        return toplam / (1024**3)
        return toplam / (1024**3)

    ev_yol = os.path.expanduser("~")
    masaustu_yol = os.path.join(ev_yol, "Desktop")
    if not os.path.isdir(masaustu_yol) or not os.listdir(masaustu_yol):
        od_masa = os.path.join(ev_yol, "OneDrive", "Masaüstü")
        od_desk = os.path.join(ev_yol, "OneDrive", "Desktop")
        masaustu_yol = (
            od_masa
            if os.path.isdir(od_masa)
            else (od_desk if os.path.isdir(od_desk) else masaustu_yol)
        )

    belgeler_yol = os.path.join(ev_yol, "Documents")
    if not os.path.isdir(belgeler_yol) or not os.listdir(belgeler_yol):
        od_belg = os.path.join(ev_yol, "OneDrive", "Belgeler")
        od_doc = os.path.join(ev_yol, "OneDrive", "Documents")
        belgeler_yol = (
            od_belg
            if os.path.isdir(od_belg)
            else (od_doc if os.path.isdir(od_doc) else belgeler_yol)
        )

    dl_yol = os.path.join(ev_yol, "Downloads")
    indirilenler_gb = _klasor_tara(dl_yol, "İndirilenler", True)
    masaustu_gb = _klasor_tara(masaustu_yol, "Masaüstü", True)
    belgeler_gb = _klasor_tara(belgeler_yol, "Belgeler", True)
    temp_gb = _klasor_tara(tempfile.gettempdir(), "Temp", False)

    klasor_haritasi = {
        "İndirilenler": indirilenler_gb,
        "Masaüstü": masaustu_gb,
        "Belgeler": belgeler_gb,
        "Windows Temp": temp_gb,
        "Çöp Kutusu": cop_gb,
    }
    dev_dosyalar = sorted(dev_adaylar, key=lambda x: x["gb"], reverse=True)[:5]

    # 8. Başlangıç Programları
    baslangic_dict: dict[str, str] = {}
    kayit_yollari = [
        (
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            "Kullanıcı",
        ),
        (
            winreg.HKEY_LOCAL_MACHINE,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            "Sistem",
        ),
    ]
    for kok_anahtar, alt_yol, kaynak in kayit_yollari:
        try:
            with winreg.OpenKey(kok_anahtar, alt_yol) as anahtar:
                idx = 0
                while True:
                    try:
                        ad, _val, _tip = winreg.EnumValue(anahtar, idx)
                        if ad and ad not in baslangic_dict:
                            baslangic_dict[ad] = kaynak
                        idx += 1
                    except OSError:
                        break
        except Exception:
            pass

    startup_klasoru = os.path.join(
        os.environ.get("APPDATA", ""),
        r"Microsoft\Windows\Start Menu\Programs\Startup",
    )
    if os.path.isdir(startup_klasoru):
        for oge in os.listdir(startup_klasoru):
            if not oge.lower().endswith(".ini"):
                ad = os.path.splitext(oge)[0]
                if ad and ad not in baslangic_dict:
                    baslangic_dict[ad] = "Başlangıç Klasörü"

    baslangic = [
        {"ad": ad, "kaynak": kaynak}
        for ad, kaynak in sorted(baslangic_dict.items(), key=lambda x: x[0].lower())
    ]

    # 9. Süreç Bazlı RAM & CPU
    proclar = []
    for proc in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            proc.cpu_percent(None)
            proclar.append(proc)
        except Exception:
            continue

    psutil.cpu_percent(interval=None)
    time.sleep(0.35)
    cpu_yuzde = float(psutil.cpu_percent(interval=None))

    surec_ram: dict[str, float] = {}
    surec_cpu: dict[str, float] = {}
    for proc in proclar:
        try:
            ad = proc.info.get("name")
            if not ad or ad.lower() in {"system idle process", "idle"}:
                continue
            mem_info = proc.info.get("memory_info")
            if mem_info:
                surec_ram[ad] = surec_ram.get(ad, 0.0) + (mem_info.rss / (1024**2))
            c_val = proc.cpu_percent(None) / mantiksal
            if c_val > 0.05:
                surec_cpu[ad] = surec_cpu.get(ad, 0.0) + c_val
        except Exception:
            continue

    ram_top5 = sorted(surec_ram.items(), key=lambda x: x[1], reverse=True)[:5]
    cpu_top5 = sorted(surec_cpu.items(), key=lambda x: x[1], reverse=True)[:5]

    # 10. Ağ & Ping
    try:
        yerel_ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        yerel_ip = "Bilinmiyor"
    try:
        ag_baglanti = len(psutil.net_connections(kind="inet"))
    except Exception:
        ag_baglanti = 0

    ping_ms = None
    try:
        t0 = time.perf_counter()
        s_test = socket.create_connection(("1.1.1.1", 443), timeout=1.5)
        s_test.close()
        ping_ms = max(1, int((time.perf_counter() - t0) * 1000))
    except Exception:
        pass

    # 11. Akıllı Puanlama & Teşhis Uyarıları
    puan = 100
    uyarilar = []

    if ram_yuzde > 85:
        puan -= 14
        uyarilar.append(f"RAM kullanımı kritik (%{int(ram_yuzde)}).")
    elif ram_yuzde > 70:
        puan -= 6
        uyarilar.append(f"RAM kullanımı yüksek (%{int(ram_yuzde)}).")

    if cpu_yuzde > 80:
        puan -= 10
        uyarilar.append(f"İşlemci yükü yüksek (%{int(cpu_yuzde)}).")

    for d in diskler:
        if d["yuzde"] > 90:
            puan -= 14
            uyarilar.append(f"{d['ad']} diski neredeyse dolu (%{int(d['yuzde'])}).")
            break
        if d["yuzde"] > 80:
            puan -= 6
            uyarilar.append(f"{d['ad']} diski dolmaya yakın (%{int(d['yuzde'])}).")
            break

    for fd in fiziksel_diskler:
        if fd["saglik"].lower() not in {"healthy", "sağlıklı", "bilinmiyor"}:
            puan -= 18
            uyarilar.append(f"Fiziksel disk uyarısı ({fd['ad']}: {fd['saglik']}).")
            break

    if hatali_suruculer:
        puan -= 8
        uyarilar.append(f"{len(hatali_suruculer)} aygıtta sürücü/donanım hatası var.")

    if guvenlik["defender"] == "Kapalı!":
        puan -= 12
        uyarilar.append("Windows Defender gerçek zamanlı koruma kapalı.")
    if guvenlik["firewall"] == "Kapalı!":
        puan -= 10
        uyarilar.append("Windows Güvenlik Duvarı kapalı.")

    if bekleyen_reboot:
        puan -= 4
        uyarilar.append("Güncelleme için bekleyen yeniden başlatma var.")

    if donmus_uygulamalar:
        puan -= 5
        uyarilar.append(
            f"Yanıt vermeyen uygulama: {', '.join(donmus_uygulamalar[:2])}."
        )

    if olaylar["ani_kapanma"] > 0:
        puan -= 7
        uyarilar.append(
            f"Son 7 günde {olaylar['ani_kapanma']} ani kapanma (Kernel-Power 41) kaydedildi."
        )
    elif olaylar["kritik"] > 0:
        puan -= 4
        uyarilar.append(f"Son 7 günde {olaylar['kritik']} kritik sistem olayı oluştu.")

    if len(baslangic) > 12:
        puan -= 7
        uyarilar.append(
            f"Başlangıçta {len(baslangic)} program var, açılışı yavaşlatabilir."
        )
    elif len(baslangic) > 7:
        puan -= 3
        uyarilar.append(f"Başlangıçta {len(baslangic)} program kayıtlı.")

    if indirilenler_gb > 20:
        puan -= 5
        uyarilar.append(f"İndirilenler klasörü {indirilenler_gb:.1f} GB yer kaplıyor.")
    if temp_gb > 3:
        puan -= 4
        uyarilar.append(
            f"Windows Temp klasöründe {temp_gb:.1f} GB geçici dosya birikmiş."
        )

    if pil_saglik is not None and pil_saglik < 65:
        puan -= 5
        uyarilar.append(f"Batarya sağlığı %{pil_saglik} seviyesine düşmüş.")

    if "tasarruf" in guc_plani.lower():
        uyarilar.append(
            f"Güç planı '{guc_plani}' modunda, performans kısıtlı olabilir."
        )

    if not uyarilar:
        uyarilar.append(
            "Tüm donanım, sürücüler, diskler ve güvenlik kalkanları sağlıklı çalışıyor."
        )

    puan = max(0, min(100, puan))
    if puan >= 85:
        durum = "Mükemmel"
    elif puan >= 70:
        durum = "İyi"
    elif puan >= 50:
        durum = "Orta"
    else:
        durum = "Dikkat Gerekli"

    # 12. Karne Trendi (Önceki Taramaya Göre Fark)
    trend = "İlk tarama kaydedildi"
    try:
        if os.path.exists(SAGLIK_GECMISI_DOSYASI):
            with open(SAGLIK_GECMISI_DOSYASI, "r", encoding="utf-8") as f:
                onceki = json.load(f)
            fark = puan - int(onceki.get("puan", puan))
            if fark > 0:
                trend = f"Önceki taramaya göre +{fark} puan iyileşti"
            elif fark < 0:
                trend = f"Önceki taramaya göre {fark} puan düştü"
            else:
                trend = f"Önceki taramayla aynı ({onceki.get('tarih', '')})"
        gecici = f"{SAGLIK_GECMISI_DOSYASI}.tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(
                {"puan": puan, "tarih": datetime.now().strftime("%d.%m %H:%M")},
                f,
                ensure_ascii=False,
            )
        os.replace(gecici, SAGLIK_GECMISI_DOSYASI)
    except Exception:
        pass

    os_bilgi = (
        f"Windows {platform.release()} (Derleme {platform.version().split('.')[-1]})"
    )

    return {
        "puan": puan,
        "durum": durum,
        "trend": trend,
        "uyarilar": uyarilar,
        "acik_sure": acik_sure,
        "son_acilis": son_acilis,
        "cpu_model": cpu_model,
        "cpu_yuzde": cpu_yuzde,
        "cpu_cekirdek": cpu_cekirdek,
        "cpu_ghz": cpu_ghz,
        "gpu_model": gpu_model,
        "ekran_bilgi": ekran_bilgi,
        "anakart": anakart,
        "bios_tarih": bios_tarih,
        "tpm_durum": tpm_durum,
        "ram_slot_bilgi": ram_slot_bilgi,
        "guc_plani": guc_plani,
        "os_bilgi": os_bilgi,
        "sicaklik": sicaklik,
        "ram": ram_yuzde,
        "ram_kullanilan_gb": ram_kullanilan,
        "ram_toplam_gb": ram_toplam,
        "pil_bilgi": pil_bilgi,
        "bekleyen_reboot": bekleyen_reboot,
        "hatali_suruculer": hatali_suruculer,
        "donmus_uygulamalar": donmus_uygulamalar,
        "diskler": diskler,
        "fiziksel_diskler": fiziksel_diskler,
        "klasor_haritasi": klasor_haritasi,
        "dev_dosyalar": dev_dosyalar,
        "indirilenler_yol": dl_yol,
        "temp_gb": temp_gb,
        "guvenlik": guvenlik,
        "olaylar": olaylar,
        "ram_top5": ram_top5,
        "cpu_top5": cpu_top5,
        "baslangic": baslangic,
        "yerel_ip": yerel_ip,
        "ping_ms": ping_ms,
        "ag_adaptor": ag_adaptor,
        "dns": dns,
        "ag_baglanti": ag_baglanti,
    }


def pc_saglik_karnesi() -> str:
    """Bilgisayarın 16 maddelik sağlık puanını, trendini, donanım, güvenlik ve depolama özetini döndürür."""
    v = pc_saglik_verileri()
    disk_ozet = (
        ", ".join(
            f"{d['ad']} yüzde {int(d['yuzde'])} dolu ({d['bos_gb']:.1f} GB boş)"
            for d in v["diskler"]
        )
        or "Disk bilgisi yok"
    )
    ping_str = (
        f"{v['ping_ms']} milisaniye" if v["ping_ms"] is not None else "ölçülemedi"
    )
    uyari_ozet = " ".join(v["uyarilar"][:2])
    return (
        f"Bilgisayar sağlık puanın 100 üzerinden {v['puan']}, durum {v['durum']} ({v['trend']}). "
        f"Güç planı {v['guc_plani']}, son açılış {v['son_acilis']}. "
        f"CPU yüzde {int(v['cpu_yuzde'])}, RAM yüzde {int(v['ram'])}. "
        f"Diskler: {disk_ozet}. "
        f"Güvenlik: Defender {v['guvenlik']['defender']}, Firewall {v['guvenlik']['firewall']}. "
        f"Sürücü hatası {len(v['hatali_suruculer'])} adet, bekleyen yeniden başlatma {'var' if v['bekleyen_reboot'] else 'yok'}. "
        f"İnternet gecikmesi {ping_str}. "
        f"Teşhis: {uyari_ozet}"
    )
