# Tony Hawk's Pro Skater 4 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 747,338,592 bytes, MD5 70c4214031d95742b58c827cc093118e, SHA-1 276056e73dfd194cb2d84d0100fb8987f038a4d1, CRC-32 8688e706.
- Serial SLES-03956, volume SLES_03956. Program SLES_039.56: load 0x80010000, entry 0x800A7820, size 0xD5000.

## Code

- `CD.HED` / `CD.WAD` hold 1,737 files (hash, offset, size). No other file of the disc holds code (`tools/study/scan_code.py`).
- **17 relocatable modules** in `CD.WAD`, `<name>.bin` + `<name>.rel`, 2 of them inside `.pre` archives (`tools/study/modules.py`). Read: the
  loader is 0x80024D80, the relocation 0x80025088, with the same word kinds as the engine's "counted" ones. They are the menus (mainmenu, playsel,
  levelsel, cresel, creedit, cresave, statedit, tricksel, multisel, handicap, options, ...) and are placed on the heap, so the address has to be
  seen in the running game: list of the live modules from 0x800D6254, printed by `modules.py <ram dump>`.
- Copy protection: no LibCrypt key read found. The program and the 17 modules never move COP0 register 3; the program has five COP0 moves, none of
  them to a debug register. What the running game does is said below once seen.
- The program does not read the BIOS region letter (0xBFC7FF52).
- `VSync` is 0x800A87D4; the calls at 0x8008008C to 0x800802FC belong to the film player. Frame step in a level: to be measured in the running game.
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
