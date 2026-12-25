#!/bin/bash
# ambil.sh repo pola...  -> menarik berkas yang cocok (regex grep -E) dari klon tanpa isi
cd /home/claude/dunia/repo/$1 || exit 1; shift
for p in "$@"; do git ls-tree -r --name-only HEAD | grep -E -- "$p"; done | sort -u > /tmp/ambil.$$; n=$(wc -l < /tmp/ambil.$$); [ "$n" -gt 0 ] && git -c gc.auto=0 checkout -q HEAD --pathspec-from-file=/tmp/ambil.$$ ; echo "$n berkas"; rm -f /tmp/ambil.$$
