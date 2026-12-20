// Schnelle Zeichenhelfer fuer glowkit.py. Rechnet bitgenau wie die fruehere numpy-Fassung (float32, abschneiden) -> gleiches Bild, nur schneller.
#include <stdint.h>
// Sprite (RGBA, Zeilenabstand ss) mit Deckkraft a (schon durch 255 geteilt) auf RGB-Bild (Zeilenabstand rs)
void blit_rgba(uint8_t*restrict R,long rs,const uint8_t*restrict S,long ss,int h,int w,float a){
  for(int y=0;y<h;y++){ uint8_t*r=R+y*rs; const uint8_t*s=S+y*ss;
    for(int x=0;x<w;x++,r+=3,s+=4){ if(!s[3])continue; float al=(float)s[3]*a,q=1.0f-al; r[0]=(uint8_t)(int)((float)r[0]*q+(float)s[0]*al); r[1]=(uint8_t)(int)((float)r[1]*q+(float)s[1]*al); r[2]=(uint8_t)(int)((float)r[2]*q+(float)s[2]*al);} } }
// Flaeche mit Faktor je Pixel abdunkeln (M = h*w Faktoren)
void darken(uint8_t*restrict R,long rs,const float*restrict M,int h,int w){
  for(int y=0;y<h;y++){ uint8_t*r=R+y*rs; const float*m=M+(long)y*w; for(int x=0;x<w;x++,r+=3){ float q=m[x]; r[0]=(uint8_t)(int)((float)r[0]*q); r[1]=(uint8_t)(int)((float)r[1]*q); r[2]=(uint8_t)(int)((float)r[2]*q);} } }
// Flaeche (Maske 0..255, Zeilenabstand w) mit fester Farbe einblenden: R*(1-al)+c*al, al=m*a (a schon durch 255 geteilt)
void box_rgb(uint8_t*restrict R,long rs,const uint8_t*restrict M,int h,int w,float c0,float c1,float c2,float a){
  for(int y=0;y<h;y++){ uint8_t*r=R+y*rs; const uint8_t*m=M+(long)y*w; for(int x=0;x<w;x++,r+=3){ float al=(float)m[x]*a,q=1.0f-al; r[0]=(uint8_t)(int)((float)r[0]*q+c0*al); r[1]=(uint8_t)(int)((float)r[1]*q+c1*al); r[2]=(uint8_t)(int)((float)r[2]*q+c2*al);} } }
// kingdom_relief.mapimg: erster groesster Wert ueber k Ebenen -> Index (wie np.argmax)
void argmax_k(const float*const*L,int k,long n,uint8_t*restrict out){
  for(long i=0;i<n;i++){ int b=0; float v=L[0][i]; for(int j=1;j<k;j++) if(L[j][i]>v){v=L[j][i];b=j;} out[i]=(uint8_t)b; } }
// kingdom_relief: Karte faerben (pal*shade, Aufblitzen, Grenzen) und mit Maske ins Bild setzen - gleiche float32-Rechnung wie numpy
void karte(uint8_t*restrict R,long rs,int h,int w,const uint8_t*restrict lab,const float*restrict pal,const float*restrict shade,const float*restrict flr,const float*restrict eab,const float*restrict mask,float wf0,float wf1,float wf2,float wb0,float wb1,float wb2){
  const float k42=0.42f,k125=1.25f,k85=0.85f;
  for(int y=0;y<h;y++){ uint8_t*r=R+y*rs; for(int x=0;x<w;x++,r+=3){ long i=(long)y*w+x; const float*p=pal+3*lab[i]; float sh=shade[i],fl=flr[i]*k42,q=1.0f-fl,ea=eab[i]*k125; ea=ea<0.0f?0.0f:ea; ea=ea>k85?k85:ea; float qe=1.0f-ea,m=mask[i],qm=1.0f-m;
    float wf[3]={wf0,wf1,wf2},wb[3]={wb0,wb1,wb2};
    for(int c=0;c<3;c++){ float v=p[c]*sh; v=v*q+wf[c]*fl; v=v*qe+wb[c]*ea; v=v<0.0f?0.0f:v; v=v>255.0f?255.0f:v; r[c]=(uint8_t)(int)((float)r[c]*qm+v*m);} } } }
// kingdom_relief.Island.start: gewichtetes Voronoi (wie numpy: argmin(d+w), bincount, w += (c - n/K) * f)
void voronoi(const double*restrict d,long n,int k,double*restrict w,int it,int*restrict own){
  long c[64];
  for(int i=0;i<it;i++){ for(int j=0;j<k;j++)c[j]=0;
    for(long p=0;p<n;p++){ int b=0; double v=d[p*k]+w[0]; for(int j=1;j<k;j++){double z=d[p*k+j]+w[j]; if(z<v){v=z;b=j;}} own[p]=b; c[b]++; }
    double f=i<160?.9:.3; for(int j=0;j<k;j++) w[j]+=((double)c[j]-(double)n/k)*f; } }   // own stammt wie frueher aus dem letzten Durchgang (vor dem letzten w-Schritt)
