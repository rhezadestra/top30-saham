// sebar W H st peta(rapat) peta(tinggi pohon) jumlahMaks percobaan seed k out : lempar panah dengan jarak antar tajuk
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
typedef float f;static uint64_t s;static inline f rn(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>40)/(f)(1<<24);}
static f*rd(const char*n,int m){f*a=malloc(m*4);FILE*q=fopen(n,"rb");if(!q||fread(a,4,m,q)!=(size_t)m)exit(2);fclose(q);return a;}
int main(int c,char**v){int W=atoi(v[1]),H=atoi(v[2]);f st=atof(v[3]);f*d=rd(v[4],W*H),*t=rd(v[5],W*H);int M=atoi(v[6]);long T=atol(v[7]);s=atol(v[8])*2654435761ull+88172645463325252ull;f k=atof(v[9]);f*o=malloc(M*12);int n=0;
 f C=1.5;int gw=W*st/C+2,gh=H*st/C+2;int*hd=malloc(gw*gh*4),*nx=malloc(M*4);for(int i=0;i<gw*gh;i++)hd[i]=-1;
 for(long q=0;q<T&&n<M;q++){f x=rn()*(W-2)*st,z=rn()*(H-2)*st;int i=(int)(z/st+.5f)*W+(int)(x/st+.5f);f p=d[i];if(rn()>p)continue;f h=t[i]*(.72f+.56f*rn()*rn()+.18f*rn()),r=h*.44f;int a=x/C,b=z/C,ok=1;for(int y=b-2;y<=b+2&&ok;y++)for(int u=a-2;u<=a+2&&ok;u++){if(u<0||y<0||u>=gw||y>=gh)continue;for(int j=hd[y*gw+u];j>=0;j=nx[j]){f dx=o[j*3]-x,dz=o[j*3+1]-z,m=k*(r+o[j*3+2]*.44f)*(p<.35f?1.25f:1);if(dx*dx+dz*dz<m*m){ok=0;break;}}}
  if(!ok)continue;o[n*3]=x;o[n*3+1]=z;o[n*3+2]=h;nx[n]=hd[b*gw+a];hd[b*gw+a]=n;n++;}
 FILE*g=fopen(v[10],"wb");fwrite(o,12,n,g);fclose(g);printf("%d\n",n);return 0;}
