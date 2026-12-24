#!/usr/bin/env python3
"""Check a repacked galaga vendor_boot image before it is published.

A bad vendor_boot stops both recovery and Android from booting, so compare the
image with the stock ramdisk that ships in this tree instead of trusting the
repack step. The ramdisks are concatenated cpio archives; they are read the way
the kernel does it (every archive is unpacked, the last entry wins).

Usage: verify-vendor-boot.py IMAGE [DEVICE_TREE]
"""
import pathlib
import stat
import struct
import subprocess
import sys

PARTITION_SIZE = 64 * 1024 * 1024
RAMDISK_PLATFORM = 1
RAMDISK_RECOVERY = 2
RECOVERY_FILES = (
    "init",
    "system/bin/recovery",
    "system/bin/init",
    "system/bin/mtk_plpath_utils",
    "system/bin/galaga_tee_prep.sh",
    "system/bin/galaga_flashlight.sh",
    "system/bin/galaga_usb_drp.sh",
    "system/bin/galaga_vbmeta_spoof.sh",
    "system/lib64/libsysutils.so",
    "system/lib64/libhidlmemory.so",
    "vendor/bin/mcDriverDaemon",
    "vendor/bin/hw/android.hardware.boot-service.mtk",
    "vendor/bin/hw/android.hardware.security.keymint@3.0-service.trustonic",
    "init.recovery.mt6878.rc",
)

errors = []


def check(ok, message):
    print(f"{'ok  ' if ok else 'FAIL'} {message}")
    if not ok:
        errors.append(message)


def unlz4(data):
    return subprocess.run(
        ["lz4", "-dc"], input=data, stdout=subprocess.PIPE, check=True
    ).stdout


def read_cpio(data):
    files = {}
    pos = 0
    while pos < len(data):
        if data[pos] == 0:  # padding between archives
            pos += 1
            continue
        if data[pos:pos + 6] != b"070701":
            raise ValueError(f"bad cpio magic at offset {pos}")
        field = [int(data[pos + 6 + 8 * i:pos + 14 + 8 * i], 16) for i in range(13)]
        mode, size, name_size = field[1], field[6], field[11]
        name = data[pos + 110:pos + 109 + name_size].decode()
        body = (pos + 110 + name_size + 3) & ~3
        if name != "TRAILER!!!":
            if stat.S_ISLNK(mode):  # permission bits of a symlink are ignored
                mode = stat.S_IFLNK
            files[name.removeprefix("./")] = (mode, data[body:body + size])
        pos = (body + size + 3) & ~3
    return files


def parse_vendor_boot(data):
    if data[:8] != b"VNDRBOOT":
        raise ValueError("not a vendor_boot image")
    version, page = struct.unpack_from("<2I", data, 8)
    if version != 4:
        raise ValueError(f"unexpected header version {version}")
    ramdisk_size, = struct.unpack_from("<I", data, 24)
    header_size, dtb_size = struct.unpack_from("<2I", data, 2096)
    _, count, entry_size, _ = struct.unpack_from("<4I", data, 2112)

    def align(value):
        return (value + page - 1) // page * page

    ramdisk = align(header_size)
    dtb = ramdisk + align(ramdisk_size)
    table = dtb + align(dtb_size)
    fragments = {}
    for i in range(count):
        size, offset, kind = struct.unpack_from("<3I", data, table + i * entry_size)
        fragments[kind] = data[ramdisk + offset:ramdisk + offset + size]
    return data[dtb:dtb + dtb_size], fragments, count


def main():
    image = pathlib.Path(sys.argv[1])
    tree = pathlib.Path(
        sys.argv[2] if len(sys.argv) > 2 else pathlib.Path(__file__).parents[2]
    )
    data = image.read_bytes()
    check(len(data) == PARTITION_SIZE, f"image fills the partition ({len(data)} bytes)")
    check(data[-64:-60] == b"AVBf", "AVB footer present")

    dtb, fragments, count = parse_vendor_boot(data)
    check(dtb == (tree / "prebuilt/dtb/mt6878.dtb").read_bytes(), "dtb matches stock")
    check(count == 2 and set(fragments) == {RAMDISK_PLATFORM, RAMDISK_RECOVERY},
          "platform and recovery fragments present")
    if errors:
        return 1

    platform = read_cpio(unlz4(fragments[RAMDISK_PLATFORM]))
    recovery = read_cpio(unlz4(fragments[RAMDISK_RECOVERY]))
    stock = read_cpio(
        unlz4((tree / "prebuilt/stock_vendor_ramdisk00.cpio.lz4").read_bytes())
    )

    # Normal boot needs the stock first-stage files and modules untouched.
    keep = [n for n in stock if n.startswith("first_stage_ramdisk/") or n.endswith(".ko")]
    changed = [n for n in keep if platform.get(n) != stock[n]]
    check(bool(keep) and not changed,
          f"{len(keep)} stock first-stage files and modules unchanged {changed[:5]}")

    modules = "lib/modules/"
    load = platform[modules + "modules.load.recovery"][1].decode().split()
    absent = [m for m in load if modules + m not in platform]
    check(bool(load) and not absent, f"{len(load)} recovery modules present {absent[:5]}")
    check("ft3683g.ko" in load, "touchscreen module is loaded")

    unresolved = set()
    for line in platform[modules + "modules.dep"][1].decode().splitlines():
        for path in line.replace(":", " ").split():
            if path.lstrip("/") not in platform:
                unresolved.add(path)
    check(not unresolved, f"module dependencies resolve {sorted(unresolved)[:5]}")

    lost = [n for n in RECOVERY_FILES if n not in recovery]
    check(not lost, f"recovery files present {lost}")
    not_exec = [
        n for n in recovery
        if (n.startswith("system/bin/galaga_") or n.startswith("vendor/bin/"))
        and not recovery[n][0] & 0o100
    ]
    check(not not_exec, f"device scripts and services are executable {not_exec}")

    if errors:
        print(f"{len(errors)} check(s) failed", file=sys.stderr)
        return 1
    print(f"{image.name}: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
