// Menghitung bentuk alami pulau (sebelum erosi) dari rumus lama supaya garis pantai, sungai, dan lahan tetap di tempatnya.
import fs from "fs";
const src=fs.readFileSync("/tmp/rw3.js","utf8").split("\n").slice(3,33).join("\n").replace(/const RF = [\s\S]*?matches;/,"const calm=()=>false;");
let code=src.replace("if (dr0 < 16 && h > -1.6)","NAT.v=h; if (dr0 < 16 && h > -1.6)");
const f=new Function("NAT",code+"\n return {rawH,coast,SL,RD,CT,cityD,dRiv,toW,fbm,vn,ridge,GX,GZ,GW,GD,setR:(r)=>{RIV=r}};");
const NAT={v:0};const W=f(NAT);
// kurva sungai: Catmull-Rom sentripetal seperti three.js (tipe bawaan 'centripetal')
function cr(P,div,n){const L=P.length;const pt=(t)=>{const p=(L-1)*t;let i=Math.floor(p),w=p-i;if(w===0&&i===L-1){i=L-2;w=1}const p1=P[i%L],p2=P[(i+1)%L];const p0=i>0?P[(i-1)%L]:[2*P[0][0]-P[1][0],2*P[0][1]-P[1][1]];const p3=i+2<L?P[(i+2)%L]:[2*P[L-1][0]-P[L-2][0],2*P[L-1][1]-P[L-2][1]];const d=(a,b)=>Math.pow((a[0]-b[0])**2+(a[1]-b[1])**2,.25);let a=d(p0,p1),b=d(p1,p2),c=d(p2,p3);if(b<1e-4)b=1;if(a<1e-4)a=b;if(c<1e-4)c=b;return[0,1].map(k=>{const x0=p0[k],x1=p1[k],x2=p2[k],x3=p3[k];let t1=(x1-x0)/a-(x2-x0)/(a+b)+(x2-x1)/b,t2=(x2-x1)/b-(x3-x1)/(b+c)+(x3-x2)/c;t1*=b;t2*=b;const c0=x1,c1=t1,c2=-3*x1+3*x2-2*t1-t2,c3=2*x1-2*x2+t1+t2;return c0+c1*w+c2*w*w+c3*w*w*w})};
  const m=200,A=[pt(0)],S=[0];for(let i=1;i<=m;i++){A.push(pt(i/m));S.push(S[i-1]+Math.hypot(A[i][0]-A[i-1][0],A[i][1]-A[i-1][1]))}const out=[];for(let i=0;i<=n;i++){const s=S[m]*i/n;let j=1;while(j<m&&S[j]<s)j++;const t=(j-1+(s-S[j-1])/Math.max(1e-9,S[j]-S[j-1]))/m;out.push(pt(t))}return out}
const riv=cr([[22,-92],[8,-70],[4,-48],[8,-28],[2,-6],[4,14],[-8,32],[-24,46],[-40,60]],0,70).map(p=>({x:p[0],z:p[1]}));W.setR(riv);
const st=.25,nx=Math.round(W.GW/st)+1,nz=Math.round(W.GD/st)+1;const nat=new Float32Array(nx*nz),full=new Float32Array(nx*nz),co=new Float32Array(nx*nz),dr=new Float32Array(nx*nz),cd=new Float32Array(nx*nz);
for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x=W.GX+i*st,z=W.GZ+j*st,k=j*nx+i;full[k]=W.rawH(x,z);nat[k]=NAT.v;co[k]=W.coast(x,z);dr[k]=z>-95&&z<66&&x>-46&&x<30?W.dRiv(x,z):99;cd[k]=W.cityD(x,z)}
for(const[n,a]of Object.entries({nat,full,co,dr,cd}))fs.writeFileSync(n+".f32",Buffer.from(a.buffer));
const roads=W.RD.map(([P,nd,cs])=>({p:cr(P,0,Math.ceil(P.reduce((s,q,i)=>i?s+Math.hypot(q[0]-P[i-1][0],q[1]-P[i-1][1]):0,0)/.5)),nd,cs:cs||0}));
fs.writeFileSync("info.json",JSON.stringify({nx,nz,st,SL:W.SL,CT:W.CT,riv:riv.map(p=>[p.x,p.z]),roads}));console.log(nx,nz,full.reduce((a,b)=>Math.max(a,b)),full.reduce((a,b)=>Math.min(a,b)),roads.length);
