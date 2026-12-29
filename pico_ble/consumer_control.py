# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Bluetooth LE Consumer Control (Media Keys) interface for Raspberry Pi Pico W / Pico 2 W."""

import time

try:
    import blehid as _blehid  # noqa: F401
except ImportError as exc:
    raise ImportError(
        "Native 'blehid' module not found. Flash the Pico 2 W BLEHID CircuitPython UF2 firmware first."
    ) from exc


class ConsumerControlCode:
    """Standard USB HID Consumer Page (0x0C) usage codes (compatible with adafruit_hid)."""

    RECORD = 0x00B2
    FAST_FORWARD = 0x00B3
    REWIND = 0x00B4
    SCAN_NEXT_TRACK = 0x00B5
    SCAN_PREVIOUS_TRACK = 0x00B6
    STOP = 0x00B7
    EJECT = 0x00B8
    PLAY_PAUSE = 0x00CD
    MUTE = 0x00E2
    VOLUME_DECREMENT = 0x00EA
    VOLUME_INCREMENT = 0x00E9
    BRIGHTNESS_DECREMENT = 0x0070
    BRIGHTNESS_INCREMENT = 0x006F
    AC_HOME = 0x0223
    AC_BACK = 0x0224
    AC_FORWARD = 0x0225
    AC_REFRESH = 0x0227
    AC_BOOKMARKS = 0x022A


class BLEConsumerControl:
    """Bluetooth LE Consumer Control (volume, playback, brightness, navigation)."""

    def __init__(self, hid):
        """Wrap an existing ``blehid.BLEHID`` (or ``PicoBluetooth``) instance."""
        self._hid = getattr(hid, "hid", hid)

    @property
    def connected(self):
        return self._hid.connected

    def press(self, code):
        """Press and hold a 16-bit HID Consumer Control usage code (0..0x03FF)."""
        if not 0 <= int(code) <= 0x03FF:
            raise ValueError("Consumer control code must be in range 0..0x03FF")
        self._hid.consumer_press(int(code))

    def release(self):
        """Release any currently held Consumer Control usage."""
        self._hid.consumer_release()

    def send(self, code, hold=0.0):
        """Send a Consumer Control key press and release."""
        if not 0 <= int(code) <= 0x03FF:
            raise ValueError("Consumer control code must be in range 0..0x03FF")
        if hold > 0:
            self._hid.consumer_press(int(code))
            time.sleep(hold)
            self._hid.consumer_release()
        else:
            self._hid.consumer_send(int(code))
