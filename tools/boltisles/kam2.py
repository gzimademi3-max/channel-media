import base64,json,sys
from playwright.sync_api import sync_playwright
A=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking']
K=json.loads(sys.argv[2]) if len(sys.argv)>2 else [None]
import cv2,numpy as np;R=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=A)
    for k in K:
        p=b.new_page(viewport={'width':270,'height':480});p.on('pageerror',lambda e:print('ERR',e));p.goto('file:///home/claude/insel/short/film.html#direkt');p.wait_for_timeout(1000);p.evaluate(f'()=>{{window.__K={json.dumps(k)}||undefined}}');p.evaluate(open('folge_'+sys.argv[1]+'.js').read());p.evaluate(open('kern.js').read())
        p.evaluate("()=>{const g=__i,o=g.ren.render;g.ren.render=()=>{};for(let i=0;i<60;i++)g.bild(1/30);g.ren.render=o;__h.neu=1;window.__aus=z=>{g.ren.setRenderTarget(null);__schritt();__schritt();if(!z){const o=g.ren.render;g.ren.render=()=>{};g.bild(1/30);g.ren.render=o;return null;}g.bild(1/30);return document.querySelector('#c').toDataURL('image/jpeg',.9)}}")
        z=[]
        for i in range(150):
            d=p.evaluate("z=>__aus(z)",i in(0,5,14,24,34,44,54,62,70,78,86,96,106,118))
            if d: z.append(cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),'u1'),1))
        R.append(np.vstack([np.hstack(z[:7]),np.hstack(z[7:14])]));print(k,p.evaluate("()=>__log"));p.close()
cv2.imwrite('kam_'+sys.argv[1]+'.png',np.vstack(R))
