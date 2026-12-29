# SPDX-FileCopyrightText: 2026
# SPDX-License-Identifier: MIT
"""Simultaneous Wi-Fi + Bluetooth LE HID test on Raspberry Pi Pico 2 W."""

import os
import time

import wifi

from pico_ble import PicoBluetooth

bt = PicoBluetooth(name="Pico 2 W Dual", debug=True)

ssid = os.getenv("CIRCUITPY_WIFI_SSID")
password = os.getenv("CIRCUITPY_WIFI_PASSWORD")
if ssid:
    print("Connecting to Wi-Fi:", ssid)
    wifi.radio.connect(ssid, password)
    print("Wi-Fi IP:", wifi.radio.ipv4_address)
else:
    print("Set CIRCUITPY_WIFI_SSID and CIRCUITPY_WIFI_PASSWORD in settings.toml to test Wi-Fi.")

print("Waiting for Bluetooth connection...")
bt.wait_for_connection()
print("Both Bluetooth and Wi-Fi active!")

while True:
    if bt.connected:
        bt.mouse.move(x=5, y=0)
        time.sleep(0.2)
        bt.mouse.move(x=-5, y=0)
    time.sleep(5)
