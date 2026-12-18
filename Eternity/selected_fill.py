import sys, re
files = {
 'common': 'data/themes/shared/eternity_common.edc',
 'widgets': 'data/themes/shared/eternity_widgets.edc',
 'clarity': 'data/themes/clarity/eternity_clarity.edc',
 'theme': 'src/lib/eternity_theme.c',
}
txt = {k: open(v, encoding='utf8').read() for k, v in files.items()}
if 'T_SEL_FILL' in txt['common']: sys.exit('ya parchado')

def once(key, old, new):
    assert txt[key].count(old) == 1, (key, old)
    txt[key] = txt[key].replace(old, new)

# 1. defaults for the other themes (no fill, underline as before)
once('common', '#ifndef T_SELECTED\n#define T_SELECTED ACCENT\n#endif\n',
 '#ifndef T_SELECTED\n#define T_SELECTED ACCENT\n#endif\n'
 '#ifndef T_UNDERLINE\n#define T_UNDERLINE T_SELECTED\n#endif\n'
 '#ifndef T_SEL_FILL\n#define T_SEL_FILL 0 0 0 0\n#endif\n')

# 2. clarity: filled pill, no underline
once('clarity', '#define T_SELECTED 255 255 255 255; color_class: ":selected"\n',
 '#define T_SELECTED 255 255 255 255; color_class: ":selected"\n'
 '#define T_UNDERLINE 0 0 0 0\n'
 '#define T_SEL_FILL 255 255 255 255; color_class: "/bg/selected/list/item"\n')

# 3. widgets: new fill part + programs
sel_old = '''  part { name: "selected"; type: RECT; mouse_events: 0; scale: 1;
   description { state: "default" 0.0; visible: 1; color: 0 0 0 0;
    offset_scale: 1; rel1 { relative: 0 1; offset: 12 -3; } rel2.offset: -13 -2; }
   description { state: "on" 0.0; inherit: "default" 0.0; visible: 1; color: T_SELECTED; } }
'''
sel_new = '''  part { name: "selfill"; type: IMAGE; mouse_events: 0; scale: 1;
   description { state: "default" 0.0; color: 0 0 0 0;
    image { normal: "eternity_button.svg"; border: 12 12 12 12; } }
   description { state: "on" 0.0; inherit: "default" 0.0; color: T_SEL_FILL; } }
  part { name: "selected"; type: RECT; mouse_events: 0; scale: 1;
   description { state: "default" 0.0; visible: 1; color: 0 0 0 0;
    offset_scale: 1; rel1 { relative: 0 1; offset: 12 -3; } rel2.offset: -13 -2; }
   description { state: "on" 0.0; inherit: "default" 0.0; visible: 1; color: T_UNDERLINE; } }
'''
once('widgets', sel_old, sel_new)
p1 = 'action: STATE_SET "default" 0.0; target: "selected"; transition: SINUSOIDAL 0.18; }'
p2 = 'action: STATE_SET "on" 0.0; target: "selected"; transition: SINUSOIDAL 0.18; }'
once('widgets', p1, 'action: STATE_SET "default" 0.0; target: "selected"; target: "selfill"; transition: SINUSOIDAL 0.18; }')
once('widgets', p2, 'action: STATE_SET "on" 0.0; target: "selected"; target: "selfill"; transition: SINUSOIDAL 0.18; }')

# 4. C: add the color class to the synchronised list
once('theme', '":bg", ":fg", ":selected", "/bg/normal/frame", "/bg/normal/frame/title", "/bg/normal/entry",',
 '":bg", ":fg", ":selected", "/bg/normal/frame", "/bg/normal/frame/title", "/bg/normal/entry",\n      "/bg/selected/list/item",')

for k in files:
    open(files[k], 'w', encoding='utf8').write(txt[k])
print('ok')
for i, l in enumerate(txt['theme'].splitlines(), 1):
    if re.search(r'\b11\b', l): print('AVISO: eternity_theme.c linea %d contiene un 11 literal; revisalo: %s' % (i, l.strip()))
