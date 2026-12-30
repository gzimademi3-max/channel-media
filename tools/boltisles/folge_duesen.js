window.__F={farbe:4,bein:'rollen',erst:'faust',zweit:'duesen',start:[-13,-77],ziel:[-13,-84],baum:(x,z)=>Math.hypot(x+13,z+80)<13,
vor(g){for(const r of g.ringe)r.visible=false;const m=g.Z[0].m;g.Z[0].ok=false;m.visible=true;g.Z[0].p=[-13,6.0,-83.4];m.position.set(-13,6.0,-83.4);m.scale.setScalar(1.4);},
steuer(h,t){const{P,g}=h;
 if(h.ph===0){h.halt();if(__t<.6){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){h.geh(-13,-84);if(P.z<-79.2){h.hupf();h.zu(2);}}
 else if(h.ph===2){h.geh(-13,-84);if(t>.3&&P.boden){h.halt();g.E.jump=false;h.mark('fail');h.zu(3);}}
 else if(h.ph===3){if(t<.4)h.geh(-13,-70,.6);else h.halt();if(t>.55){P.dir=Math.PI;g.wechsel('duesen');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){h.halt();P.dir=Math.PI;if(t>.45)h.zu(5);}
 else if(h.ph===5){h.geh(-13,-84);if(P.z<-79.4){h.hupf();h.mark('zug');h.zu(6);}}
 else if(h.ph===6){h.geh(-13,-84.2);if(!h.d&&t>.36){g.E.jump=false;h.hupf();h.d=1;}if(g.Z[0].ok||t>4){h.halt();if(g.Z[0].ok)h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P,b=h.b??(h.b=h.g.H(-13,-79)),k=h.ph>=6?Math.min(1,h.ph===6?(__t-h.t0)*.8:1):0;return[[L(-5.2,-6.6,k),b+L(3.2,3.6,k),L(-73.6,-75.4,k)],[L(-13,-12.9,k),b+L(4.0,3.9,k),L(-80.4,-82.4,k)]];}};
