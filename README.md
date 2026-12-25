<div align="center">

<img src="assets/banner.svg" alt="OrangeFox Recovery for the CMF Phone 2 Pro" width="100%">

[![Release](https://img.shields.io/github/v/release/yadavnikhil03/Cmf_phone_2_Pro_ofox?style=for-the-badge&label=release&color=ff6a1a)](https://github.com/yadavnikhil03/Cmf_phone_2_Pro_ofox/releases)
[![Downloads](https://img.shields.io/github/downloads/yadavnikhil03/Cmf_phone_2_Pro_ofox/total?style=for-the-badge&color=ff6a1a)](https://github.com/yadavnikhil03/Cmf_phone_2_Pro_ofox/releases)
[![Lint](https://img.shields.io/github/actions/workflow/status/yadavnikhil03/Cmf_phone_2_Pro_ofox/lint.yml?branch=fox_14.1&style=for-the-badge&label=lint)](https://github.com/yadavnikhil03/Cmf_phone_2_Pro_ofox/actions/workflows/lint.yml)

**[Download](https://github.com/yadavnikhil03/Cmf_phone_2_Pro_ofox/releases)** ·
**[Install](#install)** ·
**[What works](#what-works)** ·
**[FAQ](#faq)** ·
**[Report a bug](#logs)**

</div>

OrangeFox for the Nothing CMF Phone 2 Pro (`galaga`). This phone has no recovery partition, so recovery lives inside `vendor_boot`, next to the stock files Android needs to boot. Those stock files are kept as they are, and every build is checked against them.

Created by **[AshBorn](https://github.com/RipperHybrid)**, who built the device tree and did the bring-up work that makes this recovery possible. The original project is [android_recovery_galaga](https://github.com/RipperHybrid/android_recovery_galaga).

## What works

| Feature | Status | |
|:--|:-:|:--|
| Touch and UI | ✅ | |
| Data decryption | ✅ | |
| ADB, MTP and sideload | ✅ | |
| Backup | ✅ | |
| Restore | ☑️ | Reported working in the original build, not retested here |
| microSD and USB OTG | ✅ | |
| Flashlight | ✅ | |
| KernelSU and KernelSU Next | ☑️ | Support is included, not retested here |

Based on stock firmware `B4.1-261028-1604` (Nothing OS 4.1, Android 16). ROMs tried with the original build are listed in the [changelog](CHANGELOG.md#tested).

## Install

> [!WARNING]
> You need an unlocked bootloader. A bad `vendor_boot` stops Android from booting too, so back up your data and keep the stock `vendor_boot.img` for your firmware version ready.

### First install, from fastboot

1. Download the `-vendor_boot.img` and `.sha256` files from [Releases](https://github.com/yadavnikhil03/Cmf_phone_2_Pro_ofox/releases), and compare the checksum.
2. Flash it and boot into recovery:

```bash
adb reboot bootloader
fastboot flash vendor_boot OrangeFox-*-vendor_boot.img
fastboot reboot recovery
```

On Windows, type the full file name instead of `*`.

### Update, from recovery

1. Boot into recovery with `adb reboot recovery`.
2. On the phone, open **ADB & Sideload** and swipe to start it.
3. Send the zip from your computer:

```bash
adb sideload OrangeFox-*.zip
```

### Go back to stock

```bash
fastboot flash vendor_boot vendor_boot.img   # stock image for your firmware version
fastboot reboot
```

## Before you flash anything else

> [!CAUTION]
> - **Never format `persist`.** It holds your device's security keys.
> - **Never restore a backup from another phone.** `persist`, `nvram`, `nvdata`, `nvcfg` and `protect1/2` hold your IMEI and calibration. Back them up once and keep the copy safe.
> - **Keep `/metadata` on f2fs.** Formatting it resets the encryption keys, so only do it when wiping `/data`.

> [!NOTE]
> `userdebug` and `eng` custom ROMs run with SELinux permissive while this recovery is installed. Stock firmware is not affected.

## FAQ

<details>
<summary><b>Sideload or a ROM flash failed. What now?</b></summary>
<br>

If the ROM provides a `super_empty.img`, reset the `super` partition with it from the bootloader, then flash the ROM again:

```bash
fastboot wipe-super super_empty.img
```

This removes the installed system, so the phone won't boot into Android until the ROM is flashed.
</details>

<details>
<summary><b>The phone shows "Press Power Button To Boot" and won't start</b></summary>
<br>

Boot to the bootloader, run `fastboot oem cdms fix`, then reboot.
</details>

<details>
<summary><b>What should I keep ready in case something breaks?</b></summary>
<br>

The Nothing Flash Tool and the stock `.ntpi` firmware package for your device.
</details>

<details>
<summary><b>Which partitions can I flash from the UI?</b></summary>
<br>

Only boot, vbmeta, dtbo and similar slot images. Bootloader and modem firmware partitions are hidden on purpose.
</details>

<details>
<summary><b>Which branch should I use?</b></summary>
<br>

`fox_14.1`. The `fox_16.0` branch needs more testing.
</details>

## Logs

Found a bug? Pull the logs right after it happens:

```bash
adb pull /tmp/recovery.log            # live log, works without decryption
adb pull /data/recovery/log.gz        # saved copy
adb pull /data/recovery/last_log.gz   # previous session
```

When you report the problem, include the logs, your ROM or firmware version and the steps that caused it.

<details>
<summary><b>Device specifications</b></summary>
<br>

| | |
|:--|:--|
| Model | `A001` (`galaga`) |
| SoC | MediaTek Dimensity 7300 Pro (MT6878) |
| CPU | 4 x 2.5 GHz Cortex-A78 + 4 x 2.0 GHz Cortex-A55 |
| GPU | Mali-G615 MC2 |
| RAM and storage | 8 GB, 128 or 256 GB, microSD (hybrid SIM slot) |
| Display | 6.77 in, 1080 x 2392, 120 Hz |
| Battery | 5000 mAh |
| Shipped with | Android 15, Nothing OS 3.2 |

</details>

## Credits

- **[AshBorn](https://github.com/RipperHybrid/android_recovery_galaga)**, author of this device tree
- [OrangeFox Recovery Project](https://gitlab.com/OrangeFox) and [TeamWin](https://twrp.me)
- [Nothing Archive](https://github.com/spike0en/nothing_archive) for the stock firmware images
- Nothing for the kernel source and firmware

Original author: [AshBorn](https://github.com/RipperHybrid).
