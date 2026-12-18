#!/usr/bin/env python3
"""Clarity theme: when an alarm rings and the window is minimized, only flash the task button
(like Midnight) instead of restoring it. Also removes the elm_win_activate added by restore_fix.py.
Run from the project root. Edits eternity_alarm.c, eternity_theme.c, eternity.h."""
import sys
A, T, H = "src/lib/eternity_alarm.c", "src/lib/eternity_theme.c", "src/lib/eternity.h"
a, t, h = open(A).read(), open(T).read(), open(H).read()
if "eternity_theme_native_get" in a: sys.exit("already patched")

old = ('         elm_win_urgent_set(app->win, EINA_TRUE);\n'
       '         elm_win_iconified_set(app->win, EINA_FALSE);\n'
       '         elm_win_raise(app->win);\n')
act = '         elm_win_activate(app->win);\n'
new = ('         elm_win_urgent_set(app->win, EINA_TRUE);\n'
       '         /* Native-decoration theme: a window restored by the app can come back unpainted,\n'
       '          * so a minimized window is left alone and only its task button flashes. */\n'
       '         if (!(eternity_theme_native_get(app) && elm_win_iconified_get(app->win)))\n'
       '            {\n'
       '               elm_win_iconified_set(app->win, EINA_FALSE);\n'
       '               elm_win_raise(app->win);\n'
       '            }\n')
if a.count(old) != 1: sys.exit("ring block not found exactly once; nothing changed")
a = a.replace(old + act, new) if (old + act) in a else a.replace(old, new)

t = t.rstrip("\n") + '''

Eina_Bool
eternity_theme_native_get(Eternity *app)
{
   return app && app->config && app->config->theme &&
          !strcmp(app->config->theme, "clarity");
}
'''
k = "void eternity_color_classes_sync(Eternity *app);\n"
if h.count(k) != 1: sys.exit("header anchor not found; nothing changed")
h = h.replace(k, k + "Eina_Bool eternity_theme_native_get(Eternity *app);\n")
open(A, "w").write(a); open(T, "w").write(t); open(H, "w").write(h)
print("ok: Clarity solo parpadea en el panel si esta minimizada")
