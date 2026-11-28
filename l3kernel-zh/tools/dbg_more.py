#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'

def dump(fn, zh_from, zh_to, label, orig_off=0):
    print('==== %s %s (zh %d-%d)' % (fn, label, zh_from, zh_to))
    z = open(os.path.join(BASE, fn), encoding='utf-8').read().splitlines()
    o = open(os.path.join(SRC, fn), encoding='utf-8').read().splitlines()
    print('-- ORIG (approx %d-%d):' % (zh_from - 6 + orig_off, zh_to + 6 + orig_off))
    for i in range(max(zh_from - 6 + orig_off, 0), min(zh_to + 6 + orig_off, len(o))):
        print('O%04d|%s' % (i + 1, o[i]))
    print('-- ZH:')
    for i in range(zh_from - 1, min(zh_to, len(z))):
        print('Z%04d|%s' % (i + 1, z[i]))

# fp-aux header: zh 33-52 (orig same area)
dump('l3fp-aux.dtx', 36, 52, 'header')
# fp-round: zh 165-180
dump('l3fp-round.dtx', 168, 180, 'math')
# fp-random: zh 176-205
dump('l3fp-random.dtx', 178, 202, 'math')
# l3token URL: zh 2330-2342
dump('l3token.dtx', 2332, 2340, 'url')
