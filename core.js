/* EDX RatioNaut | independent, synchronous Float64 calculation, row-major. */
"use strict";
function ratioCore(x,y,p) {
  const {w,h,level,block:b,sigma,minimum,limit}=p,B=level==="B";
  if(![w,h,b].every(v=>Number.isSafeInteger(v)&&v>0)||w*h!==x.length||y.length!==x.length||
     !["A","B"].includes(level)||![sigma,minimum,limit].every(Number.isFinite)||sigma<0||sigma>12||minimum<=0||limit<=0) throw Error("params");
  const W=Math.floor(w/b),H=Math.floor(h/b),n=W*H;
  if(!n)throw Error("size");
  const buf=()=>new Float64Array(n);
  function group(raw) {
    const a=buf();
    for(let i=0;i<h;i++)for(let j=0;j<w;j++) {
      const v=raw[i*w+j];
      if(!Number.isFinite(v)||v<0||(B&&!Number.isSafeInteger(v)))throw Error("values");
      if(i<H*b&&j<W*b)a[Math.floor(i/b)*W+Math.floor(j/b)]+=v;
    }
    if(!B)for(let i=0;i<n;i++)a[i]/=b*b;
    return a;
  }
  const r=Math.ceil(4*sigma),k=new Float64Array(r+1);
  let sum=0;
  for(let i=0;i<=r;i++){k[i]=i?Math.exp(-.5*(i/sigma)**2):1;sum+=(i?2:1)*k[i]}
  for(let i=0;i<=r;i++)k[i]/=sum;
  const temp=sigma?buf():null;
  // Zero exterior. Renormalise once, with squared weights for variances.
  function blur(a,variance=false) {
    if(!sigma)return a;
    const out=buf(),weights=variance?k.map(t=>t*t):k;
    for(let pass=0;pass<2;pass++){
      const len=pass?W:H,stride=pass?1:W,src=pass?temp:a,dst=pass?out:temp;
      for(let i=0;i<H;i++)for(let j=0;j<W;j++){
        const pos=i*W+j,v=pass?j:i;
        let s=weights[0]*src[pos];
        for(let l=1;l<=r;l++){
          const a0=l<=v?src[pos-l*stride]:0,a1=v+l<len?src[pos+l*stride]:0;
          s+=weights[l]*(a0+a1);
        }
        dst[pos]=s;
      }
    }
    return out;
  }
  const norm=sigma?blur(buf().fill(1)):null;
  const out={W,H,code:new Uint8Array(n),valide:new Uint8Array(n),ratio:buf(),ratio_masque:buf()};
  for(const name of ["x","y"]){
    const g=group(name==="x"?x:y),m=blur(g),v=B?blur(g,true):null;
    if(norm)for(let i=0;i<n;i++){m[i]/=norm[i]; if(B)v[i]/=norm[i]**2;}
    out[name]=m;
    if(B){out["var_"+name]=v;out["n_eff_"+name]=buf()}
  }
  if(B){out.u=buf();out.u_rel=buf()}
  for(let i=0;i<n;i++){
    const a=out.x[i],d=out.y[i],q=d>0?a/d:NaN;
    let c=d>0?0:1;
    if(B){
      let vx=out.var_x[i],vy=out.var_y[i];
      let nx=out.n_eff_x[i]=a>0?a*a/vx:0,ny=out.n_eff_y[i]=d>0?d*d/vy:0;
      const u=out.u[i]=a>0&&d>0?Math.sqrt((vx+q*q*vy)/(d*d)):NaN;
      const rel=out.u_rel[i]=q>0?u/q:NaN;
      if(a<=0)c|=2;
      if(nx<minimum)c|=4;
      if(ny<minimum)c|=8;
      if(rel>limit)c|=16;
    }
    out.ratio[i]=q;out.code[i]=c;out.valide[i]=c===0;out.ratio_masque[i]=c?NaN:q;
  }
  return out;
}
function summarize(o,cap,threshold,bins=50){
  const a=o.ratio_masque,values=new Float64Array(a.length);
  let n=0,above=0,clipped=0;
  for(let i=0;i<a.length;i++)if(Number.isFinite(a[i])){
    values[n++]=a[i];if(threshold!==null&&a[i]>threshold)above++;
    if(cap&&a[i]>cap)clipped++;
  }
  const v=values.subarray(0,n);v.sort();
  const max=v[n-1]||1,mid=n?(v[Math.floor((n-1)/2)]+v[Math.floor(n/2)])/2:null;
  const hist=new Uint32Array(bins);
  for(let i=0;i<n;i++)hist[Math.min(bins-1,Math.floor(v[i]/max*bins))]++;
  return {n,total:a.length,above,mid,clipped,max,top:cap||max,hist};
}
if(typeof module!=="undefined")module.exports={ratioCore,summarize};

