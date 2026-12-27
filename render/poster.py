"""Hydexx daily poster renderer. Usage: poster.py --perfume X --house Y --day THURSDAY --date "DEC 3" --hi 70 --lo 51 --verdict up|down [--cutout path] --out file.png"""
import argparse, os, html
from playwright.sync_api import sync_playwright
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
for k in ['perfume','house','day','date','hi','lo','verdict','out']: ap.add_argument('--'+k, required=True)
ap.add_argument('--cutout', default='')
ap.add_argument('--photo', default='')
ap.add_argument('--note', default='')
a = ap.parse_args()
e = lambda s: html.escape(s)
thumb = os.path.join(HERE,'assets','1f44d.svg' if a.verdict=='up' else '1f44e.svg')
name_len = len(a.perfume)
name_px = 84 if name_len<=12 else 68 if name_len<=18 else 54 if name_len<=26 else 44
if a.photo:
    middle = f'<div style="position:absolute;left:130px;top:335px;width:820px;height:670px;border-radius:26px;border:4px solid #D8B982;box-shadow:0 30px 50px rgba(0,0,0,.55);overflow:hidden;background:url(file://{os.path.abspath(a.photo)}) center/cover no-repeat"></div>'
    name_top, house_top = 1030, 1128
elif a.cutout:
    im = Image.open(a.cutout); w,h = im.size
    box_w, box_h = 700, 640
    s = min(box_w/w, box_h/h); W,H = int(w*s), int(h*s)
    middle = f'<img src="file://{os.path.abspath(a.cutout)}" style="position:absolute;left:{(1080-W)//2}px;top:{360+(box_h-H)//2}px;width:{W}px;height:{H}px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.55))">'
    name_top, house_top = 1030, 1128
else:
    middle = f'<div style="position:absolute;top:420px;width:100%;font-size:{name_px+60}px;font-weight:800;line-height:1.05;padding:0 70px;box-sizing:border-box">{e(a.perfume)}</div><div style="position:absolute;top:760px;width:100%;font-size:44px;letter-spacing:10px;color:#D8B982">{e(a.house.upper())}</div>'
    name_top = house_top = -500
page = f'''<html><body style="margin:0;width:1080px;height:1350px;background:radial-gradient(circle at 50% 45%,#1a1ab0 0%,#101080 45%,#0A0A5A 100%);font-family:Poppins,Arial,sans-serif;color:#fff;text-align:center;position:relative;overflow:hidden">
<div style="position:absolute;top:56px;width:100%;letter-spacing:12px;font-size:26px;color:#D8B982">HYDEXX PERFUMES</div>
<div style="position:absolute;top:100px;width:100%;font-size:96px;font-weight:800">{e(a.day.upper())}</div>
<div style="position:absolute;top:218px;width:100%;font-size:60px;font-weight:800;color:#D8B982">{e(a.date.upper())}</div>
{middle}
<div style="position:absolute;top:{name_top}px;width:100%;font-size:{name_px}px;font-weight:800;padding:0 60px;box-sizing:border-box;line-height:1.1">{e(a.perfume)}</div>
<div style="position:absolute;top:{house_top}px;width:100%;font-size:32px;letter-spacing:8px;color:#D8B982">{e(a.house.upper())}</div>
<div style="position:absolute;top:1205px;width:100%;font-size:34px">HIGH {e(a.hi)}° &bull; LOW {e(a.lo)}°F</div>
<div style="position:absolute;top:1255px;width:100%;font-size:22px;letter-spacing:4px;opacity:.8">LITTLE ELM, TX{' &bull; ' + e(a.note) if a.note else ''}</div>
<img src="file://{thumb}" style="position:absolute;right:56px;top:1130px;width:130px;height:130px">
<img src="file://{os.path.join(HERE,'assets','logo-badge.png')}" style="position:absolute;right:52px;top:30px;width:128px;height:128px">
</body></html>'''
tmp = a.out + '.html'
open(tmp,'w').write(page)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1350})
    pg.goto('file://'+os.path.abspath(tmp)); pg.wait_for_timeout(400)
    pg.screenshot(path=a.out); b.close()
os.remove(tmp)
