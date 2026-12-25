// Erosi: 1) aliran sungai (stream power, implisit) membentuk lembah bercabang, 2) tetes hujan mengukir alur halus, 3) longsoran lereng.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef float f;static int W,H;
static uint64_t s=88172645463325252ull;static inline f rn(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>40)/(f)(1<<24);}
static f*rd(const char*n,int m){f*a=malloc(m*4);FILE*q=fopen(n,"rb");if(!q||fread(a,4,m,q)!=(size_t)m){printf("gagal %s\n",n);exit(1);}fclose(q);return a;}
static void wr(const char*n,f*a,int m){FILE*q=fopen(n,"wb");fwrite(a,4,m,q);fclose(q);}
static int cmp(const void*a,const void*b,void*c){f*h=c;f x=h[*(int*)a],y=h[*(int*)b];return x<y?-1:x>y;}
int main(int c,char**v){
  // erosi mode W H dx h.f32 w.f32(bobot erosi 0..1) out.f32 ...
  char m=v[1][0];W=atoi(v[2]);H=atoi(v[3]);f dx=atof(v[4]);int N=W*H;f*h=rd(v[5],N),*w=rd(v[6],N);
  if(m=='a'){ // aliran: iterasi, k, m, difusi
    int it=atoi(v[8]);f K=atof(v[9]),ex=atof(v[10]),D=atof(v[11]);f*u=malloc(N*4),*A=malloc(N*4),*t=malloc(N*4);memcpy(u,h,N*4);f*ha=rd("keras.f32",N);{f*h0=rd("awal.f32",N);memcpy(h,h0,N*4);}int*o=malloc(N*4),*r=malloc(N*4);f*L=malloc(N*4);
    int*cnt=malloc(65537*4),*key=malloc(N*4);
    for(int q=0;q<it;q++){
      f lo=1e9,hi=-1e9;for(int i=0;i<N;i++){if(h[i]<lo)lo=h[i];if(h[i]>hi)hi=h[i];}
      // urut naik (radix 16 bit cukup)
      memset(cnt,0,65537*4);f sc=65535/(hi-lo+1e-6);for(int i=0;i<N;i++){key[i]=(int)((h[i]-lo)*sc);cnt[key[i]+1]++;}for(int i=0;i<65536;i++)cnt[i+1]+=cnt[i];for(int i=0;i<N;i++)o[cnt[key[i]]++]=i;
      for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x,b=i;f bs=0,bl=1;for(int dy=-1;dy<=1;dy++)for(int dxx=-1;dxx<=1;dxx++){int X=x+dxx,Y=y+dy;if((!dxx&&!dy)||X<0||Y<0||X>=W||Y>=H)continue;int j=Y*W+X;f l=dxx&&dy?1.41421356f:1,sl=(h[i]-h[j])/l*(1+.35f*rn());if(sl>bs){bs=sl;b=j;bl=l;}}r[i]=b;L[i]=bl*dx;A[i]=dx*dx;}
      for(int k=N-1;k>=0;k--){int i=o[k];if(r[i]!=i)A[r[i]]+=A[i];}
      f dt=1;for(int k=0;k<N;k++){int i=o[k];if(h[i]<=0||w[i]<=0)continue;f up=u[i]/it*1.0f;if(r[i]==i){h[i]+=up*w[i];continue;}f e=K*ha[i]*w[i]*powf(A[i],ex)*dt/L[i];h[i]=(h[i]+up*w[i]+e*h[r[i]])/(1+e);}
      if(D>0){memcpy(t,h,N*4);for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;if(w[i]>0)h[i]=t[i]+D*w[i]*(t[i-1]+t[i+1]+t[i-W]+t[i+W]-4*t[i]);}}
    }
    wr(v[7],h,N);wr("alir.f32",A,N);
  }else if(m=='t'){ // tetes: jumlah, jari-jari
    int n=atoi(v[8]);int R=atoi(v[9]);f cap=atof(v[10]),er=atof(v[11]),dep=.25,ev=.012,iner=.08,minS=.01;f*fl=calloc(N,4);
    int bn=0;int bo[400];f bw[400],ws=0;for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){f d=sqrtf(x*x+y*y);if(d<R){bo[bn]=y*W+x;bw[bn]=R-d;ws+=R-d;bn++;}}for(int i=0;i<bn;i++)bw[i]/=ws;
    for(int q=0;q<n;q++){f x,y;int tr=0;do{x=R+2+rn()*(W-2*R-5);y=R+2+rn()*(H-2*R-5);}while((h[(int)y*W+(int)x]<.6f||w[(int)y*W+(int)x]<.05f)&&++tr<60);f dxv=0,dyv=0,sp=1,wa=1,se=0;
      for(int k=0;k<110;k++){int X=x,Y=y,i=Y*W+X;f u=x-X,z=y-Y;f a=h[i],b=h[i+1],cc=h[i+W],d=h[i+W+1];f gx=(b-a)*(1-z)+(d-cc)*z,gy=(cc-a)*(1-u)+(d-b)*u,ho=a*(1-u)*(1-z)+b*u*(1-z)+cc*(1-u)*z+d*u*z;dxv=dxv*iner-gx*(1-iner);dyv=dyv*iner-gy*(1-iner);f l=sqrtf(dxv*dxv+dyv*dyv);if(l<1e-6f)break;dxv/=l;dyv/=l;f nx=x+dxv,ny=y+dyv;if(nx<R+1||ny<R+1||nx>W-R-3||ny>H-R-3)break;int j=(int)ny*W+(int)nx;f p=nx-(int)nx,t=ny-(int)ny,hn=h[j]*(1-p)*(1-t)+h[j+1]*p*(1-t)+h[j+W]*(1-p)*t+h[j+W+1]*p*t,dh=hn-ho;f C=fmaxf(-dh/dx,minS)*sp*wa*cap;fl[i]+=wa;
        if(se>C||dh>0){f am=dh>0?fminf(dh,se):(se-C)*dep;se-=am;am*=w[i];h[i]+=am*(1-u)*(1-z);h[i+1]+=am*u*(1-z);h[i+W]+=am*(1-u)*z;h[i+W+1]+=am*u*z;}
        else{f am=fminf((C-se)*er,-dh)*w[i];for(int g=0;g<bn;g++){h[i+bo[g]]-=am*bw[g];}se+=am;}
        sp=sqrtf(fmaxf(0,sp*sp-dh*4/ dx*.25f));sp=fminf(sp,6);wa*=1-ev;x=nx;y=ny;if(hn<.15f)break;}}
    wr(v[7],h,N);wr("tetes.f32",fl,N);
  }else if(m=='l'){ // longsor: iterasi, sudut
    int it=atoi(v[8]);f tn=atof(v[9])*dx;f*t=malloc(N*4);for(int q=0;q<it;q++){memcpy(t,h,N*4);for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;if(w[i]<=0)continue;int J[4]={i-1,i+1,i-W,i+W};f g=0;for(int k=0;k<4;k++){f d=t[i]-t[J[k]];if(d>tn)g-=(d-tn)*.22f;else if(d<-tn)g+=(-d-tn)*.22f;}h[i]=t[i]+g*w[i];}}wr(v[7],h,N);
  }
  return 0;}
