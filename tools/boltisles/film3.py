import sys,base64,os,json,time
from playwright.sync_api import sync_playwright
# film2.py folge breite hoehe schritt ziel [von]
f,W,Hh,st,ziel=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5];os.makedirs(ziel,exist_ok=True)
A=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=A);p=b.new_page(viewport={'width':W,'height':Hh});p.on('console',lambda m:print(m.text)) if 'swiftshader' not in '' else 0;p.on('pageerror',lambda e:print('ERR',e))
    p.goto('file:///home/claude/insel/short/film.html#direkt');p.wait_for_timeout(1200);p.evaluate(open(f'folge_{f}.js').read());p.evaluate(open('kern.js').read())
    p.evaluate("""()=>{const g=__i;window.__aus=z=>{g.ren.setRenderTarget(null);__schritt();__schritt();if(!z){const o=g.ren.render;g.ren.render=()=>{};g.bild(1/30);g.ren.render=o;return null;}g.bild(1/30);return document.querySelector('#c').toDataURL('image/jpeg',.96);}}""")
    p.evaluate('()=>{const g=__i,o=g.ren.render;g.ren.render=()=>{};for(let i=0;i<120;i++)g.bild(1/30);g.ren.render=o;/*vorw*/__h.neu=1;}')
    t=time.time();n=0;ende=None
    for i in range(600):
        d=p.evaluate("z=>__aus(z)",i%st==0)
        if d: open(f'{ziel}/{i:04d}.jpg','wb').write(base64.b64decode(d.split(',')[1]));n+=1
        if ende is None and p.evaluate("()=>'ende' in __log"): ende=i
        elif ende and i>ende+16: break
    r=p.evaluate("()=>({log:__log,ton:__ton,ph:__h.ph,p:[__i.p.x,__i.p.y,__i.p.z]})");r['bilder']=i+1;json.dump(r,open(f'{ziel}/daten.json','w'));print(f,r['log'],i,r['ph'],r['p'],'s/Bild %.2f'%((time.time()-t)/n))
