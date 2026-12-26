#!/usr/bin/env bash
# Let an engine prepare the built-in ad blocker's filter lists, so a first start does not have to.
# Adds peach-adblock/_metadata and peach-adblock.json (what the engine records about it in a profile:
# without the version there, it counts as newly installed and the checksums are dropped).
# Usage: prepare.sh <engine dir>
set -euo pipefail
engine=$(realpath "$1"); profile=$(mktemp -d); pid=
trap '[ -z "$pid" ] || kill "$pid" 2>/dev/null || true; sleep 1; rm -rf "$profile"' EXIT
exec 9<"$engine/peach-adblock"
"$engine/chrome" --headless=new --user-data-dir="$profile" --no-first-run about:blank >/dev/null 2>&1 & pid=$!
# an empty address bar database of this engine version, which AppRun gives to new profiles
webdata() {
	kill "$pid"; wait "$pid" 2>/dev/null || true; pid=
	install -m644 "$profile/Default/Web Data" "$engine/peach-webdata"
}
want=$(python3 -I -c 'import json,sys; print(sum(r["enabled"] for r in json.load(open(sys.argv[1]))["declarative_net_request"]["rule_resources"]))' "$engine/peach-adblock/manifest.json")
for _ in $(seq 60); do
	sleep 2
	python3 -I - "$profile/Default/Preferences" "$(cat "$(dirname "$0")/id.txt")" "$want" "$engine/peach-adblock.json" <<'PY' && { webdata; echo "prepare peach-block: $want lists ready"; exit 0; }
import json, sys
path, ext, want, out = sys.argv[1:]
try:
    entry = json.load(open(path))['extensions']['settings'][ext]
    rules = entry['dnr_static_ruleset']
except (OSError, ValueError, KeyError):
    sys.exit(1)
rules = {k: {'checksum': v['checksum']} for k, v in rules.items() if 'checksum' in v}
if len(rules) < int(want):
    sys.exit(1)
keep = ('active_permissions', 'creation_flags', 'location', 'manifest', 'from_webstore', 'first_install_time', 'last_update_time')
json.dump({**{k: entry[k] for k in keep if k in entry}, 'dnr_static_ruleset': rules}, open(out, 'w'))
PY
done
echo "prepare peach-block: the engine did not finish" >&2; exit 1
