"""Малює текстовий звіт Newman як вікно консолі. Аргументи: звіт.txt, рисунок.png."""
import sys
from PIL import Image, ImageDraw, ImageFont
L=[l.rstrip() for l in open(sys.argv[1],encoding='utf-8')]
L=L[next(i for i,l in enumerate(L) if l=='newman')+2:]
a=L[:22]; b=['  …']+L[next(i for i,l in enumerate(L) if '┌' in l):next(i for i,l in enumerate(L) if 'assertions' in l)+3]
f=ImageFont.truetype('consola.ttf',24); H=31; T=a+b
im=Image.new('RGB',(1230,H*len(T)+40),'#fbfbfb'); d=ImageDraw.Draw(im)
for i,l in enumerate(T):
    col='#1f7a3d' if '√' in l else '#1b4f8a' if l.startswith('→') else '#222'
    d.text((24,20+i*H),l,font=f,fill=col)
d.rectangle((0,0,im.width-1,im.height-1),outline='#999',width=2); im.save(sys.argv[2])
