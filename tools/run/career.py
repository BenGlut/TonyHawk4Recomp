#!/usr/bin/env python3
"""career.py college|second|check: a career objective finished in two levels by script, saved, then loaded in a new start (French disc only).
Run the three in this order on an empty memory card (NOTES, "Career objectives"); each leaves its pictures in logs/shots/career-*.png.
  college  a new career: skates to the first green icon, takes "score débutant", banks it with a trick, ends the run, saves the career
  second   loads that career, opens San Francisco, takes its "score débutant", saves again
  check    loads the career: the level choice with its points, then the list of objectives of San Francisco
Three things are written into memory by the test, never by the program: the score (so no one has to make 10,000 points), the flag that opens every
level (San Francisco asks for 10 points) and the skater's place (on the icon of San Francisco). Taking the objective, the tricks that bank the score,
"RÉUSSI", the end of the run, the save and the load are the game's own."""
import struct, sys
from thps4 import *
mode = sys.argv[1]
if DISC != 1: fail('the addresses are those of the French program')
def pos(): return [v // 4096 for v in struct.unpack('<iii', ram(u32(SKATER) + 4, 12))]
def bank_and_save():
    a = u32(SKATER) + 0x168                                                              # the score of the run
    for i in range(4): call('write_ram', addr=hex(a + i), val=format(20000 >> 8 * i & 255, 'x'))
    for i in range(4):                                                                    # ollie and flip, several times: a trick that
        put(1, 'CROSS'); frames(25); put(1); frames(6); press('SQUARE', hold=4, after=60)  # does not land counts nothing, and one that
        shot(f'career-{mode}-done-{i}'); frames(120)                                      # lands makes the game compare the score
    frames(600)
    for i, k in enumerate('START UP CROSS UP UP CROSS CROSS CROSS CROSS CROSS'.split()):     # end the run, save the career
        press(k, after=110); shot(f'career-{mode}-save-{i:02d}-{k}')
def level(): reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100); reach('level', alive, keys='CROSS', patience=100)
put(1)
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100)
if mode == 'college':
    level()
    put(1, 'UP')
    for _ in range(100):                                                                  # the icon is straight ahead of the start
        frames(4)
        if pos()[0] > 5700: break
    put(1); shot('career-college-icon')
    press('CIRCLE', after=100)
    for i in range(2): press('CROSS', after=60); shot(f'career-college-taken-{i}')
    bank_and_save()
else:
    frames(400)
    for k in 'CROSS DOWN DOWN CROSS CROSS CROSS CROSS'.split(): press(k, after=60 if k != 'CROSS' else 200)        # load the career
    reach('levelsel', lambda: 'levelsel' in names(), keys='CROSS', patience=100); frames(400); shot(f'career-{mode}-choice')
    unlock_levels(); frames(200)
    press('RIGHT', after=60); press('UP', after=60)
    if u32(0x800DAC38) != 1: fail('San Francisco not chosen')
    frames(200); shot(f'career-{mode}-sanfrancisco')
    level(); frames(100)
    if mode == 'check':
        press('START', after=100); press('DOWN', after=60); press('CROSS', after=100); shot('career-check-objectives')
    else:
        call('write_bulk', addr=hex(u32(SKATER) + 4), hex=struct.pack('<iii', 2015 << 12, -100 << 12, 423 << 12).hex())    # its icon
        for i in range(16): press('CIRCLE', hold=3, after=5)      # he rolls through it; the prompt comes up to 2 s later and does not stay
        shot('career-second-asked')
        for i in range(2): press('CROSS', after=60); shot(f'career-second-taken-{i}')
        bank_and_save()
print('unknown dispatches', call('dispatch_stats')['miss_total'])
