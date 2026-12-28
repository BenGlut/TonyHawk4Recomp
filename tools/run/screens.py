#!/usr/bin/env python3
"""screens.py: the menus for the screenshots, at the internal resolution (start it with HIRES=1 IR=4x, through run.sh)."""
from thps4 import *
put(1); reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(100); shot('title')
press('START', after=200); shot('menu')
press('CROSS', after=200); press('DOWN', after=40); press('CROSS', after=200); shot('skaters'); press('CROSS', after=300); shot('levels')
report(); print('SCREENS OK')
