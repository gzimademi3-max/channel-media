// Schnelle Zeichenhelfer fuer glowkit.py. Rechnet bitgenau wie die fruehere numpy-Fassung (float32, abschneiden) -> gleiches Bild, nur schneller.
#include <stdint.h>
// Sprite (RGBA, Zeilenabstand ss) mit Deckkraft a (schon durch 255 geteilt) auf RGB-Bild (Zeilenabstand rs)
void blit_rgba(uint8_t*restrict R,long rs,const uint8_t*restrict S,long ss,int h,int w,float a){
  for(int y=0;y<h;y++){ uint8_t*r=R+y*rs; const uint8_t*s=S+y*ss;
    for(int x=0;x<w;x++,r+=3,s+=4){ if(!s[3])continue; float al=(float)s[3]*a,q=1.0f-al; r[0]=(uint8_t)(int)((float)r[0]*q+(float)s[0]*al); r[1]=(uint8_t)(int)((float)r[1]*q+(float)s[1]*al); r[2]=(uint8_t)(int)((float)r[2]*q+(float)s[2]*al);} } }
// Flaeche mit Faktor je Pixel abdunkeln (M = h*w Faktoren)
void darken(uint8_t*restrict R,long rs,const float*restrict M,int h,int w){
  for(int y=0;y<h;y++){ uint8_t*r=R+y*rs; const float*m=M+(long)y*w; for(int x=0;x<w;x++,r+=3){ float q=m[x]; r[0]=(uint8_t)(int)((float)r[0]*q); r[1]=(uint8_t)(int)((float)r[1]*q); r[2]=(uint8_t)(int)((float)r[2]*q);} } }
