# CircuitPython Pico 2 W Bluetooth (`pico_ble`)

Raspberry Pi **Pico 2 W (RP2350)** için **CircuitPython 10.3.1** üzerinde **Bluetooth LE HID (Mouse + Klavye)** desteği sağlayan özel `.uf2` firmware ve sıfır bağımlılıklı yüksek seviye Python kütüphanesi (`pico_ble`).

> Resmi CircuitPython henüz Pico W / Pico 2 W (CYW43439) üzerinde yerleşik Bluetooth desteği sunmamaktadır ([adafruit/circuitpython#7693](https://github.com/adafruit/circuitpython/issues/7693)). Bu repo, Pico SDK'nın **BTstack** yığınını ve CYW43 Bluetooth sürücüsünü kullanan Pico 2 W derlemesini ve kolay kullanımlı Python API'sini sunar.

---

## Özellikler

- **Raspberry Pi Pico 2 W (RP2350, 4 MB Flash) için özel derlenmiş CircuitPython 10.3.1 UF2**
  - Tüm standart CircuitPython modülleri korunmuştur (`wifi`, `ulab`, `synthio`, `audiomp3`, `usb_hid` vb. kesilmemiştir).
  - Flash düzeni: `1792 KB` Firmware + `4 KB` NVM + `8 KB` Bluetooth bond (eşleştirme) alanı + `~2.22 MB` `CIRCUITPY` sürücüsü.
- **Birleşik Bluetooth LE HID Aygıtı (HOGP):**
  - **Mouse:** Göreceli hareket, yumuşak hareket (`smooth_move`), 5 buton (Sol/Sağ/Orta/Geri/İleri), tıklama, çift tıklama, sürükle-bırak (`drag`), tekerlek kaydırma (`scroll`).
  - **Klavye:** 6 tuş + modifier kombinasyonları, `adafruit_hid.keycode.Keycode` uyumlu tuş kodları, **US QWERTY** ve **Türkçe-Q (`layout="tr"`)** metin yazma.
- **Kalıcı Eşleştirme (Bonding):** Flash'taki 8 KB'lık BTstack TLV alanında 16 cihaza kadar eşleştirme saklanır; `code.py` yeniden yüklendiğinde veya güç kesilip açıldığında tekrar eşleştirme gerekmez.
- **Wi-Fi + Bluetooth Eşzamanlı Çalışma:** CYW43439 üzerinde Wi-Fi ve BLE aynı anda çalışır.
- **Donanım Üzerinde Doğrulandı:** Raspberry Pi Pico 2 W (`rp2350a`) + Android (Samsung Galaxy S23 FE, HOGP + 128-bit AES şifreli bağlantı, `11.25–15 ms` aralık) ile canlı test edilmiştir.

---

## Kurulum

### 1. Firmware'i Pico 2 W'ye Yükleyin
1. Pico 2 W üzerindeki **BOOTSEL** butonuna basılı tutarak bilgisayara USB ile bağlayın.
2. Açılan **`RP2350`** sürücüsüne [`firmware/circuitpython-pico2w-blehid.uf2`](firmware/circuitpython-pico2w-blehid.uf2) dosyasını kopyalayın.
3. Kart yeniden başlayacak ve **`CIRCUITPY`** sürücüsü görünecektir.

> **Uyarı:** İlk kurulumda flash bölümleme düzeni değiştiği için `CIRCUITPY` sürücüsü yeniden biçimlendirilir. Önce önemli dosyalarınızı yedekleyin.

### 2. `pico_ble` Kütüphanesini Kopyalayın
Bu repodaki `pico_ble` klasörünü doğrudan `CIRCUITPY/lib/pico_ble` olarak kopyalayın:

```text
CIRCUITPY/
├── code.py
└── lib/
    └── pico_ble/
        ├── __init__.py
        ├── mouse.py
        ├── keyboard.py
        └── keycode.py
```

---

## Hızlı Başlangıç

```python
import time
from pico_ble import PicoBluetooth, Keycode

# Bluetooth yayınını başlat
bt = PicoBluetooth(name="Pico 2 W HID", layout="tr", debug=True)

print("Bluetooth bağlantısı bekleniyor...")
bt.wait_for_connection()
print("Bağlandı!")

time.sleep(1)

# Fareyi yumuşakça hareket ettir ve kaydır
bt.mouse.smooth_move(100, 0, steps=10)
bt.mouse.scroll(-3)
bt.mouse.click(bt.mouse.LEFT_BUTTON)

# Metin yaz ve kısayol gönder
bt.keyboard.write("Merhaba Pico 2 W!\n")
bt.keyboard.send(Keycode.CONTROL, Keycode.A)
```

---

## API Özeti

### `PicoBluetooth(name="Pico 2 W HID", *, layout="us", debug=False)`
| Üye | Açıklama |
|---|---|
| `bt.mouse` | `BLEMouse` örneği |
| `bt.keyboard` | `BLEKeyboard` örneği (`layout="us"` veya `"tr"`) |
| `bt.connected` | Bağlı, şifreli ve rapor göndermeye hazır olduğunda `True` |
| `bt.advertising` | Yayın açıkken ve bağlı değilken `True` |
| `bt.wait_for_connection(timeout=None)` | Bağlanana kadar bekler (`bool` döner) |
| `bt.start_advertising()` / `bt.stop_advertising()` | BLE yayınını başlatır / durdurur |
| `bt.clear_bonds()` | Kayıtlı tüm Bluetooth eşleştirmelerini siler |
| `crash_info()` | Önceki açılışta hard-fault olduysa `(breadcrumb, pc, lr)` döner |

### `BLEMouse`
- `move(x=0, y=0, wheel=0)`
- `smooth_move(dx, dy, steps=10, delay=0.015)`
- `scroll(delta)`
- `press(buttons)` / `release(buttons)` / `release_all()`
- `click(buttons=LEFT_BUTTON, hold=0.02)` / `double_click(buttons=LEFT_BUTTON)`
- `drag(dx, dy, button=LEFT_BUTTON, steps=12, delay=0.015)`
- Buton sabitleri: `LEFT_BUTTON`, `RIGHT_BUTTON`, `MIDDLE_BUTTON`, `BACK_BUTTON`, `FORWARD_BUTTON`

### `BLEKeyboard`
- `press(*keycodes)` / `release(*keycodes)` / `release_all()`
- `send(*keycodes)`
- `write(text, delay=0.02)` (`"us"` ve `"tr"` klavye düzeni destekli)

---

## Örnekler
- [`examples/ble_mouse_demo.py`](examples/ble_mouse_demo.py) — Kare çizme ve kaydırma testi
- [`examples/ble_keyboard_demo.py`](examples/ble_keyboard_demo.py) — Metin yazma ve kısayol örneği
- [`examples/ble_mouse_jiggler.py`](examples/ble_mouse_jiggler.py) — Ekranı uyanık tutan fare oynatıcı
- [`examples/ble_wifi_coexistence.py`](examples/ble_wifi_coexistence.py) — Wi-Fi + BLE eşzamanlı test

---

## Kaynak Koddan Derleme
Pico 2 W uyarlama yaması [`firmware/patches/pico2w-blehid.patch`](firmware/patches/pico2w-blehid.patch) dosyasında yer alır. Temel BTstack `blehid` altyapısı [ed-ong/circuitpython (`blehid` dalı)](https://github.com/ed-ong/circuitpython/tree/blehid) üzerine kuruludur ve RP2350 (`raspberry_pi_pico2_w`, 4 MB flash düzeni) için uyarlanmıştır.

```bash
git clone -b blehid https://github.com/ed-ong/circuitpython.git
cd circuitpython
git apply /path/to/pico2w-blehid.patch
pip install -r requirements-dev.txt pycryptodomex
make -C ports/raspberrypi fetch-port-submodules
git -C ports/raspberrypi/sdk submodule update --init lib/btstack
make -C mpy-cross
make -C ports/raspberrypi BOARD=raspberry_pi_pico2_w -j$(nproc)
```

---

## Teşekkür ve Lisans
- Python kütüphanesi ve örnekler **MIT Lisansı** altındadır.
- Alt seviye `blehid` C/BTstack entegrasyonu [ed-ong/circuitpython](https://github.com/ed-ong/circuitpython/tree/blehid) çalışmasına dayanmaktadır.
- Firmware içindeki **BTstack**, Raspberry Pi Ltd.'nin BlueKitchen ile yaptığı lisans anlaşması kapsamında Raspberry Pi RP2040/RP2350 donanımlarında kullanılabilir.
