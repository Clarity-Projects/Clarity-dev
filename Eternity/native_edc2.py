#!/usr/bin/env python3
"""Native window decorations, STEP 2 only (the "eternity,native" signal and the hidden
window buttons already exist in the file). Run from the project root. Only touches
data/themes/shared/eternity_common.edc and eternity_motion_parts.edc.
Computes everything in memory and writes only if all checks pass."""
import re, sys

COMMON = "data/themes/shared/eternity_common.edc"
MOTION = "data/themes/shared/eternity_motion_parts.edc"
HIDE = ["title"]
HID = 'description { state: "native" 0.0; inherit: "default" 0.0; visible: 0; }'

def block_end(s, start):
    i = s.index("{", start); depth = 0
    for j in range(i, len(s)):
        if s[j] == "{": depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0: return j + 1
    sys.exit("unbalanced braces")

def part_span(w, name):
    ms = list(re.finditer(r'part \{ name: "%s";' % re.escape(name), w))
    if len(ms) != 1: sys.exit("part %s: %d matches in window group" % (name, len(ms)))
    return ms[0].start(), block_end(w, ms[0].start())

def add_state(w, name, desc):
    a, b = part_span(w, name)
    return w[:b - 1] + " " + desc + "\n" + w[b - 1:]

def patch_window(w):
    for n in HIDE: w = add_state(w, n, HID)
    w = add_state(w, "eternity.content",
                  'description { state: "native" 0.0; inherit: "default" 0.0; rel1.offset: 14 44; }')
    # anchor of the menu button: moves to the top-right in native mode
    a, _ = part_span(w, "menu")
    extra = ('part { name: "menu.origin"; type: RECT; mouse_events: 0; scale: 1;\n'
        ' description { state: "default" 0.0; rel.to: "background"; color: 0 0 0 0;\n'
        '  rel1 { relative: 0 0; offset: 0 0; } rel2 { relative: 0 0; offset: 0 0; } }\n'
        ' description { state: "native" 0.0; inherit: "default" 0.0;\n'
        '  rel1 { relative: 1 0; offset: -56 0; } rel2 { relative: 1 0; offset: -56 0; } }\n}\n'
        'part { name: "motion.clip"; type: RECT; mouse_events: 0; scale: 1;\n'
        ' description { state: "default" 0.0; rel.to: "background"; color: 255 255 255 255; }\n'
        ' description { state: "native" 0.0; inherit: "default" 0.0; visible: 0; }\n}\n')
    w = w[:a] + extra + w[a:]
    for n in ("menu", "menu-text"):
        a, b = part_span(w, n)
        seg = w[a:b]
        if 'rel.to: "background"' not in seg: sys.exit("no rel.to in " + n)
        w = w[:a] + seg.replace('rel.to: "background"', 'rel.to: "menu.origin"') + w[b:]
    hidden = HIDE + ["menu.origin", "motion.clip", "eternity.content"]
    prog = ('program { signal: "eternity,native"; source: "eternity";\n'
            ' action: STATE_SET "native" 0.0; ' + "".join('target: "%s"; ' % n for n in hidden) + '}\n')
    key = 'program { signal: "eternity,restored"; source: "eternity";'
    if w.count(key) != 1: sys.exit("restored program not found")
    k = w.index(key); e = w.index("}\n", k) + 2
    return w[:e] + prog + w[e:]

s = open(COMMON).read()
if "eternity,native" not in s: sys.exit("falta el paso 1 (signal eternity,native)")
if "menu.origin" in s: sys.exit("already patched (common)")
m = re.search(r'group \{ name: "eternity/window";', s)
if not m: sys.exit("window group not found")
a, b = m.start(), block_end(s, m.start())
new_common = s[:a] + patch_window(s[a:b]) + s[b:]

mo = open(MOTION).read()
if "motion.clip" in mo: sys.exit("already patched (motion)")
for i in range(3):
    old = 'part { name: "motion_%d"; type: IMAGE; mouse_events: 0; scale: 1;' % i
    if mo.count(old) != 1: sys.exit("motion_%d not found" % i)
    mo = mo.replace(old, old + ' clip_to: "motion.clip";')

assert len(new_common) > len(s) > 1000
open(COMMON, "w").write(new_common); open(MOTION, "w").write(mo)
print("ok: tema parcheado")
