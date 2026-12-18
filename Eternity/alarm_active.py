#!/usr/bin/env python3
"""Colour the icon+text of 'Set alarm' / 'Start timer' with :selected while active.
Run from the project root. Edits src/lib/eternity_alarm.c, eternity_theme.c, eternity.h.
Works by overriding the :fg colour class on that button only. Checks first, then writes."""
import sys

def load(p): return open(p).read()
A, T, H = "src/lib/eternity_alarm.c", "src/lib/eternity_theme.c", "src/lib/eternity.h"
a, t, h = load(A), load(T), load(H)
if "eternity_theme_button_active_set" in a: sys.exit("already patched")

def once(s, old, new, what):
    if s.count(old) != 1: sys.exit("%s: expected exactly once, found %d; nothing changed" % (what, s.count(old)))
    return s.replace(old, new)

# 1) alarm.c: callback + registration of the start buttons + updates
cb = '''static void
_eternity_alarm_start_deleted(void *data, Evas *evas EINA_UNUSED, Evas_Object *obj,
                              void *info EINA_UNUSED)
{
   Eternity *app = data;
   const char *slot = evas_object_data_get(obj, "slot");

   if (slot && app->win && evas_object_data_get(app->win, slot) == obj)
      evas_object_data_del(app->win, slot);
}

'''
a = once(a, "static void\n_eternity_alarm_actions_add(", cb + "static void\n_eternity_alarm_actions_add(", "actions_add")
reg = '''         evas_object_data_set(panel, i ? "stop" : "start", button);
         if (!i)
            {
               const char *slot = scheduled ? "start-scheduled" : "start-timer";

               evas_object_data_set(button, "slot", slot);
               evas_object_data_set(app->win, slot, button);
               evas_object_event_callback_add(button, EVAS_CALLBACK_DEL,
                                              _eternity_alarm_start_deleted, app);
               eternity_theme_button_active_set(button, scheduled
                                                ? app->config->scheduled_deadline > 0
                                                : app->config->alarm_deadline > 0);
            }
'''
a = once(a, '         evas_object_data_set(panel, i ? "stop" : "start", button);\n', reg, "start button")
a = once(a, "         active = app->config->alarm_deadline > 0;\n",
         "         active = app->config->alarm_deadline > 0;\n"
         '         eternity_theme_button_active_set(evas_object_data_get(app->win, "start-timer"), active);\n',
         "timer active")
a = once(a, "         active = app->config->scheduled_deadline > 0;\n",
         "         active = app->config->scheduled_deadline > 0;\n"
         '         eternity_theme_button_active_set(evas_object_data_get(app->win, "start-scheduled"), active);\n',
         "alarm active")

# 2) theme.c: helper
helper = '''
/* Paint a button's icon and text with the theme's :selected colour while "active",
 * by overriding the :fg colour class on that button only (clarity theme). */
void
eternity_theme_button_active_set(Evas_Object *button, Eina_Bool active)
{
   Evas_Object *edje;
   int r, g, b, a, r2, g2, b2, a2, r3, g3, b3, a3;

   if (!button) return;
   edje = elm_layout_edje_get(button);
   if (!edje) return;
   if (!active)
      {
         edje_object_color_class_del(edje, ":fg");
         return;
      }
   if (edje_color_class_get(":selected", &r, &g, &b, &a, &r2, &g2, &b2, &a2,
                            &r3, &g3, &b3, &a3))
      edje_object_color_class_set(edje, ":fg", r, g, b, a, r2, g2, b2, a2,
                                  r3, g3, b3, a3);
}
'''
t = t.rstrip("\n") + "\n" + helper

# 3) header
h = once(h, "void eternity_color_classes_sync(Eternity *app);\n",
         "void eternity_color_classes_sync(Eternity *app);\n"
         "void eternity_theme_button_active_set(Evas_Object *button, Eina_Bool active);\n", "header")

open(A, "w").write(a); open(T, "w").write(t); open(H, "w").write(h)
print("ok: botones activos con :selected")
