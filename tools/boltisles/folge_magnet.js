{const X=1.2,Z0=26;window.__F={bein:'saug',erst:'antenne',zweit:'magnet',extra:['faust'],start:[X,Z0],ziel:[X,0],baum:(x,z)=>Math.abs(x-X)<8&&z>2,
vor(g){for(const r of g.ringe)r.visible=false;g.S.forEach(s=>{});const n=g.schr.length;let i=0;for(const s of g.schr){s.ok=true;s.m.visible=false;}
 for(let k=0;k<17;k++)for(const q of[-1,1]){const s=g.schr[i++];if(!s)break;const x=X+q*(2.3+(k%3)*.75),z=Z0-2.6-k*1.0;s.ok=false;s.m.visible=true;s.m.position.set(x,g.H(x,z)+.9,z);}g.NB=i;
 const m=g.Z[0].m;g.Z[0].ok=false;m.visible=true;g.Z[0].p=[X,g.H(X,6)+1.7,6];m.position.set(...g.Z[0].p);m.scale.setScalar(1.35);},
steuer(h,t){const{P,g}=h;
 if(h.ph===0){h.halt();if(__t<.55){P.quet=Math.sin(__t*22)*.07;return;}h.zu(1);}
 else if(h.ph===1){h.geh(X,0);if(P.z<Z0-5.6){h.halt();h.mark('fail');h.zu(2);}}
 else if(h.ph===2){h.halt();if(t>.45){g.wechsel('magnet');h.mark('swap');h.zu(3);}}
 else if(h.ph===3){h.halt();if(t>.8)h.zu(4);}
 else if(h.ph===4){h.geh(X,6);h.mark('lauf');if(g.Z[0].ok){h.halt();h.mark('ende');h.zu(5);}}
 else h.halt();},
cam(h,L){const p=h.P,y=h.gy??(h.gy=h.g.H(X,18));return[[X-1.9,y+5.4,p.z+7.2],[X+.1,y+1.3,p.z-4.2]];}};}
