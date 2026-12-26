# translate svg text nodes -> html -> png by Edge
import sys,re,subprocess,os,json
from PIL import Image,ImageChops
src,out,mapf,w,h=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
t=open(src,encoding='utf-8').read(); t=t[t.index('<svg'):]; M=json.load(open(mapf,encoding='utf-8'))
for a,b in M['re']: t,n=re.subn(a,b,t,flags=re.S); print(n,a[:50])
H=os.path.abspath(out+'.html'); open(H,'w',encoding='utf-8').write('<meta charset=utf-8><style>body{margin:0;background:#fff}text,tspan{font-family:Arial!important}</style>'+t)
subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--hide-scrollbars','--force-device-scale-factor=2.5',f'--window-size={w},{h}','--screenshot='+os.path.abspath(out),'file:///'+H.replace('\\','/')],timeout=50,capture_output=True)
im=Image.open(out).convert('RGB'); bb=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox(); im.crop((max(bb[0]-10,0),max(bb[1]-10,0),bb[2]+10,bb[3]+10)).save(out); print(im.size,bb); os.remove(H)
