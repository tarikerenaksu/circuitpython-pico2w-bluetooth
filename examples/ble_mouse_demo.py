# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Bluetooth LE Mouse demo: smooth square, scroll, and click."""

import time

from pico_ble import PicoBluetooth

bt = PicoBluetooth(name="Pico 2 W Mouse", debug=True)
print("Waiting for Bluetooth connection...")
bt.wait_for_connection()
print("Connected! Starting mouse demo in 2 seconds...")
time.sleep(2)

# Draw a smooth square
for dx, dy in [(120, 0), (0, 120), (-120, 0), (0, -120)]:
    bt.mouse.smooth_move(dx, dy, steps=12, delay=0.02)
    time.sleep(0.2)

# Scroll down and back up
bt.mouse.scroll(-3)
time.sleep(0.4)
bt.mouse.scroll(3)

print("Done!")
while True:
    time.sleep(1)
