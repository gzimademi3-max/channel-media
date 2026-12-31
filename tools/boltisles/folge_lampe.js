{const X=5,Z=5;window.__F={farbe:0,bein:'federn',erst:'faust',zweit:'duesen',start:[X,Z+3.0],ziel:[X,Z],baum:(x,z)=>Math.hypot(x-X,z-Z)<14&&z>Z-7,
vor(g){for(const r of g.ringe)r.visible=false;g.G.q.s=6;g.G.q.st=1;g.G.q.n=0;for(const l of g.lampen)l.ok=false;g.welt();const L=g.lampen[0];g.lampen.forEach((l,i)=>{if(i)l.m.position.y=-90;});L.m.scale.setScalar(1.5);
 const m=g.Z[0].m;g.Z[0].ok=false;m.visible=false;g.Z[0].p=[X,-80,Z];m.position.set(X,-80,Z);m.scale.setScalar(1.4);g.GX=[X,g.H(X,Z-3.4)+1.7,Z-3.4];},
steuer(h,t){const{P,g}=h,L=g.lampen[0];
 if(h.ph===0){h.halt();P.dir=Math.PI;if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){const l=h.geh(X,Z+.25);if(l<.5){h.halt();P.vx=P.vz=0;h.hupf();h.zu(2);}}
 else if(h.ph===2){h.halt();if(t>.3&&P.boden){g.E.jump=false;h.mark('fail');h.zu(3);}}
 else if(h.ph===3){h.halt();if(t>.4){g.wechsel('duesen');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){h.halt();if(t>.45){h.hupf();h.mark('zug');h.zu(5);}}
 else if(h.ph===5){h.halt();if(!h.d&&t>.3){g.E.jump=false;h.hupf();h.d=1;}if(L.ok&&!h.li){h.li=1;h.mark('licht');const m=g.Z[0].m;m.visible=true;g.Z[0].p=g.GX;m.position.set(...g.GX);}if(t>.5&&P.boden){g.E.jump=false;h.zu(6);}}
 else if(h.ph===6){h.geh(g.GX[0],g.GX[2]);if(g.Z[0].ok||t>4){h.halt();if(g.Z[0].ok)h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P,b=h.b??(h.b=h.g.H(X,Z)),k=h.ph>=5?1:0;return[[X-5.4,b+2.7,Z+10.2],[X+.1,b+3.7,Z]];}};}
