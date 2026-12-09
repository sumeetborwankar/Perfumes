"""Hydexx daily-post builder. Usage: daily.py --out DIR --start-date YYYY-MM-DD [--count 7]
Reads daily/2026-12-08-daily-posts.json and daily/state.json ({next_id, cycle}); renders posters and writes daily-manifest.json.
Does not touch state.json, GitHub or Buffer (the caller advances state after scheduling succeeds)."""
import argparse, json, os, re, html, unicodedata, datetime
from playwright.sync_api import sync_playwright
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--start-date', required=True); ap.add_argument('--count', type=int, default=7)
a = ap.parse_args()
norm = lambda s: re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
ALIASES = {'louisvuitton': 'lv', 'yvessaintlaurent': 'ysl', 'jeanpaulgaultier': 'jpg', 'maisonfranciskurkdjian': 'mfk', 'christiandior': 'dior', 'giorgioarmani': 'emporioarmani', 'armani': 'emporioarmani', 'rabanne': 'pacorabanne'}
def house_ok(x, y):
    x, y = norm(x), norm(y); x = ALIASES.get(x, x); y = ALIASES.get(y, y)
    return x == y or x in y or y in x
LOGO = os.path.join(HERE, 'assets', 'logo-badge.png')
DISP = {'MFK': 'Maison Francis Kurkdjian', 'LV': 'Louis Vuitton', 'JPG': 'Jean Paul Gaultier', 'YSL': 'Yves Saint Laurent'}
idx = json.load(open(os.path.join(ROOT, 'bottles', '2026-12-06-bottle-library-index.json')))['images']
def cutout(perfume, house):
    for i in idx:
        if norm(i['perfume']) == norm(perfume) and house_ok(i['house'], house):
            c = os.path.join(ROOT, 'bottles', 'cutouts', i['file'].rsplit('.', 1)[0] + '.png')
            if os.path.exists(c): return c
    return None
posts = {p['id']: p for p in json.load(open(os.path.join(ROOT, 'daily', '2026-12-08-daily-posts.json')))['posts']}
st = json.load(open(os.path.join(ROOT, 'daily', 'state.json')))
nid, cyc = st['next_id'], st['cycle']
if cyc > 1: raise SystemExit('cycle 2 needs fresh hooks and bottles (alt content not written yet): hold and tell Sumeet')
os.makedirs(a.out, exist_ok=True)
e = html.escape; start = datetime.date.fromisoformat(a.start_date); man = {'start_date': a.start_date, 'cycle': cyc, 'first_id': nid, 'posts': []}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    for k in range(a.count):
        pid = (nid - 1 + k) % 30 + 1; po = posts[pid]; dt = start + datetime.timedelta(days=k)
        cut = cutout(po['perfume'], po['house']); assert cut, f"no cutout for {po['perfume']}"
        im = Image.open(cut); w, h = im.size; s = min(680 / w, 590 / h); W, H = int(w * s), int(h * s)
        hl = len(po['hook']); hp = 84 if hl <= 24 else 70 if hl <= 34 else 58
        name = po['perfume']; npx = 56 if len(name) <= 18 else 46 if len(name) <= 26 else 38
        page = f'''<html><body style="margin:0;width:1080px;height:1350px;background:radial-gradient(circle at 50% 50%,#1a1ab0 0%,#101080 45%,#0A0A5A 100%);font-family:Poppins,Arial,sans-serif;color:#fff;text-align:center;position:relative;overflow:hidden">
<div style="position:absolute;top:56px;width:100%;letter-spacing:12px;font-size:26px;color:#D8B982">HYDEXX PERFUMES</div>
<div style="position:absolute;top:195px;width:100%;padding:0 70px;box-sizing:border-box;font-size:{hp}px;font-weight:800;line-height:1.08">{e(po['hook'])}</div>
<div style="position:absolute;top:410px;width:100%;padding:0 90px;box-sizing:border-box;font-size:34px;color:#D8B982;line-height:1.25">{e(po['sub'])}</div>
<img src="file://{cut}" style="position:absolute;left:{(1080-W)//2}px;top:{500+(600-H)//2}px;width:{W}px;height:{H}px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.55))">
<div style="position:absolute;top:1160px;width:100%;font-size:{npx}px;font-weight:800;padding:0 60px;box-sizing:border-box;line-height:1.1">{e(name)}</div>
<div style="position:absolute;top:1232px;width:100%;font-size:26px;letter-spacing:7px;color:#D8B982">{e(DISP.get(po['house'], po['house']).upper())}</div>
<div style="position:absolute;top:1290px;width:100%;font-size:20px;letter-spacing:4px;opacity:.75">PERFUME TALK &bull; @HYDEXXPERFUMES</div>
<img src="file://{LOGO}" style="position:absolute;right:52px;top:30px;width:128px;height:128px">
</body></html>'''
        out = os.path.join(a.out, f"{dt.isoformat()}-daily-{pid:02d}-{norm(name)[:20]}.png")
        t = out + '.html'; open(t, 'w').write(page); pg.goto('file://' + os.path.abspath(t)); pg.wait_for_timeout(300); pg.screenshot(path=out); os.remove(t)
        man['posts'].append({'id': pid, 'date': dt.isoformat(), 'poster': out, 'perfume': po['perfume'], 'house': po['house'],
            'fb_caption': po['caption'] + '\n\n' + po['fb_tags'], 'ig_caption': po['ig_lead'] + '\n\n' + po['caption'] + '\n\n' + po['ig_tags']})
        print(dt.isoformat(), pid, po['perfume'], flush=True)
    b.close()
man['next_id_after'] = (nid - 1 + a.count) % 30 + 1
man['cycle_after'] = cyc + ((nid - 1 + a.count) // 30)
json.dump(man, open(os.path.join(a.out, 'daily-manifest.json'), 'w'), indent=1, ensure_ascii=False)
print('daily manifest written')
