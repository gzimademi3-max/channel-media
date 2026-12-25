// The Bounce Lab: wie multi() in sim2d.c, aber "kb" Baelle kommen zurueck und der Start hat "ns" Baelle mit Familien (Farbe wird vererbt). ev: t, art (0 Ring, 1 entkommt), i, x, y, familie
#include <math.h>
#define EV(a,b,c,d,e,f) if(ne<maxe){ev[6*ne]=a;ev[6*ne+1]=b;ev[6*ne+2]=c;ev[6*ne+3]=d;ev[6*ne+4]=e;ev[6*ne+5]=f;ne++;}
int multi2(int maxb,int kb,int ns,double r,double Rg,double om,double a0,double gap,unsigned seed,int frames,int sub,double g,double tend,double*out,int*fam,double*ev,int maxe,int*full){
  static double p[8192],v[8192]; static int in[4096]; double dt=1.0/(30.0*sub); int n=ns,ne=0; unsigned s=seed*2654435761u+12345u; *full=0;
  #define RND ((s=s*1664525u+1013904223u),(double)(s>>8)/16777216.0)
  for(int i=0;i<maxb;i++){in[i]=0;fam[i]=0;} double w=RND*6.2831853;
  for(int i=0;i<ns;i++){double q=w+6.2831853*i/ns; p[2*i]=ns>1?60*cos(q):0;p[2*i+1]=ns>1?60*sin(q):0;v[2*i]=620*cos(q);v[2*i+1]=620*sin(q);in[i]=1;fam[i]=i;}
  for(int f=0;f<frames;f++){ for(int i=0;i<maxb;i++){out[(f*maxb+i)*2]=in[i]?p[2*i]:1e9;out[(f*maxb+i)*2+1]=in[i]?p[2*i+1]:1e9;}
   for(int q=0;q<sub;q++){double t=(f*sub+q+1)*dt; if(t<.25)continue; int m=n; for(int i=0;i<m;i++){ if(!in[i])continue; double*x=p+2*i,*y=x+1,*a=v+2*i,*b=a+1; *b+=g*dt;*x+=*a*dt;*y+=*b*dt; double d=sqrt(*x**x+*y**y);
     if(in[i]==2){ if(d>1300)in[i]=0; continue; }
     if(d+r>Rg){double th=fmod(atan2(*y,*x)-a0-om*t,6.283185307); if(th<0)th+=6.283185307; double e=asin(r/Rg)*.7;
       if(th>e&&th<gap-e&&t<tend){ if(d>Rg){in[i]=2; EV(t,1,i,*x,*y,fam[i]); if(n+kb>maxb){*full=1;return ne;} for(int j=0;j<kb;j++){double z=RND*6.2831853; p[2*n]=8*cos(z);p[2*n+1]=8*sin(z);v[2*n]=640*cos(z);v[2*n+1]=640*sin(z);in[n]=1;fam[n]=fam[i];n++;}} }
       else{double nx=*x/d,ny=*y/d,vn=*a*nx+*b*ny; if(vn>0){*a-=2*vn*nx;*b-=2*vn*ny;*a+=-ny*om*60;*b+=nx*om*60;double z=sqrt(*a**a+*b**b);*a*=700/z;*b*=700/z; EV(t,0,i,*x,*y,vn);} *x=nx*(Rg-r);*y=ny*(Rg-r);}}}}
  } return ne; }
