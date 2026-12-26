import sys,base64,os,json,threading,functools,http.server
from playwright.sync_api import sync_playwright as P
H='/home/claude/otto'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=H));threading.Thread(target=srv.serve_forever,daemon=True).start()
J=json.load(open(sys.argv[1]))
with P() as p:
    b=p.chromium.launch(args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);g=b.new_page(viewport={"width":1080,"height":1920})
    g.on("pageerror",lambda e:print("ERR",e));g.goto(f"http://127.0.0.1:{srv.server_port}/team/scene.html");g.wait_for_function("window.ready",timeout=60000)
    for n,w,o in J:open(f"/tmp/o/f_{n}.png","wb").write(base64.b64decode(g.evaluate("([w,o])=>pose(w,o)",[w,o]).split(",")[1]))
    b.close()
