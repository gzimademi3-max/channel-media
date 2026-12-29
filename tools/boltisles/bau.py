s=open('../spiel_en.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b,n)
r("let ac=null,ton=true","let ac={},ton=true")
r("v=.12,w=0)=>{if(!ac||!ton)return;","v=.12,w=0)=>{if(window.__ton)window.__ton.push(['p',window.__t||0,f,f2,d,ty,v,w]);return;")
r("const rausch=(d,v=.1,f=900,w=0)=>{if(!ac||!ton)return;","const rausch=(d,v=.1,f=900,w=0)=>{if(window.__ton)window.__ton.push(['r',window.__t||0,d,v,f,w]);return;")
r("const tonAn=()=>{","const tonAn=()=>{return;")
r("sun.target.position.set(p.x,p.y,p.z)","if(window.__cam)window.__cam(cam,p,T);pfeil.visible=false;sun.target.position.set(p.x,p.y,p.z)")
r("window.__i={","window.__i={bild,baeumeA,laubA,cam,T,fig,leib,A:()=>A,funken,groesse,kisten,ren2:()=>zeichne(),bodenH,")
r('const K2=false','const K2=true')
r('window.__i={','window.__i={schr,PS,baeume2,laub2,')
i=s.rindex("requestAnimationFrame(lauf);"); s=s[:i]+s[i+len("requestAnimationFrame(lauf);"):]
open('../film.js','w').write(s)
