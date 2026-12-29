# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""High-level Bluetooth LE Keyboard interface for Raspberry Pi Pico W / Pico 2 W."""

import time

from .keycode import Keycode

try:
    import blehid as _blehid  # noqa: F401
except ImportError as exc:
    raise ImportError(
        "Native 'blehid' module not found. Flash the Pico 2 W BLEHID CircuitPython UF2 firmware first."
    ) from exc


# US QWERTY ASCII lookup: char -> (keycode, needs_shift)
_US_ASCII = {
    " ": (Keycode.SPACE, False),
    "\n": (Keycode.ENTER, False),
    "\r": (Keycode.ENTER, False),
    "\t": (Keycode.TAB, False),
    "a": (Keycode.A, False), "A": (Keycode.A, True),
    "b": (Keycode.B, False), "B": (Keycode.B, True),
    "c": (Keycode.C, False), "C": (Keycode.C, True),
    "d": (Keycode.D, False), "D": (Keycode.D, True),
    "e": (Keycode.E, False), "E": (Keycode.E, True),
    "f": (Keycode.F, False), "F": (Keycode.F, True),
    "g": (Keycode.G, False), "G": (Keycode.G, True),
    "h": (Keycode.H, False), "H": (Keycode.H, True),
    "i": (Keycode.I, False), "I": (Keycode.I, True),
    "j": (Keycode.J, False), "J": (Keycode.J, True),
    "k": (Keycode.K, False), "K": (Keycode.K, True),
    "l": (Keycode.L, False), "L": (Keycode.L, True),
    "m": (Keycode.M, False), "M": (Keycode.M, True),
    "n": (Keycode.N, False), "N": (Keycode.N, True),
    "o": (Keycode.O, False), "O": (Keycode.O, True),
    "p": (Keycode.P, False), "P": (Keycode.P, True),
    "q": (Keycode.Q, False), "Q": (Keycode.Q, True),
    "r": (Keycode.R, False), "R": (Keycode.R, True),
    "s": (Keycode.S, False), "S": (Keycode.S, True),
    "t": (Keycode.T, False), "T": (Keycode.T, True),
    "u": (Keycode.U, False), "U": (Keycode.U, True),
    "v": (Keycode.V, False), "V": (Keycode.V, True),
    "w": (Keycode.W, False), "W": (Keycode.W, True),
    "x": (Keycode.X, False), "X": (Keycode.X, True),
    "y": (Keycode.Y, False), "Y": (Keycode.Y, True),
    "z": (Keycode.Z, False), "Z": (Keycode.Z, True),
    "1": (Keycode.ONE, False), "!": (Keycode.ONE, True),
    "2": (Keycode.TWO, False), "@": (Keycode.TWO, True),
    "3": (Keycode.THREE, False), "#": (Keycode.THREE, True),
    "4": (Keycode.FOUR, False), "$": (Keycode.FOUR, True),
    "5": (Keycode.FIVE, False), "%": (Keycode.FIVE, True),
    "6": (Keycode.SIX, False), "^": (Keycode.SIX, True),
    "7": (Keycode.SEVEN, False), "&": (Keycode.SEVEN, True),
    "8": (Keycode.EIGHT, False), "*": (Keycode.EIGHT, True),
    "9": (Keycode.NINE, False), "(": (Keycode.NINE, True),
    "0": (Keycode.ZERO, False), ")": (Keycode.ZERO, True),
    "-": (Keycode.MINUS, False), "_": (Keycode.MINUS, True),
    "=": (Keycode.EQUALS, False), "+": (Keycode.EQUALS, True),
    "[": (Keycode.LEFT_BRACKET, False), "{": (Keycode.LEFT_BRACKET, True),
    "]": (Keycode.RIGHT_BRACKET, False), "}": (Keycode.RIGHT_BRACKET, True),
    "\\": (Keycode.BACKSLASH, False), "|": (Keycode.BACKSLASH, True),
    ";": (Keycode.SEMICOLON, False), ":": (Keycode.SEMICOLON, True),
    "'": (Keycode.QUOTE, False), '"': (Keycode.QUOTE, True),
    "`": (Keycode.GRAVE_ACCENT, False), "~": (Keycode.GRAVE_ACCENT, True),
    ",": (Keycode.COMMA, False), "<": (Keycode.COMMA, True),
    ".": (Keycode.PERIOD, False), ">": (Keycode.PERIOD, True),
    "/": (Keycode.FORWARD_SLASH, False), "?": (Keycode.FORWARD_SLASH, True),
}

# Turkish-Q overrides: char -> (keycode, modifier_or_None)
_TR_Q_EXTRA = {
    "ğ": (Keycode.LEFT_BRACKET, None), "Ğ": (Keycode.LEFT_BRACKET, Keycode.LEFT_SHIFT),
    "ü": (Keycode.RIGHT_BRACKET, None), "Ü": (Keycode.RIGHT_BRACKET, Keycode.LEFT_SHIFT),
    "ş": (Keycode.SEMICOLON, None), "Ş": (Keycode.SEMICOLON, Keycode.LEFT_SHIFT),
    "i": (Keycode.QUOTE, None), "İ": (Keycode.QUOTE, Keycode.LEFT_SHIFT),
    "ı": (Keycode.I, None), "I": (Keycode.I, Keycode.LEFT_SHIFT),
    "ö": (Keycode.COMMA, None), "Ö": (Keycode.COMMA, Keycode.LEFT_SHIFT),
    "ç": (Keycode.PERIOD, None), "Ç": (Keycode.PERIOD, Keycode.LEFT_SHIFT),
    ".": (Keycode.FORWARD_SLASH, None), ":": (Keycode.FORWARD_SLASH, Keycode.LEFT_SHIFT),
    ",": (Keycode.BACKSLASH, None), ";": (Keycode.BACKSLASH, Keycode.LEFT_SHIFT),
    "*": (Keycode.MINUS, None), "?": (Keycode.MINUS, Keycode.LEFT_SHIFT),
    "-": (Keycode.EQUALS, None), "_": (Keycode.EQUALS, Keycode.LEFT_SHIFT),
    '"': (Keycode.GRAVE_ACCENT, None),
    "@": (Keycode.Q, Keycode.RIGHT_ALT),
}


class BLEKeyboard:
    """Bluetooth LE Keyboard with adafruit_hid-style methods and US / TR-Q typing."""

    def __init__(self, hid, layout="us"):
        """Wrap a ``blehid.BLEHID`` (or ``PicoBluetooth``) instance.

        :param layout: ``"us"`` (default) or ``"tr"`` (Turkish-Q host layout).
        """
        self._hid = getattr(hid, "hid", hid)
        self.layout = layout.lower()

    @property
    def connected(self):
        return self._hid.connected

    def press(self, *keycodes):
        """Press and hold one or more keycodes (up to 6 non-modifier keys)."""
        self._hid.key_press(*keycodes)

    def release(self, *keycodes):
        """Release one or more keycodes."""
        self._hid.key_release(*keycodes)

    def release_all(self):
        """Release all currently pressed keys."""
        self._hid.key_release_all()

    def send(self, *keycodes):
        """Press all given keycodes together and immediately release them."""
        self._hid.send_keys(*keycodes)

    def write(self, text, delay=0.02):
        """Type a string using the configured keyboard layout (``"us"`` or ``"tr"``)."""
        for ch in text:
            if self.layout == "tr" and ch in _TR_Q_EXTRA:
                kc, mod = _TR_Q_EXTRA[ch]
                if mod is not None:
                    self._hid.send_keys(mod, kc)
                else:
                    self._hid.send_keys(kc)
            elif ch in _US_ASCII:
                kc, shifted = _US_ASCII[ch]
                if shifted:
                    self._hid.send_keys(Keycode.LEFT_SHIFT, kc)
                else:
                    self._hid.send_keys(kc)
            else:
                raise ValueError("Unsupported character for layout '{}': {!r}".format(self.layout, ch))
            if delay > 0:
                time.sleep(delay)
