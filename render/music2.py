"""Original instrumental v2 (more bass, harder pump, uplifting lead) for Hydexx reels (synthesized; no samples, no third-party material). 118 BPM, A minor, ~32 s."""
import numpy as np, wave, sys
SR=44100; BPM=118; beat=60/BPM; bars=16; T=bars*4*beat
n=int(T*SR); t=np.arange(n)/SR
rng=np.random.default_rng(7)
def hz(m): return 440*2**((m-69)/12)
def env(length,a=.005,d=.2,s=0.0):
    x=np.arange(length)/SR; e=np.where(x<a,x/a,np.exp(-(x-a)/d)); return np.maximum(e,s)
mix=np.zeros(n); side=np.ones(n)
def add(buf,start,sig,g=1.0):
    i=int(start*SR); j=min(i+len(sig),len(buf)); 
    if i<len(buf): buf[i:j]+=sig[:j-i]*g
kick=np.zeros(n); hat=np.zeros(n); bass=np.zeros(n); pad=np.zeros(n); arp=np.zeros(n); clap=np.zeros(n)
# kick
L=int(.35*SR); x=np.arange(L)/SR; k=np.sin(2*np.pi*(45*x+ 90*(1-np.exp(-x*35))/35*1.0))*np.exp(-x*9)
k=np.sin(2*np.pi*np.cumsum(46+130*np.exp(-x*26))/SR)*np.exp(-x*6.5)*1.25
for b in range(bars*4): add(kick,b*beat,k)
# sidechain envelope
sc=np.ones(n)
for b in range(bars*4):
    i=int(b*beat*SR); m=int(beat*SR*.8); j=min(i+m,n); r=np.linspace(0,1,j-i)**1.5; sc[i:j]=np.minimum(sc[i:j],.06+.94*r)
# hats (offbeat open + 16th closed)
for b in range(bars*4):
    for s16,(g,dec) in {2:(1.0,.07)}.items():
        h=rng.standard_normal(int(.12*SR)); h=np.diff(h,prepend=0); add(hat,b*beat+s16*beat/4,h*env(len(h),.001,dec),.35)
    for s16 in (1,3):
        h=rng.standard_normal(int(.05*SR)); h=np.diff(h,prepend=0); add(hat,b*beat+s16*beat/4,h*env(len(h),.001,.015),.12)
# clap on 2 and 4
for b in range(1,bars*4,2):
    c=rng.standard_normal(int(.18*SR)); c=np.convolve(c,np.ones(6)/6,'same'); add(clap,b*beat,c*env(len(c),.002,.06),.5)
# progression Am - F - C - G (one chord per bar)
prog=[(57,[69,72,76]),(53,[65,69,72]),(48,[67,72,76]),(55,[67,71,74])]
for bar in range(bars):
    root,ch=prog[bar%4]
    # bass: offbeat 8ths
    for e in range(8):
        if e%2==1 or e==0:
            st=bar*4*beat+e*beat/2; L=int(beat/2*SR*.9); x=np.arange(L)/SR
            f=hz(root-12); sig=np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)+.2*np.sin(6*np.pi*f*x); add(bass,st,sig*env(L,.004,.5),1.0)
    # sub: continuous low sine per bar, pumped by sidechain
    L=int(4*beat*SR); x=np.arange(L)/SR; sub=np.sin(2*np.pi*hz(root-24)*x)*np.minimum(x/.05,1)*np.minimum((4*beat-x)/.05,1); add(bass,bar*4*beat,sub,.75)
    # pad: detuned saws, soft
    L=int(4*beat*SR); x=np.arange(L)/SR; p=np.zeros(L)
    for m in ch:
        for dt in (-.07,0,.07):
            f=hz(m)*2**(dt/12); p+=2*((x*f)%1)-1
    p=np.convolve(p,np.ones(40)/40,'same'); p*=np.minimum(x/.6,1)*np.minimum((4*beat-x)/.6,1); add(pad,bar*4*beat,p,.05)
    # arp: 16ths, pluck
    notes=ch+[ch[1]+12]
    for s in range(16):
        if s%4==3 and bar%2==0: continue
        m=notes[[0,1,2,3,2,1,2,3][s%8]]+ (12 if bar>=8 and s%8>=4 else 0); L=int(.2*SR); x=np.arange(L)/SR
        f=hz(m+12); sig=(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)+.2*np.sin(6*np.pi*f*x))*env(L,.002,.09)
        add(arp,bar*4*beat+s*beat/4,sig,.12)
lead=np.zeros(n)
for bar in range(bars):
    if not (8<=bar<12 or bar>=14): continue
    root,ch=prog[bar%4]; top=[ch[2],ch[2]+2 if bar%4!=0 else ch[2]+3,ch[2]+4 if bar%4 in (1,2) else ch[2]+3,ch[2]+7]
    for q in range(4):
        m=top[q]+12; st=bar*4*beat+q*beat; L=int(beat*.95*SR); x=np.arange(L)/SR; f=hz(m)
        sig=(2*((x*f)%1)-1)*.5+np.sin(2*np.pi*f*x); sig=np.convolve(sig,np.ones(8)/8,'same'); add(lead,st,sig*env(L,.01,.5),.11)
# riser into bar 14
rl=int(2*4*beat*SR); rx=np.arange(rl)/SR; ris=np.diff(rng.standard_normal(rl),prepend=0)*np.linspace(0,1,rl)**2; ris=np.convolve(ris,np.ones(3)/3,'same')
rise=np.zeros(n); add(rise,12*4*beat,ris*.22)
# simple delay on arp
d=int(beat*.75*SR); arpd=arp.copy(); arpd[d:]+=arp[:-d]*.4; arpd[2*d:]+=arp[:-2*d]*.18
# arrangement: intro (bars0-1: pad+arp), drums from bar 2, breakdown bar 12-13 w/o kick, full finish
bar_i=lambda b:int(b*4*beat*SR)
def gate(sig,b0,b1,g=1.0):
    m=np.zeros(n); m[bar_i(b0):bar_i(b1)]=g; return sig*m
kick_g=gate(kick,2,12)+gate(kick,14,16)
hat_g=gate(hat,2,16)
clap_g=gate(clap,4,12)+gate(clap,14,16)
bass_g=(gate(bass,0,12)+gate(bass,14,16))
mix=kick_g*1.0+hat_g+clap_g+bass_g*1.0*sc+pad*sc*.9+arpd*(sc*.6+.4)+lead*(sc*.5+.5)+rise*.0+rise
# fades and master
fade=int(1.0*SR); mix[:int(.3*SR)]*=np.linspace(0,1,int(.3*SR)); mix[-fade:]*=np.linspace(1,0,fade)
mix=np.tanh(mix*0.75); mix/=np.abs(mix).max()/.89
out=(mix*32767).astype(np.int16)
with wave.open(sys.argv[1],'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('seconds',round(T,1))
