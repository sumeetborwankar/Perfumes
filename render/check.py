"""Hydexx weekly package checker. Usage: check.py --manifest DIR/manifest.json --captions captions.json [--urls urls.json]
captions.json: {"fb_recap": str, "ig_caption": str, "ig_first_comment": str, "reel_hook": str, "reel_end": str, "ig_cover_hook": str, "ig_closing": str}
Exit 0 = pass, 1 = fail (every failure printed)."""
import argparse, json, os, re, subprocess, datetime, sys, urllib.request
from PIL import Image, ImageStat
ap = argparse.ArgumentParser(); ap.add_argument('--manifest', required=True); ap.add_argument('--captions', required=True); ap.add_argument('--urls')
a = ap.parse_args(); fails = []
def fail(m): fails.append(m); print('FAIL', m)
man = json.load(open(a.manifest)); cap = json.load(open(a.captions))
# --- days
days = man['days']
if len(days) != 7: fail(f'expected 7 days, got {len(days)}')
dates = [datetime.date.fromisoformat(d['date']) for d in days]
for i in range(1, len(dates)):
    if (dates[i] - dates[i-1]).days != 1: fail(f'dates not consecutive at {dates[i]}')
if dates and dates[0].weekday() != 0: fail('week does not start on a Monday')
for d in days:
    if not (isinstance(d['hi'], int) and isinstance(d['lo'], int)): fail(f"{d['date']} temperatures must be whole numbers")
    elif not (d['lo'] < d['hi'] and 0 <= d['lo'] and d['hi'] <= 115): fail(f"{d['date']} implausible temperatures lo={d['lo']} hi={d['hi']}")
    if d['verdict'] not in ('up', 'down'): fail(f"{d['date']} verdict must be up or down")
    if d['day'] != datetime.date.fromisoformat(d['date']).strftime('%A'): fail(f"{d['date']} weekday label wrong")
# --- images
def img_ok(p, size):
    if not os.path.exists(p): return fail(f'missing {p}')
    im = Image.open(p).convert('RGB')
    if im.size != size: fail(f'{os.path.basename(p)} is {im.size}, need {size}')
    if max(ImageStat.Stat(im).stddev) < 12: fail(f'{os.path.basename(p)} looks blank')
for p in man['files']['posters']: img_ok(p, (1080, 1350))
car = man['files']['carousel']
if len(car) != 9: fail(f'carousel must have 9 slides, has {len(car)}')
for p in car: img_ok(p, (1080, 1350))
# --- reel
r = man['files']['reel']
if not os.path.exists(r): fail('reel missing')
else:
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', r], capture_output=True, text=True).stdout)
    v = [s for s in pr['streams'] if s['codec_type'] == 'video']; au = [s for s in pr['streams'] if s['codec_type'] == 'audio']
    if not v or (v[0]['width'], v[0]['height']) != (1080, 1920) or v[0]['codec_name'] != 'h264': fail('reel must be 1080x1920 h264')
    if not au: fail('reel has no audio')
    dur = float(pr['format']['duration'])
    if not 18 <= dur <= 30: fail(f'reel duration {dur:.1f}s outside 18 to 30')
    if os.path.getsize(r) > 100e6: fail('reel over 100 MB')
    vd = subprocess.run(['ffmpeg', '-i', r, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.search(r'mean_volume: (-?[\d.]+)', vd)
    if m and float(m.group(1)) < -30: fail('reel audio nearly silent')
# --- writing rules (Sumeet's anti-AI guide)
BANNED = ['delve', 'nuanced', 'nuance', 'tapestry', 'unpack', 'dive deep', 'deep dive', 'explore', 'navigate', 'leverage', 'robust', 'holistic', 'synergy', 'synergistic',
 'paradigm shift', 'seamlessly', 'transformative', 'game-changer', 'game-changing', 'cutting-edge', 'groundbreaking', 'revolutionize', 'empower', 'empowering', 'foster',
 'facilitate', 'showcase', 'at the end of the day', "in today's", "it's worth noting", "it's important to note", 'without further ado', "let's get started",
 'that being said', 'having said that', 'moving forward', 'going forward', 'at its core', 'in essence', 'first and foremost', 'last but not least', 'testament',
 'myriad', 'plethora', 'multifaceted', 'multitude', 'wide array', 'vast array', 'a wealth of', 'thought leader', 'best practices', 'circle back', 'low-hanging fruit',
 'bandwidth', 'ecosystem', 'landscape', 'elevate', 'curated', 'journey', 'unlock', 'embrace']
for k, t in cap.items():
    low = t.lower()
    for w in BANNED:
        if re.search(r'(?<![a-z])' + re.escape(w) + r'(?![a-z])', low): fail(f'{k}: banned word/phrase "{w}"')
    if '—' in t or '–' in t or ' -- ' in t: fail(f'{k}: dash used (no em or en dashes)')
    if t.count('!') > 1: fail(f'{k}: more than one exclamation mark')
    if re.search(r'\b(certainly|absolutely|of course)\b[!,]', low): fail(f'{k}: assistant-style opener')
fb, ig, fc = cap['fb_recap'], cap['ig_caption'], cap.get('ig_first_comment','')
if len(re.findall(r'#\w+', fb)) > 4: fail('fb_recap: more than 4 hashtags')
if not 3 <= len(re.findall(r'#\w+', ig)) <= 8: fail('ig_caption: end with 3 to 8 hashtags (free Buffer plan has no first comment)')
pass  # first comment not available on free plan
if len(ig) > 2000: fail('ig_caption too long')
if not re.search(r'perfume|fragrance|cologne|scent', ig.split('\n')[0].lower()): fail('ig_caption: first line needs a search keyword (perfume, fragrance, cologne or scent)')
if not re.sub(r'(\s*#\w+)+\s*$','',ig).rstrip().endswith('?'): fail('ig_caption: should end on a question')
if '?' not in fb: fail('fb_recap: should ask a question')
# --- public URLs
if a.urls:
    for u in json.load(open(a.urls)):
        try:
            req = urllib.request.Request(u, method='HEAD'); resp = urllib.request.urlopen(req, timeout=20)
            if resp.status != 200: fail(f'{u} returned {resp.status}')
        except Exception as e: fail(f'{u} not reachable: {e}')
print('PASS' if not fails else f'{len(fails)} problem(s)'); sys.exit(1 if fails else 0)
