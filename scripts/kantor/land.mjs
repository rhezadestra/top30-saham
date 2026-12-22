import {feature} from 'topojson-client';import fs from 'fs';
const l=JSON.parse(fs.readFileSync('node_modules/world-atlas/land-110m.json'));const F=feature(l,l.objects.land);const o=[];(F.features||[F]).forEach(f=>{const P=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;P.forEach(p=>o.push(p))});fs.writeFileSync('out2/land.json',JSON.stringify(o))
