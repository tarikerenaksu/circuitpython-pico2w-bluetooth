# CircuitPython Pico 2 W Bluetooth (`pico_ble`)

[![CI](https://github.com/tarikerenaksu/circuitpython-pico2w-bluetooth/actions/workflows/ci.yml/badge.svg)](https://github.com/tarikerenaksu/circuitpython-pico2w-bluetooth/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/tarikerenaksu/circuitpython-pico2w-bluetooth)](https://github.com/tarikerenaksu/circuitpython-pico2w-bluetooth/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Custom **CircuitPython 10.3.1** `.uf2` firmware and zero-dependency high-level Python library (`pico_ble`) adding **Bluetooth LE HID (Mouse + Keyboard + Media Keys)** support to the **Raspberry Pi Pico 2 W (RP2350)**.

> Upstream CircuitPython does not yet include native Bluetooth support for the Raspberry Pi Pico W / Pico 2 W (CYW43439) ([adafruit/circuitpython#7693](https://github.com/adafruit/circuitpython/issues/7693)). This repository provides a reproducible Pico 2 W firmware build using the Pico SDK's **BTstack** + CYW43 Bluetooth driver along with a clean, tested Python API.

---

## Features

- **Custom CircuitPython 10.3.1 UF2 for Raspberry Pi Pico 2 W (RP2350, 4 MB Flash)**
  - All standard CircuitPython modules remain intact (`wifi`, `ulab`, `synthio`, `audiomp3`, `usb_hid`, etc. — nothing stripped).
  - Flash layout: `1792 KB` Firmware + `4 KB` NVM + `8 KB` Bluetooth bond storage + `~2.22 MB` `CIRCUITPY` drive.
- **Composite Bluetooth LE HID Device (HOGP, 3 Report IDs):**
  - **Mouse (`BLEMouse`):** Relative movement, smooth interpolated moves (`smooth_move`), 5 buttons (Left/Right/Middle/Back/Forward), click, double-click, drag-and-drop (`drag`), and scroll wheel.
  - **Keyboard (`BLEKeyboard`):** 6-key rollover + modifiers, `adafruit_hid.keycode.Keycode`-compatible keycodes, plus text typing with **US QWERTY (`layout="us"`)** and **Turkish-Q (`layout="tr"`)** layouts.
  - **Media Keys (`BLEConsumerControl`):** Volume Up/Down/Mute, Play/Pause, Next/Previous Track, Stop, Brightness Up/Down, and browser navigation (`ConsumerControlCode`).
- **Persistent Bonding:** Stores up to 16 paired hosts in a dedicated 8 KB BTstack TLV flash region; connections survive `code.py` soft reloads and power cycles without re-pairing.
- **Wi-Fi + Bluetooth Coexistence:** Runs Wi-Fi and BLE simultaneously on the CYW43439 radio.
- **Reproducible CI/CD:** Automated `ruff` linting, `pytest` unit tests, and an automated Ubuntu ARM GCC firmware build workflow.

---

## Scope & Limitations (`blehid` vs `_bleio`)

- This firmware provides a dedicated **Bluetooth LE HID (HOGP)** peripheral module (`blehid`) — it is **not** a general-purpose `_bleio` implementation (no BLE scanning, arbitrary custom GATT services, or Nordic UART Service).
- Single active host connection at a time (up to 16 bonded hosts remembered in flash).
- Report-protocol mode only (does not work inside PC BIOS/UEFI boot menus).

---

## Host OS Compatibility Matrix

| Host OS | Status | Notes |
|---|---|---|
| **Android** | ✅ Verified (Samsung Galaxy S23 FE) | Encrypted 128-bit AES LE HOGP (`BTA_HH_OK`), `11.25–15 ms` interval; mouse, scroll, keyboard, and media keys supported. |
| **Windows 11** | ✅ Supported (BTstack HOGP) | Just Works pairing; firmware auto-recovers if Windows delays subscribing to HID input reports on first pairing (~30 s). |
| **Linux (BlueZ)** | 🟡 Expected (Standard HOGP) | Standard BLE HID over GATT via BlueZ; not yet hardware-verified on Pico 2 W. |
| **macOS / iOS** | 🟡 Expected (Standard HOGP) | Standard BLE HID over GATT. macOS caches GATT attributes aggressively — forget and re-pair after upgrading firmware (e.g. v1.0.0 → v1.1.0). |

---

## Installation

### 1. Download & Flash the Firmware
1. Download `circuitpython-pico2w-blehid.uf2` from the **[Latest GitHub Release](https://github.com/tarikerenaksu/circuitpython-pico2w-bluetooth/releases/latest)**.
2. Hold the **BOOTSEL** button on your Pico 2 W while plugging it into your computer via USB.
3. Copy `circuitpython-pico2w-blehid.uf2` onto the **`RP2350`** drive.
4. The board will reboot and mount the **`CIRCUITPY`** drive.

> **Warning:** Flashing from stock CircuitPython/MicroPython changes the flash layout and reformats `CIRCUITPY`. Back up your files first.
> **Upgrading from v1.0.0 to v1.1.0:** v1.1.0 adds Report ID 3 (Consumer Control / Media Keys) to the GATT database. Remove/forget the old pairing on your host OS and re-pair so the host discovers the new media key report.

### 2. Install the `pico_ble` Library
Download `pico_ble-v*.zip` from the Release (or copy `pico_ble/` from this repo) into `CIRCUITPY/lib/pico_ble`:

```text
CIRCUITPY/
├── code.py
└── lib/
    └── pico_ble/
        ├── __init__.py
        ├── mouse.py
        ├── keyboard.py
        ├── keycode.py
        └── consumer_control.py
```

---

## Quick Start

```python
import time
from pico_ble import PicoBluetooth, Keycode, ConsumerControlCode

# Start Bluetooth LE advertising
bt = PicoBluetooth(name="Pico 2 W HID", layout="us", debug=True)

print("Waiting for Bluetooth connection...")
bt.wait_for_connection()
print("Connected!")

time.sleep(1)

# Mouse: smooth move, scroll, and click
bt.mouse.smooth_move(100, 0, steps=10)
bt.mouse.scroll(-3)
bt.mouse.click(bt.mouse.LEFT_BUTTON)

# Keyboard: type text and send shortcut
bt.keyboard.write("Hello from Pico 2 W!")
bt.keyboard.send(Keycode.ENTER)

# Media keys: volume up & play/pause
bt.media.send(ConsumerControlCode.VOLUME_INCREMENT)
bt.media.send(ConsumerControlCode.PLAY_PAUSE)
```

---

## API Reference

### `PicoBluetooth(name="Pico 2 W HID", *, layout="us", debug=False)`
| Member | Description |
|---|---|
| `bt.mouse` | `BLEMouse` instance |
| `bt.keyboard` | `BLEKeyboard` instance (`layout="us"` or `"tr"`) |
| `bt.media` / `bt.consumer_control` | `BLEConsumerControl` instance (media & volume keys) |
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

### `BLEConsumerControl`
- `send(code, hold=0.0)`
- `press(code)` / `release()`
- Usage constants in `ConsumerControlCode`: `VOLUME_INCREMENT`, `VOLUME_DECREMENT`, `MUTE`, `PLAY_PAUSE`, `SCAN_NEXT_TRACK`, `SCAN_PREVIOUS_TRACK`, `STOP`, `BRIGHTNESS_INCREMENT`, `BRIGHTNESS_DECREMENT`, `AC_HOME`, `AC_BACK`, `AC_FORWARD`, etc.

---

## Examples
- [`examples/ble_mouse_demo.py`](examples/ble_mouse_demo.py) — Smooth square movement and scroll demo
- [`examples/ble_keyboard_demo.py`](examples/ble_keyboard_demo.py) — Typing text and shortcuts
- [`examples/ble_media_demo.py`](examples/ble_media_demo.py) — Volume and playback media key demo
- [`examples/ble_mouse_jiggler.py`](examples/ble_mouse_jiggler.py) — Periodic cursor nudge to keep host awake
- [`examples/ble_wifi_coexistence.py`](examples/ble_wifi_coexistence.py) — Simultaneous Wi-Fi + BLE HID demo

---

## Development & Testing

Run linting and unit tests locally (uses a mock native `blehid` module so tests run on desktop Python without hardware):

```bash
pip install pytest ruff
ruff check pico_ble examples tests
pytest -v
```

---

## Building Firmware from Source

You can trigger the **Build Pico 2 W UF2 Firmware** GitHub Actions workflow directly in the Actions tab, or build locally on Linux/WSL using Arm GNU Toolchain 14.2+:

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
- The `pico_ble` Python library, examples, and tests are released under the **MIT License**.
- The underlying native `blehid` C/BTstack integration is based on [ed-ong/circuitpython](https://github.com/ed-ong/circuitpython/tree/blehid).
- **BTstack** in the prebuilt UF2 firmware is licensed for use on Raspberry Pi RP2040/RP2350 hardware under Raspberry Pi Ltd.'s agreement with BlueKitchen.
