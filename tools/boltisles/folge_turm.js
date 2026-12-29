window.__F={farbe:3,bein:'rollen',erst:'faust',zweit:'saug',start:[6.2,-90],ziel:[15,-90],baum:(x,z)=>z<-74&&x>-6&&x<14&&z>-101,
vor(g){for(const s of g.LIFT){s.tot=true;s.fahr=()=>[0,-60,0];}for(const r of g.ringe)r.visible=false;g.zeiger.visible=false;g.Z.forEach((z,i)=>{if(i)z.m.visible=false;});for(const n in g.NPC){const q=g.NPC[n];if(Math.hypot(q.x-12,q.z+92)<11)(q.g||q.m).visible=false;}const m=g.Z[0].m;g.Z[0].ok=false;m.visible=true;g.Z[0].p=[13.1,16.1,-90];m.position.set(13.1,16.1,-90);m.scale.setScalar(1.5);},
steuer(h,t){const{P,g}=h;const W=11.96;
 if(h.ph===0){h.halt();if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){h.geh(15,-90);if(P.x>9.6){h.hupf();h.zu(2);}}
 else if(h.ph===2){h.geh(15,-90);if(t>.25&&P.boden){h.halt();g.E.jump=false;h.mark('fail');h.zu(3);}}
 else if(h.ph===3){if(t<.35)h.geh(4,-90,.6);else h.halt();if(t>.55){P.dir=Math.PI/2;g.wechsel('saug');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){h.halt();P.dir=Math.PI/2;if(t>.4)h.zu(5);}
 else if(h.ph===5){h.geh(15,-90);if(P.klett)h.mark('klett');if(g.Z[0].ok){h.mark('ende');h.zu(6);}}
 else{if(t<.12)h.geh(15,-90);else h.halt();}},
cam(h,L){const p=h.P,k=h.ph>=5?Math.min(1,Math.max(0,(p.y-3)/10)):0;return[[L(-3.6,2.6,k),L(5.4,p.y+3,k),L(-101,-98.2,k)],[L(10.9,12.4,k),L(10.2,p.y+2.6,k),L(-90.4,-90,k)]];}};
