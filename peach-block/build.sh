#!/usr/bin/env bash
# Build Peach Block, the browser's ad blocker, into the given folder. It is a changed
# version of uBlock Origin Lite (GPL-3.0, https://github.com/uBlockOrigin/uBOL-home) plus
# one more list, HaGeZi's Light list (GPL-3.0, https://github.com/hagezi/dns-blocklists).
# Both are pinned by version and checksum. What we change is in change.py.
# Usage: peach/peach-block/build.sh DEST
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cache=${XDG_CACHE_HOME:-$HOME/.cache}/peach-build
ver=2026.1223.54
list=153fc2503aadc72e2f2ca605cac73698562ed0be
get() { # url file sha256
	if [ ! -f "$cache/$2" ]; then
		mkdir -p "$cache"
		curl -sfL -o "$cache/$2.part" "$1"
		mv "$cache/$2.part" "$cache/$2"
	fi
	echo "$3  $cache/$2" | sha256sum -c --quiet
}
get "https://github.com/uBlockOrigin/uBOL-home/releases/download/$ver/uBOLite_$ver.chromium.zip" "uBOLite_$ver.chromium.zip" 23786d6edc047dbb0705bfa23b1abaea564e0569baa8868599f858c35450ebb5
get "https://raw.githubusercontent.com/hagezi/dns-blocklists/$list/wildcard/light-onlydomains.txt" "hagezi-light-${list:0:12}.txt" 70cc48ab484c09934e404a76d7fbe2cd891442094ce5f64bb16ae3fb7424c7d8
mkdir -p "$1"
unzip -q "$cache/uBOLite_$ver.chromium.zip" -d "$1"
python3 -I "$here/change.py" "$1" "$cache/hagezi-light-${list:0:12}.txt"
