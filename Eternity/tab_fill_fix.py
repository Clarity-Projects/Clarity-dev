import sys
p='data/themes/shared/eternity_widgets.edc'
t=open(p,encoding='utf8').read()
old='''   description { state: "default" 0.0; color: 0 0 0 0;
    image { normal: "eternity_button.svg"; border: 12 12 12 12; } }
   description { state: "on" 0.0; inherit: "default" 0.0; color: T_SEL_FILL; } }
'''
new=old.replace('color: 0 0 0 0;','color: 255 255 255 0;',1)
if new in t: sys.exit('ya parchado')
assert t.count(old)==1
open(p,'w',encoding='utf8').write(t.replace(old,new))
print('ok')
