import sys
p='data/themes/shared/eternity_common.edc'
t=open(p,encoding='utf8').read()
a='transition: SINUSOIDAL 0.18; after: "hidden";'
b='transition: SINUSOIDAL 0.18; after: "shown";'
if 'ACCELERATE 0.09; after: "hidden"' in t: sys.exit('ya parchado')
assert t.count(a)==1 and t.count(b)==1
t=t.replace(a,'transition: ACCELERATE 0.09; after: "hidden";').replace(b,'transition: DECELERATE 0.20; after: "shown";')
open(p,'w',encoding='utf8').write(t)
print('ok')
