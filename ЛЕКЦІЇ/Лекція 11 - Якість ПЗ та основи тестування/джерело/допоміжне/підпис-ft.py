# Напис у ft.svg зроблено кривими, тому українську назву вписуємо в готовий PNG
import sys
from PIL import Image, ImageDraw, ImageFont
p=sys.argv[1]; i=Image.open(p).convert('RGB'); d=ImageDraw.Draw(i); k=i.width/604
d.rectangle([158*k,12*k,400*k,50*k],fill='white'); d.text((278*k,31*k),'Відмова системи',font=ImageFont.truetype('arialbd.ttf',int(27*k)),fill='black',anchor='mm'); i.save(p)
