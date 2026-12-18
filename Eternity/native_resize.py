#!/usr/bin/env python3
"""Clarity (native decorations): stop touching the window-manager shadow geometry on every
resize / state change. Run from the project root. Edits src/lib/eternity_theme.c only."""
import sys
P = "src/lib/eternity_theme.c"
s = open(P).read()
if "eternity-native" in s: sys.exit("already patched")

k1 = "   if (!surface) return;\n"
if s.count(k1) != 1: sys.exit("shadow_geometry_update start not found exactly once; nothing changed")
s = s.replace(k1, k1 + '   if (evas_object_data_get(frame, "eternity-native")) return;\n')

old = '''         elm_layout_signal_emit(app->frame, "eternity,native", "eternity");
         edje_object_message_signal_process(edje);
         ecore_evas_shadow_geometry_set(ecore_evas_ecore_evas_get(evas_object_evas_get(window)),
                                        0, 0, 0, 0);
         return;
'''
new = '''         if (!evas_object_data_get(app->frame, "eternity-native"))
            {
               elm_layout_signal_emit(app->frame, "eternity,native", "eternity");
               edje_object_message_signal_process(edje);
               ecore_evas_shadow_geometry_set(ecore_evas_ecore_evas_get(evas_object_evas_get(window)),
                                              0, 0, 0, 0);
               evas_object_data_set(app->frame, "eternity-native", (void *)1);
            }
         return;
'''
if s.count(old) != 1: sys.exit("native block not as expected (is restore_fix.py applied?); nothing changed")
s = s.replace(old, new)

k2 = '   elm_win_alpha_set(window, edje_object_part_exists(edje, "eternity.shadow"));\n'
if s.count(k2) != 1: sys.exit("alpha line not found exactly once; nothing changed")
s = s.replace(k2, '   evas_object_data_del(app->frame, "eternity-native");\n' + k2)
open(P, "w").write(s)
print("ok")
