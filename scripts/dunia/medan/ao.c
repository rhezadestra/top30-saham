#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef float f;int main(int c,char**v){int W=atoi(v[1]),H=atoi(v[2]);f st=atof(v[3]);int N=W*H;f*h=malloc(N*4),*o=malloc(N*4);FILE*q=fopen(v[4],"rb");if(fread(h,4,N,q)!=(size_t)N)return 1;fclose(q);enum{K=20,M=22};
for(int y=0;y<H;y++)for(int x=0;x<W;x++){f a=0,b=h[y*W+x];for(int k=0;k<K;k++){f t=(k+.5f*((x*7+y*13)&1))*6.2831853f/K,cx=cosf(t),cy=sinf(t),mx=0;for(int j=1;j<=M;j++){f r=.6f*powf(j,1.55f)/st;int X=x+cx*r,Y=y+cy*r;if(X<0||Y<0||X>=W||Y>=H)break;f g=(fmaxf(h[Y*W+X],0)-fmaxf(b,0))/(r*st);if(g>mx)mx=g;}f s=mx/sqrtf(1+mx*mx);a+=1-s*s;}o[y*W+x]=a/K;}
q=fopen(v[5],"wb");fwrite(o,4,N,q);return 0;}
