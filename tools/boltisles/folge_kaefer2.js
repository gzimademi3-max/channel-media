// Neuer Anfang: erster Schlag im ersten Bild, Kamera nah und von vorne
{window.g_H=h=>h.gy??(h.gy=h.g.H(.4,-80.5));
window.__F={farbe:1,bein:'saug',erst:'faust',zweit:'hammer',stufe:{hammer:3},start:[.2,-80.25],ziel:[.2,-82.2],baum:(x,z)=>z<-74&&z>-92&&Math.abs(x)<9||Math.abs(x)<3.5&&z>-80&&z<-66,
vor(g){for(const s of g.schr)if(s.m.position.z<-60&&s.m.position.z>-92){s.ok=true;s.m.visible=false;}for(const r of g.ringe)r.visible=false;const e=g.GE.find(q=>q.panzer);g.KF=e;Object.assign(e,{x:.2,z:-82.2,hx:.2,hz:-82.2,tot:0,hp:e.max,st:'ruh',zt:99});e.g.visible=true;for(const z of g.Z)if(z.m.position.z<-60){z.ok=true;z.m.visible=false;}},
steuer(h,t){const{P,g}=h,e=g.KF;if(e.tot<=0){e.st='ruh';e.zt=9;}P.dir=Math.atan2(e.x-P.x,e.z-P.z);h.halt();
 if(h.ph===0){h.n=h.n||0;if(h.n<2&&t>=h.n*.5){g.E.akt=true;h.n++;}if(t>.95){h.mark('fail');h.zu(3);}}
 else if(h.ph===3){if(t>.4){g.wechsel('hammer');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){if(t>.35)h.zu(5);}
 else if(h.ph===5){if(e.tot>0){h.mark('hit');h.zu(6);return;}const d=Math.hypot(e.x-P.x,e.z-P.z);if(d>2.25)h.geh(e.x,e.z);else if(P.faust<=.05)g.E.akt=true;h.t0=__t;}
 else if(h.ph===6){if(t>.5){if(P.boden&&!h.j){h.hupf();h.j=1;}if(t>.9){h.mark('ende');h.zu(7);}}}},
cam(h,L){const y=g_H(h),p=h.P,e=h.g.KF;if(h.ph<6)h.m=[(p.x+e.x)/2,(p.z+e.z)/2];const m=h.m;if(h.ph>=6){const u=(p.y-y)*.75;return[[p.x+1.15,y+1.75+u*.5,p.z-4.1],[p.x-.05,y+1.45+u,p.z]];};return[[m[0]+1.75,y+2.25,m[1]-3.75],[m[0]-.1,y+.98,m[1]+.15]];}};
}
