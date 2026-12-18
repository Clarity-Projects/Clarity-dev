import sys
p='src/lib/eternity_analogue.c'
t=open(p,encoding='utf8').read()
if 'analogue artwork load failed' in t: sys.exit('ya parchado')
a1='   if (!edje_object_file_set(source, theme, "eternity/analogue/artwork"))\n      {\n'
a2='         if (!copy)\n            {\n'
a3='   return object;\n}\n'
for a in (a1,a2,a3): assert t.count(a)==1, a
t=t.replace(a1,a1+'         fprintf(stderr, "eternity: analogue artwork load failed (%s): %s\\n", theme ? theme : "(null)", edje_load_error_str(edje_object_load_error_get(source)));\n')
t=t.replace(a2,a2+'            fprintf(stderr, "eternity: analogue part %s: part=%p svg=%p\\n", parts[i], (void *)part, (void *)svg);\n')
t=t.replace(a3,'   fprintf(stderr, "eternity: analogue created ok (%s)\\n", theme);\n'+a3)
open(p,'w',encoding='utf8').write(t)
print("ok")
