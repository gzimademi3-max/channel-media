{const X=8,Z=-102;window.__F={farbe:3,bein:'rollen',erst:'faust',zweit:'werfer',start:[X,Z+6.0],ziel:[X,Z],baum:(x,z)=>Math.hypot(x-X,z-Z-2)<14,
vor(g){for(const r of g.ringe)r.visible=false;g.G.q.s=15;g.G.q.st=1;g.G.q.n=0;for(const k of g.KRI)k.ok=false;g.welt();g.KRI.forEach((k,i)=>{if(i!==1)k.m.scale.setScalar(.001);else k.m.scale.set(1.5,2.2,1.5);});
 g.Z.forEach((z,i)=>{if(i)z.m.visible=false;});const m=g.Z[0].m;g.Z[0].ok=false;m.visible=false;g.Z[0].p=[X,-80,Z];m.position.set(X,-80,Z);m.scale.setScalar(1.4);g.GX=[X,g.H(X,Z)+1.7,Z];},
steuer(h,t){const{P,g}=h,k=g.KRI[1];
 if(h.ph===0){h.halt();P.dir=Math.PI;if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){const l=h.geh(X,Z+1.1);if(l<.6){h.halt();P.vx=P.vz=0;P.dir=Math.PI;h.hupf();h.zu(2);}}
 else if(h.ph===2){h.halt();P.dir=Math.PI;if(!h.d&&t>.18){h.d=1;g.E.akt=true;}if(t>.3&&P.boden){g.E.jump=false;h.mark('fail');h.zu(3);}}
 else if(h.ph===3){if(t<.62){h.geh(X,Z+4.8);}else{h.halt();P.dir=Math.PI;if(t>.9){g.wechsel('werfer');h.mark('swap');h.zu(4);}}}
 else if(h.ph===4){h.halt();P.dir=Math.PI;if(t>.45){g.E.akt=true;h.mark('zug');h.zu(5);}}
 else if(h.ph===5){h.halt();P.dir=Math.PI;if(k.ok){h.mark('treffer');const m=g.Z[0].m;m.visible=true;g.Z[0].p=g.GX;m.position.set(...g.GX);h.zu(6);}else if(t>.8){g.E.akt=true;h.zu(5);}}
 else if(h.ph===6){if(t>.25)h.geh(X,Z);else h.halt();if(g.Z[0].ok||t>4){h.halt();if(g.Z[0].ok)h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const b=h.b??(h.b=h.g.H(X,Z));return[[X-5.6,b+3.0,Z+13.6],[X+.5,b+3.7,Z+1.6]];}};}
