const fs=require('fs');
const s=fs.readFileSync(require('path').join(__dirname,'..','..','design','project','Main.dc.html'),'utf8');
let code=s.slice(s.indexOf('const SPOTS'),s.indexOf('function sub(')).replace(/^const /gm,'var ');
eval(code);
const MIN=31, fixes=[];
for(const sh of SHIPS){
  const sets=[['side',sh.spots]]; if(sh.views) for(const k in sh.views) sets.push([k,sh.views[k]]);
  for(const [face,sp] of sets){
    const pts=sp.map(z=>{const [n,ch,x,y,w,h,p,d]=z; return {n,x,y,w,h,moved:false,
      px:Array.isArray(d)?d[0]:d==='edge'?x:x+w/2, py:Array.isArray(d)?d[1]:d==='edge'?y:y+h/2}});
    for(let it=0;it<20;it++){ let any=false;
      for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++){const a=pts[i],b=pts[j];
        let dx=b.px-a.px, dy=b.py-a.py, d=Math.hypot(dx,dy); if(d>=MIN) continue; any=true;
        if(d<0.5){dx=1;dy=0;d=1}
        const push=(MIN-d)/2+0.6, ux=dx/d, uy=dy/d;
        a.px-=ux*push; a.py-=uy*push; b.px+=ux*push; b.py+=uy*push; a.moved=b.moved=true;}
      if(!any) break; }
    for(const p of pts) if(p.moved) fixes.push([sh.id,face,p.n,[Math.round(p.px),Math.round(p.py)]]);
  }
}
console.log(JSON.stringify(fixes));
