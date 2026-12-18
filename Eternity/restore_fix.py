#!/usr/bin/env python3
"""Avoid re-applying borderless/alpha on every window-state update (can re-frame the window and
leave it transparent when it is restored), and ask the WM to activate the window when an alarm rings.
Run from the project root. Edits src/lib/eternity_theme.c and src/lib/eternity_alarm.c."""
import sys
T, A = "src/lib/eternity_theme.c", "src/lib/eternity_alarm.c"
t, a = open(T).read(), open(A).read()
if "elm_win_borderless_get(window)" in t: sys.exit("already patched")

old = '''   elm_win_borderless_set(window, !native);
   if (native)
      {
         elm_win_alpha_set(window, EINA_FALSE);
'''
new = '''   if (elm_win_borderless_get(window) == native) elm_win_borderless_set(window, !native);
   if (native)
      {
         if (elm_win_alpha_get(window)) elm_win_alpha_set(window, EINA_FALSE);
'''
if t.count(old) != 1: sys.exit("state_update block not as expected; nothing changed")
k = "         elm_win_raise(app->win);\n"
if a.count(k) != 1: sys.exit("elm_win_raise line not found exactly once; nothing changed")
open(T, "w").write(t.replace(old, new))
open(A, "w").write(a.replace(k, k + "         elm_win_activate(app->win);\n"))
print("ok")
