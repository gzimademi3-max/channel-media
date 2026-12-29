window.__F={bein:'saug',erst:'werfer',zweit:'faust',start:[-15.2,5.6],ziel:[-15,12],baum:(x,z)=>Math.hypot(x+15,z-9)<13&&z<17,
vor(g){for(const r of g.ringe)if(Math.hypot(r.position.x+15,r.position.z-12)<9)r.visible=false;g.Z[3].m.position.y+=.35;g.Z[3].m.scale.setScalar(1.15);},
steuer(h,t){const{P,g}=h;
 if(h.ph===0){h.halt();P.dir=0;if(__t<.75){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);h.n=0;}
 else if(h.ph===1){h.halt();P.dir=0;if(t>=h.n*.42&&h.n<2){g.E.akt=true;h.n++;}if(t>1.0){h.mark('fail');h.zu(2);}}
 else if(h.ph===2){h.halt();P.dir=0;if(t>.45){g.wechsel('faust');h.mark('swap');h.zu(3);}}
 else if(h.ph===3){h.halt();if(t>.45){h.zu(4);}}
 else if(h.ph===4){const l=h.geh(-15,10.6);if(l<.3){h.halt();P.dir=0;h.zu(5);h.n=0;}}
 else if(h.ph===5){ // links, rechts, Mitte
  const z=[-16.5,-13.5,-15][h.n];if(z===undefined){h.halt();if(t>.35)h.zu(6);return;}
  const l=h.geh(z,10.75,.9);if(Math.abs(P.x-z)<.28){h.halt();P.vx*=.4;P.dir=0;if(P.faust<=.05){g.E.akt=true;h.mark('hit'+h.n);h.w=__t;h.n++;h.zu(5);}}
  else if(h.w&&__t-h.w<.3){h.halt();P.dir=0;}}
 else if(h.ph===6){const l=h.geh(-15,15.4);if(g.Z[3].ok){h.halt();h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P,k=h.ph>=6?2:h.ph>=5?1:0;return[[-18.6,6.1,-.4],[-17.8,5.2,2.8],[-16.6,4.2,5.4]][k].map(v=>v)&&[[[-18.6,6.1,-.4],[-17.8,5.2,2.8],[-16.6,4.2,5.4]][k],[[-14.7,4.1,12],[-14.6,3.5,13],[-14.9,3.0,15]][k]];}};