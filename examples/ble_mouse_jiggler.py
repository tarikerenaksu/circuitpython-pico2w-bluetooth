# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Bluetooth LE Mouse Jiggler: gently nudges cursor every 30 seconds."""

import time

from pico_ble import PicoBluetooth

bt = PicoBluetooth(name="Pico 2 W Jiggler")

while True:
    if bt.connected:
        bt.mouse.move(x=2, y=0)
        time.sleep(0.1)
        bt.mouse.move(x=-2, y=0)
    time.sleep(30)
