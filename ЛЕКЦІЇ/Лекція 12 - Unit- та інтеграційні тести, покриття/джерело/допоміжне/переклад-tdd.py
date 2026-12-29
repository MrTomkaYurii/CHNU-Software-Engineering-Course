"""Переклад підписів на схемі TDD (Xavier Pigeon, CC BY-SA 4.0)."""
import os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__))
im=Image.open(os.path.join(H,'оригінали','tdd.png')).convert('RGB'); d=ImageDraw.Draw(im)
def F(s,b=False): return ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',s)
def put(box,text,size,color='black',b=False,bg=None):
    x0,y0,x1,y1=box; bg=bg or im.getpixel((x0+1,y0+1)); d.rectangle(box,fill=bg)
    d.multiline_text(((x0+x1)//2,(y0+y1)//2),text,font=F(size,b),fill=color,anchor='mm',align='center',spacing=4)
R='#7a0e14';G='#4c6b00'
put((190,100,710,150),'ТЕСТ КЕРУЄ КОДОМ',38,'#7f7f7f'); put((1300,100,1640,150),'РЕФАКТОРИНГ',38,'#7f7f7f')
put((245,355,385,412),'Написати\nабо виправити\nтест',21); put((242,645,387,732),'Чи падає\nтест?',25)
put((578,502,732,560),'Написати рівно\nстільки коду',21); put((1198,474,1335,588),'Чи всі\nтести\nпроходять?',25,bg=im.getpixel((1210,560)))
put((1505,304,1640,362),'Поліпшити\nкод',25); put((1597,607,1722,660),'Оновити\nтести',22); put((1550,716,1677,770),'Виправити\nзламане',22)
put((120,548,226,600),'Тест\nпройшов',20,R); put((490,341,630,366),'Тест падає',21,R); put((455,746,600,773),'Тест падає',21,G)
put((840,329,1040,356),'Тест пройшов',22,G); put((1385,641,1503,691),'Щось\nвпало',20,R)
put((1266,763,1432,813),'Якість коду\nзадовольняє',20,'#404040'); put((915,818,1005,846),'Повторити',22)
put((280,892,618,985),'мета: виконати домовленість,\nзаписану тестом',24,'white'); put((1315,892,1625,985),'мета: узгодити будову\nз відомими потребами',24,'white')
put((640,1040,1275,1088),'РОЗРОБКА ЧЕРЕЗ ТЕСТУВАННЯ',36,'white',True)
d.polygon([(1272,372),(1398,280),(1415,300),(1290,388)],fill='white')
t=Image.new('RGBA',(170,30),(0,0,0,0)); ImageDraw.Draw(t).text((85,15),'Усі зелені',font=F(21),fill=G,anchor='mm'); t=t.rotate(36,expand=True,resample=Image.BICUBIC); im.paste(t,(1265,270),t)
im.save(os.path.join(H,'..','..','рисунки','web_tdd.png'))
