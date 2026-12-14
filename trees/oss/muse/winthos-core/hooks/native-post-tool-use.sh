#!/bin/sh
set -eu
script=$0
hops=0
while [ -L "$script" ]; do
  hops=$((hops + 1))
  if [ "$hops" -gt 8 ]; then
    echo "winthos-muse-hook: symlink cycle" >&2
    exit 1
  fi
  link=$(readlink "$script") || exit 1
  case $link in
    /*) script=$link ;;
    *) script=$(dirname -- "$script")/$link ;;
  esac
done
logical_root=$(CDPATH= cd -L -- "$(dirname -- "$0")/.." && pwd -L) || exit 1
physical_root=$(CDPATH= cd -P -- "$(dirname -- "$script")/.." && pwd -P) || exit 1
logical_hook="$logical_root/bin/winthos-hook"
physical_hook="$physical_root/bin/winthos-hook"
ino() {
  if stat -L -c %d:%i "$1" >/dev/null 2>&1; then
    stat -L -c %d:%i "$1"
  else
    stat -L -f %d:%i "$1"
  fi
}
if [ ! -f "$physical_hook" ] || [ ! -f "$logical_hook" ]; then
  echo "winthos-muse-hook: dispatcher missing" >&2
  exit 1
fi
logical_ino=$(ino "$logical_hook") || exit 1
physical_ino=$(ino "$physical_hook") || exit 1
if [ "$logical_ino" != "$physical_ino" ]; then
  echo "winthos-muse-hook: refusing decoy dispatcher" >&2
  exit 1
fi
if [ "$hops" -eq 0 ]; then
  exec sh "$logical_hook" muse post-write
fi
exec sh "$physical_hook" muse post-write
