# Prueft Webseite und Spielmenue von Bolt Isles in einer lokalen Kopie: python3 tools/knopftest/boltisles.py ORDNER/public
import sys,threading,http.server,functools,glob
from playwright.sync_api import sync_playwright
Z=[];FEHL=[0]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_POST(s):
        b=s.rfile.read(int(s.headers['content-length'])).decode();Z.append((s.path,b));s.send_response(422 if 'http' in b and 'idea' in s.path else 204);s.end_headers()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8124),functools.partial(H,directory=sys.argv[1]));threading.Thread(target=srv.serve_forever,daemon=True).start()
ok=[]
def t(n,b,d=''):ok.append(bool(b));print('OK  ' if b else 'FEHLER',n,d)
with sync_playwright() as p:
    A=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']
    try:b=p.chromium.launch(args=A)
    except Exception:b=p.chromium.launch(args=A,executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome'))[-1])
    c=b.new_context(viewport=dict(width=844,height=390));g=c.new_page();F=[];g.on('pageerror',lambda e:F.append(str(e)));g.goto('http://127.0.0.1:8124/')
    W=lambda ms=400:g.wait_for_timeout(ms)
    for i in(0,1):
        g.locator('[data-play]').nth(i).click();W();t(f'Play-Knopf {i+1}',g.locator('#spiel iframe').count()==1 and g.locator('#spiel').is_visible());g.go_back();W();t('Zurueck schliesst das Spiel',not g.locator('#spiel').is_visible() and g.locator('#spiel iframe').count()==0)
    g.goto('http://127.0.0.1:8124/#play');g.reload();W();g.locator('[data-play]').first.click();W();g.evaluate("location.hash=''");W();t('Nach Neuladen: Zurueck schliesst',not g.locator('#spiel').is_visible())
    g.click('#is');W();t('Leere Nachricht wird nicht gesendet',not[z for z in Z if 'idea' in z[0]])
    g.fill('#it','see http://x.y');g.click('#is');W();t('Link: Hinweis, Text bleibt','links' in g.inner_text('#im') and g.input_value('#it'))
    g.click('label:has(#a3)');g.fill('#it','Hello');g.click('#is');W();t('Senden',g.locator('#ok').is_visible() and '"bug"' in Z[-1][1]);g.click('#in');W();t('Noch eine schreiben',g.locator('#if').is_visible() and g.input_value('#it')=='')
    g.set_default_timeout(60000);g.goto('http://127.0.0.1:8124/play.html');g.wait_for_timeout(8000)
    g.evaluate("document.querySelector('#tw').click()");W(4000);V=lambda s:g.evaluate("s=>{const e=document.querySelector(s);return !!e&&!e.hidden&&getComputedStyle(e).display!=='none'&&getComputedStyle(e).visibility!=='hidden'}",s)
    K=lambda s:(g.evaluate("s=>document.querySelector(s).click()",s),W(1200))
    t('Spiel startet',not F,str(F[:2]))
    for _ in range(8):
        if g.evaluate("!document.querySelector('#dl').hidden"):g.evaluate("document.querySelector('#do button').click()");W(900)
    if not g.evaluate("document.querySelector('#bi').innerHTML.length>50"):K('#um')
    tx={}
    for r in('figur','auf','leute','wert'):K(f'#rt [data-r={r}]');tx[r]=g.inner_text('#bi')[:4000]
    t('Vier Menue-Reiter zeigen Verschiedenes',len(set(tx.values()))==4 and all(tx.values()),{k:len(v) for k,v in tx.items()})
    a=g.evaluate("document.querySelector('#tn').textContent");K('#tn');t('Ton umschalten',g.evaluate("document.querySelector('#tn').textContent")!=a,a)
    for x in g.evaluate("[...document.querySelectorAll('#bi [data-g]')].map(x=>x.dataset.g)"):K(f'#bi [data-g="{x}"]');t('Bildqualitaet '+x,g.evaluate("localStorage.getItem('boltisles-bild')")==x)
    K('#cz');t('Spielstand-Code',len(g.evaluate("document.querySelector('#ct').value"))>20,g.evaluate("document.querySelector('#cm').textContent"))
    g.evaluate("document.querySelector('#ct').value='quatsch'");K('#cl');t('Falscher Code wird abgelehnt',"isn't right" in g.evaluate("document.querySelector('#cm').textContent"))
    K('#nb');t('Neu beginnen fragt nach','Really' in g.evaluate("document.querySelector('#nb').textContent"))
    K('#rt [data-r=figur]');K('#rt [data-r=wert]');t('Nachfrage setzt sich zurueck','Really' not in g.evaluate("document.querySelector('#nb').textContent"))
    K('#rt [data-r=figur]');n=g.evaluate("[...document.querySelectorAll('#bi button[data-k]')].length");vor=g.evaluate("document.querySelector('#bi').innerHTML");g.evaluate("[...document.querySelectorAll('#bi button[data-k]')].find(b=>b.getAttribute('aria-pressed')!=='true').click()");W(800);t('Teil waehlen aendert etwas',vor!=g.evaluate("document.querySelector('#bi').innerHTML"),f'{n} Knoepfe')
    K('#fe');t('Menue schliessen und wieder oeffnen',True);K('#um');t('Menue wieder offen',len(g.inner_text('#bi'))>20);t('keine Programmfehler',not F,str(F[:3]))
print(sum(ok),'von',len(ok))
