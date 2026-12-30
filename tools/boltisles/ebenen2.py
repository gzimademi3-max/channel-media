from playwright.sync_api import sync_playwright
import base64
f=lambda n:base64.b64encode(open(n,'rb').read()).decode();N=dict(werfer='Launcher',faust='Fist',propeller='Propeller',rollen='Wheels',saug='Suction',hammer='Hammer',antenne='Antenna',magnet='Magnet',haken='Hook',duesen='Jets')
c=lambda t,cl:f'<div class="c {cl}" id="{t}{cl}"><img src="data:image/png;base64,{f(t+".png")}"><b>{N[t]}</b></div>'
h=f'''<style>@font-face{{font-family:L;src:url(data:font/woff2;base64,{f("../site/lilita.woff2")})}}body{{margin:0;background:transparent;font-family:L}}
.t{{display:inline-block;padding:14px;font-size:80px;color:#fff;-webkit-text-stroke:16px #1B323C;paint-order:stroke fill;white-space:nowrap}}
.c{{width:236px;height:262px;margin:20px;border-radius:40px;background:#FFF6E3;border:10px solid #1B323C;text-align:center;overflow:hidden;box-sizing:border-box}}
.c img{{width:200px;height:200px;margin:-8px 0 -20px}}.c b{{font-weight:400;font-size:44px;color:#1B323C;display:block}}
.an{{border-color:#FFC93C;box-shadow:0 0 0 8px #1B323C}}.off{{filter:saturate(.3) brightness(.8)}}#x{{width:200px;height:200px;display:block}}
#l,#u,#g{{display:inline-block;padding:16px;font-size:128px;line-height:1;color:#FFC93C;-webkit-text-stroke:24px #1B323C;paint-order:stroke fill;white-space:nowrap}}#g{{color:#fff;font-size:100px}}#u{{font-size:66px;-webkit-text-stroke:15px #1B323C}}</style>
<div class=t id=q_kisten>Which arm breaks the boxes?</div><br><div class=t id=q_wasser>Which arm crosses the water?</div><br><div class=t id=q_turm>Which legs climb the tower?</div><br><div class=t id=q_kaefer>Which arm cracks the armor?</div><br><div class=t id=q_haken>Which arm gets the gear?</div><br><div class=t id=q_duesen>Which legs reach the airship?</div><br><div class=t id=q_magnet>Which head grabs the bolts?</div><br>'''+''.join('<div style="display:flex">'+c(t,'')+c(t,'an')+c(t,'off')+'</div>' for t in N)+'''
<svg id=x viewBox="0 0 100 100"><path d="M20 20L80 80M80 20L20 80" stroke="#1B323C" stroke-width="30" stroke-linecap="round"/><path d="M20 20L80 80M80 20L20 80" stroke="#E8402F" stroke-width="18" stroke-linecap="round"/></svg><div id=g>Play free:</div><br><div id=l>boltisles.com</div><br><div id=u>boltisles.com</div><br><div id=n style="display:inline-block;padding:12px;font-size:54px;color:#fff;-webkit-text-stroke:13px #1B323C;paint-order:stroke fill;white-space:nowrap">New world: coming soon!</div><br><div id=k style="display:inline-block;padding:12px;font-size:64px;color:#8FE3C2;-webkit-text-stroke:15px #1B323C;paint-order:stroke fill;white-space:nowrap">Comment the next part!</div>'''
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);p=b.new_page(viewport={'width':1300,'height':5200});p.set_content(h);p.wait_for_timeout(500)
    for i in ['q_kisten','q_wasser','q_turm','q_kaefer','q_magnet','q_haken','q_duesen','x','g','l','u','n','k']+[t+k for t in N for k in('','an','off')]:
        r=p.evaluate("i=>{const r=document.getElementById(i).getBoundingClientRect();return[r.x,r.y,r.width,r.height]}",i);m=12 if i.startswith(tuple(N)) else 0
        p.screenshot(path=f'e_{i}.png',omit_background=True,clip=dict(x=r[0]-m,y=r[1]-m,width=r[2]+2*m,height=r[3]+2*m));print(i,[round(v) for v in r[2:]])
