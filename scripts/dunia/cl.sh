#!/bin/bash
# kloning tanpa isi berkas: hanya daftar nama; isi diambil belakangan per berkas
cd /home/claude/dunia/repo
for r in "$@"; do
  if [ ! -d "$r/.git" ]; then GIT_LFS_SKIP_SMUDGE=1 timeout 100 git -c gc.auto=0 clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/zuujis-cc0/$r $r >/dev/null 2>&1; git -C $r config gc.auto 0; fi
  echo "$r $(git -C $r ls-tree -r --name-only HEAD 2>/dev/null | wc -l)"
done
