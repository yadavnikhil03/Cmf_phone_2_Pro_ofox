# OrangeFox Recovery for Nothing CMF Phone 2 Pro (Galaga)

Unofficial OrangeFox 14.1 recovery for the Nothing CMF Phone 2 Pro (`Galaga`, model `A001`, MediaTek MT6878). The device has no recovery partition, so recovery is packed into `vendor_boot` while the stock platform fragment is kept for normal boot.

## Device specifications

| | |
|---|---|
| SoC | MediaTek Dimensity 7300 Pro (MT6878) |
| CPU | 4 x 2.5 GHz Cortex-A78 + 4 x 2.0 GHz Cortex-A55 |
| GPU | Mali-G615 MC2 |
| RAM / storage | 8 GB / 128-256 GB, microSD (hybrid SIM slot) |
| Display | 1080 x 2392, 6.77 in, 60/120 Hz |
| Battery | 5000 mAh |
| Shipped | Android 15, NothingOS 3.2 |
| Current | Android 16, NothingOS 4.1, `B4.1-261028-1604` |
| Vendor | Android 14, SDK 34 |

## 📌 Status

Almost everything works (UI/touch, decrypt, backup/restore, ADB/MTP/sideload, microSD/USB OTG). Use with caution. Tested on NothingOS 4.1 (`B4.1-261028-1604`) with the upstream build.

`fox_14.1` is the maintained branch. `fox_16.0` needs more testing.

## ⚡ Flash

### ADB sideload (zip)

Use this when recovery is already installed and booted.

```bash
adb reboot recovery
adb sideload OrangeFox-*-Unofficial-galaga-fox_14.1-*.zip
```

### Fastboot (img)

Use this to install or replace recovery from the bootloader. The bootloader must be unlocked. Check your download against the `.sha256` file from the release first. Then flash the `-vendor_boot.img` file from the release, or the identical `recovery.img` from inside the zip.

```bash
adb reboot bootloader
fastboot flash vendor_boot recovery.img
fastboot reboot recovery
```

## 📝 Notes

- Only the boot, vbmeta, dtbo and similar slot images can be flashed from the UI. Bootloader and modem firmware partitions are not listed.
- `persist`, `nvram`, `nvdata`, `nvcfg` and `protect1/2` are listed for backup. They hold the IMEI, calibration and security keys of **your** device. Back them up once, keep the copy safe, and never restore a backup from another phone.
- `vendor_boot` is shared with Android, and this image adds `androidboot.selinux=permissive` to its command line, as in the original build. Stock (`user`) builds ignore the flag, but `userdebug`/`eng` custom ROMs will run with SELinux permissive while this recovery is installed.
- Keep `/metadata` on f2fs. Formatting it resets encryption keys, so only do it when wiping `/data`.
- Never format `/persist`. It holds the device security keys.

## Logs

If you run into a bug or flash issue, pull the recovery logs over ADB and share them along with a short description of what happened:

```bash
adb pull /data/recovery/log.gz
adb pull /data/recovery/last_log.gz
```

- `log.gz` is the current recovery log.
- `last_log.gz` is the log from the previous boot/session.
- If no log file is available, describe the problem clearly, the steps that triggered it, and what ROM/firmware you were using.

## ❓ FAQ

**Q: Sideload/ROM flash failed, what should I check?**  
A: Use the ROM's matching `super_empty.img` from fastboot when the ROM provides one, then retry.

**Q: What should I keep handy for unbrick/recovery?**  
A: Keep the Nothing Flash Tool and a matching stock `.ntpi` firmware package for your device.

**Q: Device shows "Press Power Button To Boot" and won't boot normally?**  
A: Boot to bootloader and run `fastboot oem cdms fix`, then reboot.

**Q: Where do I report bugs/issues?**  
A: Contact [yadavnikhil03](https://github.com/yadavnikhil03) with [logs](#logs) and details.

## Credits

- [AshBorn](https://github.com/RipperHybrid/android_recovery_galaga) for the original device tree
- [OrangeFox Recovery Project](https://gitlab.com/OrangeFox) and [TeamWin](https://twrp.me)
- [Nothing Archive](https://github.com/spike0en/nothing_archive) for the stock firmware images used to verify the prebuilts
- Nothing for the kernel source and firmware

## 👤 Maintainer

- [**yadavnikhil03**](https://github.com/yadavnikhil03)
