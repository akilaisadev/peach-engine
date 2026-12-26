#!/usr/bin/env python3
"""Note what the pictures and texts that rebrand-pak.py replaces look like in an untouched engine.
Usage: make-stock-ids.py <folder of ungoogled-chromium-<version>-x86_64_linux.tar.xz> > stock-ids.json
Run it again for every new engine version, with the Linux build that has the numbers used in rebrand-pak.py."""
import hashlib, importlib.util, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..'))
spec = importlib.util.spec_from_file_location('rebrand', os.path.join(here, '../rebrand-pak.py'))
rebrand = importlib.util.module_from_spec(spec); spec.loader.exec_module(rebrand)
pictures = sorted({13296, 13303, 39270, 39272, 39273, 13312, *(int(f.split('_')[0]) for f in os.listdir(os.path.join(here, 'tabicons')))})
out = {}
for name, ids in (('resources.pak', [13154]), ('chrome_100_percent.pak', pictures), ('chrome_200_percent.pak', pictures),
                  ('locales/en-US.pak', [r for r in rebrand.MENU if r != 8967])):
    items = dict(rebrand.load(os.path.join(sys.argv[1], name))[1])
    out[name] = {rid: hashlib.sha256(items[rid]).hexdigest()[:24] for rid in ids}
print(json.dumps(out, indent=1))
