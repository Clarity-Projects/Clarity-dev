#!/usr/bin/env python3
"""Native (window-manager) decorations for the Eternity 'clarity' theme.
Run from the project root:  python3 native_deco.py
Idempotent: refuses to patch twice."""
import re, sys

HIDE = ["minimize", "minimize-text", "maximize", "maximize-text",
        "close", "close-text", "grip", "drag", "resize"]

def rw(path, fn):
    s = open(path).read()
    s2 = fn(s)
    open(path, "w").write(s2)
    print("ok", path)

def part_end(s, name):
    m = re.search(r'part \{ name: "%s";' % re.escape(name), s)
    assert m, "part %s not found" % name
    i = s.index("{", m.start()); depth = 0
    for j in range(i, len(s)):
        if s[j] == "{": depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0: return j        # index of the part's closing brace
    raise SystemExit("unbalanced " + name)

def edc(s):
    assert 'eternity,native' not in s, "edc already patched"
    for n in HIDE:
        j = part_end(s, n)
        s = s[:j] + ' description { state: "native" 0.0; inherit: "default" 0.0; visible: 0; }\n' + s[j:]
    tgt = "".join('target: "%s"; ' % n for n in HIDE)
    prog = ('program { signal: "eternity,native"; source: "eternity";\n'
            ' action: STATE_SET "maximized" 0.0; target: "background"; target: "eternity.shadow"; target: "maximized.fill"; }\n'
            'program { signal: "eternity,native"; source: "eternity";\n'
            ' action: STATE_SET "native" 0.0; ' + tgt + '}\n')
    key = 'program { signal: "eternity,restored"; source: "eternity";'
    assert s.count(key) == 1
    k = s.index(key); e = s.index("}\n", k) + 2
    return s[:e] + prog + s[e:]

OLD_FN = '''   Eternity *app = data;
   Evas_Object *edje = elm_layout_edje_get(app->frame);

   elm_win_alpha_set(window, edje_object_part_exists(edje, "eternity.shadow"));
'''
NEW_FN = '''   Eternity *app = data;
   Evas_Object *edje = elm_layout_edje_get(app->frame);
   /* The clarity theme uses the window manager's decorations. */
   Eina_Bool native = app->config && app->config->theme &&
                      !strcmp(app->config->theme, "clarity");

   elm_win_borderless_set(window, !native);
   if (native)
      {
         elm_win_alpha_set(window, EINA_FALSE);
         elm_layout_signal_emit(app->frame, "eternity,native", "eternity");
         edje_object_message_signal_process(edje);
         ecore_evas_shadow_geometry_set(ecore_evas_ecore_evas_get(evas_object_evas_get(window)),
                                        0, 0, 0, 0);
         return;
      }
   elm_win_alpha_set(window, edje_object_part_exists(edje, "eternity.shadow"));
'''
def theme_c(s):
    assert s.count(OLD_FN) == 1, "state_update body not as expected"
    s = s.replace(OLD_FN, NEW_FN)
    k = "   app->config->theme = theme;\n"
    assert s.count(k) == 1
    return s.replace(k, k + "   eternity_theme_window_state_update(app, app->win, NULL);\n")

def ui_c(s):
    k = "   elm_win_borderless_set(app->win, EINA_TRUE);\n"
    assert s.count(k) == 1
    s = s.replace(k, '   elm_win_borderless_set(app->win, !(app->config->theme &&\n'
                     '                                       !strcmp(app->config->theme, "clarity")));\n')
    k2 = "                                  eternity_theme_shadow_geometry_update, NULL);\n"
    assert s.count(k2) == 1
    return s.replace(k2, k2 + "   eternity_theme_window_state_update(app, app->win, NULL);\n")

rw("data/themes/shared/eternity_common.edc", edc)
rw("src/lib/eternity_theme.c", theme_c)
rw("src/lib/eternity_ui.c", ui_c)
