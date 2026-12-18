#!/usr/bin/env python3
"""Step 2 of native decorations (run after native_deco.py), from the project root:
hides the title and the sparkles in native mode, moves the menu button to the
top-right and shrinks the top strip. Idempotent."""
import re

def part_span(s, name):
    m = re.search(r'part \{ name: "%s";' % re.escape(name), s)
    assert m, "part %s not found" % name
    i = s.index("{", m.start()); depth = 0
    for j in range(i, len(s)):
        if s[j] == "{": depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0: return m.start(), j + 1
    raise SystemExit("unbalanced " + name)

def add_state(s, name, desc):
    a, b = part_span(s, name)
    return s[:b - 1] + " " + desc + "\n" + s[b - 1:]

def edc(s):
    assert 'menu.origin' not in s, "already patched"
    assert 'eternity,native' in s, "run native_deco.py first"
    # menu anchored to a point that moves to the right in native mode
    s = s.replace('part { name: "menu"; type: IMAGE;',
        'part { name: "menu.origin"; type: RECT; mouse_events: 0; scale: 1;\n'
        ' description { state: "default" 0.0; rel.to: "background"; color: 0 0 0 0;\n'
        '  rel1 { relative: 0 0; offset: 0 0; } rel2 { relative: 0 0; offset: 0 0; } }\n'
        ' description { state: "native" 0.0; inherit: "default" 0.0;\n'
        '  rel1 { relative: 1 0; offset: -56 0; } rel2 { relative: 1 0; offset: -56 0; } }\n}\n'
        'part { name: "motion.clip"; type: RECT; mouse_events: 0; scale: 1;\n'
        ' description { state: "default" 0.0; rel.to: "background"; color: 255 255 255 255; }\n'
        ' description { state: "native" 0.0; inherit: "default" 0.0; visible: 0; }\n}\n'
        'part { name: "menu"; type: IMAGE;', 1)
    for n in ("menu", "menu-text"):
        a, b = part_span(s, n)
        seg = s[a:b]
        assert 'rel.to: "background"' in seg
        s = s[:a] + seg.replace('rel.to: "background"', 'rel.to: "menu.origin"') + s[b:]
    s = add_state(s, "title", 'description { state: "native" 0.0; inherit: "default" 0.0; visible: 0; }')
    s = add_state(s, "eternity.content",
                  'description { state: "native" 0.0; inherit: "default" 0.0; rel1.offset: 14 44; }')
    prog = ('program { signal: "eternity,native"; source: "eternity";\n'
            ' action: STATE_SET "native" 0.0; target: "title"; target: "menu.origin"; '
            'target: "motion.clip"; target: "eternity.content"; }\n')
    key = 'program { signal: "eternity,restored"; source: "eternity";'
    k = s.index(key); e = s.index("}\n", k) + 2
    return s[:e] + prog + s[e:]

def motion(s):
    for i in range(3):
        old = 'part { name: "motion_%d"; type: IMAGE; mouse_events: 0; scale: 1;' % i
        assert s.count(old) == 1
        s = s.replace(old, old + ' clip_to: "motion.clip";')
    return s

for path, fn in (("data/themes/shared/eternity_common.edc", edc),
                 ("data/themes/shared/eternity_motion_parts.edc", motion)):
    s = open(path).read()
    if path.endswith("motion_parts.edc") and 'motion.clip' in s:
        raise SystemExit("already patched")
    open(path, "w").write(fn(s)); print("ok", path)
