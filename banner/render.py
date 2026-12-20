# Screenshot layout.html at 1600x404 to layout.png, then: python3 render.py . anim 72
import json,math,sys
from PIL import Image,ImageFilter,ImageDraw
W=sys.argv[1]; FPS=12; STAGE=2.5; FRAMES=int(STAGE*4*FPS)
base=Image.open(W+"/layout.png").convert("RGB").resize((1600,404)); meta=json.load(open(W+"/sprites/meta.json"))
C=dict(alkali="#ffc36a",transition="#a8dcff",carbon="#eaf0f5")
pos=dict(K=0,Al=1,Li=2,N=3)
order=list(pos)
rgb=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
spr={}
for s in order:
    L=[]
    for k in range(4):
        im=Image.open(f"{W}/sprites/{s}-{k}.png").convert("RGBA")
        f=min(212/im.width,190/im.height)*(0.80+0.0667*k); f=min(f,1.35)
        L.append(im.resize((round(im.width*f),round(im.height*f)),Image.LANCZOS))
    spr[s]=L
def tint(im,col,a):
    o=Image.new("RGBA",im.size,col+(255,)); o.putalpha(im.getchannel("A")); r=Image.blend(im,o,a); r.putalpha(im.getchannel("A")); return r
def fade(im,a):
    r=im.copy(); r.putalpha(im.getchannel("A").point(lambda v:int(v*a))); return r
def scaled(im,sx,sy): return im.resize((max(1,round(im.width*sx)),max(1,round(im.height*sy))),Image.BICUBIC)
shadow=Image.new("RGBA",(188,42),(0,0,0,0)); ImageDraw.Draw(shadow).ellipse((15,10,173,32),fill=(0,0,0,120)); shadow=shadow.filter(ImageFilter.GaussianBlur(4))
def frame(i):
    im=base.copy().convert("RGBA"); T=STAGE*4
    for j,s in enumerate(order):
        cx=48+pos[s]*258+122; foot=50+256
        t=(i/FPS-j*0.11)%T; k=int(t//STAGE); u=t-k*STAGE
        ph=2*math.pi*(i/FPS/2.5)+j*0.9
        q=u-(STAGE-0.6)         # last 0.6s of a stage is the change
        cur=spr[s][k]; flash=0; pop=1
        if q>0:
            if q<0.3: flash=q/0.3
            else: cur=spr[s][(k+1)%4]; flash=1-(q-0.3)/0.3*0.6; pop=1+0.10*math.sin(math.pi*(q-0.3)/0.6)
        elif u<0.25: flash=0.4*(1-u/0.25)
        b=0.014*math.sin(ph); sx,sy=1-b*0.6,1+b
        c=scaled(cur,sx*pop,sy*pop)
        if flash>0: c=tint(c,rgb(C[meta[s]["cls"]]),min(1,flash))
        im.alpha_composite(shadow,(cx-94,foot-25))
        if flash>0.3:
            gl=Image.new("RGBA",(244,244),(0,0,0,0)); g=tint(c,rgb(C[meta[s]["cls"]]),1); g.thumbnail((236,236)); gl.alpha_composite(g,((244-g.width)//2,(244-g.height)//2))
            gl=fade(gl.filter(ImageFilter.GaussianBlur(9)),0.75*flash); im.alpha_composite(gl,(cx-122,foot-c.height//2-122))
        im.alpha_composite(c,(cx-c.width//2,foot-c.height))
    return im
mask=Image.new("L",(3200,808),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,3199,807),28,fill=255); mask=mask.resize((1600,404),Image.LANCZOS)
def out(i):
    f=frame(i); f.putalpha(mask); return f
if sys.argv[2]=="still": out(int(sys.argv[3])).save(W+f"/hero-{sys.argv[3]}.png")
else:
    START=104; fr=[out((i+START)%FRAMES) for i in range(FRAMES)]
    fr[0].save(W+"/../banner.webp",save_all=True,append_images=fr[1:],duration=round(1000/FPS),loop=0,quality=int(sys.argv[3]),method=4,minimize_size=False,kmax=40)
    fr[0].save(W+"/../banner-still.webp",quality=88,method=6)
