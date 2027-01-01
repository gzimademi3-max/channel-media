"""Ein Rechner von vielen: holt sich laufend das naechste freie Paket Bilder, bis nichts mehr da ist. So warten die schnellen nicht auf die langsamen.
Freie Pakete stehen als Marken refs/drei/<LAUF>/<Paket> auf GitHub. Wer die Marke zuerst setzt, rechnet das Paket (git laesst nur einen gewinnen).
  arbeiter.py holen ORDNER    Umgebung: FOLGEN="formen:2 zahlen:1" LAUF=.. NR=.. GR=720x1280 SA=10
  arbeiter.py rest ORDNER     rechnet am Schluss nach, was fehlt (falls ein Rechner ausgefallen ist)"""
import importlib,os,random,subprocess,sys,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
V=os.environ['FOLGEN'].split(); SA=int(os.environ['SA']); GR=tuple(map(int,os.environ['GR'].split('x'))); was,ORD=sys.argv[1:3]
def modul(v):
    s,n=v.split(':'); os.environ['FOLGE']=n; sys.modules.pop(s,None); return importlib.import_module(s)
def pakete():
    o=[]
    for v in V:
        m=modul(v); L=list(getattr(m,'LISTE',range(m.F))); g=len(L)*3//4; T=[L[i:min(i+6,g)] for i in range(0,g,6)]+[L[i:i+3] for i in range(g,len(L),3)]   # vorne grosse, hinten kleine Pakete
        o+=[(v,k,t) for k,t in enumerate(T)]
    return o
name=lambda v,k: f"refs/drei/{os.environ['LAUF']}/{v.replace(':','-')}-{k}"
def git(*a): return subprocess.run(['git',*a],capture_output=True,text=True)
offen=[None,None]
def rechnen(v,bilder):
    import bpy
    if offen[0]!=v: m=modul(v); s,b=m.bauen(SA,*GR)[:2]; offen[:]=[v,(s,b)]
    s,b=offen[1]; d=f"{ORD}/{v.replace(':','-')}"; os.makedirs(d,exist_ok=True)
    for f in bilder:
        t=time.time(); s.frame_set(f); b(f); s.render.filepath=f'{d}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('BILD',v,f,round(time.time()-t,1),flush=True)
P=pakete()
if was=='rest':
    for v,k,t in P:
        fehlt=[f for f in t if not os.path.exists(f"{ORD}/{v.replace(':','-')}/{f:04d}.jpg")]
        if fehlt: print('FEHLTE',v,fehlt,flush=True); rechnen(v,fehlt)
    sys.exit()
nr=int(os.environ['NR']); mein=V[nr%len(V)]; b=subprocess.run(['git','hash-object','-w','--stdin'],input=f'{nr} {random.random()}',capture_output=True,text=True,check=True).stdout.strip(); fehler=0; n=0
while True:
    r=git('ls-remote','origin',f"refs/drei/{os.environ['LAUF']}/*")
    if r.returncode:
        fehler+=1; time.sleep(5)
        if fehler>10: sys.exit('GitHub antwortet nicht')
        continue
    weg={z.split('\t')[1] for z in r.stdout.splitlines() if '\t' in z}; frei=[p for p in P if name(p[0],p[1]) not in weg]
    if not frei: break
    jetzt=offen[0] or mein; z=[p for p in frei if p[0]==jetzt] or frei; v,k,t=random.choice(z[:max(1,len(V)*3)] if n else z[nr//len(V)%len(z):][:1]); x=name(v,k)
    if git('push','-q',f'--force-with-lease={x}:','origin',f'{b}:{x}').returncode: fehler+=1; time.sleep(random.random()); sys.exit('zu viele Fehler beim Abholen') if fehler>60 else None; continue
    rechnen(v,t); n+=len(t)
print('FERTIG',n,'Bilder, verpasste Versuche',fehler)
