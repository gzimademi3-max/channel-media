// Kisten: Werfer prallt ab, Faust zertruemmert. Nah und von vorne
window.__F={bein:'saug',erst:'werfer',zweit:'faust',start:[-15,9.9],ziel:[-15,12],baum:(x,z)=>Math.hypot(x+15,z-10)<15,
vor(g){for(const r of g.ringe)if(Math.hypot(r.position.x+15,r.position.z-12)<12)r.visible=false;g.Z[3].ok=true;g.Z[3].m.visible=false;},
steuer(h,t){const{P,g}=h;h.halt();
 if(h.ph===0){P.dir=-.55;h.n=h.n||0;if(h.n<2&&t>=h.n*.45){g.E.akt=true;h.n++;}if(t>.95){h.mark('fail');h.zu(2);}}
 else if(h.ph===2){P.dir=-.55;if(t>.4){g.wechsel('faust');h.mark('swap');h.zu(3);}}
 else if(h.ph===3){P.dir=-.55;if(t>.3){h.zu(5);h.n=0;}}
 else if(h.ph===5){const z=[-13.5,-15,-16.5][h.n];if(z===undefined){if(t>.1){h.mark('hit');h.zu(6);}return;}
  h.geh(z,10.75,1);if(Math.abs(P.x-z)<.3){h.halt();P.vx*=.4;P.dir=0;if(P.faust<=.05){g.E.akt=true;h.w=__t;h.n++;h.zu(5);}}else if(h.w&&__t-h.w<.22){h.halt();P.dir=0;}}
 else if(h.ph===6){P.dir=Math.atan2(-2.3,-3.7);if(t>.35&&!h.j){h.hupf();h.j=1;}if(t>.8){h.mark('ende');h.zu(7);}}},
cam(h,L){const p=h.P,b=h.b??(h.b=h.g.H(-15,10));if(h.ph>=6){const u=(p.y-b)*.75;return[[p.x-2.3,b+1.75+u*.5,p.z-3.7],[p.x,b+1.4+u,p.z]];}return[[h.ph===5?-20.2:-19.0,b+2.2,h.ph===5?9.6:10.7],[-14.9,b+1.35,h.ph===5?11:10.75]];}};
