import sys
p='data/themes/shared/eternity_widgets.edc'
t=open(p,encoding='utf8').read()
if 'n_show_center' in t: sys.exit('ya parchado')
old_c='''group { name: "elm/notify/center/eternity";
 parts { part { name: "elm.swallow.content"; type: SWALLOW;
  description { state: "default" 0.0; } } }
}
'''
old_t='''group { name: "elm/notify/top_left/eternity";
 parts { part { name: "elm.swallow.content"; type: SWALLOW; scale: 1;
  description { state: "default" 0.0; offset_scale: 1;
   rel1.offset: 8 46; rel2.offset: -9 -9; } } }
}
'''
assert t.count(old_c)==1 and t.count(old_t)==1
def grp(name, tag, d_extra, s_extra):
    return '''group { name: "%s";
 parts {
  part { name: "nclip"; type: RECT; mouse_events: 0;
   description { state: "default" 0.0; color: 255 255 255 255; }
   description { state: "start" 0.0; inherit: "default" 0.0; color: 255 255 255 0; } }
  part { name: "elm.swallow.content"; type: SWALLOW; scale: 1; clip_to: "nclip";
   description { state: "default" 0.0; offset_scale: 1; %s }
   description { state: "start" 0.0; inherit: "default" 0.0; %s } } }
 programs {
  /* Si la senal nunca llega, el contenido queda visible (estado default). */
  program { name: "n_show_%s"; signal: "elm,action,show"; source: "elm";
   action: STATE_SET "start" 0.0; targets: "nclip" "elm.swallow.content"; after: "n_in_%s"; }
  program { name: "n_in_%s"; action: STATE_SET "default" 0.0;
   targets: "nclip" "elm.swallow.content"; transition: DECELERATE 0.18; }
 }
}
''' % (name, d_extra, s_extra, tag, tag, tag)
new_c=grp("elm/notify/center/eternity","center","","rel1.offset: 0 10; rel2.offset: 0 10;")
new_t=grp("elm/notify/top_left/eternity","top","rel1.offset: 8 46; rel2.offset: -9 -9;","rel1.offset: 8 56; rel2.offset: -9 1;")
t=t.replace(old_c,new_c).replace(old_t,new_t)
open(p,'w',encoding='utf8').write(t)
print('ok')
