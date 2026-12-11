#!/bin/sh
# Compila los fondos animados y deja los .edj en esta misma carpeta (donde esta build.sh).
# Uso: ./build.sh            -> los tres
#      ./build.sh dark       -> solo uno (light, dark o black)
# Cualquier opcion extra de edje_cc se puede poner en la variable EDJE_OPTS, por ejemplo: EDJE_OPTS=-v ./build.sh
DIR="$(cd "$(dirname "$0")" && pwd)"
TEMAS="${1:-light dark black}"

for t in $TEMAS; do
  if [ ! -f "$DIR/$t/clarity-$t.edc" ]; then
    echo "No existe $DIR/$t/clarity-$t.edc" >&2
    exit 1
  fi
  echo "Compilando $t ..."
  ( cd "$DIR/$t" && edje_cc $EDJE_OPTS -id . -fd . "clarity-$t.edc" -o "$DIR/clarity-$t.edj" ) || {
    echo "ERROR compilando $t (revisa el mensaje de edje_cc de arriba)" >&2
    exit 1
  }
done

echo
ls -la "$DIR"/clarity-*.edj
