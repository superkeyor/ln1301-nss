# ln1301-nss

OpenWrt images with NSS hardware offload ([ppe-nss](https://ppenss.github.io)) for the Linksys LN1301 / MX4300,
with a few extra packages and a first-boot script baked in. Both a **factory** image (install from the stock
Linksys firmware) and a **sysupgrade** image are built, so no official OpenWrt image is needed first.

## Install

1. In the stock Linksys web page (192.168.1.1, password on the sticker), click "CA" at the bottom for support
   mode, then Connectivity > Choose file: the `factory.bin` from the newest [release](../../releases/latest).
   If there is no button, use https://192.168.1.1/fwupdate.html.
2. Join the open Wi-Fi "OpenWrt" (or use a cable on a LAN port) and configure the router.

![LN1301 back panel: USB, Ethernet 1 2 3, Internet, 12V](docs/ports.png)

<!-- swrt.sh ports -->
```
socket    port  network                 addresses      Wi-Fi band
1         lan1  IoT                     192.168.3.x    2.4 GHz
2         lan2  LAN + IoT tagged        192.168.1.x    5 GHz high
          (NanoPC/shome: Home 192.168.1.2 untagged, Home Assistant 192.168.3.2 on VLAN 3)
3         lan3  LAN                     192.168.1.x    5 GHz high
          (Media 192.168.1.3: wired, so Wake-on-LAN still works after a router reboot)
-         -     Guest (Wi-Fi only)      192.168.2.x    5 GHz low
Internet  wan   WAN (DHCP from the ISP)
Sockets 1-3 = lan1-lan3 is inferred: after flashing, swrt.sh setup vlan prints the port map with each port's link.
```
<!-- /swrt.sh ports -->

The table is written by `swrt.sh firmware push` from the router setup script, which sets the ports; edit it there.

The MX4300 has two firmware slots: if the new image fails to boot three times, it starts the other one again.
Check first that the router is an MX4300 and not a HomeWRK (see the
[OpenWrt wiki](https://openwrt.org/toh/linksys/mx4300)).

## How it is built

[`build.yml`](.github/workflows/build.yml) takes the ImageBuilder of the newest ppe-nss release from
[JuliusBairaktaris/Qualcommax_NSS_Builder](https://github.com/JuliusBairaktaris/Qualcommax_NSS_Builder), adds the
packages and first-boot script in [`config/image.json`](config/image.json), and releases the images as
`nss-<ppe-nss build>-<hash of config and plan.py>`. It runs daily and on every change to the config, and builds only versions
that are not released yet.

ppe-nss sorts devices into build groups and renames them now and then (the MX4300 moved from `ipq807x-1g` to
`ipq807x` in December 2026), so [`plan.py`](scripts/plan.py) takes the group each release lists for the
`linksys_mx4300` profile instead of a fixed one.

`config/image.json` is written by `swrt.sh firmware push` (the router setup script); edit it there.
