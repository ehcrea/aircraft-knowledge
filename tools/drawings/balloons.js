const fs=require('fs');
const s=fs.readFileSync(require('path').join(__dirname,'..','..','design','project','Main.dc.html'),'utf8');
const a=s.indexOf('const SPOTS'), b=s.indexOf('function sub(');
let code=s.slice(a,b);
code=code.replace(/^const /gm,'var ');
eval(code);
const out=[];
for(const sh of SHIPS){
  const sets=[['side',sh.spots]]; if(sh.views) for(const k in sh.views) sets.push([k,sh.views[k]]);
  for(const [face,sp] of sets){
    const pts=sp.map(z=>{const [n,ch,x,y,w,h,p,d]=z; return [n, Array.isArray(d)?d[0]:d==='edge'?x:x+w/2, Array.isArray(d)?d[1]:d==='edge'?y:y+h/2]});
    for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++){const dd=Math.hypot(pts[i][1]-pts[j][1],pts[i][2]-pts[j][2]); if(dd<30) out.push(`${sh.id} ${face} ${pts[i][0]}@${pts[i][1]|0},${pts[i][2]|0} ~ ${pts[j][0]}@${pts[j][1]|0},${pts[j][2]|0} d=${dd.toFixed(0)}`)}
    for(const p of pts) if(p[1]<10||p[1]>990||p[2]<8||p[2]>330) out.push(`${sh.id} ${face} edge ${p[0]}@${p[1]|0},${p[2]|0}`);
  }
}
console.log(out.join('\n')); console.log(out.length,'issues');
