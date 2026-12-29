// Ehrliche 2D-Physik fuer marble_glow.py und country_glow.py (wird beim ersten Start uebersetzt)
#include <math.h>
#include <string.h>
#define EV(T,A,I,X,Y,V) do{ if(ne<maxe){double*e=ev+6*ne++; e[0]=T;e[1]=A;e[2]=I;e[3]=X;e[4]=Y;e[5]=V;} }while(0)
static int caps(double*x,double*y,double*vx,double*vy,double r,double x1,double y1,double x2,double y2,double h,double e,double om,double cx,double cy,double*imp,double*px,double*py){
  double dx=x2-x1,dy=y2-y1,l=dx*dx+dy*dy,u=l>0?((*x-x1)*dx+(*y-y1)*dy)/l:0; u=u<0?0:u>1?1:u;
  double qx=x1+u*dx,qy=y1+u*dy,nx=*x-qx,ny=*y-qy,d=sqrt(nx*nx+ny*ny); if(d>=r+h||d<1e-9) return 0;
  nx/=d;ny/=d; *x=qx+nx*(r+h); *y=qy+ny*(r+h); double wx=-om*(qy-cy),wy=om*(qx-cx),vn=(*vx-wx)*nx+(*vy-wy)*ny;
  if(vn<0){ double b=vn<-90?e:0; *vx-=(1+b)*vn*nx; *vy-=(1+b)*vn*ny; *imp=-vn; *px=qx+nx*h; *py=qy+ny*h; return 1;} return 0; }
// Kipp-Weiche (marble_weiche.py): Balken um (cx,cy), kippt ab T in D Sekunden von Winkel w0 auf w1. Ohne weiche(...) bzw. mit l=0 aus, dann rechnet marble() wie immer
static double WE[8]={0}; void weiche(const double*w){ for(int i=0;i<8;i++) WE[i]=w[i]; }
static double wwinkel(double t){ double u=(t-WE[6])/WE[7]; u=u<0?0:u>1?1:u; return WE[4]+(WE[5]-WE[4])*u; }
// ev: t, art (0 Wand/Rampe 1 Stift 2 Drehkreuz 3 Bumper 4 Murmel 5 AUS 6 Ziel), i, x, y, staerke
int marble(int k,double r,int ns,const double*S,int np,const double*P,int nr,const double*R,double*p,double*v,int ng,const double*G,double fin,int frames,int sub,double g,double*out,double*ev,int maxe,int quick){   // quick=1: nur Suche, sofort -1, sobald marble_glow.Race den Lauf sicher verwirft (Sieger nicht zwischen 14 und 18.5 s, Zweiter spaeter als .75 s, zwei AUS naeher als 1.6 s)
  double tw=-1,lo=-1; int nf=0; double dt=1.0/(30.0*sub); int ne=0,alive[16],done[16]={0},gi=0; double last[16]; for(int i=0;i<k;i++){alive[i]=1;last[i]=-1;}
  for(int f=0;f<frames;f++){ for(int i=0;i<k;i++){out[(f*k+i)*2]=p[2*i];out[(f*k+i)*2+1]=p[2*i+1];}
   for(int q=0;q<sub;q++){ double t=(f*sub+q+1)*dt; if(quick&&((nf==0&&t>18.5)||(nf==1&&t>tw+.76))) return -1;
    for(int i=0;i<k;i++){ if(!alive[i]) continue; double*x=p+2*i,*y=x+1,*a=v+2*i,*b=a+1,im=0,hx,hy; int art=-1; double best=0;
      *b+=g*dt; double sp=sqrt(*a**a+*b**b); if(sp>1250){*a*=1250/sp;*b*=1250/sp;} *x+=*a*dt;*y+=*b*dt;
      for(int s=0;s<ns;s++){const double*c=S+6*s; double lo=c[1]<c[3]?c[1]:c[3],hi=c[1]<c[3]?c[3]:c[1]; if(*y<lo-60||*y>hi+60) continue;
        if(caps(x,y,a,b,r,c[0],c[1],c[2],c[3],c[4],c[5],0,0,0,&im,&hx,&hy)&&im>best){best=im;art=0;}}
      for(int s=0;s<np;s++){const double*c=P+5*s; double nx=*x-c[0],ny=*y-c[1],m=r+c[2]; if(ny>m||ny<-m||nx>m||nx<-m) continue; double d=sqrt(nx*nx+ny*ny); if(d>=m||d<1e-9) continue;
        nx/=d;ny/=d;*x=c[0]+nx*m;*y=c[1]+ny*m; double vn=*a*nx+*b*ny; if(vn<0){*a-=(1+c[3])*vn*nx;*b-=(1+c[3])*vn*ny; if(c[4]>0){*a+=c[4]*nx;*b+=c[4]*ny;} if(-vn>best||c[4]>0){best=-vn+c[4];art=c[4]>0?3:1;}}}
      if(WE[2]>0&&fabs(*y-WE[1])<WE[2]+r+20){ double w=wwinkel(t),om=(t>=WE[6]&&t<WE[6]+WE[7])?(WE[5]-WE[4])/WE[7]:0,cw=WE[2]*cos(w),sw=WE[2]*sin(w); if(caps(x,y,a,b,r,WE[0]-cw,WE[1]-sw,WE[0]+cw,WE[1]+sw,WE[3],.3,om,WE[0],WE[1],&im,&hx,&hy)&&im>best){best=im;art=0;} }
      for(int s=0;s<nr;s++){const double*c=R+7*s; if(fabs(*y-c[1])>c[2]+r+20) continue; int na=(int)c[6]; for(int j=0;j<na;j++){double w=c[5]+c[4]*t+6.283185307*j/na;
        if(caps(x,y,a,b,r,c[0],c[1],c[0]+c[2]*cos(w),c[1]+c[2]*sin(w),c[3],.35,c[4],c[0],c[1],&im,&hx,&hy)&&im>best){best=im;art=2;}}}
      if(art>=0&&best>130&&t-last[i]>.07){last[i]=t;EV(t,art,i,*x,*y,best);}
      if(!done[i]&&*y>fin){done[i]=1;EV(t,6,i,*x,*y,0); if(nf++==0){tw=t; if(quick&&t<=14) return -1;}} }
    for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){ if(!alive[i]||!alive[j])continue; double nx=p[2*j]-p[2*i],ny=p[2*j+1]-p[2*i+1],d=sqrt(nx*nx+ny*ny); if(d>=2*r||d<1e-9)continue; nx/=d;ny/=d; double o=(2*r-d)/2;
      p[2*i]-=nx*o;p[2*i+1]-=ny*o;p[2*j]+=nx*o;p[2*j+1]+=ny*o; double rv=(v[2*j]-v[2*i])*nx+(v[2*j+1]-v[2*i+1])*ny; if(rv<0){double J=-.8*rv; v[2*i]-=J*nx;v[2*i+1]-=J*ny;v[2*j]+=J*nx;v[2*j+1]+=J*ny; if(-rv>160&&t-last[i]>.07){last[i]=t;EV(t,4,i,p[2*i],p[2*i+1],-rv);}}}
    if(gi<ng){int na=0,ps=0,l=-1; for(int i=0;i<k;i++)if(alive[i]){na++; if(p[2*i+1]>G[gi])ps++; else l=i;} if(na-ps==1){alive[l]=0;EV(t,5,l,p[2*l],p[2*l+1],gi);gi++; if(quick&&nf==0&&lo>=0&&t-lo<1.599) return -1; lo=t;}}
   }} return ne; }
// ev: t, art (0 Ring 1 Ball-Ball 2 RAUS), i, x, y, staerke
int country(int k,double r,double Rg,double om,double a0,const double*gap,double*p,double*v,int frames,int sub,double g,double*out,double*ev,int maxe,int*left,int quick){   // quick=1: nur Suche, hoert beim Sieger auf oder bricht ab (left=-1), sobald country_glow.Battle den Lauf sicher verwirft; quick=2: es gibt schon einen guten Lauf, nur noch gute zaehlen
  double to=-1; double dt=1.0/(30.0*sub); int ne=0,in[32],n=k; double last[32]; for(int i=0;i<k;i++){in[i]=1;last[i]=-1;} double gp=gap[k];
  for(int f=0;f<frames;f++){ for(int i=0;i<k;i++){out[(f*k+i)*2]=p[2*i];out[(f*k+i)*2+1]=p[2*i+1];} out[frames*k*2+f]=gp;
   for(int q=0;q<sub;q++){ double t=(f*sub+q+1)*dt; if(t<.35) continue; if((quick&&t>20)||(quick==2&&(t>18.5||(to<0?t>2.8:t>to+4.21)))){*left=-1;return ne;} double tg=gap[n]; gp+=(tg-gp)*dt*3; if(n==1) {gp+= (0-gp)*dt*9;}
    for(int i=0;i<k;i++){ double*x=p+2*i,*y=x+1,*a=v+2*i,*b=a+1; *b+=(in[i]?g:1900)*dt; *x+=*a*dt;*y+=*b*dt; if(!in[i])continue; double d=sqrt(*x**x+*y**y);
      if(d+r>Rg){ double th=fmod(atan2(*y,*x)-a0-om*t,6.283185307); if(th<0)th+=6.283185307; double m=asin(r/Rg)*.8;
        if(th>m&&th<gp-m){ if(d>Rg+r*.2&&n>1){in[i]=0;n--;EV(t,2,i,*x,*y,n); if(quick==2&&to<0&&t<=.8){*left=-1;return ne;} to=t; if(quick&&n==1){*left=1;return ne;}} }
        else { double nx=*x/d,ny=*y/d,vn=*a*nx+*b*ny; if(d>Rg){ /* Kante der Luecke */ } if(vn>0){*a-=2*vn*nx;*b-=2*vn*ny; double w=om*Rg*.22; *a+=-ny*w;*b+=nx*w; double s=sqrt(*a**a+*b**b),want=650+16*(k-n); *a*=want/s;*b*=want/s; if(t-last[i]>.06){last[i]=t;EV(t,0,i,*x+nx*r,*y+ny*r,vn);}}
          *x=nx*(Rg-r);*y=ny*(Rg-r);} } }
    for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){ if(!in[i]||!in[j])continue; double nx=p[2*j]-p[2*i],ny=p[2*j+1]-p[2*i+1],d=sqrt(nx*nx+ny*ny); if(d>=2*r||d<1e-9)continue; nx/=d;ny/=d; double o=(2*r-d)/2;
      p[2*i]-=nx*o;p[2*i+1]-=ny*o;p[2*j]+=nx*o;p[2*j+1]+=ny*o; double rv=(v[2*j]-v[2*i])*nx+(v[2*j+1]-v[2*i+1])*ny; if(rv<0){double J=-.98*rv; v[2*i]-=J*nx;v[2*i+1]-=J*ny;v[2*j]+=J*nx;v[2*j+1]+=J*ny; if(t-last[i]>.06){last[i]=t;EV(t,1,i,p[2*i]+nx*r,p[2*i+1]+ny*r,-rv);}}}
   }} *left=n; return ne; }
// Vermehrung: Ball, der durch die Luecke entkommt, kommt als 2 neue in der Mitte zurueck. out: frames*maxb*2 (NaN = nicht da); cnt[f] = Baelle bisher gesamt
int multi(int maxb,double r,double Rg,double om,double a0,double gap,unsigned seed,int frames,int sub,double g,double tend,double*out,int*cnt,double*ev,int maxe){
  static double p[4096],v[4096]; static int in[2048]; double dt=1.0/(30.0*sub); int n=1,ne=0; unsigned s=seed*2654435761u+12345u;
  #define RND ((s=s*1664525u+1013904223u),(double)(s>>8)/16777216.0)
  for(int i=0;i<maxb;i++)in[i]=0; double w=RND*6.2831853; p[0]=p[1]=0; v[0]=620*cos(w);v[1]=620*sin(w);in[0]=1;
  for(int f=0;f<frames;f++){ for(int i=0;i<maxb;i++){out[(f*maxb+i)*2]=in[i]?p[2*i]:1e9;out[(f*maxb+i)*2+1]=in[i]?p[2*i+1]:1e9;} cnt[f]=n;
   for(int q=0;q<sub;q++){double t=(f*sub+q+1)*dt; if(t<.25)continue; int m=n; for(int i=0;i<m;i++){ if(!in[i])continue; double*x=p+2*i,*y=x+1,*a=v+2*i,*b=a+1; *b+=g*dt;*x+=*a*dt;*y+=*b*dt; double d=sqrt(*x**x+*y**y);
     if(in[i]==2){ if(d>1300)in[i]=0; continue; }
     if(d+r>Rg){double th=fmod(atan2(*y,*x)-a0-om*t,6.283185307); if(th<0)th+=6.283185307; double e=asin(r/Rg)*.7;
       if(th>e&&th<gap-e&&t<tend){ if(d>Rg){in[i]=2; EV(t,1,i,*x,*y,n); for(int j=0;j<2&&n<maxb;j++){double z=RND*6.2831853; p[2*n]=8*cos(z);p[2*n+1]=8*sin(z);v[2*n]=640*cos(z);v[2*n+1]=640*sin(z);in[n]=1;n++;}} }
       else{double nx=*x/d,ny=*y/d,vn=*a*nx+*b*ny; if(vn>0){*a-=2*vn*nx;*b-=2*vn*ny;*a+=-ny*om*60;*b+=nx*om*60;double z=sqrt(*a**a+*b**b);*a*=700/z;*b*=700/z; EV(t,0,i,*x,*y,vn);} *x=nx*(Rg-r);*y=ny*(Rg-r);}}}}
  } return ne; }
// Turnier-Arena (country_long_glow.py): ng Luecken, optional Drehkreuz in der Mitte (sl>0), Ring schrumpft von R0 auf R1 bis T1. lives: Leben pro Kugel; nach Verlust Rueckkehr gegenueber der Luecke nach 0.9 s. Stoppt bei nstop uebrigen.
// out: frames*k*2 Positionen, dann frames Lueckenbreite, dann frames Ringradius. ev: t, art (0 Ring 1 Ball-Ball 2 Leben weg 3 Kreuz 4 AUS), i, x, y, staerke (bei 2/4: Leben uebrig)
int arena(int k,double r,double R0,double R1,double T1,double om,double a0,int ng,const double*gap,double sl,double so,int nstop,int nl,unsigned seed,double*p,double*v,int frames,int sub,double g,double spd,double*out,double*ev,int maxe,int*left,int quick,double hi){   // quick=1: nur Suche – sofort abbrechen, wenn der Verlauf unbrauchbar (<1.8 s zwischen zwei AUS, spaeter als hi) oder entschieden ist
  double dt=1.0/(30.0*sub),lo4=-9; int ne=0,in[32],n=k; double last[32]; int lv[32]; double back[32]; unsigned rs=seed*2654435761u+99u; for(int i=0;i<k;i++){in[i]=1;last[i]=-1;lv[i]=nl;back[i]=0;} double gp=gap[k],imp,hx,hy;
  for(int f=0;f<frames;f++){ double Rg=R0+(R1-R0)*(f/30.0<T1?f/30.0/T1:1); for(int i=0;i<k;i++){out[(f*k+i)*2]=p[2*i];out[(f*k+i)*2+1]=p[2*i+1];} out[frames*k*2+f]=gp; out[frames*k*2+frames+f]=Rg;
   for(int q=0;q<sub;q++){ double t=(f*sub+q+1)*dt; double tg=n<=nstop?0:gap[n]; gp+=(tg-gp)*dt*3;
    for(int i=0;i<k;i++){ double*x=p+2*i,*y=x+1,*a=v+2*i,*b=a+1; *b+=(in[i]?g:1900)*dt; *x+=*a*dt;*y+=*b*dt;
      if(!in[i]&&lv[i]>0&&t>back[i]&&n>nstop){ double w=a0+om*t+gp/2+3.14159265/ng+((ng==1)?0:0); rs=rs*1664525u+1013904223u; double z=w+3.14159265+(((rs>>8)/16777216.0)-.5)*1.6; *x=(Rg-r-50)*cos(w);*y=(Rg-r-50)*sin(w);*a=spd*cos(z);*b=spd*sin(z);in[i]=1; EV(t,5,i,*x,*y,lv[i]); }
      if(!in[i])continue; double d=sqrt(*x**x+*y**y);
      if(sl>0)for(int s=0;s<3;s++){double w=so*t+2.0943951*s; if(caps(x,y,a,b,r,0,0,sl*cos(w),sl*sin(w),11,.95,so,0,0,&imp,&hx,&hy)&&t-last[i]>.06){last[i]=t;EV(t,3,i,hx,hy,imp);}}
      d=sqrt(*x**x+*y**y);
      if(d+r>Rg){ double per=6.283185307/ng,th=fmod(atan2(*y,*x)-a0-om*t,per); if(th<0)th+=per; double m=asin(r/Rg)*.8;
        if(th>m&&th<gp-m&&n>nstop){ if(d>Rg+r*.2){in[i]=0;lv[i]--;back[i]=t+.9; if(lv[i]==0){n--;EV(t,4,i,*x,*y,0); if(quick){ if(t-lo4<1.8||t>hi){*left=-1;return ne;} lo4=t; if(n==nstop){*left=n;return ne;} } } else EV(t,2,i,*x,*y,lv[i]);} }
        else { double nx=*x/d,ny=*y/d,vn=*a*nx+*b*ny; if(vn>0){*a-=2*vn*nx;*b-=2*vn*ny; double w=om*Rg*.22; *a+=-ny*w;*b+=nx*w; if(t-last[i]>.06){last[i]=t;EV(t,0,i,*x+nx*r,*y+ny*r,vn);}} *x=nx*(Rg-r);*y=ny*(Rg-r);} }
      double s=sqrt(*a**a+*b**b); if(s>1){double z=s+(spd-s)*dt*4; *a*=z/s;*b*=z/s;} }
    for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){ if(!in[i]||!in[j])continue; double nx=p[2*j]-p[2*i],ny=p[2*j+1]-p[2*i+1],d=sqrt(nx*nx+ny*ny); if(d>=2*r||d<1e-9)continue; nx/=d;ny/=d; double o=(2*r-d)/2;
      p[2*i]-=nx*o;p[2*i+1]-=ny*o;p[2*j]+=nx*o;p[2*j+1]+=ny*o; double rv=(v[2*j]-v[2*i])*nx+(v[2*j+1]-v[2*i+1])*ny; if(rv<0){double J=-.98*rv; v[2*i]-=J*nx;v[2*i+1]-=J*ny;v[2*j]+=J*nx;v[2*j+1]+=J*ny; if(t-last[i]>.06){last[i]=t;EV(t,1,i,p[2*i]+nx*r,p[2*i+1]+ny*r,-rv);}}}
   }} *left=n; return ne; }
