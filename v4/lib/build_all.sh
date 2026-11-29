#!/bin/bash
# build_all.sh - build every v4 program into v4/build/<problem>/<language>/.
#   build_all.sh [problem-or-program ...]   (default: all of problems/ and programs/)
# A C file may name extra compiler arguments on a line "// BUILD: <args>" (db_deadlock links libpq).
set -uo pipefail
V4="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export GOCACHE="${GOCACHE:-$HOME/.cache/go-build}" GO111MODULE=off
fail=0
for p in ${@:-$(ls "$V4/problems") $(ls "$V4/programs" 2>/dev/null)}; do
    if [[ -d "$V4/programs/$p" ]]; then base="$V4/programs/$p"; SHORT=$p
    else base="$V4/problems/$p"; SHORT=$(sed -n 's/^SHORT=//p' "$base/problem.sh"); fi
    for lang in c go java python node; do
        src="$base/$lang"
        [[ -d "$src" ]] || continue
        out="$V4/build/$p/$lang"
        rm -rf "$out"; mkdir -p "$out"
        case "$lang" in
            c)      gcc -O2 -pthread -o "$out/${SHORT}_c" "$src/main.c" $(sed -n 's|^// BUILD: ||p' "$src/main.c") ;;
            go)     (cd "$src" && go build -o "$out/${SHORT}_go" main.go) ;;
            java)   javac -d "$out" "$src/Main.java" ;;
            python) cp "$src/main.py" "$out/" && python3 -m py_compile "$out/main.py" ;;
            node)   cp "$src/main.js" "$out/" && node --check "$out/main.js" ;;
        esac
        if [[ $? -eq 0 ]]; then echo "built $p/$lang"; else echo "FAILED $p/$lang"; fail=1; fi
    done
done
exit $fail
