"""SD card write/read test (like H2testw / f3) for a FAT32-formatted removable drive.

usage:  py -3 -I sdtest.py E:

Phase A (quick): write + verify the first 4 GiB (where Raspberry Pi OS lives).
Phase B (full):  fill the rest of the card, then verify EVERYTHING again.
A fake card shows up as blocks whose header names a different block (the card
wrapped around and overwrote earlier data); a dying card shows corrupted data.
Reads bypass the Windows file cache, so data really comes back from the card.
"""
import ctypes
import os
import random
import shutil
import sys
import time
from ctypes import wintypes

BLOCK = 1 << 20          # 1 MiB
FILE_BLOCKS = 1024       # 1 GiB per file
QUICK_FILES = 4
MAGIC = b"SDTEST01"

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.CreateFileW.restype = wintypes.HANDLE
k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                            wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
k32.ReadFile.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD,
                         ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
k32.CloseHandle.argtypes = [wintypes.HANDLE]
k32.VirtualAlloc.restype = ctypes.c_void_p
k32.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD, wintypes.DWORD]
k32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
INVALID = ctypes.c_void_p(-1).value


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def block_data(g):
    data = bytearray(random.Random(g).randbytes(BLOCK))
    data[0:8] = MAGIC
    data[8:16] = g.to_bytes(8, "little")
    return bytes(data)


def write_file(path, first_block):
    """Write up to FILE_BLOCKS blocks. Returns blocks written (stops when the card is full)."""
    written = 0
    with open(path, "wb", buffering=0) as f:
        try:
            for b in range(FILE_BLOCKS):
                data = block_data(first_block + b)
                n = f.write(data)
                if n != BLOCK:
                    break
                written += 1
        except OSError:
            pass
        try:
            f.truncate(written * BLOCK)
            f.flush()
            os.fsync(f.fileno())
        except OSError:
            pass
    return written


def verify_file(path, first_block, nblocks, buf, stats):
    h = k32.CreateFileW(path, 0x80000000, 1, None, 3, 0x20000000 | 0x08000000, None)
    if h in (None, INVALID):
        log(f"  cannot open {path} for reading (error {ctypes.get_last_error()})")
        stats["bad"] += nblocks
        return
    try:
        got = wintypes.DWORD(0)
        for b in range(nblocks):
            g = first_block + b
            ok = k32.ReadFile(h, buf, BLOCK, ctypes.byref(got), None)
            if not ok or got.value != BLOCK:
                stats["bad"] += 1
                stats["readerr"] += 1
                stats.setdefault("first_bad", g)
                continue
            data = ctypes.string_at(buf, BLOCK)
            if data == block_data(g):
                stats["good"] += 1
                continue
            stats["bad"] += 1
            stats.setdefault("first_bad", g)
            if data[0:8] == MAGIC and int.from_bytes(data[8:16], "little") != g:
                stats["wrapped"] += 1          # fake-capacity signature
            else:
                stats["corrupt"] += 1
    finally:
        k32.CloseHandle(h)


def report(title, stats):
    total = stats["good"] + stats["bad"]
    log(f"===== {title} =====")
    log(f"  tested: {total / 1024:.2f} GiB   good: {stats['good'] / 1024:.2f} GiB   bad: {stats['bad']} MiB")
    if stats["bad"]:
        log(f"  first bad position: {stats['first_bad'] / 1024:.2f} GiB into the card")
        log(f"  bad blocks: {stats['corrupt']} corrupted, {stats['wrapped']} overwritten by other data (fake-card sign),"
            f" {stats['readerr']} read errors")
    log(f"  RESULT: {'PASS - no errors' if not stats['bad'] else 'FAIL - card loses data'}")


def main():
    if len(sys.argv) != 2 or len(sys.argv[1].rstrip(":\\")) != 1:
        sys.exit("usage: sdtest.py E:")
    root = sys.argv[1].rstrip(":\\").upper() + ":\\"
    if k32.GetDriveTypeW(root) != 2:
        sys.exit(f"{root} is not a removable drive - refusing to test it.")
    total, used, free = shutil.disk_usage(root)
    if not (8 * 2**30 <= total <= 260 * 2**30):
        sys.exit(f"{root} size {total / 2**30:.1f} GiB looks wrong for an SD card - refusing.")
    tdir = os.path.join(root, "sdtest")
    os.makedirs(tdir, exist_ok=True)
    log(f"Testing {root}  size {total / 2**30:.2f} GiB, free {free / 2**30:.2f} GiB")

    buf = k32.VirtualAlloc(None, BLOCK, 0x3000, 0x04)
    files = []   # (path, first_block, nblocks)

    def write_next():
        i = len(files)
        path = os.path.join(tdir, f"{i:03d}.bin")
        t0 = time.time()
        n = write_file(path, i * FILE_BLOCKS)
        dt = max(time.time() - t0, 0.001)
        if n:
            files.append((path, i * FILE_BLOCKS, n))
            log(f"  wrote {path}  {n} MiB  {n / dt:.1f} MB/s")
        return n == FILE_BLOCKS

    # Phase A: quick test of the OS area
    log("Phase A: write + verify the first 4 GiB (Raspberry Pi OS area)")
    full = False
    while len(files) < QUICK_FILES and not full:
        full = not write_next()
    stats = {"good": 0, "bad": 0, "corrupt": 0, "wrapped": 0, "readerr": 0}
    for path, fb, n in files:
        verify_file(path, fb, n, buf, stats)
    report("QUICK RESULT (first 4 GiB)", stats)

    # Phase B: fill the card, then verify everything
    log("Phase B: fill the whole card, then verify everything")
    while not full:
        full = not write_next()
    log(f"card full after {sum(n for _, _, n in files) / 1024:.2f} GiB; verifying all data")
    stats = {"good": 0, "bad": 0, "corrupt": 0, "wrapped": 0, "readerr": 0}
    t0 = time.time()
    for path, fb, n in files:
        before = stats["bad"]
        verify_file(path, fb, n, buf, stats)
        log(f"  read {os.path.basename(path)}: {'OK' if stats['bad'] == before else f'{stats['bad'] - before} MiB BAD'}")
    log(f"  read speed {sum(n for _, _, n in files) / max(time.time() - t0, 0.001):.1f} MB/s")
    report("FULL RESULT (whole card)", stats)

    for path, _, _ in files:
        try:
            os.remove(path)
        except OSError:
            pass
    try:
        os.rmdir(tdir)
    except OSError:
        pass
    log("test files removed")


if __name__ == "__main__":
    main()
