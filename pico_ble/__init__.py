# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""CircuitPython Bluetooth LE HID library for Raspberry Pi Pico W & Pico 2 W."""

import time

try:
    import blehid as _blehid
except ImportError as exc:
    raise ImportError(
        "Native 'blehid' module not found. Flash the Pico 2 W BLEHID CircuitPython UF2 firmware first."
    ) from exc

from .keycode import Keycode
from .mouse import BLEMouse
from .keyboard import BLEKeyboard
from .consumer_control import BLEConsumerControl, ConsumerControlCode

__version__ = "1.1.0"
__all__ = [
    "PicoBluetooth",
    "BLEMouse",
    "BLEKeyboard",
    "BLEConsumerControl",
    "Keycode",
    "ConsumerControlCode",
    "crash_info",
]


def crash_info():
    """Return ``(breadcrumb, pc, lr)`` if the board hard-faulted before last reboot, else ``None``."""
    return _blehid.crash_info()


class PicoBluetooth:
    """Unified Bluetooth LE HID controller exposing ``mouse``, ``keyboard``, and ``media``."""

    def __init__(self, name="Pico 2 W HID", *, layout="us", debug=False):
        self._hid = _blehid.BLEHID(name=name, debug=debug)
        self.mouse = BLEMouse(self._hid)
        self.keyboard = BLEKeyboard(self._hid, layout=layout)
        self.media = BLEConsumerControl(self._hid)
        self.consumer_control = self.media

    @property
    def hid(self):
        """Underlying native ``blehid.BLEHID`` object."""
        return self._hid

    @property
    def name(self):
        return self._hid.name

    @property
    def connected(self):
        return self._hid.connected

    @property
    def advertising(self):
        return self._hid.advertising

    @property
    def debug(self):
        return self._hid.debug

    @debug.setter
    def debug(self, value):
        self._hid.debug = bool(value)

    def start_advertising(self):
        self._hid.start_advertising()

    def stop_advertising(self):
        self._hid.stop_advertising()

    def clear_bonds(self):
        """Disconnect and erase all stored Bluetooth pairings from flash."""
        self._hid.clear_bonds()

    def wait_for_connection(self, timeout=None, poll_interval=0.1):
        """Block until a BLE host connects (returns ``True``) or ``timeout`` seconds expire (``False``)."""
        start = time.monotonic()
        while not self._hid.connected:
            if timeout is not None and (time.monotonic() - start) >= timeout:
                return False
            time.sleep(poll_interval)
        return True
