#!/bin/bash
# Crea un .deb a partir de una carpeta generada con:
#   DESTDIR="carpeta" ninja -C build install
#
# Uso (dentro de la carpeta):  bash ~/hacer-deb.sh
#      (o indicandola):        bash ~/hacer-deb.sh ~/Descargas/Evisum
# Opciones (antes de la carpeta): -n nombre  -v version
#   -m "Nombre <correo>"  -r "recomendados"  -d "dependencias extra"
set -euo pipefail

EFL_MIN="1.29.0"   # version minima de efl que piden las aplicaciones
error() { echo "Error: $*" >&2; exit 1; }

NAME="" VER="" MAINT="" RECS="" EXTRA=""
while getopts "n:v:m:r:d:h" o; do
  case $o in
    n) NAME=$OPTARG ;; v) VER=$OPTARG ;; m) MAINT=$OPTARG ;;
    r) RECS=$OPTARG ;; d) EXTRA=$OPTARG ;;
    *) sed -n '2,9p' "$0"; exit 0 ;;
  esac
done
shift $((OPTIND - 1))

for c in dpkg-shlibdeps dpkg-deb file; do
  command -v "$c" >/dev/null || error "falta $c (sudo apt install dpkg-dev file)"
done

PKG=$(realpath "${1:-.}")
[ "$PKG" != "/" ] && [ -d "$PKG/usr" ] || error "$PKG no contiene una carpeta usr/"
mkdir -p "$PKG/DEBIAN"
CONTROL="$PKG/DEBIAN/control"
# Si el control quedo fuera de DEBIAN/, lo mueve a su lugar
if [ ! -f "$CONTROL" ] && [ -f "$PKG/control" ]; then
  mv "$PKG/control" "$CONTROL"
fi

# Reutiliza los datos de un control existente
campo() { [ ! -f "$CONTROL" ] || sed -n "s/^$1: *//p" "$CONTROL" | head -n1; }
NAME=${NAME:-$(campo Package)}
NAME=${NAME:-$(basename "$PKG")}
NAME=$(echo "$NAME" | tr 'A-Z_ ' 'a-z--')
VER=${VER:-$(campo Version)}
MAINT=${MAINT:-$(campo Maintainer)}
RECS=${RECS:-$(campo Recommends)}
DESC=""
if [ -f "$CONTROL" ]; then
  DESC=$(awk '/^Description:/{f=1;print;next} f&&/^[ \t]/{print;next} {f=0}' "$CONTROL")
fi
[ -n "$VER" ]   || read -rp "Version de $NAME: " VER
[ -n "$MAINT" ] || read -rp "Maintainer (Nombre <correo>): " MAINT
[ -n "$VER" ] && [ -n "$MAINT" ] || error "faltan la version o el maintainer"
[ -n "$DESC" ]  || DESC="Description: $NAME (Compiled by Clarity)"
ARCH=$(dpkg --print-architecture)

# --- Dependencias ---
mapfile -t ELFS < <(find "$PKG/usr" -type f -exec sh -c \
  'file -b "$1" | grep -Eq "^ELF.*(executable|shared object)"' _ {} \; -print)

OTRAS=""
if [ ${#ELFS[@]} -gt 0 ]; then
  # Carpetas del propio paquete que contienen librerias
  LIBOPTS=()
  while IFS= read -r d; do LIBOPTS+=("-l$d"); done < <(
    find "$PKG/usr" -name '*.so*' -printf '%h\n' | sort -u)

  TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
  mkdir "$TMP/debian"; touch "$TMP/debian/control"
  SALIDA=$(cd "$TMP" && dpkg-shlibdeps -O --ignore-missing-info \
    ${LIBOPTS[@]+"${LIBOPTS[@]}"} "${ELFS[@]}") || error "dpkg-shlibdeps fallo"

  # Quita los paquetes de EFL (los cubre el paquete "efl")
  OTRAS=$(echo "$SALIDA" | sed -n 's/^shlibs:Depends=//p' | sed 's/, /\n/g' |
    awk -v yo="$NAME" 'NF && $1!=yo && !/^(efl( |$)|lib(ecore|ector|edje|eet|eeze|efreet|eina|eio|elementary|elput|embryo|emile|emotion|ethumb|evas))/' |
    paste -sd, - | sed 's/,/, /g')
fi

DEPS=$OTRAS
[ "$NAME" = efl ] || DEPS="efl (>= $EFL_MIN)${DEPS:+, $DEPS}"
[ -z "$EXTRA" ] || DEPS="${DEPS:+$DEPS, }$EXTRA"

# --- control ---
{
  echo "Package: $NAME"
  echo "Version: $VER+clarity"
  echo "Architecture: $ARCH"
  echo "Maintainer: $MAINT"
  echo "Priority: optional"
  if [ "$NAME" = efl ]; then echo "Section: libs"; else echo "Section: x11"; fi
  [ -z "$DEPS" ] || echo "Depends: $DEPS"
  [ -z "$RECS" ] || echo "Recommends: $RECS"
  if [ "$NAME" = efl ]; then
    # Paquetes de EFL de Debian que este paquete reemplaza
    P="libecore-audio1 libecore-bin libecore-con1t64 libecore-drm2-1
      libecore-evas1 libecore-fb1 libecore-file1 libecore-imf1
      libecore-input1 libecore-ipc1 libecore-wl2-1 libecore-x1 libecore1
      libector1 libedje1 libeet1 libeeze1 libefreet-bin libefreet1a
      libeina1t64 libeio1 libelementary-bin libelementary-data
      libelementary1 libelput1 libembryo1 libemile1 libemotion1
      libethumb-client-bin libethumb-client1 libethumb1 libevas-loaders
      libevas1 libevas1-engines-drm libevas1-engines-fb
      libevas1-engines-wayland libevas1-engines-x"
    LISTA=$(printf '%s, ' $P); PROV=$(printf "%s (= $VER), " $P)
    echo "Conflicts: ${LISTA%, }"
    echo "Replaces: ${LISTA%, }"
    echo "Provides: ${PROV%, }"
  fi
  echo "$DESC"
} > "$CONTROL.new"
mv "$CONTROL.new" "$CONTROL"

[ "$NAME" != efl ] || echo "activate-noawait ldconfig" > "$PKG/DEBIAN/triggers"

OUT="$(dirname "$PKG")/${NAME}_${VER}_${ARCH}+clarity.deb"
dpkg-deb --build --root-owner-group "$PKG" "$OUT"
echo
grep -E '^(Package|Version|Depends):' "$CONTROL"
echo
echo "Simular instalacion:  sudo apt install -s \"$OUT\""
