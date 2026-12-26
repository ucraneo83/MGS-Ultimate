# patch 0015: what the tree has beyond 0001-0014
O=/mnt/d/ClaudeCode/MGS-Ultimate; cd ~/mgs/mgsone-recomp; T=~/mgs/patchtree; rm -rf $T; git worktree prune; git worktree add -q --detach $T HEAD && cd $T
for p in $O/patches/mgsone-recomp/00[01][0-9]*.patch; do case $p in *0015*) ;; *) git apply "$p" || echo "FAILED $p";; esac; done
git add -A; git -c user.name=x -c user.email=x@localhost commit -qm base
cd ~/mgs/mgsone-recomp; { git diff --name-only HEAD; git ls-files -o --exclude-standard; } | sort -u > ~/mgs/files.txt
while read f; do mkdir -p "$T/$(dirname $f)"; cp "$f" "$T/$f"; done < ~/mgs/files.txt
cd $T; git add -A; git diff --cached --stat; git diff --cached > $O/patches/mgsone-recomp/0015-mgs-water-walls-and-lights.patch; cd ~/mgs/mgsone-recomp; git worktree remove --force $T; git worktree prune
