"""Bilder + Ton (+ Frage am Anfang) zu einem fertigen Short unter 10 MB: FOLGE=2 python3 zusammen.py formen BILDER_ORDNER AUS.mp4"""
import importlib,os,subprocess,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
m=importlib.import_module(sys.argv[1]); d,aus=sys.argv[2:4]; fehlt=[f for f in range(m.F) if not os.path.exists(f'{d}/{f:04d}.jpg')]
if fehlt: sys.exit(f'{len(fehlt)} Bilder fehlen: {fehlt[:10]}')
m.klang(d+'/ton.wav'); t=getattr(m,'SCHRIFT',None); ein=['-framerate','30','-i',d+'/%04d.jpg','-i',d+'/ton.wav']; f='[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.5'
if t: subprocess.run([sys.executable,H+'/schrift.py',t,d+'/schrift.png'],check=True); ein+=['-loop','1','-framerate','30','-i',d+'/schrift.png']; f+="[a];[2]format=rgba,fade=t=out:st=1.45:d=0.2:alpha=1[x];[a][x]overlay=enable='lt(t,1.7)':shortest=1"
subprocess.run(['ffmpeg','-y','-v','error',*ein,'-filter_complex',f+',format=yuv420p[v]','-map','[v]','-map','1:a','-c:v','libx264','-b:v','6500k','-maxrate','9000k','-bufsize','12000k','-preset','slow','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(m.F/30),aus],check=True)
mb=os.path.getsize(aus)/1e6; print(aus,round(mb,1),'MB'); sys.exit(0 if mb<10 else 'zu gross')
