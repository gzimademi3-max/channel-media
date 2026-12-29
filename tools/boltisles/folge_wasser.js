{const D=[.7188,.6952];window.__F={bein:'saug',erst:'faust',zweit:'propeller',start:[-29+D[0]*17.2,-28+D[1]*17.2],ziel:[-29,-28],baum:(x,z)=>{const a=x+29,b=z+28,d=a*D[0]+b*D[1],q=Math.abs(-a*D[1]+b*D[0]);return d<32&&q<11;},
vor(g){for(const r of g.ringe)if(Math.hypot(r.position.x+24,r.position.z+22)<4)r.visible=false;g.Z[2].m.scale.setScalar(1.3);g.Z[2].m.position.y+=.2;},
steuer(h,t){const{P,g}=h,d=()=>Math.hypot(P.x+29,P.z+28);
 if(h.ph===0){h.halt();if(__t<.7){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){h.geh(-29,-28);if(d()<11.6){h.hupf();h.zu(2);}}
 else if(h.ph===2){h.geh(-29,-28);h.v=h.v??P.y;if(P.y>h.v+1&&h.v<0||(t>.4&&Math.hypot(P.vx,P.vz)<.01)){h.halt();g.E.jump=false;h.mark('fail');P.x=-29+D[0]*14.2;P.z=-28+D[1]*14.2;P.y=g.H(P.x,P.z)+1;P.dir=Math.atan2(-D[0],-D[1]);h.starr=1;g.fig.visible=false;h.zu(8);}h.v=P.y;}
 else if(h.ph===8){h.halt();P.vx=P.vz=0;if(t>.42){h.starr=0;h.neu=1;g.fig.visible=true;h.zu(3);}}
 else if(h.ph===3){h.halt();if(t>.3){g.wechsel('propeller');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){h.halt();if(t>.35)h.zu(5);}
 else if(h.ph===5){h.geh(-29,-28);if(d()<11.6){h.hupf();h.mark('flug');h.zu(6);}}
 else if(h.ph===6){h.geh(-29,-28);if(g.Z[2].ok){h.halt();g.E.jump=false;h.mark('ende');h.zu(7);}}
 else h.halt();},
cam(h,L){const p=h.P;const d=Math.max(3,(p.x+29)*D[0]+(p.z+28)*D[1]);const c=d+(h.ph>=6?7.5:6.2),s=h.ph>=6?3.2:3.4;
 const X=-29+D[0]*c-D[1]*s,Z=-28+D[1]*c+D[0]*s,y=Math.max(p.y,1.5)+(h.ph===2?4.2:3.6);
 return[[X,y,Z],[L(p.x,-29,.5),L(Math.max(p.y,0),4.2,.5)+1.1,L(p.z,-28,.5)]];}};}
