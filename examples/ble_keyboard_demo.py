# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Bluetooth LE Keyboard demo: typing text and keyboard shortcuts."""

import time
from pico_ble import PicoBluetooth, Keycode

# Use layout="tr" if your host uses Turkish-Q, or layout="us" for US QWERTY
bt = PicoBluetooth(name="Pico 2 W KB", layout="us", debug=True)
print("Waiting for Bluetooth connection...")
bt.wait_for_connection()
print("Connected! Open a text editor — typing in 3 seconds...")
time.sleep(3)

bt.keyboard.write("Hello from Raspberry Pi Pico 2 W over Bluetooth LE!\n")
time.sleep(0.5)

# Example shortcut: Ctrl+A (Select All)
# bt.keyboard.send(Keycode.CONTROL, Keycode.A)

print("Done!")
while True:
    time.sleep(1)
