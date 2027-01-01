// Kristall: Faust prallt ab, Werfer sprengt ihn. Nah und von vorne
{const X=8,Z=-102;window.__F={farbe:3,bein:'rollen',erst:'faust',zweit:'werfer',start:[X,Z+2.1],ziel:[X,Z],baum:(x,z)=>Math.hypot(x-X,z-Z-2)<16,
vor(g){for(const s of g.schr){s.ok=true;s.m.visible=false;}for(const r of g.ringe)r.visible=false;g.G.q.s=15;g.G.q.st=1;g.G.q.n=0;for(const k of g.KRI)k.ok=false;g.welt();g.KRI.forEach((k,i)=>{if(i!==1)k.m.scale.setScalar(.001);else{k.m.scale.set(1.1,1.55,1.1);k.y=g.H(X,Z)+1.45;}});for(const n in g.NPC){const q=g.NPC[n];if(Math.hypot(q.x-X,q.z-Z)<12)(q.g||q.m).visible=false;}g.Z.forEach(z=>{z.ok=true;z.m.visible=false;});},
steuer(h,t){const{P,g}=h,k=g.KRI[1];h.halt();P.dir=Math.PI;
 if(h.ph===0){h.n=h.n||0;if(h.n<2&&t>=h.n*.5){g.E.akt=true;h.n++;}if(t>.95){h.mark('fail');h.zu(3);}}
 else if(h.ph===3){if(t>.4){g.wechsel('werfer');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){if(t<.4)h.geh(X,Z+2.9);else if(t>.6){P.dir=Math.PI;g.E.akt=true;h.zu(5);}}
 else if(h.ph===5){if(k.ok){h.mark('hit');h.zu(6);}else if(t>.7){g.E.akt=true;h.zu(5);}}
 else if(h.ph===6){if(t>.4&&!h.j){h.hupf();h.j=1;}if(t>.85){h.mark('ende');h.zu(7);}}},
cam(h,L){const p=h.P,b=h.b??(h.b=h.g.H(X,Z));if(h.ph>=6&&__t-h.t0>.25||h.ph===7){const u=(p.y-b)*.75;return[[p.x+1.15,b+1.75+u*.5,p.z-4.1],[p.x-.05,b+1.45+u,p.z]];}const m=(p.z+Z)/2;return[[X+3.5,b+2.2,m-3.5],[X-.1,b+1.2,m+.1]];}};}
