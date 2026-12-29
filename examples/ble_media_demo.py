# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Bluetooth LE Consumer Control (Media Keys) demo: volume & playback control."""

import time

from pico_ble import ConsumerControlCode, PicoBluetooth

bt = PicoBluetooth(name="Pico 2 W Media", debug=True)
print("Waiting for Bluetooth connection...")
bt.wait_for_connection()
print("Connected! Sending volume up / volume down in 2 seconds...")
time.sleep(2)

bt.media.send(ConsumerControlCode.VOLUME_INCREMENT)
time.sleep(0.5)
bt.media.send(ConsumerControlCode.VOLUME_DECREMENT)
time.sleep(0.5)
# bt.media.send(ConsumerControlCode.PLAY_PAUSE)

print("Media demo done!")
while True:
    time.sleep(1)
