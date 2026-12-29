# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Unit tests for pico_ble using a mock native blehid module."""

import sys
import types

import pytest


class FakeBLEHID:
    """In-memory mock matching the native CircuitPython blehid.BLEHID interface."""

    def __init__(self, name="Pico HID", *, debug=False):
        if not 1 <= len(name) <= 20:
            raise ValueError("name length out of range")
        self.name = name
        self.debug = debug
        self.connected = True
        self.advertising = False
        self.events = []

    def start_advertising(self):
        self.advertising = True
        self.events.append(("start_advertising",))

    def stop_advertising(self):
        self.advertising = False
        self.events.append(("stop_advertising",))

    def clear_bonds(self):
        self.connected = False
        self.events.append(("clear_bonds",))

    def mouse_move(self, x=0, y=0, wheel=0):
        self.events.append(("mouse_move", x, y, wheel))

    def mouse_press(self, buttons):
        self.events.append(("mouse_press", buttons))

    def mouse_release(self, buttons):
        self.events.append(("mouse_release", buttons))

    def mouse_release_all(self):
        self.events.append(("mouse_release_all",))

    def mouse_click(self, buttons):
        self.events.append(("mouse_click", buttons))

    def key_press(self, *keycodes):
        self.events.append(("key_press", keycodes))

    def key_release(self, *keycodes):
        self.events.append(("key_release", keycodes))

    def key_release_all(self):
        self.events.append(("key_release_all",))

    def send_keys(self, *keycodes):
        self.events.append(("send_keys", keycodes))

    def consumer_press(self, code):
        self.events.append(("consumer_press", code))

    def consumer_release(self):
        self.events.append(("consumer_release",))

    def consumer_send(self, code):
        self.events.append(("consumer_send", code))


@pytest.fixture(autouse=True)
def mock_blehid_module(monkeypatch):
    fake_mod = types.ModuleType("blehid")
    fake_mod.LEFT = 1
    fake_mod.RIGHT = 2
    fake_mod.MIDDLE = 4
    fake_mod.BACK = 8
    fake_mod.FORWARD = 16
    fake_mod.BLEHID = FakeBLEHID
    fake_mod.crash_info = lambda: None
    monkeypatch.setitem(sys.modules, "blehid", fake_mod)
    for mod_name in list(sys.modules):
        if mod_name == "pico_ble" or mod_name.startswith("pico_ble."):
            monkeypatch.delitem(sys.modules, mod_name, raising=False)
    yield fake_mod


def test_pico_bluetooth_lifecycle():
    from pico_ble import PicoBluetooth, crash_info

    bt = PicoBluetooth(name="Test Pico 2 W", debug=True)
    assert bt.name == "Test Pico 2 W"
    assert bt.debug is True
    assert bt.connected is True
    assert bt.wait_for_connection(timeout=0.1) is True
    assert crash_info() is None

    bt.debug = False
    assert bt.debug is False
    bt.start_advertising()
    assert bt.advertising is True
    bt.stop_advertising()
    assert bt.advertising is False
    bt.clear_bonds()
    assert bt.connected is False
    assert bt.wait_for_connection(timeout=0.05, poll_interval=0.01) is False


def test_mouse_move_smooth_scroll_and_clicks():
    from pico_ble import PicoBluetooth

    bt = PicoBluetooth(name="Mouse Test")
    bt.mouse.move(10, -5, 1)
    assert bt.hid.events[-1] == ("mouse_move", 10, -5, 1)

    bt.hid.events.clear()
    bt.mouse.smooth_move(100, -50, steps=10, delay=0)
    total_x = sum(ev[1] for ev in bt.hid.events if ev[0] == "mouse_move")
    total_y = sum(ev[2] for ev in bt.hid.events if ev[0] == "mouse_move")
    assert total_x == 100
    assert total_y == -50

    bt.hid.events.clear()
    bt.mouse.scroll(-3)
    assert bt.hid.events == [("mouse_move", 0, 0, -3)]

    bt.hid.events.clear()
    bt.mouse.click(bt.mouse.RIGHT_BUTTON, hold=0)
    assert bt.hid.events == [("mouse_press", 2), ("mouse_release", 2)]

    bt.hid.events.clear()
    bt.mouse.drag(30, 15, steps=3, delay=0)
    assert bt.hid.events[0] == ("mouse_press", 1)
    assert bt.hid.events[-1] == ("mouse_release", 1)
    drag_x = sum(ev[1] for ev in bt.hid.events if ev[0] == "mouse_move")
    drag_y = sum(ev[2] for ev in bt.hid.events if ev[0] == "mouse_move")
    assert (drag_x, drag_y) == (30, 15)


def test_keyboard_us_and_turkish_layouts():
    from pico_ble import Keycode, PicoBluetooth

    bt_us = PicoBluetooth(name="KB US", layout="us")
    bt_us.keyboard.write("Hi!\n", delay=0)
    assert bt_us.hid.events == [
        ("send_keys", (Keycode.LEFT_SHIFT, Keycode.H)),
        ("send_keys", (Keycode.I,)),
        ("send_keys", (Keycode.LEFT_SHIFT, Keycode.ONE)),
        ("send_keys", (Keycode.ENTER,)),
    ]

    bt_tr = PicoBluetooth(name="KB TR", layout="tr")
    bt_tr.keyboard.write("ğİ@", delay=0)
    assert bt_tr.hid.events == [
        ("send_keys", (Keycode.LEFT_BRACKET,)),
        ("send_keys", (Keycode.LEFT_SHIFT, Keycode.QUOTE)),
        ("send_keys", (Keycode.RIGHT_ALT, Keycode.Q)),
    ]

    with pytest.raises(ValueError):
        bt_us.keyboard.write("ğ", delay=0)


def test_consumer_control_media_keys():
    from pico_ble import ConsumerControlCode, PicoBluetooth

    bt = PicoBluetooth(name="Media Test")
    assert bt.media is bt.consumer_control

    bt.media.send(ConsumerControlCode.VOLUME_INCREMENT)
    assert bt.hid.events[-1] == ("consumer_send", 0x00E9)

    bt.hid.events.clear()
    bt.media.send(ConsumerControlCode.PLAY_PAUSE, hold=0.001)
    assert bt.hid.events == [
        ("consumer_press", 0x00CD),
        ("consumer_release",),
    ]

    with pytest.raises(ValueError):
        bt.media.send(0x0400)
