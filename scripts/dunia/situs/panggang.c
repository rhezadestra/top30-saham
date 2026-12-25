// panggang tri.f32 nt q.f32 nq lampu.f32 nl sinar out.f32 : keterbukaan langit (AO) dan cahaya lampu per titik
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef float f;typedef struct{f lo[3],hi[3];int a,b;}N;static f*T;static int*I;static N*B;static int nb=0;static f*Ce;
static f*rd(const char*n,int m){f*a=malloc(m*4+4);FILE*q=fopen(n,"rb");if(!q||fread(a,4,m,q)!=(size_t)m){fprintf(stderr,"baca %s\n",n);exit(1);}fclose(q);return a;}
static int ax;static int cmp(const void*a,const void*b){f x=Ce[*(int*)a*3+ax],y=Ce[*(int*)b*3+ax];return x<y?-1:x>y;}
static int bv(int a,int b){int k=nb++;N*n=&B[k];for(int i=0;i<3;i++){n->lo[i]=1e9;n->hi[i]=-1e9;}f cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};for(int i=a;i<b;i++){f*t=T+I[i]*9;for(int j=0;j<9;j++){if(t[j]<n->lo[j%3])n->lo[j%3]=t[j];if(t[j]>n->hi[j%3])n->hi[j%3]=t[j];}for(int j=0;j<3;j++){f c=Ce[I[i]*3+j];if(c<cl[j])cl[j]=c;if(c>ch[j])ch[j]=c;}}
 if(b-a<=4){n->a=-a-1;n->b=b;return k;}int x=0;for(int j=1;j<3;j++)if(ch[j]-cl[j]>ch[x]-cl[x])x=j;ax=x;int m=(a+b)/2;
 // belah tengah ruang, jatuh ke median bila timpang
 f c=.5f*(cl[x]+ch[x]);int i=a,j=b-1;while(i<=j){if(Ce[I[i]*3+x]<c)i++;else{int t=I[i];I[i]=I[j];I[j]=t;j--;}}if(i-a<(b-a)/10||b-i<(b-a)/10){qsort(I+a,b-a,4,cmp);i=m;}
 int l=bv(a,i),r=bv(i,b);B[k].a=l;B[k].b=r;return k;}
static int hit(const f*o,const f*d,f tm){f iv[3]={1/(fabsf(d[0])<1e-8f?1e-8f:d[0]),1/(fabsf(d[1])<1e-8f?1e-8f:d[1]),1/(fabsf(d[2])<1e-8f?1e-8f:d[2])};int st[64],s=0;st[s++]=0;while(s){N*n=&B[st[--s]];f a=0,b=tm;for(int i=0;i<3;i++){f u=(n->lo[i]-o[i])*iv[i],v=(n->hi[i]-o[i])*iv[i];if(u>v){f t=u;u=v;v=t;}if(u>a)a=u;if(v<b)b=v;}if(a>b)continue;
  if(n->a<0){for(int i=-n->a-1;i<n->b;i++){f*t=T+I[i]*9;f e1[3]={t[3]-t[0],t[4]-t[1],t[5]-t[2]},e2[3]={t[6]-t[0],t[7]-t[1],t[8]-t[2]},p[3]={d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]};f D=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(fabsf(D)<1e-12f)continue;D=1/D;f q[3]={o[0]-t[0],o[1]-t[1],o[2]-t[2]};f u=(q[0]*p[0]+q[1]*p[1]+q[2]*p[2])*D;if(u<0||u>1)continue;f r[3]={q[1]*e1[2]-q[2]*e1[1],q[2]*e1[0]-q[0]*e1[2],q[0]*e1[1]-q[1]*e1[0]};f v=(d[0]*r[0]+d[1]*r[1]+d[2]*r[2])*D;if(v<0||u+v>1)continue;f z=(e2[0]*r[0]+e2[1]*r[1]+e2[2]*r[2])*D;if(z>1e-4f&&z<tm)return 1;}}
  else{st[s++]=n->a;st[s++]=n->b;}}return 0;}
int main(int c,char**v){int nt=atoi(v[2]),nq=atoi(v[4]),nl=atoi(v[6]),K=atoi(v[7]);T=rd(v[1],nt*9);f*Q=rd(v[3],nq*6),*L=rd(v[5],nl*5);Ce=malloc(nt*12);I=malloc(nt*4);for(int i=0;i<nt;i++){I[i]=i;for(int j=0;j<3;j++)Ce[i*3+j]=(T[i*9+j]+T[i*9+3+j]+T[i*9+6+j])/3;}B=malloc(sizeof(N)*(nt*2+8));if(nt)bv(0,nt);f*O=malloc(nq*8);
 #pragma omp parallel for schedule(dynamic,256)
 for(int q=0;q<nq;q++){f*p=Q+q*6,*n=p+3;f a[3]={fabsf(n[0])<.9f?1:0,fabsf(n[0])<.9f?0:1,0};f t[3]={n[1]*a[2]-n[2]*a[1],n[2]*a[0]-n[0]*a[2],n[0]*a[1]-n[1]*a[0]};f l=1/sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]+1e-12f);t[0]*=l;t[1]*=l;t[2]*=l;f b[3]={n[1]*t[2]-n[2]*t[1],n[2]*t[0]-n[0]*t[2],n[0]*t[1]-n[1]*t[0]};f o[3]={p[0]+n[0]*.012f,p[1]+n[1]*.012f+.002f,p[2]+n[2]*.012f};f s=0,j=fmodf(sinf(q*12.9898f)*43758.5453f,1);if(j<0)j+=1;
  for(int i=0;i<K;i++){f u=(i+.5f)/K,w=6.2831853f*(i*.61803399f+j),r=sqrtf(u),z=sqrtf(1-u);f d[3];for(int k=0;k<3;k++)d[k]=t[k]*cosf(w)*r+b[k]*sinf(w)*r+n[k]*z;if(d[1]<-.02f){s+=.32f*(hit(o,d,3.f)?.6f:1.f);continue;}if(hit(o,d,30))s+=.13f;else s+=1;}
  O[q*2]=s/K;f e=0;for(int i=0;i<nl;i++){f*g=L+i*5;f d[3]={g[0]-o[0],g[1]-o[1],g[2]-o[2]},r=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);if(r>g[4])continue;for(int k=0;k<3;k++)d[k]/=r;f cs=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];if(cs<=0)continue;if(hit(o,d,r-.12f))continue;f fa=1-r/g[4];e+=g[3]*cs*fa*fa/(r*r+.06f);}O[q*2+1]=e;}
 FILE*g=fopen(v[8],"wb");fwrite(O,8,nq,g);return 0;}
