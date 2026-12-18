#!/usr/bin/env python3
"""When the window leaves the native (clarity) layout, bring back the title, the window buttons,
the sparkles, the menu position and the content offset. Run from the project root.
Edits data/themes/shared/eternity_common.edc only."""
import sys
P = "data/themes/shared/eternity_common.edc"
s = open(P).read()
if 'signal: "eternity,restored"; source: "eternity";\n action: STATE_SET "default" 0.0; target: "title"' in s \
   or "native reset" in s: sys.exit("already patched")
anchor = 'target: "eternity.content"; }\n'
if s.count(anchor) != 1: sys.exit("anchor not found exactly once; nothing changed")
names = ["title", "minimize", "minimize-text", "maximize", "maximize-text", "close", "close-text",
         "grip", "drag", "resize", "menu.origin", "motion.clip", "eternity.content"]
t = "".join('target: "%s"; ' % n for n in names)
prog = ('/* native reset */\n'
        'program { signal: "eternity,restored"; source: "eternity"; action: STATE_SET "default" 0.0; ' + t + '}\n'
        'program { signal: "eternity,maximized"; source: "eternity"; action: STATE_SET "default" 0.0; ' + t + '}\n')
open(P, "w").write(s.replace(anchor, anchor + prog))
print("ok: al salir del modo nativo se restaura la cabecera")
