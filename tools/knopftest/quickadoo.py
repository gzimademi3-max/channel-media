# Prueft jeden Knopf von Quickadoo in einer lokalen Kopie, nichts geht an die echte Seite: python3 tools/knopftest/quickadoo.py ORDNER/public
import sys,json,threading,http.server,functools
from playwright.sync_api import sync_playwright
PUB=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_POST(s):Z.append(s.rfile.read(int(s.headers['content-length'])).decode());s.send_response(204);s.end_headers()
Z=[];srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(H,directory=PUB));threading.Thread(target=srv.serve_forever,daemon=True).start()
ok=[];
def t(n,b,d=''):ok.append(b);print('OK  ' if b else 'FEHLER',n,d)
with sync_playwright() as p:
    import glob
    try:b=p.chromium.launch()
    except Exception:b=p.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome'))[-1])
    c=b.new_context(viewport=dict(width=390,height=844));c.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8123');g=c.new_page();F=[];g.on('pageerror',lambda e:F.append(str(e)))
    U='http://127.0.0.1:8123/';g.goto(U);sicht=lambda s:(g.wait_for_timeout(250),g.locator(s).is_visible())[1];txt=lambda s:g.locator(s).inner_text()
    def loes(prak=False):
        for _ in range(3):
            g.wait_for_selector('.stage.in .tile');i=g.evaluate("""()=>{const a=[...document.querySelectorAll('#stage .tile')].map(x=>x.innerHTML);return a.findIndex(x=>a.filter(y=>y===x).length===1)}""")
            g.locator('#stage .tile').nth(i).click();g.wait_for_timeout(1650)
    i=g.evaluate("()=>{const a=[...document.querySelectorAll('#demoGrid .tile')].map(x=>x.innerHTML);return a.findIndex(x=>a.filter(y=>y===x).length===1)}");g.locator('#demoGrid .tile').nth((i+1)%16).click();t('Aufwaermspiel: falsch',txt('#demoSay')=='Not that one');g.locator('#demoGrid .tile').nth(i).click();t('Aufwaermspiel: richtig','Quick' in txt('#demoSay'))
    g.click('#cta');t('Play today',sicht('#play') and sicht('#go'));g.click('#go');t('Start the clock',g.locator('#stage .tile').count()==30)
    g.click('.logo');g.wait_for_timeout(250);t('Logo: zurueck',sicht('#home'));t('Knopf sagt Continue','Continue' in txt('#cta'));g.click('#cta');g.wait_for_timeout(200);t('Continue: laeuft weiter',g.locator('#stage .tile').count()==30)
    loes();t('Ergebnis erscheint',sicht('#share'));pt=txt('.score');g.click('#share');g.wait_for_timeout(200);t('Share kopiert',txt('#share')=='Copied' and 'Quickadoo' in g.evaluate('navigator.clipboard.readText()'));
    g.click('#again');t('Uebung startet',txt('#label')=='Practice')
    g.click('footer a[href="#play"]');g.wait_for_timeout(300);t("Fusszeile «Today's puzzle» waehrend der Uebung",sicht('#share') or 'Puzzle' in txt('#label'),'| zeigt: '+txt('#label'))
    if txt('#label')!='Practice':g.click('#again')
    loes();t('Uebung: Ergebnis',sicht('#again') and not g.locator('#share').count());w=txt('#wallet');g.click('#again');t('Another round',txt('#label')=='Practice');t('Uebung aendert Punkte nicht',txt('#wallet')==w)
    g.click('footer a[href="#home"]');t('See result','result' in txt('#cta'));g.click('#cta');g.wait_for_selector('.score');t('Ergebnis bleibt gleich',txt('.score')==pt)
    g.click('footer a[href="#privacy"]');t('Privacy',sicht('#privacy'));g.click('#nocount');t('Nicht mitzaehlen',txt('#nocount').startswith('Not counted'));n=len(Z);g.click('footer a[href="#play"]');g.click('#again');g.wait_for_timeout(200);t('danach wird nichts gezaehlt',len(Z)==n);g.click('footer a[href="#privacy"]');g.click('#nocount');t('Wieder mitzaehlen',txt('#nocount').startswith('Don'))
    g.click('#wipe');t('Loeschen fragt nach','again' in txt('#wipe') and g.evaluate("!!localStorage['quickadoo.v1']"));g.click('#wipe');t('Loeschen loescht',txt('#wipe')=='Deleted' and not g.evaluate("localStorage['quickadoo.v1']||''") and txt('#wallet')=='');g.click('footer a[href="#play"]');t('danach von vorn',sicht('#go'))
    t('keine Programmfehler',not F,str(F));t('Links vollstaendig',all(x.startswith(('http','#','mailto')) for x in g.eval_on_selector_all('a','a=>a.map(x=>x.getAttribute("href"))')))
print(sum(ok),'von',len(ok),'| gezaehlt',Z)
