/* Thresholding and particle counting on one plane (ratio, element map or electron image). */
"use strict";
// Otsu threshold: the cut that best separates the histogram into two groups.
function otsu(values,top,bins=256){
  const h=new Float64Array(bins);let n=0,total=0;
  for(const v of values)if(Number.isFinite(v)){const i=Math.max(0,Math.min(bins-1,Math.floor(v/top*bins)));h[i]++;n++;total+=i}
  let low=0,sum=0,best=-1,first=0,last=0;
  for(let i=0;i<bins-1;i++){
    low+=h[i];sum+=i*h[i];
    if(!low||low===n)continue;
    const gap=(total*low/n-sum)**2/(low*(n-low));
    if(gap>best*(1+1e-12)){best=gap;first=last=i}else if(gap>=best*(1-1e-12))last=i;
  }
  return best<0?top/2:((first+last)/2+1)/bins*top;
}
// Connected groups of pixels where keep(i) is true. Diagonal neighbours count for particles, not for holes.
function groups(keep,W,H,diagonal){
  const label=new Int32Array(W*H),stack=new Int32Array(W*H),sizes=[0],edge=[false];
  for(let start=0;start<W*H;start++){
    if(label[start]||!keep(start))continue;
    const id=sizes.length;let n=0,size=0,touch=false;
    stack[n++]=start;label[start]=id;
    while(n){
      const i=stack[--n],x=i%W,y=(i-x)/W;size++;
      if(!x||!y||x===W-1||y===H-1)touch=true;
      for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){
        if(!a&&!b||!diagonal&&a&&b)continue;
        const X=x+a,Y=y+b,j=Y*W+X;
        if(X<0||Y<0||X>=W||Y>=H||label[j]||!keep(j))continue;
        label[j]=id;stack[n++]=j;
      }
    }
    sizes.push(size);edge.push(touch);
  }
  return {label,sizes,edge};
}
// Holes of at most `holes` pixels are filled, then particles smaller than `spots` pixels are removed.
function segment(v,W,H,{threshold,below,spots,holes}){
  const mask=new Uint8Array(W*H);let base=0,area=0;
  for(let i=0;i<mask.length;i++)if(Number.isFinite(v[i]))mask[i]=(below?v[i]<threshold:v[i]>threshold)?1:0;
  if(holes){
    const g=groups(i=>!mask[i],W,H,false);
    for(let i=0;i<mask.length;i++){const k=g.label[i];if(k&&!g.edge[k]&&g.sizes[k]<=holes)mask[i]=1}
  }
  const g=groups(i=>mask[i],W,H,true),sizes=[];let count=0,cut=0;
  for(let k=1;k<g.sizes.length;k++)if(g.sizes[k]>=spots){count++;if(g.edge[k])cut++;else sizes.push(g.sizes[k])}
  for(let i=0;i<mask.length;i++){
    if(mask[i]&&g.sizes[g.label[i]]<spots)mask[i]=0;
    if(mask[i])area++;
    if(mask[i]||Number.isFinite(v[i]))base++;
  }
  sizes.sort((a,b)=>a-b);
  const m=sizes.length,mid=m?(sizes[Math.floor((m-1)/2)]+sizes[Math.floor(m/2)])/2:NaN;
  return {mask,area,base,fraction:base?area/base:NaN,count,cut,diameter:2*Math.sqrt(mid/Math.PI)};
}
if(typeof module!=="undefined")module.exports={otsu,groups,segment};
