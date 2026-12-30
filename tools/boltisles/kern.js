// Gemeinsamer Kern: __F = Folge ({teile,arm,start,blick,baum,steuer,cam})
window.__ton=[];window.__t=0;
(()=>{const g=__i,P=g.p,F=window.__F;g.G.intro=1;for(const t of ['propeller','faust','werfer','saug','federn','rollen','duesen','hammer','magnet','antenne','haken','solar','radar'])g.G.teile[t]=(window.__F.stufe||{})[t]||1;g.G.q.kaefer=0;try{g.zu()}catch(e){}g.pause=false;g.G.hp=9;
for(const e of g.GE){e.tot=1e9;e.g.visible=false;}
const st=document.createElement('style');st.textContent='#hud,#zi,#sag,#st,.k,#tl,#em,#tp,#bb,#ru,#fo,#bl,#bi,#dl,#ti{visibility:hidden!important}';document.head.append(st);
if(F.farbe!=null)g.bau.farbe=F.farbe;for(const x of F.extra||[])g.anbauen(x);g.anbauen(F.bein);g.anbauen(F.erst);Object.assign(P,{x:F.start[0],z:F.start[1],vx:0,vy:0,vz:0,dir:Math.atan2(F.ziel[0]-F.start[0],F.ziel[1]-F.start[1])});P.y=g.H(P.x,P.z);P.sx=P.x;P.sz=P.z;P.sy=P.y;
g.baeumeA.forEach((q,i)=>{if(F.baum(q.x,q.z)){q.o=new g.T.Matrix4().makeScale(0,0,0);for(const m of g.laubA){m.setMatrixAt(i,q.o);m.instanceMatrix.needsUpdate=true;}}});
if(F.baum)g.baeume2.forEach((q,i)=>{if(F.baum(q.x,q.z)){q.o.makeScale(0,0,0);for(const m of g.laub2){m.setMatrixAt(i,q.o);m.instanceMatrix.needsUpdate=true;}}});if(F.vor)F.vor(g);
window.__log={};const L=(a,b,k)=>a+(b-a)*k;
const h={g,P,mark:n=>{if(!(n in __log))__log[n]=+__t.toFixed(3);},geh:(x,z,k=1)=>{const dx=x-P.x,dz=z-P.z,l=Math.hypot(dx,dz)||1;g.E.x=dx/l*k;g.E.y=-dz/l*k;return l;},halt:()=>{g.E.x=g.E.y=0;},hupf:()=>{g.E.jump=true;g.E.jb=.14;},ph:0,t0:0,zu(k){h.ph=k;h.t0=__t;}};
window.__h=h;let cp=null,ct=null;
window.__cam=(cam,p)=>{if(h.starr&&cp){cam.position.set(...cp);cam.lookAt(...ct);return;}if(h.neu){cp=null;h.neu=0;}const dt=1/30,[q,w]=F.cam(h,L);if(!cp){cp=q;ct=w;}const k=1-Math.exp(-dt*5);for(let i=0;i<3;i++){cp[i]=L(cp[i],q[i],k);ct[i]=L(ct[i],w[i],k);}cam.position.set(...cp);cam.lookAt(...ct);};
window.__schritt=()=>{g.yaw=0;F.steuer(h,__t-h.t0);g.schritt(1/60);__t+=1/60;};
})();
