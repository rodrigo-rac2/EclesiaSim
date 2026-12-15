#!/bin/sh
# Monta as cinco variantes do codigo a partir de um clone do repositorio no commit 1d8fb91.
# Uso: sh 00_montar_variantes.sh <pasta do clone> <pasta de destino>
# O clone nao e alterado. Cada variante e uma copia de eclesiasim/ com um diff de ../correcoes aplicado.
set -e
CLONE="$1"; DEST="$2"; AQUI="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
for V in O P S PS PSA; do
  rm -rf "$DEST/$V"; mkdir -p "$DEST/$V/eclesiasim"
  cp "$CLONE/eclesiasim/agentes.py" "$CLONE/eclesiasim/modelo.py" "$CLONE/eclesiasim/calibracao_ga.py" "$DEST/$V/eclesiasim/"
done
(cd "$DEST/P"   && patch -p1 < "$AQUI/../correcoes/P_passo_unico.diff")
(cd "$DEST/S"   && patch -p1 < "$AQUI/../correcoes/S_semente_na_rede.diff")
(cd "$DEST/PS"  && patch -p1 < "$AQUI/../correcoes/PS_passo_e_semente.diff")
(cd "$DEST/PSA" && patch -p1 < "$AQUI/../correcoes/PSA_passo_semente_ordem_aleatoria.diff")
