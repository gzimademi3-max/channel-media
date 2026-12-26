// Fadenskulptur: Block -> Schnitzen -> Glatt -> Faden -> erwacht.  s A B STEP  (Bilder A..B als rgb24 nach stdout)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 1080
#define HH 1920
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));} static inline V nrm(V a){return mul(a,1.f/(len(a)+1e-9f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float su(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static inline float smx(float a,float b,float k){return -su(-a,-b,k);}
static inline unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static inline float h3(int a,int b,int c){return (hs(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static float ns(V p){int a=floorf(p.x),b=floorf(p.y),c=floorf(p.z);float x=p.x-a,y=p.y-b,z=p.z-c;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define L(a,b,t) ((a)+((b)-(a))*(t))
 return L(L(L(h3(a,b,c),h3(a+1,b,c),x),L(h3(a,b+1,c),h3(a+1,b+1,c),x),y),L(L(h3(a,b,c+1),h3(a+1,b,c+1),x),L(h3(a,b+1,c+1),h3(a+1,b+1,c+1),x),y),z);}
static float ell(V p,V r){V a=v(p.x/r.x,p.y/r.y,p.z/r.z),b=v(a.x/r.x,a.y/r.y,a.z/r.z);float k=len(a);return k*(k-1)/(len(b)+1e-6f);}
static float cap(V p,V a,V b,float ra,float rb){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-(ra+(rb-ra)*h);}
#define EX .225f
#define EY .36f
#define EZ .345f
#define ER .165f
static float owl(V p){V q=p;q.x=fabsf(p.x);
 float d=ell(sub(p,v(0,-.66f,-.02f)),v(.60f,.74f,.50f));
 d=su(d,ell(sub(p,v(0,.33f,0)),v(.60f,.47f,.47f)),.16f);
 d=su(d,ell(sub(q,v(.55f,-.68f,-.06f)),v(.17f,.58f,.36f)),.05f);
 d=su(d,cap(q,v(.34f,.60f,.08f),v(.54f,1.02f,.0f),.15f,.012f),.10f);
 // Gesichtsscheiben
 {V c=sub(q,v(EX+.015f,EY-.01f,.40f));float r=sqrtf(c.x*c.x+c.y*c.y);(void)r;V dc=c;dc.z=c.z+.13f+.30f*mx(0,c.x);d=su(d,ell(dc,v(.315f,.315f,.165f)),.045f);V bw=sub(q,v(EX+.02f,EY,.73f));bw.z+=.30f*mx(0,c.x);d=smx(d,-(len(bw)-.325f),.045f);}
 d=su(d,cap(q,v(.0f,.40f,.50f),v(.36f,.63f,.36f),.05f,.02f),.06f);
 float bk=cap(p,v(0,.33f,.47f),v(0,.20f,.60f),.065f,.055f);bk=su(bk,cap(p,v(0,.20f,.60f),v(0,.06f,.585f),.055f,.008f),.03f);d=su(d,bk,.025f);
 // Augenhoehle
 d=smx(d,-(len(sub(q,v(EX,EY,EZ)))-ER-.004f),.012f);
 // Federn auf Brust und Fluegeln
 if(p.y<-.02f){float row=p.y*11,sft=((int)floorf(row)&1)*.5f,a=atan2f(p.x,p.z+.02f)*5.2f+sft;float fx=a-floorf(a)-.5f,fy=row-floorf(row);d-=.020f*ss(-.02f,-.2f,p.y)*(1-fy)*(1-2.2f*fx*fx)-.006f;}
 return mx(d*.85f,-1.16f-p.y);}
static float block(V p){V q=v(fabsf(p.x)-.80f+.05f,fabsf(p.y+.04f)-1.13f+.05f,fabsf(p.z-.02f)-.72f+.05f);V m=v(mx(q.x,0),mx(q.y,0),mx(q.z,0));return len(m)+mn(mx(q.x,mx(q.y,q.z)),0)-.05f+.012f*(ns(mul(p,9))-.5f);}
#define NX 201
#define NY 251
#define NZ 201
#define G .01f
#define ID(i,j,k) (((k)*NY+(j))*NX+(i))
static float *H,*B,*D,*O,*O2;static unsigned short*C1,*C2,*C3;
static float smp(const float*g,V p){float x=(p.x+1)/G,y=(p.y+1.25f)/G,z=(p.z+1)/G;x=cl(x,0,NX-1.001f);y=cl(y,0,NY-1.001f);z=cl(z,0,NZ-1.001f);int i=x,j=y,k=z;x-=i;y-=j;z-=k;const float*a=g+ID(i,j,k);
 float c=L(L(a[0],a[1],x),L(a[NX],a[NX+1],x),y),e;a+=NX*NY;e=L(L(a[0],a[1],x),L(a[NX],a[NX+1],x),y);return L(c,e,z);}
static V grad(const float*g,V p,float e){return nrm(v(smp(g,v(p.x+e,p.y,p.z))-smp(g,v(p.x-e,p.y,p.z)),smp(g,v(p.x,p.y+e,p.z))-smp(g,v(p.x,p.y-e,p.z)),smp(g,v(p.x,p.y,p.z+e))-smp(g,v(p.x,p.y,p.z-e))));}
static V cc[3][4096];static int nc[3];static float ct[3][4096];static V cn[3][4096];
static void cells(int L0,float s,unsigned short*C){int nx=ceilf(2/s)+2,ny=ceilf(2.5f/s)+2;nc[L0]=nx*ny*nx;if(nc[L0]>4096)exit(9);
 for(int c=0;c<nc[L0];c++){int i=c%nx,j=c/nx%ny,k=c/nx/ny;cc[L0][c]=v(-1+(i-1+h3(i,j,k+L0*99))*s,-1.25f+(j-1+h3(i+50,j,k+L0*99))*s,-1+(k-1+h3(i,j+50,k+L0*99))*s);cn[L0][c]=nrm(v(h3(i,j,k+7)-.5f,h3(i,j,k+17)-.5f,h3(i,j,k+27)-.5f));ct[L0][c]=h3(i,j,k+37);}
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){V p=v(-1+i*G,-1.25f+j*G,-1+k*G);int a=(p.x+1)/s+1,b=(p.y+1.25f)/s+1,c=(p.z+1)/s+1;float bd=1e9;int bi=0;
  for(int z=c-1;z<=c+1;z++)for(int y=b-1;y<=b+1;y++)for(int x=a-1;x<=a+1;x++){if(x<0||y<0||z<0||x>=nx||y>=ny||z>=nx)continue;int id=(z*ny+y)*nx+x;V e=sub(p,cc[L0][id]);float dd=dot(e,e);if(dd<bd){bd=dd;bi=id;}}C[ID(i,j,k)]=bi;}}
// ---- Zeitplan (s)
#define T0 1.7f
#define P1 2.0f
#define P2 3.7f
#define P3 5.2f
#define SM 6.7f
#define PIN 7.7f
#define TH 8.3f
#define THE 13.6f
#define DARK 14.0f
#define OPEN 15.1f
#define DUR 19.5f
static float when(int l,int c){float y=(1.1f-cc[l][c].y)/2.3f;float a[3]={P1,P2,P3},d[3]={1.35f,1.2f,1.25f};return a[l]+d[l]*cl(.72f*y+.28f*ct[l][c],0,1);}
static void build(float t){float s=ss(SM,SM+.9f,t);
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int q=ID(i,j,k);float o=9;int c;V p=v(-1+i*G,-1.25f+j*G,-1+k*G);
  if(t>=P1){c=C1[q];if(t>when(0,c)){o=.21f+.5f*dot(cn[0][c],sub(p,cc[0][c]));o=cl(o,.12f,.34f);}c=C2[q];if(t>when(1,c)){o=.075f+.4f*dot(cn[1][c],sub(p,cc[1][c]));o=cl(o,.045f,.12f);}c=C3[q];if(t>when(2,c)){o=.012f+.35f*dot(cn[2][c],sub(p,cc[2][c]));o=cl(o,.0f,.03f);}}
  o*=1-s;O[q]=mn(o,.6f);}
 if(t<SM+.95f){int sd[3]={1,NX,NX*NY};for(int a=0;a<3;a++){for(int q=sd[a];q<NX*NY*NZ-sd[a];q++)O2[q]=.25f*(O[q-sd[a]]+O[q+sd[a]])+.5f*O[q];float*x=O;O=O2;O2=x;}}
 for(int q=0;q<NX*NY*NZ;q++)D[q]=mx(B[q],H[q]-O[q]);}
// ---- Faden
typedef struct{V a,b,n;float t,d,tone;int cop;}S;static S*sg;static int nsg;typedef struct{V p,n;float t;}P;static P*pin;static int np;
static float tone(V p,V*dir){V q=p;q.x=fabsf(p.x);float s=p.x<0?-1:1;*dir=v(p.x*.25f,-1,0);float n=ns(mul(p,7)),n2=ns(mul(p,19));
 V e=sub(q,v(EX,EY,EZ));float r=sqrtf(e.x*e.x+e.y*e.y);
 if(p.z>.28f&&p.y<.34f&&p.y>.03f&&q.x<.075f&&p.z>.42f){*dir=v(0,-1,.2f);return .97f;}
 if(p.z>.12f&&r<.335f){*dir=v(e.x*s,e.y,0);if(r<.215f)return 1.f;if(r>.27f)return .85f;return .22f+.25f*n2;}
 if(q.x>.30f&&p.y>.66f)return .95f-.3f*(q.x<.40f);
 if(p.z>.2f&&p.y>.42f&&p.y<.78f){float l=fabsf(p.y-(.42f+.72f*q.x));if(l<.075f){*dir=v(s,.7f,0);return .05f;}}
 if(p.y>.0f)return .45f+.5f*n;
 if(q.x>.47f)return .62f+.35f*n;
 float row=p.y*11,fy=row-floorf(row);if(p.y>-.14f)return .10f+.25f*n;return (fy<.34f?.92f:.16f+.2f*n2);}
static int cmp(const void*a,const void*b){float x=((S*)a)->t,y=((S*)b)->t;return x<y?-1:x>y;}
static void weave(){int N=17000;pin=malloc(N*sizeof(P));sg=malloc(N*16*sizeof(S));int gx=64;int*hd=malloc(gx*gx*gx*4),*nx=malloc(N*4);memset(hd,255,gx*gx*gx*4);unsigned r=1;
#define RN ((r=hs(r+0x9e3779b9u))&0xffffff)/16777216.f
#define CELL(p) ({int a=cl((p.x+1)/2*gx,0,gx-1),b=cl((p.y+1.25f)/2.5f*gx,0,gx-1),c=cl((p.z+1)/2*gx,0,gx-1);(c*gx+b)*gx+a;})
 for(int tr=0;tr<900000&&np<N;tr++){V p;p.x=RN*2-1;p.y=RN*2.4f-1.2f;p.z=RN*2-1;float d=smp(H,p);if(fabsf(d)>.09f)continue;for(int i=0;i<5;i++){V g=grad(H,p,.008f);p=sub(p,mul(g,smp(H,p)));}if(fabsf(smp(H,p))>.004f||p.y<-1.13f)continue;
  V q=p;q.x=fabsf(p.x);float re=len(sub(q,v(EX,EY,EZ+.1f)));if(len(sub(q,v(EX,EY,EZ)))<ER+.006f)continue;float md=re<.36f?.0125f:p.y>0?.0185f:.0205f;int ok=1,c=CELL(p);
  for(int z=-1;z<=1&&ok;z++)for(int y=-1;y<=1&&ok;y++)for(int x=-1;x<=1&&ok;x++){int k=c+(z*gx+y)*gx+x;if(k<0||k>=gx*gx*gx)continue;for(int i=hd[k];i>=0;i=nx[i])if(len(sub(pin[i].p,p))<md){ok=0;break;}}
  if(!ok)continue;pin[np].p=p;pin[np].n=grad(H,p,.012f);pin[np].t=PIN+.75f*(1-(p.y+1.15f)/2.2f)*.8f+.12f*RN;nx[np]=hd[c];hd[c]=np++;}
 for(int i=0;i<np;i++){V p=pin[i].p,dir;float to=tone(p,&dir);dir=sub(dir,mul(pin[i].n,dot(dir,pin[i].n)));dir=nrm(dir);int c=CELL(p),nb[400],m=0;float sc[400];
  for(int z=-2;z<=2;z++)for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){int k=c+(z*gx+y)*gx+x;if(k<0||k>=gx*gx*gx)continue;for(int j=hd[k];j>=0;j=nx[j])if(j!=i&&m<400){V e=sub(pin[j].p,p);float l=len(e);if(l>.085f||dot(pin[j].n,pin[i].n)<.45f)continue;nb[m]=j;sc[m++]=l*(1.7f-1.2f*fabsf(dot(e,dir))/l)+.012f*RN;}}
  int want=2+(int)(to*to*11+RN);for(int w=0;w<want&&w<m;w++){int b=w;for(int j=w+1;j<m;j++)if(sc[j]<sc[b])b=j;float f=sc[b];sc[b]=sc[w];sc[w]=f;int q=nb[b];nb[b]=nb[w];nb[w]=q;
   S*s=&sg[nsg++];s->a=add(p,mul(pin[i].n,.009f+.004f*RN));s->b=add(pin[q].p,mul(pin[q].n,.009f+.004f*RN));s->tone=to;s->n=pin[i].n;float h=(p.y+1.15f)/2.2f;s->t=TH+(THE-TH-.25f)*cl(.06f+.80f*h+.14f*(w/(float)want)+.08f*(RN-.5f),0,1);s->d=.10f+.08f*RN;s->cop=(RN<.10f);}}
 qsort(sg,nsg,sizeof(S),cmp);fprintf(stderr,"Naegel %d Faeden %d\n",np,nsg);}
// ---- Kamera / Bild
static V co,cu,cr,cf;static float foc;static float ang,twist,lidO,dim,gx_,gy_;static V Lk;
static inline float tw(float y){return twist*ss(-.12f,.10f,y);}
static inline V rot(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}
static inline V toO(V p){return rot(p,-ang-tw(p.y));} static inline V toW(V p){return rot(p,ang+tw(p.y));}
static float fld(V w){if(w.y<-1.26f||w.y>1.26f)return .2f;V p=toO(w);float e=mx(fabsf(p.x)-.98f,fabsf(p.z)-.98f);if(e>0)return e+.05f;return smp(D,p);}
static float zb[W*HH];static float img[W*HH][3];
static float tm;static float glow;
static V eyec(int s){return v(s*EX,EY,EZ);}
static V shade(V o,V d,float*z){ // Weltkoordinaten
 float t=0,hit=-1;V p;*z=1e9;
 // Kugelhuelle
 {V c=sub(o,v(0,0,0));float b=dot(c,d),q=b*b-(dot(c,c)-1.75f*1.75f);if(q>0){float s=sqrtf(q);t=mx(0,-b-s);float te=-b+s;for(int i=0;i<140&&t<te;i++){p=add(o,mul(d,t));float f=fld(p);if(f<.0012f){hit=t;break;}t+=mx(f*.72f,.0022f);}}}
 // Augen
 int eye=0;V en,ep;if(tm>SM+.6f||tm<T0)for(int s=-1;s<=1;s+=2){V c=toW(eyec(s));V e=sub(o,c);float b=dot(e,d),q=b*b-(dot(e,e)-ER*ER);if(q>0){float h=-b-sqrtf(q);if(h>0&&(hit<0||h<hit)){hit=h;eye=s;ep=add(o,mul(d,h));en=nrm(sub(ep,c));}}}
 // Tisch
 float tp=(-1.165f-o.y)/d.y;int tab=0;if(tp>0&&(hit<0||tp<hit)){V q=add(o,mul(d,tp));if(q.x*q.x+q.z*q.z<1.12f*1.12f){hit=tp;tab=1;eye=0;}else if(tp<30&&hit<0){tab=2;}}
 float amb=.21f*(1-.55f*dim),key=.98f*(1-.62f*dim);
 if(hit<0){ // Hintergrund
  V q=add(o,mul(d,6/(-d.z*0+1)));float r=(q.x*q.x*.06f+(q.y-.5f)*(q.y-.5f)*.035f);float g=expf(-r*1.4f)*(1-.6f*dim);V c=v(.018f+.055f*g,.035f+.105f*g,.045f+.125f*g);
  if(tab==2){V w=add(o,mul(d,tp));float rr=sqrtf(w.x*w.x+w.z*w.z);float sh=1-.6f*expf(-(rr-1.1f)*2.2f);float g2=expf(-rr*.28f)*(1-.6f*dim);c=mul(v(.30f,.20f,.13f),.75f*sh*g2+.05f);float st=ns(v(w.x*1.2f,0,w.z*9));c=mul(c,.8f+.35f*st);}
  return c;}
 *z=hit;p=add(o,mul(d,hit));V n,al;float spec=0,gl=20,wrap=0;V em=v(0,0,0);
 if(tab==1){n=v(0,1,0);float rr=sqrtf(p.x*p.x+p.z*p.z);V q=rot(p,-ang);float g=ns(v(q.x*2.5f,1,q.z*24))*.6f+ns(v(q.x*6,4,q.z*60))*.4f;al=mul(v(.52f,.34f,.20f),.62f+.6f*g);if(rr>1.06f)al=v(.10f,.09f,.09f);spec=.12f;
  if(tm>P1){float dd=ns(v(q.x*38,3,q.z*38)),a=ss(P1,SM,tm)*(1-ss(SM,SM+1.f,tm));if(dd>1-.42f*a)al=v(.86f,.84f,.76f);}}
 else if(eye){n=en;V c=toW(eyec(eye));V f=rot(v(gx_,gy_,1),ang+twist);f=nrm(f);V lo=rot(sub(ep,c),-ang-twist);
  float lid=lo.y/ER,ed=-1.1f+2.2f*0; // Lid: offen wenn lid < Rand
  float up=.62f*lidO+(1-lidO)*-.72f,ls=-.62f-.12f*lidO; up+= -.10f*lo.x*eye/ER; 
  if(tm>=T0&&tm<OPEN-.02f||lid>up||lid<ls){n=en;float st=ns(v(lo.x*60,lo.y*160,lo.z*30));al=mul(v(.17f,.14f,.13f),.45f+1.1f*st);if(lid<=up&&lid>ls&&tm>=T0&&tm<OPEN)al=mul(al,.55f);float e1=fabsf(lid-up);if(tm<T0||tm>=OPEN-.02f)if(e1<.07f)al=v(.02f,.02f,.02f);}
  else{float ca=dot(n,f),r=acosf(cl(ca,-1,1))/1.02f;V u=nrm(cross(v(0,1,0),f)),w=cross(f,u);float a=atan2f(dot(n,w),dot(n,u));float pu=.40f-.06f*glow;
   if(r<pu)al=v(.004f,.004f,.004f);else if(r<.93f){float k=(r-pu)/(.93f-pu);float fi=ns(v(a*13,r*3,eye))*.6f+ns(v(a*34,r*5,3))*.4f;al=mul(v(1.0f-.25f*k,.52f-.30f*k,.03f),.45f+.95f*fi);al=mul(al,ss(0,.08f,k)*(1-.75f*ss(.8f,1,k)));em=mul(al,.38f+.75f*glow);}else al=v(.05f,.035f,.03f);
   float shl=ss(up+.0f,up-.32f,lid);al=mul(al,.35f+.65f*shl);em=mul(em,.35f+.65f*shl);spec=1.3f;gl=240;}}
 else{V q=toO(p);V go=grad(D,q,.0085f);n=rot(go,ang+tw(p.y));float s=ss(SM+.1f,SM+.9f,tm);V b=mul(q,70);float bump=(tm<T0)?.03f:.16f*(1-s)+.035f*s;V bn=v(ns(b)-.5f,ns(add(b,v(31,7,3)))-.5f,ns(add(b,v(5,41,17)))-.5f);n=nrm(add(n,mul(bn,bump*2)));if(dot(n,d)>.2f)n=mul(n,-1);
  V foam=mul(v(.88f,.84f,.70f),.93f+.14f*ns(mul(q,60))),pl=v(.80f,.79f,.76f);al=add(mul(foam,1-s),mul(pl,s));wrap=.2f*(1-s);spec=.06f;}
 // Licht
 float nl=dot(n,Lk),sh=1;V r=sub(d,mul(n,2*dot(n,d)));
 if(nl>0||wrap>0){V q=add(p,mul(n,.012f));float tt=.01f;for(int i=0;i<34&&tt<2.6f;i++){float f=fld(add(q,mul(Lk,tt)));if(f<.0005f){sh=0;break;}sh=mn(sh,f*16/tt);tt+=cl(f*.8f,.012f,.2f);}}
 float ao=1;if(!eye){float a=0,w=1;for(int i=1;i<=4;i++){float h=.035f*i*i*.6f;a+=w*mx(0,h-fld(add(p,mul(n,h))));w*=.72f;}ao=cl(1-2.6f*a,.12f,1);}else ao=.8f;
 float df=mx(0,(nl+wrap)/(1+wrap))*sh*key;float rim=mx(0,dot(n,nrm(v(-.8f,.35f,-.55f))))*.55f*(1-.25f*dim),fil=mx(0,dot(n,nrm(v(-.7f,.1f,.7f))))*.22f;
 V c=v(al.x*(df*1.05f+amb*ao*.92f+rim*.55f*ao+fil*ao),al.y*(df*.98f+amb*ao*1.0f+rim*.85f*ao+fil*ao),al.z*(df*.86f+amb*ao*1.12f+rim*1.15f*ao+fil*1.1f*ao));
 float sp=powf(mx(0,dot(r,Lk)),gl)*spec*(eye?1.f:sh)*(1-.3f*dim);c=add(c,v(sp,sp*.97f,sp*.9f));if(eye&&spec>1){float s2=powf(mx(0,dot(r,nrm(v(-.6f,.5f,.75f)))),90)*.35f;c=add(c,v(s2*.7f,s2*.9f,s2));}
 return add(c,em);}
static inline int proj(V w,float*x,float*y,float*z){V e=sub(w,co);*z=dot(e,cf);if(*z<.05f)return 0;*x=W*.5f+foc*dot(e,cr)/ *z;*y=HH*.5f-foc*dot(e,cu)/ *z;return 1;}
static void line(V a,V b,V c,float wpx,float al){float x0,y0,z0,x1,y1,z1;if(!proj(a,&x0,&y0,&z0)||!proj(b,&x1,&y1,&z1))return;float dx=x1-x0,dy=y1-y0;float l=sqrtf(dx*dx+dy*dy);if(l<.3f||l>900)return;float w=mx(wpx,.55f),R=w*.5f+.7f;al*=mn(1,wpx/.55f);
 int xa=cl(mn(x0,x1)-R,0,W-1),xb=cl(mx(x0,x1)+R+1,0,W-1),ya=cl(mn(y0,y1)-R,0,HH-1),yb=cl(mx(y0,y1)+R+1,0,HH-1);float ux=dx/l,uy=dy/l;
 for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float px=x-x0,py=y-y0,s=px*ux+py*uy;if(s<-.5f||s>l+.5f)continue;float d=fabsf(px*uy-py*ux),k=cl(w*.5f+.5f-d,0,1);if(k<=0)continue;float z=z0+(z1-z0)*cl(s/l,0,1);int q=y*W+x;if(z>zb[q]+.02f)continue;k*=al;float hi=1+.7f*(1-2*d/(w+1));for(int c_=0;c_<3;c_++)img[q][c_]+=(((float*)&c)[c_]*hi-img[q][c_])*k;}}
static void tri(float*X,float*Y,float*Z,int a,int b,int c,V col){float ar=(X[b]-X[a])*(Y[c]-Y[a])-(Y[b]-Y[a])*(X[c]-X[a]);if(fabsf(ar)<.5f)return;int xa=cl(mn(X[a],mn(X[b],X[c])),0,W-1),xb=cl(mx(X[a],mx(X[b],X[c]))+1,0,W-1),ya=cl(mn(Y[a],mn(Y[b],Y[c])),0,HH-1),yb=cl(mx(Y[a],mx(Y[b],Y[c]))+1,0,HH-1);
 for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float u=((X[b]-x)*(Y[c]-y)-(Y[b]-y)*(X[c]-x))/ar,w=((X[c]-x)*(Y[a]-y)-(Y[c]-y)*(X[a]-x))/ar,q=1-u-w;if(u<0||w<0||q<0)continue;float z=u*Z[a]+w*Z[b]+q*Z[c];int i=y*W+x;if(z<zb[i]){zb[i]=z;img[i][0]=col.x;img[i][1]=col.y;img[i][2]=col.z;}}}
static void chips(float t){for(int l=0;l<3;l++)for(int c=0;c<nc[l];c++){float a=when(l,c),u=t-a;if(u<0||u>1.0f)continue;V p=cc[l][c];float hh=smp(H,p),bb=smp(B,p);if(l==0&&(bb>.02f||hh<.12f))continue;if(l==1&&(hh<.02f||hh>.24f))continue;if(l==2&&fabsf(hh)>.07f)continue;
 int m=l==0?5:l==1?2:1;for(int i=0;i<m;i++){V g=grad(H,p,.03f);V vel=add(mul(g,.9f+1.3f*h3(c,i,1)),v((h3(c,i,2)-.5f)*1.2f,.5f+1.3f*h3(c,i,3),(h3(c,i,4)-.5f)*1.2f));V q=toW(add(p,v((h3(c,i,5)-.5f)*.16f,(h3(c,i,6)-.5f)*.16f,(h3(c,i,7)-.5f)*.16f)));vel=rot(vel,ang);q=add(q,mul(vel,u));q.y-=3.4f*u*u;if(q.y<-1.13f)continue;float s=(l==0?.075f:l==1?.036f:.018f)*(.5f+h3(c,i,8));
  float r1=u*9*(h3(c,i,9)-.3f)+c,r2=u*7+i;V ax=rot(v(cosf(r1),sinf(r1),0),r2),ay=rot(v(-sinf(r1),cosf(r1),0),r2),az=cross(ax,ay);float X[8],Y[8],Z[8];int ok=1;for(int k=0;k<8;k++){V w=add(q,add(mul(ax,(k&1?s:-s)),add(mul(ay,(k&2?s*.6f:-s*.6f)),mul(az,(k&4?s*.8f:-s*.8f)))));ok&=proj(w,X+k,Y+k,Z+k);}if(!ok)continue;
  static const int F[6][4]={{0,1,3,2},{4,5,7,6},{0,1,5,4},{2,3,7,6},{0,2,6,4},{1,3,7,5}};V N[6]={mul(az,-1),az,mul(ay,-1),ay,mul(ax,-1),ax};for(int f=0;f<6;f++){if(dot(N[f],sub(q,co))>0)continue;float li=.28f+.95f*mx(0,dot(N[f],Lk));V cl_=mul(v(.88f,.83f,.68f),li);tri(X,Y,Z,F[f][0],F[f][1],F[f][2],cl_);tri(X,Y,Z,F[f][0],F[f][2],F[f][3],cl_);}}}}
static V mix(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static void camera(float t){V tg;float fov;
 if(t<T0){float u=t/T0;co=v(.42f-.10f*u,.40f,1.75f-.22f*u);tg=v(.135f,.35f,.35f);fov=24;}
 else{float a=ss(TH,TH+2.2f,t),b=ss(THE-1.2f,DARK+.5f,t),e=ss(OPEN+.5f,DUR,t);V p0=v(0,.55f,5.6f),t0=v(0,-.10f,0),p1=v(0,.45f+.5f*0,3.35f),t1=v(0,-.62f+1.05f*ss(TH+.3f,THE,t),0),p2=v(0,.42f,4.2f),t2=v(0,.12f,0),p3=v(0,.36f,2.75f),t3=v(0,.30f,.2f);co=mix(mix(mix(p0,p1,a),p2,b),p3,e);tg=mix(mix(mix(t0,t1,a),t2,b),t3,e);fov=44;co=add(co,v(.02f*sinf(t*1.3f),.015f*sinf(t*1.7f),0));}
 cf=nrm(sub(tg,co));cr=nrm(cross(cf,v(0,1,0)));cu=cross(cr,cf);foc=HH*.5f/tanf(fov*.5f*M_PI/180);}
static void frame(float t,unsigned char*out){tm=t;Lk=nrm(v(.62f,.72f,.62f));build(t<T0?99:t<PIN?t:99);
 twist=0;lidO=0;dim=0;glow=0;gx_=gy_=0;
 if(t<T0){ang=-.12f;float bl=ss(.95f,1.02f,t)*(1-ss(1.08f,1.18f,t));lidO=ss(-.35f,.32f,t)*(1-bl);gx_=.10f+.28f*(1-ss(.35f,.5f,t));gy_=.02f;dim=.35f;glow=.6f;}
 else{ang=.55f+.62f*(t-T0);float fin=ss(THE-1.4f,DARK+.6f,t);float full=.55f+.62f*(THE-1.4f-T0);float tgt=12.566370614f-.42f;if(t>THE-1.4f)full+=0;ang=ang*(1-fin)+tgt*fin;if(ang>tgt)ang=tgt;
  dim=ss(DARK,DARK+.8f,t)*.85f;glow=ss(OPEN,OPEN+.4f,t);float bl=ss(OPEN+1.05f,OPEN+1.12f,t)*(1-ss(OPEN+1.18f,OPEN+1.28f,t))+ss(OPEN+3.0f,OPEN+3.07f,t)*(1-ss(OPEN+3.13f,OPEN+3.23f,t));lidO=ss(OPEN,OPEN+.28f,t)*(1-bl);twist=.42f*ss(OPEN+.55f,OPEN+.8f,t)+0;gx_=.30f*ss(OPEN+.32f,OPEN+.42f,t)*(1-ss(OPEN+.6f,OPEN+.8f,t));}
 camera(t);
 for(int y=0;y<HH;y++)for(int x=0;x<W;x++){V d=nrm(add(cf,add(mul(cr,(x+.5f-W*.5f)/foc),mul(cu,(HH*.5f-y-.5f)/foc))));float z;V c=shade(co,d,&z);int q=y*W+x;zb[q]=z>1e8?1e9:z*dot(d,cf);img[q][0]=c.x;img[q][1]=c.y;img[q][2]=c.z;}
 // Kanten glaetten
 static unsigned char ed[W*HH];for(int y=1;y<HH-1;y++)for(int x=1;x<W-1;x++){int q=y*W+x;float a=zb[q],m=0,s=0;int o[4]={-1,1,-W,W};for(int i=0;i<4;i++){m=mx(m,fabsf(mn(zb[q+o[i]],50)-mn(a,50)));s=mx(s,fabsf(img[q+o[i]][1]-img[q][1]));}ed[q]=m>.02f||s>.10f;}
 for(int y=1;y<HH-1;y++)for(int x=1;x<W-1;x++){int q=y*W+x;if(!ed[q])continue;V c=v(img[q][0],img[q][1],img[q][2]);static const float o[3][2]={{.17f,.83f},{.83f,.67f},{.33f,.17f}};for(int i=0;i<3;i++){V d=nrm(add(cf,add(mul(cr,(x+o[i][0]-W*.5f)/foc),mul(cu,(HH*.5f-y-o[i][1])/foc))));float z;c=add(c,shade(co,d,&z));}c=mul(c,.25f);img[q][0]=c.x;img[q][1]=c.y;img[q][2]=c.z;}
 if(t>P1&&t<SM+1)chips(t);
 float tt=t<T0?99:t;
 if(tt>PIN){float px=foc*.0021f;
  for(int i=0;i<np;i++){if(tt<pin[i].t)continue;V a=toW(pin[i].p),n=rot(pin[i].n,ang+tw(pin[i].p.y));if(dot(n,sub(a,co))>0)continue;float pop=1+3*(1-ss(0,.15f,tt-pin[i].t));float z=dot(sub(a,co),cf);V b=add(a,mul(n,.013f*pop));float li=(.35f+.9f*mx(0,dot(n,Lk)))*(1-.55f*dim);line(a,b,mul(v(.62f,.60f,.56f),li),px*1.7f/z,1);}
  for(int i=0;i<nsg;i++){S*s=sg+i;if(tt<s->t)break;float u=cl((tt-s->t)/s->d,0,1);V a=toW(s->a),b=toW(mix(s->a,s->b,u));V n=rot(s->n,ang+tw(s->a.y));if(dot(n,nrm(sub(a,co)))>.25f)continue;float li=(.25f+1.0f*mx(0,dot(n,Lk)))*(1-.55f*dim);V c=s->cop?v(.55f,.26f,.09f):v(.050f,.045f,.050f);float z=dot(sub(a,co),cf);line(a,b,mul(c,li),px*(u<1?2.4f:1.f)/z,.93f);}}
 for(int q=0;q<W*HH;q++){int x=q%W,y=q/W;float vx=(x-W*.5f)/W,vy=(y-HH*.5f)/HH;float vg=1-.55f*(vx*vx*.9f+vy*vy*1.0f)*1.3f;for(int c=0;c<3;c++){float a=img[q][c]*vg*1.12f;a=a*(2.51f*a+.03f)/(a*(2.43f*a+.59f)+.14f);a=powf(cl(a,0,1),1/2.2f);out[q*3+c]=cl(a*255+h3(x,y,c)*.9f,0,255);}}}
int main(int n,char**a){int A=atoi(a[1]),E=atoi(a[2]),st=n>3?atoi(a[3]):1;H=malloc(NX*NY*NZ*4);B=malloc(NX*NY*NZ*4);D=malloc(NX*NY*NZ*4);O=calloc(NX*NY*NZ,4);O2=calloc(NX*NY*NZ,4);C1=malloc(NX*NY*NZ*2);C2=malloc(NX*NY*NZ*2);C3=malloc(NX*NY*NZ*2);
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){V p=v(-1+i*G,-1.25f+j*G,-1+k*G);H[ID(i,j,k)]=owl(p);B[ID(i,j,k)]=block(p);}
 cells(0,.34f,C1);cells(1,.21f,C2);cells(2,.17f,C3);weave();static unsigned char o[W*HH*3];for(int f=A;f<E;f+=st){frame(f/30.f,o);fwrite(o,1,sizeof o,stdout);}}
