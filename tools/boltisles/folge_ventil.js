window.__F={farbe:5,bein:'saug',erst:'werfer',zweit:'faust',start:[-18,-88.6],ziel:[-18,-94],baum:(x,z)=>Math.hypot(x+18,z+95)<15,
vor(g){for(const r of g.ringe)r.visible=false;g.G.q.s=11;g.G.q.st=1;g.G.q.n=0;g.G.vent=[0,0,0,0];const d=g.DAMPF[0];g.D0=d;g.Z.forEach((z,i)=>{if(i)z.m.visible=false;});const m=g.Z[0].m;g.Z[0].ok=false;m.visible=true;g.Z[0].p=[d.px,(d.py||d.y+6)+1.7,d.pz];m.position.set(...g.Z[0].p);m.scale.setScalar(1.4);},
steuer(h,t){const{P,g}=h,d=g.D0;
 if(h.ph===0){h.halt();if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){const l=h.geh(d.vx,d.vz);if(l<1.9){h.halt();h.zu(2);h.n=0;}}
 else if(h.ph===2){h.halt();P.dir=Math.atan2(d.vx-P.x,d.vz-P.z);if(h.n<2&&t>=h.n*.42){g.E.akt=true;h.n++;}if(t>.95){h.mark('fail');h.zu(3);}}
 else if(h.ph===3){h.halt();if(t>.4){g.wechsel('faust');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){h.halt();P.dir=Math.atan2(d.vx-P.x,d.vz-P.z);if(t>.45){g.E.akt=true;h.mark('zug');h.zu(5);}}
 else if(h.ph===5){h.halt();if(t>.5)h.zu(6);}
 else if(h.ph===6){if(P.y>d.y+3.5){h.zu(8);return;}const a=h.w?[d.x,d.z]:[d.x+1.9,(d.z+d.vz)/2];const l=h.geh(...a);if(!h.w&&l<.5)h.w=1;}
 else if(h.ph===8){if(P.y>d.y+6.9||h.r){h.r=1;h.geh(d.px,d.pz);}else h.geh(d.x,d.z,.4);if(g.Z[0].ok||t>5){h.halt();if(g.Z[0].ok)h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P,b=h.b??(h.b=h.g.H(-18,-94)),k=h.ph>=6&&h.ph!==7||h.ph===7?Math.min(1,Math.max(0,(p.y-b-1)/6)):0;return[[L(-22.6,-23.4,k),b+L(3.2,8.4,k),L(-81.6,-82.6,k)],[L(-17.4,-17.8,k),b+L(6.3,7.0,k),L(-95.4,-96,k)]];}};
