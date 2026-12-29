{window.g_H=h=>h.gy??(h.gy=h.g.H(.4,-78));
window.__F={farbe:1,bein:'saug',erst:'faust',zweit:'hammer',stufe:{hammer:3},start:[.4,-77.3],ziel:[.2,-81],baum:(x,z)=>z<-68&&z>-94&&Math.abs(x)<9,
vor(g){for(const s of g.schr)if(s.m.position.z<-66&&s.m.position.z>-92){s.ok=true;s.m.visible=false;}for(const r of g.ringe)r.visible=false;const e=g.GE.find(q=>q.panzer);g.KF=e;Object.assign(e,{x:.2,z:-82.2,hx:.2,hz:-82.2,tot:0,hp:e.max,st:'ruh',zt:99});e.g.visible=true;const m=g.Z[1].m;g.Z[1].ok=false;m.visible=true;g.Z[1].p=[.2,g.H(.2,-85.8)+1.7,-85.8];m.position.set(...g.Z[1].p);m.scale.setScalar(1.35);},
steuer(h,t){const{P,g}=h,e=g.KF,d=Math.hypot(e.x-P.x,e.z-P.z);if(e.tot<=0){e.st='ruh';e.zt=9;}
 if(h.ph===0){h.halt();if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);h.n=0;}
 else if(h.ph===1){h.geh(e.x,e.z);if(d<2.1){h.halt();h.zu(2);}}
 else if(h.ph===2){h.halt();P.dir=Math.atan2(e.x-P.x,e.z-P.z);if(h.n<2&&t>=h.n*.5){g.E.akt=true;h.n++;}if(t>1.0){h.mark('fail');h.zu(3);}}
 else if(h.ph===3){h.halt();if(t>.4){g.wechsel('hammer');h.mark('swap');h.zu(4);h.n=0;}}
 else if(h.ph===4){h.halt();if(t>.45)h.zu(5);}
 else if(h.ph===5){if(e.tot>0){h.mark('hit');h.halt();if(t>.3)h.zu(6);return;}if(d>2.3){h.geh(e.x,e.z);}else{h.halt();P.dir=Math.atan2(e.x-P.x,e.z-P.z);if(P.faust<=.05){g.E.akt=true;}}h.t0=__t;}
 else if(h.ph===6){h.geh(.2,-85.8);if(g.Z[1].ok){h.halt();h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P,z=Math.min(-77.8,p.z);return[[5.0,g_H(h)+4.4,z+5.4],[-.2,g_H(h)+1.9,z-3.4]];}};
}