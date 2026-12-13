"""Hydexx weekly package builder. Usage: weekly.py --week week.json --out DIR --run-date YYYY-MM-DD
Builds 7 posters, the Instagram carousel, the reel and manifest.json. Does not touch GitHub or Buffer."""
import argparse, json, os, re, subprocess, sys, unicodedata, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--week', required=True); ap.add_argument('--out', required=True); ap.add_argument('--run-date', required=True)
a = ap.parse_args()
norm = lambda s: re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFKD', s.replace('œ', 'oe').replace('Œ', 'oe')).encode('ascii', 'ignore').decode().lower())
week = json.load(open(a.week))
idx = json.load(open(os.path.join(ROOT, 'bottles', '2026-12-06-bottle-library-index.json')))
unver = json.load(open(os.path.join(HERE, 'unverified.json')))
ALIASES = {'louisvuitton': 'lv', 'yvessaintlaurent': 'ysl', 'jeanpaulgaultier': 'jpg', 'maisonfranciskurkdjian': 'mfk', 'christiandior': 'dior',
           'viktorrolf': 'viktorrolf', 'pacorabanne': 'pacorabanne', 'rabanne': 'pacorabanne', 'giorgioarmani': 'emporioarmani', 'armani': 'emporioarmani',
           'penhaligons': 'penhaligons', 'bondno9': 'bondno9', 'tomford': 'tomford'}
def house_ok(a, b):
    a, b = norm(a), norm(b); a = ALIASES.get(a, a); b = ALIASES.get(b, b)
    return a == b or a in b or b in a
import glob
def hand_photo(perfume):
    g = sorted(glob.glob(os.path.join(ROOT, 'bottles', 'hand', '*-hand-' + norm(perfume) + '.jpg')))
    return g[-1] if g else None
def resolve(perfume, house):
    for u in unver:
        if norm(u['house']) in norm(house) and norm(u['perfume']) in norm(perfume): return None, 'unverified: ' + u['reason']
    hits = [i for i in idx['images'] if norm(i['perfume']) == norm(perfume) and house_ok(i['house'], house)]
    if not hits: return None, 'no photo in library'
    cut = os.path.join(ROOT, 'bottles', 'cutouts', hits[0]['file'].rsplit('.', 1)[0] + '.png')
    return (cut, 'ok') if os.path.exists(cut) else (None, 'cutout missing')
os.makedirs(a.out, exist_ok=True)
days = week['days']; assert len(days) == 7, 'need exactly 7 days'
posters = []; man = {'run_date': a.run_date, 'week_start': week['week_start'], 'days': [], 'files': {}}
for d in days:
    dt = datetime.date.fromisoformat(d['date']); dow = dt.strftime('%A'); slug = norm(d['perfume'])[:24]
    out = os.path.join(a.out, f"{a.run_date}-poster-{dow[:3].lower()}-{slug}.png")
    photo = hand_photo(d['perfume'])
    cut, why = (None, 'hand-held photo') if photo else resolve(d['perfume'], d['house'])
    cmd = [sys.executable, os.path.join(HERE, 'poster.py'), '--perfume', d['perfume'], '--house', d['house'], '--day', dow, '--date', dt.strftime('%b %-d'),
           '--hi', str(d['hi']), '--lo', str(d['lo']), '--verdict', d['verdict'], '--out', out]
    if photo: cmd += ['--photo', photo]
    elif cut: cmd += ['--cutout', cut]
    subprocess.run(cmd, check=True)
    posters.append(out); man['days'].append({**d, 'day': dow, 'poster': out, 'bottle': 'hand-photo' if photo else 'photo' if cut else 'type-only', 'bottle_note': why})
    print(dow, d['perfume'], '->', 'hand-photo' if photo else 'photo' if cut else 'type-only (' + why + ')', flush=True)
wav = os.path.join(a.out, f'{a.run_date}-reel-music.wav')
subprocess.run([sys.executable, os.path.join(HERE, 'music2.py'), wav], check=True)
reel = os.path.join(a.out, f'{a.run_date}-weekly-reel.mp4')
rp = subprocess.Popen([sys.executable, os.path.join(HERE, 'reel.py'), '--posters', *posters, '--hook', week['reel_hook'], '--end', week['reel_end'], '--music', wav, '--out', reel])
ws = datetime.date.fromisoformat(week['week_start'])
car = subprocess.run([sys.executable, os.path.join(HERE, 'carousel.py'), '--posters', *posters, '--week-label', 'Week of ' + ws.strftime('%b %-d'), '--hook', week['ig_cover_hook'],
                      '--closing', week['ig_closing'], '--outdir', a.out, '--prefix', a.run_date], check=True, capture_output=True, text=True).stdout.split()
assert rp.wait() == 0, 'reel render failed'
man['files'] = {'posters': posters, 'carousel': car, 'reel': reel, 'music': wav}
json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
print('manifest written:', os.path.join(a.out, 'manifest.json'))
