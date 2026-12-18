#!/usr/bin/env python3
"""Clarity (native decorations): do not draw the big window-background SVG; a plain colour
rectangle (already there as 'maximized.fill') is enough. Cuts the repaint cost while the window
manager animates a resize/maximize. Run from the project root. Edits shared/eternity_common.edc."""
import sys, re
P = "data/themes/shared/eternity_common.edc"
s = open(P).read()
if 'state: "native" 0.0; inherit: "maximized" 0.0' in s: sys.exit("already patched")

old = ('program { signal: "eternity,native"; source: "eternity";\n'
       ' action: STATE_SET "maximized" 0.0; target: "background"; target: "eternity.shadow"; target: "maximized.fill"; }\n')
new = ('program { signal: "eternity,native"; source: "eternity";\n'
       ' action: STATE_SET "native" 0.0; target: "background"; }\n'
       'program { signal: "eternity,native"; source: "eternity";\n'
       ' action: STATE_SET "maximized" 0.0; target: "eternity.shadow"; target: "maximized.fill"; }\n')
if s.count(old) != 1: sys.exit("native program not found exactly once (apply native_edc2.py first); nothing changed")
s = s.replace(old, new)

m = re.search(r'part \{ name: "background";', s)
i = s.index("{", m.start()); depth = 0
for j in range(i, len(s)):
    if s[j] == "{": depth += 1
    elif s[j] == "}":
        depth -= 1
        if depth == 0: break
if 'rel1.offset: 0 0; rel2.offset: -1 -1;' not in s[m.start():j]: sys.exit("background maximized state not as expected; nothing changed")
s = s[:j] + ' description { state: "native" 0.0; inherit: "maximized" 0.0; visible: 0; }\n' + s[j:]

# background must also return to default when leaving the native layout
rs = 'program { signal: "eternity,restored"; source: "eternity"; action: STATE_SET "default" 0.0; target: "title";'
if rs not in s: sys.exit("native_reset.py not applied; nothing changed")
open(P, "w").write(s)
print("ok")
