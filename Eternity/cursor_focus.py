#!/usr/bin/env python3
"""Cursor only visible in the focused entry (like Elementary's default theme).
Run from the project root. Edits data/themes/shared/eternity_widgets.edc."""
import sys
p = "data/themes/shared/eternity_widgets.edc"
s = open(p).read()
old = '''group { name: "elm/entry/cursor/eternity"; min: 1 0;
 parts { part { name: "cursor"; type: RECT; mouse_events: 0;
  description { state: "default" 0.0; color: ACCENT; min: 1 10; } } }
}'''
new = '''group { name: "elm/entry/cursor/eternity"; min: 1 0;
 parts { part { name: "cursor"; type: RECT; mouse_events: 0;
  description { state: "default" 0.0; color: ACCENT; min: 1 10; visible: 0; }
  description { state: "visible" 0.0; inherit: "default" 0.0; visible: 1; } } }
 programs {
  program { signal: "elm,action,focus"; source: "elm"; action: STATE_SET "visible" 0.0; target: "cursor"; }
  program { signal: "elm,action,show,cursor"; source: "elm"; action: STATE_SET "visible" 0.0; target: "cursor"; }
  program { signal: "elm,action,unfocus"; source: "elm"; action: STATE_SET "default" 0.0; target: "cursor"; }
 }
}'''
if "elm,action,show,cursor" in s: sys.exit("already patched")
if s.count(old) != 1: sys.exit("cursor group not as expected; nothing changed")
open(p, "w").write(s.replace(old, new)); print("ok: cursor solo en el campo activo")
