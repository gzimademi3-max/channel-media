#include <math.h>
#define EV(T,A,I,X,Y,V) do{ if(ne<maxe){double*e=ev+6*ne++; e[0]=T;e[1]=A;e[2]=I;e[3]=X;e[4]=Y;e[5]=V;} }while(0)
int country(int k,double r,double R0,double Rm,double sr,double om,double a0,const double*gap,double*p,double*v,int frames,int sub,double g,double*out,double*ev,int maxe,int*left,int quick){   // quick=1: nur Suche, hoert beim Sieger auf oder bricht ab (left=-1), sobald country_glow.Battle den Lauf sicher verwirft; quick=2: es gibt schon einen guten Lauf, nur noch gute zaehlen
  double to=-1; double dt=1.0/(30.0*sub); int ne=0,in[32],n=k; double last[32]; for(int i=0;i<k;i++){in[i]=1;last[i]=-1;} double gp=gap[k];
  for(int f=0;f<frames;f++){ for(int i=0;i<k;i++){out[(f*k+i)*2]=p[2*i];out[(f*k+i)*2+1]=p[2*i+1];} out[frames*k*2+f]=gp;
   for(int q=0;q<sub;q++){ double t=(f*sub+q+1)*dt; if(t<.35) continue; double Rg=R0-sr*t; if(Rg<Rm)Rg=Rm; if((quick&&t>20)||(quick==2&&(t>18.5||(to<0?t>2.8:t>to+4.21)))){*left=-1;return ne;} double tg=gap[n]; gp+=(tg-gp)*dt*3; if(n==1) {gp+= (0-gp)*dt*9;}
    for(int i=0;i<k;i++){ double*x=p+2*i,*y=x+1,*a=v+2*i,*b=a+1; *b+=(in[i]?g:1900)*dt; *x+=*a*dt;*y+=*b*dt; if(!in[i])continue; double d=sqrt(*x**x+*y**y);
      if(d+r>Rg){ double th=fmod(atan2(*y,*x)-a0-om*t,6.283185307); if(th<0)th+=6.283185307; double m=asin(r/Rg)*.8;
        if(th>m&&th<gp-m){ if(d>Rg+r*.2&&n>1){in[i]=0;n--;EV(t,2,i,*x,*y,n); if(quick==2&&to<0&&t<=.8){*left=-1;return ne;} to=t; if(quick&&n==1){*left=1;return ne;}} }
        else { double nx=*x/d,ny=*y/d,vn=*a*nx+*b*ny; if(d>Rg){ /* Kante der Luecke */ } if(vn>0){*a-=2*vn*nx;*b-=2*vn*ny; double w=om*Rg*.22; *a+=-ny*w;*b+=nx*w; double s=sqrt(*a**a+*b**b),want=650+16*(k-n); *a*=want/s;*b*=want/s; if(t-last[i]>.06){last[i]=t;EV(t,0,i,*x+nx*r,*y+ny*r,vn);}}
          *x=nx*(Rg-r);*y=ny*(Rg-r);} } }
    for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){ if(!in[i]||!in[j])continue; double nx=p[2*j]-p[2*i],ny=p[2*j+1]-p[2*i+1],d=sqrt(nx*nx+ny*ny); if(d>=2*r||d<1e-9)continue; nx/=d;ny/=d; double o=(2*r-d)/2;
      p[2*i]-=nx*o;p[2*i+1]-=ny*o;p[2*j]+=nx*o;p[2*j+1]+=ny*o; double rv=(v[2*j]-v[2*i])*nx+(v[2*j+1]-v[2*i+1])*ny; if(rv<0){double J=-.98*rv; v[2*i]-=J*nx;v[2*i+1]-=J*ny;v[2*j]+=J*nx;v[2*j+1]+=J*ny; if(t-last[i]>.06){last[i]=t;EV(t,1,i,p[2*i]+nx*r,p[2*i+1]+ny*r,-rv);}}}
   }} *left=n; return ne; }
