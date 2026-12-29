import base64
from playwright.sync_api import sync_playwright
A=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=A);p=b.new_page(viewport={'width':600,'height':600})
    p.goto('file:///home/claude/insel/short/film.html#direkt');p.wait_for_timeout(1000)
    for t in('werfer','faust','propeller'):
        d=p.evaluate("""t=>{const g=__i,T=g.T;g.G.teile[t]=1;g.anbauen(t);const s=new T.Scene();s.background=new T.Color('#FFF6E3');s.add(new T.HemisphereLight('#ffffff','#d8c8a8',2.2));const l=new T.DirectionalLight('#fff',2.2);l.position.set(-2,4,4);s.add(l);
        const h=new T.Group();if(t==='propeller'){h.add(g.A().prop);h.rotation.y=Math.PI-.45;}else{const a=g.A().arm[1];a.rotation.set(-1.0,0,0);h.add(a);h.rotation.y=.8;}s.add(h);h.updateMatrixWorld(true);const bx=new T.Box3().setFromObject(h),c=bx.getCenter(new T.Vector3()),z=bx.getSize(new T.Vector3());const k=new T.PerspectiveCamera(20,1,.1,50);k.position.set(c.x,c.y+.9,c.z+Math.max(z.x,z.y)*3.5);k.lookAt(c);g.ren.setRenderTarget(null);g.ren.shadowMap.enabled=false;g.ren.render(s,k);return document.querySelector('#c').toDataURL('image/png')}""",t)
        open(t+'.png','wb').write(base64.b64decode(d.split(',')[1]))
