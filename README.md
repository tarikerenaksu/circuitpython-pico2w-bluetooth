# BLE HID for Raspberry Pi Pico 2 W

Use a Pico 2 W as a Bluetooth LE mouse, keyboard or media controller. This experimental CircuitPython 10.3.1 port builds on [@ed-ong’s blehid implementation](https://github.com/ed-ong/circuitpython/tree/blehid). The Python library requires a custom firmware build with the native `blehid` module.

> [!IMPORTANT]
> **Back up your entire CIRCUITPY drive before flashing.** The flash layout changes. Installing this build or returning to stock firmware can erase your files.

> **Distribution update.** Prebuilt UF2 release assets have been withdrawn pending a review of [third-party terms](THIRD_PARTY.md). Use the source patch and Python library below. Older tagged documentation may still refer to a firmware download.

## Scope and verification

This build supports one BLE HID host at a time. It has no general-purpose `_bleio` API, custom GATT services or BLE scanning. The board configuration disables `CIRCUITPY_BLEIO_HCI` and retains `wifi`, `ulab`, `synthio`, `audiomp3` and `usb_hid`. It reserves 1792 KiB for firmware, 4 KiB for NVM and 8 KiB for bonds, leaving about 2.22 MiB on CIRCUITPY.

On a Pico 2 W with a Samsung Galaxy S23 FE running Android 16, I tested mouse movement, scrolling, keyboard reports, volume up/down and reconnection with an existing bond after reloads and an MCU reset. I also observed mouse events during a Wi-Fi scan. Playback controls, sustained Wi-Fi traffic and other host platforms need separate tests on this board. The original Pico W project reports its own Windows results.

I used AI to generate my code changes and the Python wrapper. Hardware tests covered the cases above. Reviews and independent tests are welcome.

## Build the firmware

Use the v1.1.0 patch in this checkout or download the matching patch and library from [Releases](https://github.com/tarikerenaksu/circuitpython-pico2w-bluetooth/releases/tag/v1.1.0). The following commands assume Linux or WSL, Git, Python 3.12 in a virtual environment, GNU Make, a host C/C++ compiler, CMake, gettext and Arm GNU Toolchain 14.2.

```bash
git clone https://github.com/tarikerenaksu/circuitpython-pico2w-bluetooth.git
PATCH="$PWD/circuitpython-pico2w-bluetooth/firmware/patches/pico2w-blehid.patch"
git clone --single-branch --branch blehid https://github.com/ed-ong/circuitpython.git
cd circuitpython
git checkout --detach bef9ae26c8851c2954ccbc73630478f1075db988
git apply --check "$PATCH"
git apply "$PATCH"
python -m pip install -r requirements-dev.txt pycryptodomex
python tools/ci_fetch_deps.py raspberrypi
git submodule update --init tools/uf2 tools/huffman
git -C ports/raspberrypi/sdk submodule update --init lib/btstack
make -C mpy-cross -j"$(nproc)"
make -C ports/raspberrypi BOARD=raspberry_pi_pico2_w -j"$(nproc)"
```

## Install and pair

1. After backing up, hold BOOTSEL while connecting the Pico 2 W over USB. Copy `ports/raspberrypi/build-raspberry_pi_pico2_w/firmware.uf2` onto the RP2350 drive.
2. Wait for CIRCUITPY. Extract the Python ZIP on your computer and copy the inner `pico_ble` directory to `CIRCUITPY/lib/`. Check that `CIRCUITPY/lib/pico_ble/__init__.py` exists.
3. Save the example below as `CIRCUITPY/code.py`. Pair with **Pico 2 W HID** in your device’s Bluetooth settings. If upgrading from v1.0.0, forget the previous pairing and pair again to refresh the media key report.
4. The pointer moves right and back once. If the example times out, check Bluetooth settings and reload the script. Other examples send real keystrokes or change volume, so prepare a safe input target first.

```python
from pico_ble import PicoBluetooth
import time

bt = PicoBluetooth(name="Pico 2 W HID")
print("Pair with Pico 2 W HID in Bluetooth settings.")
if bt.wait_for_connection(timeout=60):
    print("Connected. Moving the pointer in 2 seconds.")
    time.sleep(2)
    bt.mouse.smooth_move(60, 0, steps=6, delay=0.03)
    time.sleep(0.5)
    bt.mouse.smooth_move(-60, 0, steps=6, delay=0.03)
    print("Done.")
else:
    print("No connection after 60 seconds. Check pairing and retry.")
```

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

## License

See [LICENSE](LICENSE) for original contributions and [THIRD_PARTY.md](THIRD_PARTY.md) for upstream code, radio firmware and other dependencies.
