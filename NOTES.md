# Tony Hawk's Pro Skater 4 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 747,338,592 bytes, MD5 70c4214031d95742b58c827cc093118e, SHA-1 276056e73dfd194cb2d84d0100fb8987f038a4d1, CRC-32 8688e706.
- Serial SLES-03956, volume SLES_03956. Program SLES_039.56: load 0x80010000, entry 0x800A7820, size 0xD5000.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x800E5000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4385. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh thps4-gen tools/run/generate.sh
tools/heavy_lock.sh thps4-build tools/run/build.sh
tools/heavy_lock.sh thps4-first tools/run/run.sh build-release tools/run/first_run.py
```
