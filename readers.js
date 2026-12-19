"use strict";
function csvPlane(s) {
  const lines=s.trim().split(/\r\n?|\n/);
  const sep=lines[0].includes(";")?";":lines[0].includes(",")?",":/\s+/;
  const w=lines[0].trim().split(sep).length,h=lines.length;
  checkShape(w,h);
  const data=new Float64Array(w*h);
  let i=0;
  for(const line of lines){
    const row=line.trim().split(sep);
    if(row.length!==w)throw Error("csv");
    for(let v of row){
      if(!/^\d+$/.test(v.trim())||!Number.isSafeInteger(+v))throw Error("csv");
      data[i++]=+v;
    }
  }
  return {w,h,data,counts:true};
}
function checkShape(w,h){
  if(!(w>0&&h>0&&w<=16384&&h<=16384&&w*h<=8388608))throw Error("large");
}
function tiffPlane(buf) {
  const v=new DataView(buf),le=v.getUint16(0)===0x4949;
  const u=i=>v.getUint16(i,le),l=i=>v.getUint32(i,le);
  if(![0x4949,0x4d4d].includes(u(0))||u(2)!==42)throw Error("tiff");
  const dir=l(4),num=u(dir),tags={};
  if(num>4096||l(dir+2+num*12)!==0)throw Error("tiff");
  for(let i=0;i<num;i++){
    const p=dir+2+i*12,key=u(p),type=u(p+2),n=l(p+4);
    if(![256,257,258,259,262,273,274,277,278,279,284,317,339].includes(key))continue;
    if(n>65536||![3,4].includes(type))throw Error("tiff");
    const bytes=type===3?2:4,at=n*bytes<=4?p+8:l(p+8);
    tags[key]=Array.from({length:n},(_,j)=>(bytes===2?u:l)(at+j*bytes));
  }
  const get=(k,d=1)=>tags[k]?.[0]??d;
  const w=get(256,0),h=get(257,0),s=get(277),bits=get(258),photo=get(262,0);
  checkShape(w,h);
  if(get(259)!==1||get(274)!==1||get(284)!==1||get(317)!==1||
    tags[339]?.some(t=>t!==1)||!tags[258]?.every(t=>t===bits)||
    !((s===1&&photo===1&&[8,16].includes(bits))||(s===3&&photo===2&&bits===8)))throw Error("tiff");
  const strips=tags[273],sizes=tags[279],rows=get(278,h);
  if(!strips||!sizes||strips.length!==Math.ceil(h/rows)||sizes.length!==strips.length)throw Error("tiff");
  const data=bits===16?new Uint16Array(w*h):new Uint8Array(w*h*s);
  let ix=0;
  for(let j=0;j<strips.length;j++){
    const pos=strips[j],len=Math.min(rows,h-j*rows)*w*s;
    if(sizes[j]!==len*(bits/8)||pos+sizes[j]>buf.byteLength)throw Error("tiff");
    if(bits===8)data.set(new Uint8Array(buf,pos,len),ix);
    else for(let k=0;k<len;k++)data[ix+k]=u(pos+2*k);
    ix+=len;
  }
  return {w,h,data,stride:s,counts:bits===16};
}
async function readFile(file){
  const ext=file.name.split(".").pop().toLowerCase();
  if(file.size>160*1024*1024)throw Error("large");
  const buf=await file.arrayBuffer();
  let r;
  if(["csv","txt"].includes(ext))r=csvPlane(new TextDecoder().decode(buf));
  else if(["tif","tiff"].includes(ext)){
    try{r=tiffPlane(buf)}catch(e){throw Error("tiff")}
  }else if(["png","bmp"].includes(ext)){
    const header=new Uint8Array(buf,0,Math.min(32,buf.byteLength));
    if(header[0]===137&&header[24]===16)throw Error("png16");
    if(!(header[0]===137&&header[1]===80||header[0]===66&&header[1]===77))throw Error("format");
    const img=await createImageBitmap(new Blob([buf]),{colorSpaceConversion:"none",imageOrientation:"none"});
    const w=img.width,h=img.height;checkShape(w,h);
    const canvas=document.createElement("canvas");canvas.width=w;canvas.height=h;
    const c=canvas.getContext("2d");c.drawImage(img,0,0);img.close();
    const data=c.getImageData(0,0,w,h).data;
    for(let i=3;i<data.length;i+=4)if(data[i]!==255)throw Error("alpha");
    r={w,h,data,stride:4,counts:false};
  }else throw Error("format");
  if(crypto.subtle)r.sha=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",buf)),n=>n.toString(16).padStart(2,"0")).join("");
  return {...r,name:file.name,csv:["csv","txt"].includes(ext)};
}
function intensity(m,channel) {
  if(!(m.stride>1))return m.data;
  const a=new Float64Array(m.w*m.h),d=m.data;
  for(let i=0,j=0;i<a.length;i++,j+=m.stride){
    a[i]=channel==="L"?d[j]*.2126+d[j+1]*.7152+d[j+2]*.0722:
      channel==="M"?Math.max(d[j],d[j+1],d[j+2]):d[j+"RGB".indexOf(channel)];
  }
  return a;
}
