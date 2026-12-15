"""Hydexx weekly reel. Usage: reel.py --posters p1.png ... p7.png --hook "text" --end "text" --out reel.mp4  (silent: no music, creator adds it in the app)"""
import argparse, os, subprocess, tempfile
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser(); ap.add_argument('--posters',nargs=7,required=True); ap.add_argument('--hook',required=True)
ap.add_argument('--end',required=True); ap.add_argument('--out',required=True); ap.add_argument('--lines',nargs=7,default=None); a=ap.parse_args()
BG="background:radial-gradient(circle at 50% 45%,#1a1ab0 0%,#101080 45%,#0A0A5A 100%)"
def card(path,inner):
    h=f'<html><body style="margin:0;width:1080px;height:1920px;{BG};font-family:Poppins,Arial,sans-serif;color:#fff;text-align:center;position:relative;overflow:hidden">{inner}</body></html>'
    open(path+'.html','w').write(h)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('file://'+path+'.html'); pg.wait_for_timeout(300); pg.screenshot(path=path); b.close()
    os.remove(path+'.html')
tmp=tempfile.mkdtemp()
hook=os.path.join(tmp,'hook.png'); end=os.path.join(tmp,'end.png'); bg=os.path.join(tmp,'bg.png')
card(hook,f'<img src="file://{os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','logo-badge.png')}" style="position:absolute;right:60px;top:50px;width:150px;height:150px"><div style="position:absolute;top:70px;width:100%;letter-spacing:14px;font-size:30px;color:#D8B982">HYDEXX PERFUMES</div><div style="position:absolute;top:640px;width:100%;font-size:96px;font-weight:800;line-height:1.12;padding:0 80px;box-sizing:border-box">{a.hook}</div><div style="position:absolute;top:1500px;width:100%;font-size:34px;letter-spacing:8px;color:#D8B982">THIS WEEK, WORN IN LITTLE ELM</div>')
card(end,f'<img src="file://{os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','logo-badge.png')}" style="position:absolute;left:390px;top:330px;width:300px;height:300px"><div style="position:absolute;top:700px;width:100%;font-size:44px;letter-spacing:14px;color:#D8B982">HYDEXX PERFUMES</div><div style="position:absolute;top:830px;width:100%;font-size:84px;font-weight:800;line-height:1.15;padding:0 80px;box-sizing:border-box">{a.end}</div><div style="position:absolute;top:1500px;width:100%;font-size:32px;letter-spacing:6px;opacity:.85">LITTLE ELM, TX</div>')
card(bg,'')
D_HOOK,D_DAY,D_END,X=2.2,3.0,2.6,0.4
clips=[]
def run(args): subprocess.run(['ffmpeg','-y','-loglevel','error']+args,check=True)
def still(src,out,dur): run(['-loop','1','-t',str(dur),'-i',src,'-vf','scale=1080:1920,fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20',out])
for name,src,dur in [('hook',hook,D_HOOK)]: o=os.path.join(tmp,name+'.mp4'); still(src,o,dur); clips.append((o,dur))
from PIL import Image
import numpy as np
def feather(src,dst,f=110):
    im=Image.open(src).convert('RGBA'); al=np.ones((im.height,im.width)); r=np.linspace(0,1,f)
    al[:f,:]*=r[:,None]; al[-f:,:]*=r[::-1][:,None]; im.putalpha(Image.fromarray((al*255).astype('uint8'))); im.save(dst)
for i,pth in enumerate(a.posters):
    fp=os.path.join(tmp,f'f{i}.png'); feather(pth,fp); pth=fp
    o=os.path.join(tmp,f'd{i}.mp4'); frames=int(D_DAY*30)
    bgi=bg
    if a.lines:
        bgi=os.path.join(tmp,f'bg{i}.png'); card(bgi,f'<div style="position:absolute;top:1672px;width:100%;font-size:54px;font-weight:800;line-height:1.15;padding:0 70px;box-sizing:border-box">{a.lines[i]}</div>')
    run(['-framerate','30','-loop','1','-t',str(D_DAY),'-i',bgi,'-i',pth,'-filter_complex',
     f"[1:v]scale=1620:2025,zoompan=z='1+0.07*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames+2}:s=1080x1350:fps=30[p];[0:v][p]overlay=0:285:format=auto,fps=30,format=yuv420p",
     '-t',str(D_DAY),'-c:v','libx264','-preset','veryfast','-crf','20',o]); clips.append((o,D_DAY))
o=os.path.join(tmp,'end.mp4'); still(end,o,D_END); clips.append((o,D_END))
# xfade chain
inp=[];fc='';off=0;prev='0:v'
for k,(f,d) in enumerate(clips): inp+=['-i',f]
for k in range(1,len(clips)):
    off+=clips[k-1][1]-X; out=f'v{k}'
    fc+=f"[{prev}][{k}:v]xfade=transition=fade:duration={X}:offset={off:.2f}[{out}];"; prev=out
total=sum(d for _,d in clips)-X*(len(clips)-1)
fc=fc.rstrip(';')
run(inp+['-filter_complex',fc,'-map',f'[{prev}]','-t',f'{total:.2f}','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-an','-movflags','+faststart',a.out])
print('seconds',round(total,1))
