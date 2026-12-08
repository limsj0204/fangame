# sheet.png → anims.gif(동작 10종 반복), sheet_preview.png
import json
from PIL import Image, ImageDraw
sh=Image.open('sheet.png'); meta=json.load(open('sheet.json')); CW,CH=meta['cell']
names=list(meta['anims'])[:11]
k=3; cols=6; pad=6; cw,ch=CW*k,CH*k+16; frames=[]
for t in range(60):
    c=Image.new('RGB',(cols*(cw+pad)+pad,2*(ch+pad)+pad),(205,228,232)); d=ImageDraw.Draw(c)
    for i,n in enumerate(names):
        a=meta['anims'][n]; L=a['frames']; per=24/a['fps']
        f=int(t/per)%L
        if n in('attack1','attack2','throw','slam','land'): f=min(L-1,int(t/per))
        cell=sh.crop((f*CW,a['row']*CH,f*CW+CW,a['row']*CH+CH)).resize((cw,CH*k),0)
        x=pad+(i%cols)*(cw+pad); y=pad+(i//cols)*(ch+pad)
        c.paste(cell,(x,y+16),cell); d.text((x+4,y+2),n,fill=(30,43,49))
    frames.append(c)
frames[0].save('anims.gif',save_all=True,append_images=frames[1:],duration=42,loop=0)
bg=Image.new('RGB',sh.size,(205,228,232)); bg.paste(sh,(0,0),sh); d=ImageDraw.Draw(bg)
for x in range(0,sh.width,CW): d.line([x,0,x,sh.height],fill=(175,195,200))
for y in range(0,sh.height,CH): d.line([0,y,sh.width,y],fill=(175,195,200))
bg.resize((sh.width*2,sh.height*2),0).save('sheet_preview.png')
