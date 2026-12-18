#!/usr/bin/env python3
"""AM/PM button: place it after the minutes (hours and minutes stay together) and fix the
truncated "A..." label. Run from the project root AFTER alarm_hour12_v2.py.
Edits src/lib/eternity_alarm.c only. Checks first, writes only if everything matches."""
import sys
P = "src/lib/eternity_alarm.c"
s = open(P, encoding="utf-8").read()
if "pack_after(box, button, hours)" not in s: sys.exit("nothing to do (already patched, or v2 not applied)")

def sub(old, new):
    global s
    n = s.count(old)
    if n != 1: sys.exit("expected once, found %d:\n%s\nnothing changed" % (n, old))
    s = s.replace(old, new)

data = '   evas_object_data_set(app->scheduled_hours, "time-box", time);\n'
call = "   eternity_alarm_hour_format_update(app);\n"
sub(data + call, data)
mins = '= _eternity_alarm_spinner_add(time, _("%02.0f m"), 59, app->config->scheduled_minute);\n'
sub(mins, mins + call)

sub("elm_box_pack_after(box, button, hours);", "elm_box_pack_end(box, button);")
old_txt = ('         elm_object_text_set(button, hour >= 12 ? _("PM") : _("AM"));\n'
           '         elm_object_disabled_set(button, elm_object_disabled_get(hours));\n'
           '         elm_box_pack_end(box, button);\n'
           '         evas_object_show(button);\n')
new_txt = ('         elm_object_disabled_set(button, elm_object_disabled_get(hours));\n'
           '         elm_box_pack_end(box, button);\n'
           '         evas_object_show(button);\n'
           '         elm_object_text_set(button, hour >= 12 ? "PM" : "AM");\n')
sub(old_txt, new_txt)
sub('elm_object_text_set(object, pm ? _("PM") : _("AM"));', 'elm_object_text_set(object, pm ? "PM" : "AM");')
sub('               elm_object_style_set(button, "eternity");\n',
    '               elm_object_style_set(button, "eternity");\n'
    '               evas_object_size_hint_min_set(button, ELM_SCALE_SIZE(64), 0);\n')
open(P, "w", encoding="utf-8").write(s)
print("ok: boton AM/PM a la derecha de los minutos")
