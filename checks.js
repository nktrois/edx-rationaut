"use strict";
const statusNode=document.getElementById("status"),result=document.getElementById("result");
let total=0;
function check(condition,label){
 if(!condition){statusNode.textContent="ERROR · "+label;throw Error(label)}
 total++;
}
const params={level:"B",w:3,h:2,block:1,sigma:0,minimum:10,limit:.35};
const x=[0,5,10,20,80,40],y=[0,30,10,100,40,120],z=ratioCore(x,y,params);
check(z.code[0]===15,"empty pair");
check(z.code[2]===16,"precision");
check(Math.abs(z.u[3]-.2*Math.sqrt(.06))<1e-14,"propagation");
check(summarize(z,null,null).n===3,"valid area");
check(ratioCore(x,y,{...params,level:"A"}).code[1]===0,"A");
const a=ratioCore(x,y,{...params,block:2});
check(a.W===1&&a.H===1&&a.x[0]===105&&a.y[0]===170,"sum and trim");
const b=ratioCore(x,y,{...params,block:2,level:"A"});
check(b.x[0]===26.25&&b.y[0]===42.5,"mean");
const X=new Float64Array(81).fill(60),Y=X.map(v=>v*3);
const c=ratioCore(X,Y,{...params,w:9,h:9,sigma:1});
check(c.ratio.every(v=>Math.abs(v-1/3)<1e-14),"constant field");
const k=Array.from({length:5},(_,i)=>Math.exp(-.5*i*i));
const sum=q=>q.reduce((a,b)=>a+b,0);
const varCorner=60*(sum(k.map(a=>a*a))/sum(k)**2)**2;
check(Math.abs(c.var_x[0]-varCorner)<1e-12,"corner");
check(c.var_x[0]>c.var_x[40],"edges");
const ring=[0,0,0,0,0,0,0, 0,9,9,9,0,0,0, 0,9,1,9,0,0,9, 0,9,9,9,0,0,0, 0,0,0,0,0,0,0],cut={threshold:5,below:false,spots:0,holes:0};
const open=segment(ring,7,5,cut),closed=segment(ring,7,5,{...cut,spots:2,holes:1});
check(open.area===9&&open.count===2&&open.cut===1,"particles");
check(closed.area===9&&closed.count===1&&closed.mask[16]===1,"filled hole, small spot removed");
check(segment(ring,7,5,{...cut,below:true}).area===26,"below");
check(segment([NaN,9,1,1],2,2,cut).fraction===1/3,"hidden pixels are not counted");
const t=otsu([1,1,2,2,8,8,9,9],10);check(t>2&&t<8,"automatic threshold");
statusNode.textContent=total+" / "+total+" · OK";
document.getElementById("large").onclick=async function(){
 this.disabled=true;result.textContent="";
 try{
  const w=2048,h=2048,x=new Uint16Array(w*h),y=new Uint16Array(w*h);
  let seed=83;
  for(let i=0;i<x.length;i++){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;x[i]=(seed>>>24)%29;
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;y[i]=(seed>>>24)%53;
  }
  for(const block of [1,2,1,2,1,2]){
    await new Promise(resolve=>setTimeout(resolve,80));
    const t=performance.now();
    const o=ratioCore(x,y,{...params,w,h,block,sigma:1.2});
    const ms=performance.now()-t;
    result.textContent+=block+" × "+block+"   "+ms.toFixed(1)+" ms   "+o.W+" × "+o.H+"\n";
  }
 }finally{this.disabled=false}
};
