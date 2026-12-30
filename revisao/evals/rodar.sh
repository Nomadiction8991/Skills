#!/usr/bin/env bash
# Roda todos os testes automáticos em paralelo. Cada teste usa repositório próprio.
set -uo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
{
    python3 -c 'import ciclo; print(*("ciclo.Ciclo." + n for n in dir(ciclo.Ciclo) if n.startswith("test_")), sep="\n")'
    python3 -c 'import panorama; print(*("panorama.Panorama." + n for n in dir(panorama.Panorama) if n.startswith("test_")), sep="\n")'
    python3 -c 'import nativa; print(*("nativa.Nativa." + n for n in dir(nativa.Nativa) if n.startswith("test_")), sep="\n")'
    echo sincronizacao.sh
} | xargs -P "${JOBS:-4}" -I{} bash -c '
    case "$1" in *.sh) cmd=(bash "$1");; *) cmd=(python3 -m unittest -q "$1");; esac
    if saida=$("${cmd[@]}" 2>&1); then echo "OK $1"; else printf "FALHOU %s\n%s\n" "$1" "$saida"; exit 1; fi' _ {}
status=$?
test "$status" = 0 && echo "Todos passaram."
exit "$status"
