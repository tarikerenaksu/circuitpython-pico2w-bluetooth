# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""High-level Bluetooth LE Mouse interface for Raspberry Pi Pico W / Pico 2 W."""

import time

try:
    import blehid as _blehid
except ImportError as exc:
    raise ImportError(
        "Native 'blehid' module not found. Flash the Pico 2 W BLEHID CircuitPython UF2 firmware first."
    ) from exc


class BLEMouse:
    """Bluetooth LE Mouse with an adafruit_hid.mouse.Mouse-compatible API."""

    LEFT_BUTTON = _blehid.LEFT
    RIGHT_BUTTON = _blehid.RIGHT
    MIDDLE_BUTTON = _blehid.MIDDLE
    BACK_BUTTON = _blehid.BACK
    FORWARD_BUTTON = _blehid.FORWARD

    def __init__(self, hid):
        """Wrap an existing ``blehid.BLEHID`` (or ``PicoBluetooth``) instance."""
        self._hid = getattr(hid, "hid", hid)

    @property
    def connected(self):
        return self._hid.connected

    def move(self, x=0, y=0, wheel=0):
        """Move cursor and/or scroll wheel by relative values."""
        self._hid.mouse_move(x=int(x), y=int(y), wheel=int(wheel))

    def smooth_move(self, dx, dy, steps=10, delay=0.015):
        """Move cursor smoothly over multiple small HID reports."""
        steps = max(1, int(steps))
        sent_x = 0
        sent_y = 0
        for i in range(1, steps + 1):
            target_x = round(dx * i / steps)
            target_y = round(dy * i / steps)
            step_x = target_x - sent_x
            step_y = target_y - sent_y
            if step_x or step_y:
                self._hid.mouse_move(x=step_x, y=step_y)
                sent_x = target_x
                sent_y = target_y
            if delay > 0:
                time.sleep(delay)

    def scroll(self, delta):
        """Scroll vertically (positive = up, negative = down)."""
        self._hid.mouse_move(wheel=int(delta))

    def press(self, buttons):
        """Press and hold one or more mouse buttons."""
        self._hid.mouse_press(buttons)

    def release(self, buttons):
        """Release one or more mouse buttons."""
        self._hid.mouse_release(buttons)

    def release_all(self):
        """Release all mouse buttons."""
        self._hid.mouse_release_all()

    def click(self, buttons=LEFT_BUTTON, hold=0.02):
        """Click (press, brief hold, release) the given button(s)."""
        self._hid.mouse_press(buttons)
        if hold > 0:
            time.sleep(hold)
        self._hid.mouse_release(buttons)

    def double_click(self, buttons=LEFT_BUTTON, interval=0.08):
        """Double-click the given button(s)."""
        self.click(buttons)
        time.sleep(interval)
        self.click(buttons)

    def drag(self, dx, dy, button=LEFT_BUTTON, steps=12, delay=0.015):
        """Hold ``button``, smoothly drag by ``(dx, dy)``, then release."""
        self.press(button)
        time.sleep(0.03)
        self.smooth_move(dx, dy, steps=steps, delay=delay)
        time.sleep(0.03)
        self.release(button)
