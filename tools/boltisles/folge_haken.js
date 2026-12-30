window.__F={farbe:2,bein:'saug',erst:'werfer',zweit:'haken',start:[-2,30.4],ziel:[-2,16],baum:(x,z)=>Math.abs(x)<11&&z>10&&z<38,
vor(g){g.ringe.forEach((r,i)=>{r.visible=i<2;});g.ringe[0].position.set(-2,6.0,25.6);g.ringe[1].position.set(-2,9.8,21.4);for(const r of g.ringe.slice(2))r.position.y=-90;const m=g.Z[0].m;g.Z[0].ok=false;m.visible=true;g.Z[0].p=[-2,10.2,15.8];m.position.set(-2,10.2,15.8);m.scale.setScalar(1.4);},
steuer(h,t){const{P,g}=h;
 if(h.ph===0){h.halt();P.dir=Math.PI;if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);h.n=0;}
 else if(h.ph===1){h.halt();P.dir=Math.PI;if(h.n<2&&t>=h.n*.42){g.E.akt=true;h.n++;}if(t>1.0){h.mark('fail');h.zu(2);}}
 else if(h.ph===2){h.halt();P.dir=Math.PI;if(t>.4){g.wechsel('haken');h.mark('swap');h.zu(3);}}
 else if(h.ph===3){h.halt();P.dir=Math.PI;if(t>.5){g.E.akt=true;h.mark('zug');h.zu(4);}}
 else if(h.ph===4){h.halt();if(t>.2&&!P.zug){h.zu(5);}}
 else if(h.ph===5){h.halt();if(t>.22){g.E.akt=true;h.zu(6);}}
 else if(h.ph===6){if(t>.2&&!P.zug)h.geh(-2,15.9);if(g.Z[0].ok||t>4){h.halt();if(g.Z[0].ok)h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P,k=Math.min(1,Math.max(0,(p.y-1.5)/7));return[[L(3.9,3.2,k),L(3.0,p.y+2.2,k),L(37.4,p.z+7,k)],[L(-3.0,-2.0,k),L(6.4,p.y+2.2,k),L(23.5,p.z-3,k)]];}};
