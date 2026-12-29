import * as C from '../src/camino.js';
let m=1e9,mi=0;const R=[];for(let i=0;i<C.n;i++){const r=1/Math.max(1e-4,Math.abs(C.rk[i]));R.push(r);if(r<m){m=r;mi=i}}R.sort((a,b)=>a-b);
console.log('largo',C.LARGO,'radio min',m.toFixed(1),'en',mi*2,'pct',[1,5,20,50].map(p=>R[R.length*p/100|0].toFixed(0)).join(' '),'rasantes',C.RASANTES);
let pm=0;for(let i=1;i<C.n;i++)pm=Math.max(pm,Math.abs(C.ry[i]-C.ry[i-1])/2);console.log('pend max',(pm*100).toFixed(1));
let cu=0,se=0,mx=[0,0];for(let i=0;i<C.n;i+=5){for(const sg of[-1,1]){const x=C.rx[i]-C.tz[i]*14*sg,z=C.rz[i]+C.tx[i]*14*sg;const d=C.H(x,z)-C.ry[i];mx[0]=Math.min(mx[0],d);mx[1]=Math.max(mx[1],d)}}console.log('a 14 m del eje',mx);
let salto=0;for(let k=0;k<200000;k++){const i=Math.random()*C.n|0,a=Math.random()*6.28,r=Math.random()*18,x=C.rx[i]+r*Math.cos(a),z=C.rz[i]+r*Math.sin(a),d=Math.abs(C.H(x,z)-C.H(x+.05,z));if(d>salto){salto=d;mx=[i,r]}}console.log('salto en 5cm',salto,mx);
const o={};let t=performance.now();for(let k=0;k<1e5;k++)C.pisa(C.rx[k%C.n]+1,C.rz[k%C.n],o);console.log('us por pisa',(performance.now()-t)/100);
