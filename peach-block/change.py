#!/usr/bin/env python3
"""Turn an unpacked uBlock Origin Lite into Peach Block. Usage: change.py DIR HOSTS.txt

Changes: name, icons and colours; a simpler pop-up; full filtering by default; more lists on
by default; one extra list; and a door for Peach's own Home page (on/off switch, counter).
Every edit must match exactly once, so an upstream change stops the build instead of being missed."""
import json, os, re, shutil, sys, zlib
root, hosts = sys.argv[1:]
here = os.path.dirname(os.path.abspath(__file__))
at = lambda *p: os.path.join(root, *p)
load = lambda p: json.load(open(p, encoding='utf-8'))
def dump(data, p): json.dump(data, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
def edit(name, *pairs):
    text = open(at(name), encoding='utf-8').read()
    for old, new in pairs:
        if text.count(old) != 1: sys.exit(f'{name}: expected once, found {text.count(old)}: {old[:60]}')
        text = text.replace(old, new)
    open(at(name), 'w', encoding='utf-8').write(text)

# lists that are off upstream and on here: cookie banners, pop-over nags, notification
# prompts, other annoyances, and tracking codes in links
MORE = {'annoyances-cookies', 'annoyances-overlays', 'annoyances-notifications', 'annoyances-others', 'adguard-spyware-url'}
# never blocked by the extra list, whatever it says: sign-in, payment and the big sites themselves
SAFE = {'google.com', 'gstatic.com', 'googleapis.com', 'youtube.com', 'facebook.com', 'facebook.net', 'fbcdn.net', 'instagram.com', 'whatsapp.com', 'whatsapp.net',
        'github.com', 'claude.ai', 'anthropic.com', 'stripe.com', 'paypal.com', 'payhere.lk', 'daraz.lk', 'hcaptcha.com', 'recaptcha.net', 'cloudflare.com', 'microsoft.com', 'live.com', 'apple.com'}
parents = lambda d: {'.'.join(d.split('.')[i:]) for i in range(d.count('.'))}

have = set()
for res in load(at('manifest.json'))['declarative_net_request']['rule_resources']:
    if not res['enabled']: continue
    for rule in load(at(res['path'].lstrip('/'))):
        c = rule['condition']
        if rule['action']['type'] != 'block' or {'initiatorDomains', 'topDomains', 'regexFilter', 'resourceTypes', 'requestMethods'} & c.keys(): continue
        m = re.fullmatch(r'\|\|([a-z0-9.-]+)\^', c.get('urlFilter', ''))
        if m: have.add(m[1])
        elif 'urlFilter' not in c: have |= set(c.get('requestDomains', []))
extra = {x.strip() for x in open(hosts) if x.strip() and x[0] != '#'}
extra = sorted(d for d in extra if d.isascii() and not parents(d) & have and not parents(d) & SAFE)
if not 20000 < len(extra) < 200000: sys.exit(f'extra list looks wrong: {len(extra)} hosts')
# only as part of another site: opening one of these addresses yourself always works
dump([{'id': 1, 'priority': 10, 'action': {'type': 'block'}, 'condition': {'requestDomains': extra, 'domainType': 'thirdParty', 'excludedResourceTypes': ['main_frame']}}], at('rulesets/main/peach-hosts.json'))

manifest = load(at('manifest.json'))
for res in manifest['declarative_net_request']['rule_resources']: res['enabled'] |= res['id'] in MORE
manifest['declarative_net_request']['rule_resources'].append({'id': 'peach-hosts', 'enabled': True, 'path': '/rulesets/main/peach-hosts.json'})
manifest.update(name='Peach Block', short_name='Peach Block', key=open(os.path.join(here, 'key.txt')).read().strip())
manifest['action']['default_popup'] = 'peach-popup.html'
# a browser keeps the old scripts of a built-in part until its version changes, so ours are part of the version
ours = b''.join(open(os.path.join(here, f), 'rb').read() for f in sorted(os.listdir(here)) if f.endswith(('.py', '.js', '.html', '.css')))
manifest['version'] += f'.{zlib.crc32(ours) % 65535 + 1}'
dump(manifest, at('manifest.json'))

details = load(at('rulesets/ruleset-details.json'))
if not MORE <= {d['id'] for d in details}: sys.exit('a list has gone: ' + str(MORE - {d['id'] for d in details}))
for d in details: d['enabled'] |= d['id'] in MORE
details.append({'id': 'peach-hosts', 'name': 'Peach – More ad and tracker hosts', 'group': 'default', 'enabled': True,
                'filters': {'total': len(extra), 'accepted': len(extra), 'rejected': 0}, 'css': {'generic': 0, 'specific': 0}, 'rules': {'total': 1, 'plain': 1, 'regex': 0, 'rejected': 0}})
dump(details, at('rulesets/ruleset-details.json'))

edit('js/mode-manager.js', ("optimal: [ 'all-urls' ],\n    complete: [],", "optimal: [],\n    complete: [ 'all-urls' ],"))
# the engine's own badge also counts rules that only change a header, so a page with no ads showed "1";
# the browser counts what was really blocked and door.js shows that
edit('js/background.js', ('''            dnr.setExtensionActionOptions({
                displayActionCountAsBadgeText: rulesetConfig.showBlockedCount,''', '''            dnr.setExtensionActionOptions({
                displayActionCountAsBadgeText: false,'''), ('''
        dnr.setExtensionActionOptions({
            displayActionCountAsBadgeText: rulesetConfig.showBlockedCount,''', '''
        dnr.setExtensionActionOptions({
            displayActionCountAsBadgeText: false,'''))
edit('js/admin.js', ('displayActionCountAsBadgeText: showBlockedCount', 'displayActionCountAsBadgeText: false'))
with open(at('js/background.js'), 'a', encoding='utf-8') as f: f.write(open(os.path.join(here, 'door.js')).read())

rename = lambda s: s.replace('uBlock Origin Lite', 'Peach Block').replace('uBO Lite', 'Peach Block')
for lang in os.listdir(at('_locales')):
    path = at('_locales', lang, 'messages.json'); data = load(path)
    for entry in data.values(): entry['message'] = rename(entry['message'])
    dump(data, path)
for name in os.listdir(root):
    if name.endswith('.html'):
        text = open(at(name), encoding='utf-8').read(); open(at(name), 'w', encoding='utf-8').write(rename(text))
edit('dashboard.html', ('</head>', '<link rel="stylesheet" href="peach-options.css">\n</head>'))
# The options show one short notice. Everybody whose work is in here is named on licences.html, which it leads to.
# The GPL asks for both, so neither may be taken out.
NOTICE = 'Copyright (c) Raymond Hill 2014-present, and contributors. Changed for Peach since December 2026.'
page = open(at('dashboard.html'), encoding='utf-8').read()
found = re.search(r'(<section data-pane="about">\s*<div class="body">)(.*?)(</div>\s*</section>)', page, re.S)
if not found or 'Raymond Hill' not in found[2]: sys.exit('dashboard.html: the about page has changed')
messages = load(at('_locales/en/messages.json'))
credits = re.sub(r'<(a|span)([^>]*) data-i18n="(\w+)"([^>]*)></\1>', lambda m: f'<{m[1]}{m[2]}{m[4]}>{messages[m[3]]["message"]}</{m[1]}>', found[2])
credits = re.sub(r'<div id="aboutNameVer"[^>]*></div>|<hr>.*', '', credits, flags=re.S)
page = page.replace(found[0], f'''<section data-pane="about"><div class="body"><div id="aboutNameVer" class="li"></div>
<div class="li">{NOTICE} Free software under the GPL-3.0, without any warranty.</div><div class="li"><a href="licences.html">Licences and source</a></div>{found[2][found[2].index("<details>"):]}</div></section>''')
page, n = re.subn(r'(data-pane="about") data-i18n="aboutPageName"([^>]*>)', r'\1\2Licences', page)
if n != 1: sys.exit('dashboard.html: the about tab has changed')
open(at('dashboard.html'), 'w', encoding='utf-8').write(page)
open(at('licences.html'), 'w', encoding='utf-8').write(f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Licences</title><meta name="viewport" content="width=device-width">
<link rel="stylesheet" href="css/default.css"><link rel="stylesheet" href="licences.css"><body><h1>Licences and source</h1>
<p>Peach Block is a changed version of <a href="https://github.com/uBlockOrigin/uBOL-home">uBlock Origin Lite</a>. {NOTICE}</p>
<p>It is free software: you may use, share and change it under the <a href="LICENSE.txt">GNU General Public License, version 3</a>. It comes without any warranty. <a href="https://github.com/akilaisadev/peach-engine">Source code, with the changes</a></p>
<p>One more list: <a href="https://github.com/hagezi/dns-blocklists">HaGeZi Light</a>, GPL-3.0.</p>
{credits}</body></html>''')
with open(at('licences.css'), 'w', encoding='utf-8') as f: f.write('@font-face{font-family:Geist;src:url(geist.woff2)}body{color-scheme:light dark;background:light-dark(#fff,#1c1816);color:light-dark(#1c1816,#f4efec);font:16px/1.6 Geist,system-ui,sans-serif;max-width:680px;margin:0 auto;padding:48px 24px}h1{font-size:32px;font-weight:600;margin:0 0 16px}p,.li{margin:8px 0}.liul{margin-left:24px}a{color:light-dark(#b3401f,#ff9b7a)}')
for name in os.listdir(os.path.join(here, 'img')): shutil.copy(os.path.join(here, 'img', name), at('img', name))
for name in ('peach-popup.html', 'peach-popup.js', 'peach-popup.css', 'peach-options.css'): shutil.copy(os.path.join(here, name), at(name))
shutil.copy(os.path.join(here, '../extensions/peach-bridge/fonts/geist.woff2'), at('geist.woff2'))
with open(at('css/default.css'), 'a', encoding='utf-8') as f: f.write(open(os.path.join(here, 'colours.css')).read())
print(f'Peach Block: {len(extra)} more hosts, {sum(d["enabled"] for d in details)} lists on')
