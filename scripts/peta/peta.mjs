// Data peta: Natural Earth (domain publik) lewat paket world-atlas 2.0.2. Keluaran: data/peta.json
import {merge,mergeArcs,feature} from 'topojson-client';import {presimplify,simplify} from 'topojson-simplify';import fs from 'fs';
const src=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const area=(r)=>{let a=0;for(let i=0,n=r.length;i<n;i++){const p=r[i],q=r[(i+1)%n];a+=p[0]*q[1]-q[0]*p[1]}return Math.abs(a/2)};
function get(min,pick,keep){const t=simplify(presimplify(src),min);const G=t.objects.countries.geometries.filter(pick);const m=merge(t,G);const o=[];m.coordinates.forEach(P0=>{const P=P0.map(h=>{let a=0;return h.map((p,i)=>{if(i){const d=p[0]-h[i-1][0];if(d>180)a-=360;else if(d<-180)a+=360}return [p[0]+a,p[1]]})});const r=P[0],a=area(r);if(a<keep||r.length<4)return;let cx=r.reduce((s,p)=>s+p[0],0)/r.length;const cy=r.reduce((s,p)=>s+p[1],0)/r.length;if(cy<-57)return;const sh=cx<-27?360:0;o.push(P.filter((h,i)=>!i||area(h)>1).map(h=>h.slice(0,-1).map(p=>[Math.round((p[0]+sh)*50),Math.round(p[1]*50)])))});return o}
const REG=new Set(['458','096','702','608','626','598','764','704','116','418','104']);
const I=get(.0012,g=>g.id==='360',.012),R=get(.004,g=>REG.has(g.id),.03),W=get(.12,g=>g.id!=='360'&&!REG.has(g.id)&&g.id!=='010',.5);
const pk=(L)=>L.map(P=>P.map(h=>{let x=0,y=0;const o=[];h.forEach(p=>{if(o.length&&p[0]===x&&p[1]===y)return;o.push(p[0]-x,p[1]-y);x=p[0];y=p[1]});return o}));
const out={src:'Natural Earth 1:50m (domain publik)',s:50,indo:pk(I),reg:pk(R),dunia:pk(W)};fs.writeFileSync('peta.json',JSON.stringify(out));
const n=(L)=>L.reduce((s,P)=>s+P.reduce((q,h)=>q+h.length,0),0);console.log(I.length,n(I),R.length,n(R),W.length,n(W),fs.statSync('peta.json').size);
