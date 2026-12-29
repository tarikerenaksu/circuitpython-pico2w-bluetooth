# Source and licensing notes

The [MIT license](LICENSE) covers the original Python wrapper, examples, tests and original patch contributions here. Ed-ong’s native HID implementation is part of [this CircuitPython fork](https://github.com/ed-ong/circuitpython/tree/bef9ae26c8851c2954ccbc73630478f1075db988). Existing copyright notices and individual file terms still apply. A locally built firmware image incorporates software from several projects under separate terms.

## Before redistributing a build

This project targets **Raspberry Pi Pico 2 W**. Distribution of prebuilt UF2 release assets is paused while firmware redistribution terms are reviewed. Check the sources, enabled modules and linker map of your build and supply all applicable notices. The reference material below is a partial inventory of the source tree used for the v1.1.0 patch. It does not establish the precise contents of earlier binaries or clear every component for redistribution.

- **CYW43 driver.** The pinned driver predates the [MIT change](https://github.com/georgerobotics/cyw43-driver/commit/1828b5ada8f27b0ba2ab8686ae144b5a79edc823). See its [Raspberry Pi terms](third_party/cyw43-driver/LICENSE.RP) and [alternative license](third_party/cyw43-driver/LICENSE). The Raspberry Pi terms require accompanying notices for binary distributions.
- **BTstack.** Read the [BlueKitchen license](third_party/btstack/LICENSE) and the [Raspberry Pi supplemental terms](third_party/pico-sdk/src/rp2_common/pico_btstack/LICENSE.RP). The latter explicitly lists Pico 2 W. Check its product and distribution scope before reuse.
- **Radio firmware.** Check the rights for the [CYW43439 firmware data](https://github.com/georgerobotics/cyw43-driver/tree/dd7568229f3bf7a37737b9e1ef250c26efe75b23/firmware) separately, including the Bluetooth patch and Wi-Fi/BT image. The driver license alone does not resolve this review.
- **MP3 decoder.** The [Helix source header](third_party/mp3/source-header.txt) specifies RPSL/RCSL terms. For distribution under [RPSL 1.0](https://opensource.org/license/RPSL-1.0), review section 2.1 and Exhibit A for source access, object-code notices and their placement. Source headers alone are insufficient.

## Reference revisions

Some dependencies are optional. Links under “Local files” include license files and, where indicated, individual source headers. See each upstream tree for file-specific notices and other dependencies. The TLSF BSD text uses the CircuitPython BSD-3-Clause template with the copyright from tlsf.h.

| Component | Upstream revision | Local files |
|---|---|---|
| circuitpython | [bef9ae26c8](https://github.com/ed-ong/circuitpython/tree/bef9ae26c8851c2954ccbc73630478f1075db988) | [LICENSE](third_party/circuitpython/LICENSE), [LICENSE_MicroPython](third_party/circuitpython/LICENSE_MicroPython) |
| pico-sdk | [a1438dff1d](https://github.com/raspberrypi/pico-sdk/tree/a1438dff1d38bd9c65dbd693f0e5db4b9ae91779) | [LICENSE.TXT](third_party/pico-sdk/LICENSE.TXT), [src/rp2_common/pico_btstack/LICENSE.RP](third_party/pico-sdk/src/rp2_common/pico_btstack/LICENSE.RP) |
| cyw43-driver | [dd7568229f](https://github.com/georgerobotics/cyw43-driver/tree/dd7568229f3bf7a37737b9e1ef250c26efe75b23) | [LICENSE](third_party/cyw43-driver/LICENSE), [LICENSE.RP](third_party/cyw43-driver/LICENSE.RP) |
| btstack | [501e6d2b86](https://github.com/bluekitchen/btstack/tree/501e6d2b86e6c92bfb9c390bcf55709938e25ac1) | [3rd-party/micro-ecc/LICENSE.txt](third_party/btstack/3rd-party/micro-ecc/LICENSE.txt), [LICENSE](third_party/btstack/LICENSE) |
| tinyusb | [5453ed09f1](https://github.com/hathach/tinyusb/tree/5453ed09f19af010b6a361562d967cfa30aaadc6) | [LICENSE](third_party/tinyusb/LICENSE) |
| lwip | [bd522fde94](https://github.com/adafruit/lwip/tree/bd522fde9409398297b4e3244c92576b86ef16ec) | [COPYING](third_party/lwip/COPYING) |
| ulab | [1d3ddd8f52](https://github.com/v923z/micropython-ulab/tree/1d3ddd8f5228e2c7335dac71f4846e6abb0ec9f9) | [LICENSE](third_party/ulab/LICENSE) |
| mbedtls | [ece41aa84d](https://github.com/Mbed-TLS/mbedtls/tree/ece41aa84d7879d7e55c59e955a5884b541f7f3b) | [LICENSE](third_party/mbedtls/LICENSE) |
| mp3 | [aac02afd9f](https://github.com/adafruit/Adafruit_MP3/tree/aac02afd9f24d2ee930f650156654ab9211a306a) | [source-header.txt](third_party/mp3/source-header.txt) |
| tlsf | [ea82911f4c](https://github.com/espressif/tlsf/tree/ea82911f4c7180f351bb17491b6bcb450e7ad812) | [BSD-3-Clause.txt](third_party/tlsf/BSD-3-Clause.txt), [source-header.txt](third_party/tlsf/source-header.txt) |
| pio-usb | [a5a2f5ae91](https://github.com/sekigon-gonnoc/Pico-PIO-USB/tree/a5a2f5ae91988449ba576ec9d237e806d5cd4416) | [LICENSE](third_party/pio-usb/LICENSE) |
| picodvi | [987cc88a70](https://github.com/circuitpython/PicoDVI/tree/987cc88a70fc7d2280bdf32428f12d42b7ea7c43) | [LICENSE](third_party/picodvi/LICENSE) |
| protomatter | [425b6c7f88](https://github.com/adafruit/Adafruit_Protomatter/tree/425b6c7f887cca5d24d768d8c80c74ba7eb88dc6) | [source-header.txt](third_party/protomatter/source-header.txt) |
| floppy | [a20190fb04](https://github.com/adafruit/Adafruit_Floppy/tree/a20190fb04d14197dcc2b578d54ce0ba9223f525) | Check upstream file headers |
| quirc | [8c6ffa228a](https://github.com/adafruit/quirc/tree/8c6ffa228a4c7643daed7039d3c51d38a43991b8) | [LICENSE](third_party/quirc/LICENSE) |
