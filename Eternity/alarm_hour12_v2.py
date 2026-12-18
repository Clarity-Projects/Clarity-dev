#!/usr/bin/env python3
"""Alarm hour in 12-hour mode: spinner 1-12 plus an AM/PM button (the stored value stays 0-23).
Replaces alarm_hour12.py: works whether or not that one was applied. Run from the project root
AFTER hour_format.py. Edits eternity_alarm.c, eternity_theme.c, eternity.h.
Checks everything in memory first; writes only if all checks pass."""
import sys
P = {"a": "src/lib/eternity_alarm.c", "t": "src/lib/eternity_theme.c", "h": "src/lib/eternity.h"}
src = {k: open(p, encoding="utf-8").read() for k, p in P.items()}
if "_eternity_alarm_pm_clicked" in src["a"]: sys.exit("already patched")
if "eternity_hour12_set" not in src["t"]: sys.exit("apply hour_format.py first")

def sub(k, old, new):
    n = src[k].count(old)
    if n != 1: sys.exit("%s: expected once, found %d:\n%s\nnothing changed" % (P[k], n, old))
    src[k] = src[k].replace(old, new)

a = src["a"]
# 1) drop the previous (special-value) implementation if it is there
had_old = "eternity_alarm_hour_format_update(Eternity *app)" in a
if had_old:
    i = a.index("\n/* Show the scheduled-alarm hour")
    j = a.index("\n}\n", i) + 3
    a = a[:i] + a[j:]
src["a"] = a

new_funcs = '''/* 12/24-hour alarm hour. In 12-hour mode the spinner shows 1-12 and an AM/PM button follows it;
 * the value handed to the scheduler is always 0-23. State lives in evas data on the spinner. */
static int
_eternity_alarm_scheduled_hour_get(Eternity *app)
{
   int value = (int)elm_spinner_value_get(app->scheduled_hours);

   if (!evas_object_data_get(app->scheduled_hours, "mode12")) return value;

   return value % 12 + (evas_object_data_get(app->scheduled_hours, "pm") ? 12 : 0);
}

static void
_eternity_alarm_pm_clicked(void *data, Evas_Object *object, void *info EINA_UNUSED)
{
   Eternity *app = data;
   Eina_Bool pm = !evas_object_data_get(app->scheduled_hours, "pm");

   evas_object_data_set(app->scheduled_hours, "pm", pm ? (void *)1 : NULL);
   elm_object_text_set(object, pm ? _("PM") : _("AM"));
}

void
eternity_alarm_hour_format_update(Eternity *app)
{
   Evas_Object *hours = app->scheduled_hours, *button, *box;
   Eina_Bool want = !!app->config->hour12;
   int hour;

   if (!hours) return;
   box = evas_object_data_get(hours, "time-box");
   if (!box) return;
   button = evas_object_data_get(hours, "pm-button");
   if (!!evas_object_data_get(hours, "mode12") == want) return;

   hour = _eternity_alarm_scheduled_hour_get(app); /* read under the current (old) mode */
   if (want)
      {
         if (!button)
            {
               button = elm_button_add(box);
               elm_object_style_set(button, "eternity");
               evas_object_size_hint_weight_set(button, EVAS_HINT_EXPAND, 0);
               evas_object_size_hint_align_set(button, EVAS_HINT_FILL, 0.5);
               evas_object_smart_callback_add(button, "clicked", _eternity_alarm_pm_clicked, app);
               evas_object_data_set(hours, "pm-button", button);
            }
         elm_spinner_min_max_set(hours, 1, 12);
         evas_object_data_set(hours, "mode12", (void *)1);
         evas_object_data_set(hours, "pm", hour >= 12 ? (void *)1 : NULL);
         elm_spinner_value_set(hours, hour % 12 ? hour % 12 : 12);
         elm_object_text_set(button, hour >= 12 ? _("PM") : _("AM"));
         elm_object_disabled_set(button, elm_object_disabled_get(hours));
         elm_box_pack_after(box, button, hours);
         evas_object_show(button);
      }
   else
      {
         evas_object_data_del(hours, "mode12");
         evas_object_data_del(hours, "pm");
         elm_spinner_min_max_set(hours, 0, 23);
         elm_spinner_value_set(hours, hour);
         if (button)
            {
               elm_box_unpack(box, button);
               evas_object_hide(button);
            }
      }
}

'''
sub("a", "static void\n_eternity_alarm_schedule_clicked(", new_funcs + "static void\n_eternity_alarm_schedule_clicked(")
sub("a", "(int)elm_spinner_value_get(app->scheduled_hours),", "_eternity_alarm_scheduled_hour_get(app),")
anchor = '= _eternity_alarm_spinner_add(time, _("%02.0f h"), 23, app->config->scheduled_hour);\n'
call = "   eternity_alarm_hour_format_update(app);\n"
data = '   evas_object_data_set(app->scheduled_hours, "time-box", time);\n'
sub("a", anchor + (call if had_old else ""), anchor + data + call)
sub("a", "         elm_object_disabled_set(app->scheduled_hours, active);\n",
    "         elm_object_disabled_set(app->scheduled_hours, active);\n"
    '         if (evas_object_data_get(app->scheduled_hours, "pm-button"))\n'
    '            elm_object_disabled_set(evas_object_data_get(app->scheduled_hours, "pm-button"), active);\n')
if "12-hour clock" not in src["a"]:
    sub("a", 'snprintf(text, sizeof(text), "%s", _("Choose a time • local time, 24-hour clock"));',
        'snprintf(text, sizeof(text), "%s",\n'
        '                  app->config->hour12 ? _("Choose a time • local time, 12-hour clock")\n'
        '                                      : _("Choose a time • local time, 24-hour clock"));')
if "eternity_alarm_hour_format_update" not in src["t"]:
    sub("t", "   app->config->hour12 = !!hour12;\n   eternity_ui_save(app);\n",
        "   app->config->hour12 = !!hour12;\n   eternity_alarm_hour_format_update(app);\n   eternity_ui_save(app);\n")
if "eternity_alarm_hour_format_update" not in src["h"]:
    sub("h", "void eternity_hour12_set(Eternity *app, Eina_Bool hour12);\n",
        "void eternity_hour12_set(Eternity *app, Eina_Bool hour12);\nvoid eternity_alarm_hour_format_update(Eternity *app);\n")
for k, p in P.items(): open(p, "w", encoding="utf-8").write(src[k])
print("ok: hora de la alarma con selector 1-12 y boton AM/PM")
