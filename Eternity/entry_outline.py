#!/usr/bin/env python3
"""Blue (:selected) outline on the focused entry, clarity theme only.
Run from the project root. Edits shared/eternity_widgets.edc, clarity/eternity_clarity.edc,
clarity/meson.build and adds clarity/eternity_outline.svg. All checks first, then writes."""
import sys, os
W = "data/themes/shared/eternity_widgets.edc"
C = "data/themes/clarity/eternity_clarity.edc"
M = "data/themes/clarity/meson.build"
SVG = "data/themes/clarity/eternity_outline.svg"

w = open(W).read(); c = open(C).read(); m = open(M).read()
if "ENTRY_OUTLINE" in w: sys.exit("already patched")

key = ' part { name: "elm.guide"; type: TEXTBLOCK;'
key = '  part { name: "elm.guide"; type: TEXTBLOCK;'
if w.count(key) != 1: sys.exit("elm.guide part not found exactly once; nothing changed")
part = ('#ifdef ENTRY_OUTLINE\n'
        '  part { name: "outline"; type: IMAGE; mouse_events: 0; scale: 1;\n'
        '   description { state: "default" 0.0; visible: 0; color: T_SELECTED;\n'
        '    image { normal: "eternity_outline.svg"; border: 12 12 12 12; } }\n'
        '   description { state: "focused" 0.0; inherit: "default" 0.0; visible: 1; } }\n'
        '#endif\n')
w = w.replace(key, part + key)

pk = '  program { signal: "elm,action,unfocus"; source: "elm"; action: STATE_SET "default" 0.0; target: "surface"; }\n'
if w.count(pk) != 1: sys.exit("entry unfocus program not found exactly once; nothing changed")
progs = ('#ifdef ENTRY_OUTLINE\n'
         '  program { signal: "elm,action,focus"; source: "elm"; action: STATE_SET "focused" 0.0; target: "outline"; }\n'
         '  program { signal: "elm,action,unfocus"; source: "elm"; action: STATE_SET "default" 0.0; target: "outline"; }\n'
         '#endif\n')
w = w.replace(pk, pk + progs)

if "T_SELECTED" not in c: sys.exit("clarity edc has no T_SELECTED; apply the previous steps first")
ik = ' image: "eternity_window.svg" COMP;\n'
if c.count(ik) != 1: sys.exit("image list not as expected; nothing changed")
c = c.replace(ik, ik + ' image: "eternity_outline.svg" COMP;\n')
c = "#define ENTRY_OUTLINE\n" + c
if "'eternity_window.svg'" in m:
    m = m.replace("'eternity_window.svg'", "'eternity_window.svg', 'eternity_outline.svg'", 1)

open(SVG, "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">'
                     '<rect x="1" y="1" width="94" height="94" rx="7" fill="none" stroke="#fff" stroke-width="2"/></svg>\n')
open(W, "w").write(w); open(C, "w").write(c); open(M, "w").write(m)
print("ok: borde :selected en el campo activo")
