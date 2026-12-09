"""Instagram carousel: cover + posters + closing slide, all 1080x1350. Usage: carousel.py --posters p1..p7 --week-label "WEEK OF DEC 7" --hook "text" --closing "question" --outdir DIR --prefix 2026-12-06"""
import argparse, os, html, re
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser()
ap.add_argument('--posters', nargs=7, required=True)
ap.add_argument('--week-label', required=True); ap.add_argument('--hook', required=True)
ap.add_argument('--closing', required=True); ap.add_argument('--outdir', required=True); ap.add_argument('--prefix', required=True)
ap.add_argument('--handle', default='@hydexxperfumes')
a = ap.parse_args()
e = html.escape
BG = "background:radial-gradient(circle at 50% 45%,#1a1ab0 0%,#101080 45%,#0A0A5A 100%)"
def card(path, inner):
    h = f'<html><body style="margin:0;width:1080px;height:1350px;{BG};font-family:Poppins,Arial,sans-serif;color:#fff;text-align:center;position:relative;overflow:hidden">{inner}<img src="file://{os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','logo-badge.png')}" style="position:absolute;right:52px;top:30px;width:128px;height:128px"></body></html>'
    open(path + '.html', 'w').write(h)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        pg.goto('file://' + os.path.abspath(path + '.html')); pg.wait_for_timeout(300); pg.screenshot(path=path); b.close()
    os.remove(path + '.html')
os.makedirs(a.outdir, exist_ok=True)
cover = os.path.join(a.outdir, f'{a.prefix}-carousel-01-cover.png')
card(cover, f'''<div style="position:absolute;top:70px;width:100%;letter-spacing:14px;font-size:28px;color:#D8B982">HYDEXX PERFUMES</div>
<div style="position:absolute;top:360px;width:100%;font-size:40px;letter-spacing:10px;color:#D8B982">{e(a.week_label.upper())}</div>
<div style="position:absolute;top:450px;width:100%;font-size:88px;font-weight:800;line-height:1.12;padding:0 70px;box-sizing:border-box">{a.hook}</div>
<div style="position:absolute;top:1160px;width:100%;font-size:30px;letter-spacing:6px">SEVEN MORNINGS &bull; LITTLE ELM, TX</div>
<div style="position:absolute;top:1230px;width:100%;font-size:26px;letter-spacing:4px;opacity:.8">SWIPE &rarr;</div>''')
outs = [cover]
for i, p in enumerate(a.posters, start=2):
    dst = os.path.join(a.outdir, f'{a.prefix}-carousel-{i:02d}-' + re.sub(r'^\d{4}-\d{2}-\d{2}-poster-', '', os.path.basename(p))); 
    open(dst, 'wb').write(open(p, 'rb').read()); outs.append(dst)
end = os.path.join(a.outdir, f'{a.prefix}-carousel-09-closing.png')
card(end, f'''<div style="position:absolute;top:70px;width:100%;letter-spacing:14px;font-size:28px;color:#D8B982">HYDEXX PERFUMES</div>
<div style="position:absolute;top:420px;width:100%;font-size:80px;font-weight:800;line-height:1.15;padding:0 80px;box-sizing:border-box">{e(a.closing)}</div>
<div style="position:absolute;top:1080px;width:100%;font-size:36px;letter-spacing:6px;color:#D8B982">{e(a.handle.upper())}</div>
<div style="position:absolute;top:1150px;width:100%;font-size:26px;letter-spacing:4px;opacity:.8">SEND THIS TO SOMEONE WHO OVERDOES THE COLOGNE</div>''')
outs.append(end)
print('\n'.join(outs))
