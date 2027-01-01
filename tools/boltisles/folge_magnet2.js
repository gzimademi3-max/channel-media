// Magnet: Faust schlaegt ins Leere, Magnet zieht alle Schrauben an. Nah und von vorne
{const X=1.2,Z0=20;const p_z=P=>P.z;window.__F={farbe:2,bein:'saug',erst:'faust',zweit:'magnet',start:[X,Z0],ziel:[X,0],baum:(x,z)=>Math.abs(x-X)<10&&z>-4&&z<32,
vor(g){for(const r of g.ringe)r.visible=false;g.Z.forEach(z=>{z.ok=true;z.m.visible=false;});let i=0;for(const s of g.schr){s.ok=true;s.m.visible=false;}
 for(let k=0;k<40;k++){const s=g.schr[i++];if(!s)break;const q=k%2?1:-1,x=X+q*(.75+((k*7)%5)*.34),z=Z0-3.1-k*.17;s.ok=false;s.m.visible=true;s.m.position.set(x,g.H(x,z)+.5+(k%3)*.35,z);}g.NB=i;},
steuer(h,t){const{P,g}=h;h.halt();P.dir=Math.PI;
 if(h.ph===0){h.n=h.n||0;if(h.n<2&&t>=h.n*.5){g.E.akt=true;h.n++;}if(t>.95){h.mark('fail');h.zu(3);}}
 else if(h.ph===3){if(t>.35){g.wechsel('magnet');h.mark('swap');h.zu(4);}}
 else if(h.ph===4){if(t>.15)h.geh(X,0,1);if(p_z(P)<Z0-7.2){h.mark('hit');h.zu(6);}}
 else if(h.ph===6){if(t>.15&&!h.j){h.hupf();h.j=1;}if(t>.7){h.mark('ende');h.zu(7);}}},
cam(h,L){const p=h.P,b=h.b??(h.b=h.g.H(X,Z0)),u=(p.y-b)*.7;return[[X+1.5,b+2.6+u*.5,p.z-5.6],[X,b+1.3+u,p.z]];}};}
