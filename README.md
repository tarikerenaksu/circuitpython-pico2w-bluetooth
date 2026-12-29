# CircuitPython Pico 2 W Bluetooth (`pico_ble`)

Custom **CircuitPython 10.3.1** `.uf2` firmware and zero-dependency high-level Python library (`pico_ble`) adding **Bluetooth LE HID (Mouse + Keyboard)** support to the **Raspberry Pi Pico 2 W (RP2350)**.

> Upstream CircuitPython does not yet include native Bluetooth support for the Raspberry Pi Pico W / Pico 2 W (CYW43439) ([adafruit/circuitpython#7693](https://github.com/adafruit/circuitpython/issues/7693)). This repository provides a prebuilt Pico 2 W firmware using the Pico SDK's **BTstack** + CYW43 Bluetooth driver along with an easy-to-use Python API.

---

## Features

- **Custom CircuitPython 10.3.1 UF2 for Raspberry Pi Pico 2 W (RP2350, 4 MB Flash)**
  - All standard CircuitPython modules remain intact (`wifi`, `ulab`, `synthio`, `audiomp3`, `usb_hid`, etc. — nothing stripped).
  - Flash layout: `1792 KB` Firmware + `4 KB` NVM + `8 KB` Bluetooth bond storage + `~2.22 MB` `CIRCUITPY` drive.
- **Composite Bluetooth LE HID Device (HOGP):**
  - **Mouse (`BLEMouse`):** Relative movement, smooth interpolated moves (`smooth_move`), 5 buttons (Left/Right/Middle/Back/Forward), click, double-click, drag-and-drop (`drag`), and scroll wheel.
  - **Keyboard (`BLEKeyboard`):** 6-key rollover + modifiers, `adafruit_hid.keycode.Keycode`-compatible keycodes, plus text typing with **US QWERTY (`layout="us"`)** and **Turkish-Q (`layout="tr"`)** layouts.
- **Persistent Bonding:** Stores up to 16 paired hosts in a dedicated 8 KB BTstack TLV flash region; connections survive `code.py` soft reloads and power cycles without re-pairing.
- **Wi-Fi + Bluetooth Coexistence:** Runs Wi-Fi and BLE simultaneously on the CYW43439 radio.
- **Hardware Verified:** Tested end-to-end on a Raspberry Pi Pico 2 W (`rp2350a`) paired with Android (Samsung Galaxy S23 FE, encrypted 128-bit AES LE HOGP at `11.25–15 ms` connection interval).

---

## Installation

### 1. Flash the Firmware to Pico 2 W
1. Hold the **BOOTSEL** button on your Pico 2 W while plugging it into your computer via USB.
2. Copy [`firmware/circuitpython-pico2w-blehid.uf2`](firmware/circuitpython-pico2w-blehid.uf2) onto the **`RP2350`** drive.
3. The board will reboot and mount the **`CIRCUITPY`** drive.

> **Warning:** Flashing for the first time changes the flash partition layout and reformats `CIRCUITPY`. Back up your files first.

### 2. Install the `pico_ble` Library
Copy the `pico_ble` folder from this repository to `CIRCUITPY/lib/pico_ble`:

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

## Quick Start

```python
import time
from pico_ble import PicoBluetooth, Keycode

# Start Bluetooth LE advertising
bt = PicoBluetooth(name="Pico 2 W HID", layout="us", debug=True)

print("Waiting for Bluetooth connection...")
bt.wait_for_connection()
print("Connected!")

time.sleep(1)

# Smoothly move cursor, scroll, and click
bt.mouse.smooth_move(100, 0, steps=10)
bt.mouse.scroll(-3)
bt.mouse.click(bt.mouse.LEFT_BUTTON)

# Type text and send a shortcut
bt.keyboard.write("Hello from Pico 2 W!\n")
bt.keyboard.send(Keycode.CONTROL, Keycode.A)
```

---

## API Reference

### `PicoBluetooth(name="Pico 2 W HID", *, layout="us", debug=False)`
| Member | Description |
|---|---|
| `bt.mouse` | `BLEMouse` instance |
| `bt.keyboard` | `BLEKeyboard` instance (`layout="us"` or `"tr"`) |
| `bt.connected` | `True` when a host is connected, encrypted, and ready for HID reports |
| `bt.advertising` | `True` while advertising and not currently connected |
| `bt.wait_for_connection(timeout=None)` | Blocks until connected (`True`) or timeout expires (`False`) |
| `bt.start_advertising()` / `bt.stop_advertising()` | Starts or stops BLE advertising |
| `bt.clear_bonds()` | Disconnects and erases all stored pairings from flash |
| `crash_info()` | Returns `(breadcrumb, pc, lr)` if a hard fault occurred before last reboot, else `None` |

### `BLEMouse`
- `move(x=0, y=0, wheel=0)`
- `smooth_move(dx, dy, steps=10, delay=0.015)`
- `scroll(delta)`
- `press(buttons)` / `release(buttons)` / `release_all()`
- `click(buttons=LEFT_BUTTON, hold=0.02)` / `double_click(buttons=LEFT_BUTTON)`
- `drag(dx, dy, button=LEFT_BUTTON, steps=12, delay=0.015)`
- Button constants: `LEFT_BUTTON`, `RIGHT_BUTTON`, `MIDDLE_BUTTON`, `BACK_BUTTON`, `FORWARD_BUTTON`

### `BLEKeyboard`
- `press(*keycodes)` / `release(*keycodes)` / `release_all()`
- `send(*keycodes)`
- `write(text, delay=0.02)` (supports `"us"` and `"tr"` layouts)

---

## Examples
- [`examples/ble_mouse_demo.py`](examples/ble_mouse_demo.py) — Smooth square movement and scroll demo
- [`examples/ble_keyboard_demo.py`](examples/ble_keyboard_demo.py) — Typing text and shortcuts
- [`examples/ble_mouse_jiggler.py`](examples/ble_mouse_jiggler.py) — Periodic cursor nudge to keep host awake
- [`examples/ble_wifi_coexistence.py`](examples/ble_wifi_coexistence.py) — Simultaneous Wi-Fi + BLE HID demo

---

## Building from Source
The Pico 2 W port patch is included at [`firmware/patches/pico2w-blehid.patch`](firmware/patches/pico2w-blehid.patch). It builds on top of the [ed-ong/circuitpython (`blehid` branch)](https://github.com/ed-ong/circuitpython/tree/blehid) BTstack integration and adapts it for the RP2350 (`raspberry_pi_pico2_w`, 4 MB flash layout).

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

## Credits & License
- The `pico_ble` Python library and examples are released under the **MIT License**.
- The underlying native `blehid` C/BTstack integration is based on [ed-ong/circuitpython](https://github.com/ed-ong/circuitpython/tree/blehid).
- **BTstack** in the prebuilt UF2 firmware is licensed for use on Raspberry Pi RP2040/RP2350 hardware under Raspberry Pi Ltd.'s agreement with BlueKitchen.
