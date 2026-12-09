"""Checker for the daily posts. Usage: check_daily.py --manifest DIR/daily-manifest.json. Exit 1 on any failure."""
import argparse, json, re, sys, datetime
from PIL import Image
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--manifest', required=True); a = ap.parse_args()
m = json.load(open(a.manifest)); bad = []
fail = lambda s: bad.append(s)
BAN = "delve nuanced tapestry leverage robust holistic synergy seamlessly transformative game-changer cutting-edge groundbreaking revolutionize empower foster facilitate showcase ecosystem landscape circle back low-hanging best practices".split()
ps = m['posts']
if len(ps) != 7: fail('need 7 posts')
d0 = datetime.date.fromisoformat(m['start_date'])
for k, p in enumerate(ps):
    if p['date'] != (d0 + datetime.timedelta(days=k)).isoformat(): fail(f"post {k}: date not consecutive")
    if k and p['id'] != ps[k-1]['id'] % 30 + 1: fail(f"post {k}: id not sequential")
    im = Image.open(p['poster']).convert('RGB')
    if im.size != (1080, 1350): fail(f"{p['poster']}: wrong size")
    if np.asarray(im.resize((108, 135))).std() < 15: fail(f"{p['poster']}: looks blank")
    for key in ('fb_caption', 'ig_caption'):
        c = p[key]
        if re.search('[—–]', c): fail(f"{p['id']} {key}: dash")
        if c.count('!') > 1: fail(f"{p['id']} {key}: too many !")
        for b in BAN:
            if re.search(r'\b' + re.escape(b), c.lower()): fail(f"{p['id']} {key}: banned word {b}")
        body = re.sub(r'(\s*#\w+)+\s*$', '', c).rstrip()
        if not body.endswith('?'): fail(f"{p['id']} {key}: should end on a question before hashtags")
    n_fb = len(re.findall(r'#\w+', p['fb_caption'])); n_ig = len(re.findall(r'#\w+', p['ig_caption']))
    if n_fb > 4: fail(f"{p['id']}: FB hashtags > 4")
    if not 3 <= n_ig <= 8: fail(f"{p['id']}: IG hashtags need 3 to 8")
    if not re.search('perfume|fragrance|cologne|scent', p['ig_caption'].split('\n')[0].lower()): fail(f"{p['id']}: IG first line needs keyword")
    if len(p['ig_caption']) > 2000: fail(f"{p['id']}: IG too long")
print('PASS' if not bad else 'FAIL\n' + '\n'.join(bad)); sys.exit(1 if bad else 0)
