#!/usr/bin/env python3
"""12-hour / 24-hour clock option in the menu. Run from the project root.
Edits: eternity_config.[ch], eternity.h, eternity_theme.c, eternity_ui.c, eternity_alarm.c,
eternity_menu.c, eternity_popup.c and data/themes/shared/eternity_widgets.edc.
All checks are done in memory first; files are written only if every check passes."""
import sys
FILES = {k: "src/lib/" + k for k in
         ["eternity_config.h", "eternity_config.c", "eternity.h", "eternity_theme.c",
          "eternity_ui.c", "eternity_alarm.c", "eternity_menu.c", "eternity_popup.c"]}
FILES["widgets"] = "data/themes/shared/eternity_widgets.edc"
src = {k: open(p).read() for k, p in FILES.items()}
if "hour12" in src["eternity_config.h"]: sys.exit("already patched")

def sub(key, old, new):
    if src[key].count(old) != 1:
        sys.exit("%s: expected once, found %d:\n%s\nnothing changed" % (FILES[key], src[key].count(old), old))
    src[key] = src[key].replace(old, new)

# config: field, descriptor, normalisation
sub("eternity_config.h", "   int analogue;\n", "   int analogue;\n   int hour12;\n")
sub("eternity_config.c", "   FIELD(analogue, EET_T_INT);\n", "   FIELD(analogue, EET_T_INT);\n   FIELD(hour12, EET_T_INT);\n")
sub("eternity_config.c", "   config->analogue = !!config->analogue;\n",
    "   config->analogue = !!config->analogue;\n   config->hour12 = !!config->hour12;\n")

# setter
sub("eternity.h", "eternity_mode_set(Eternity *app, Eina_Bool analogue);\n",
    "eternity_mode_set(Eternity *app, Eina_Bool analogue);\n"
    "void eternity_hour12_set(Eternity *app, Eina_Bool hour12);\n")
src["eternity_theme.c"] = src["eternity_theme.c"].rstrip("\n") + '''

/* 12/24-hour clock; the clocks pick the new format on their next tick (<= 1 s). */
void
eternity_hour12_set(Eternity *app, Eina_Bool hour12)
{
   if (app->menu) evas_object_del(app->menu);
   app->config->hour12 = !!hour12;
   eternity_ui_save(app);
}
'''

# formatting
sub("eternity_ui.c", 'strftime(text, sizeof(text), "%H:%M:%S", &clock->time);',
    'strftime(text, sizeof(text), app->config->hour12 ? "%I:%M:%S %p" : "%H:%M:%S", &clock->time);')
sub("eternity_alarm.c", 'strftime(text, sizeof(text), _("Next alarm: %a %d %b, %H:%M %Z"), &local);',
    'strftime(text, sizeof(text),\n'
    '                           app->config->hour12 ? _("Next alarm: %a %d %b, %I:%M %p %Z")\n'
    '                                               : _("Next alarm: %a %d %b, %H:%M %Z"),\n'
    '                           &local);')

# menu
cbs = '''static void
_eternity_menu_hour24(void *data, Evas_Object *obj EINA_UNUSED, void *info EINA_UNUSED)
{
   eternity_hour12_set(data, EINA_FALSE);
}

static void
_eternity_menu_hour12(void *data, Evas_Object *obj EINA_UNUSED, void *info EINA_UNUSED)
{
   eternity_hour12_set(data, EINA_TRUE);
}

'''
sub("eternity_menu.c", "static void\n_eternity_menu_choice(", cbs + "static void\n_eternity_menu_choice(")
an = '   _eternity_menu_choice(app, _("Analogue"), _eternity_menu_analogue, app->config->analogue);\n'
sub("eternity_menu.c", an, an +
    '   eternity_popup_label_add(actions, _("TIME FORMAT"));\n'
    '   _eternity_menu_choice(app, _("24-hour"), _eternity_menu_hour24, !app->config->hour12);\n'
    '   _eternity_menu_choice(app, _("12-hour"), _eternity_menu_hour12, app->config->hour12);\n')

# icon style for the two new entries (clock icon)
sub("eternity_popup.c", '{ N_("Atelier"), "eternity/leaf" },',
    '{ N_("Atelier"), "eternity/leaf" },\n'
    '           { N_("24-hour"), "eternity/clock" },       { N_("12-hour"), "eternity/clock" },')
grp = '''group { name: "elm/button/base/eternity/clock"; inherit: "elm/button/base/eternity/icon";
 parts { part { name: "icon";
  description { state: "default" 0.0; image.normal: "eternity_icon_clock.svg"; }  description { state: "over" 0.0; inherit: "default" 0.0; image.normal: "eternity_icon_clock.svg"; color: ICON_HOVER; }
 description { state: "pressed" 0.0; inherit: "default" 0.0; image.normal: "eternity_icon_clock.svg"; color: INK; } } }
}
'''
k = 'group { name: "elm/button/base/eternity/close"; inherit: "elm/button/base/eternity/icon";'
sub("widgets", k, grp + k)

for key, p in FILES.items(): open(p, "w").write(src[key])
print("ok: opcion 12/24 horas")
