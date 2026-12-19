"use strict";
const $=id=>document.getElementById(id);
let lang=/^fr/i.test(navigator.language)?"fr":"en",maps=[],demo=true,block=1,view="ratio",res=null,timer,serial=0;
const words={
 sources:["Cartes sources","Source maps"],example:["Exemple","Example"],restore:["Ouvrir JSON","Load JSON"],save:["Réglages JSON","Save JSON"],
 drop:["Déposer ou choisir des cartes","Drop or choose maps"],kind:["Entrée","Input"],A:["A · Images","A · Images"],B:["B · Coups","B · Counts"],num:["Élément du haut","Top element"],den:["Divisé par","Divided by"],
 clear:["Effacer les cartes","Clear maps"],process:["Traitement","Processing"],reset:["Réinitialiser","Reset"],bin:["Regroupement","Binning"],sigma:["Lissage gaussien σ","Gaussian smoothing σ"],
 counts:["Coups effectifs min.","Min. effective counts"],unc:["Incertitude max. (%)","Max. uncertainty (%)"],more:["Figure","Figure"],
 cap:["Plafond des couleurs","Colour scale maximum"],threshold:["Seuil","Threshold"],pitch:["Pas initial (µm/px)","Input pitch (µm/px)"],width:["Largeur d’export","Export width"],ratio:["Rapport","Ratio"],mask:["Masque","Mask"],u:["Incertitude","Uncertainty"],
 hist:["Histogramme du rapport","Ratio histogram"],summary:["Statistiques","Statistics"],limits:["Un rapport de coups ne donne pas un rapport de concentrations. O et Si restent sensibles au relief.","Count ratios are not concentration ratios. O and Si remain sensitive to topography."],
 local:["Calcul local · Aucun transfert","Local processing · No uploads"],levelA:["A · Images qualitatives","A · Qualitative images"],levelB:["B · Comptages","B · Counts"],synth:["EXEMPLE PUBLIC","PUBLIC EXAMPLE"],own:["Données locales","Local data"],choose:["Dépose tes cartes","Drop your maps"],
 mono:["Plan unique","Single plane"],M:["Max RVB","RGB max"],L:["Luminance","Luminance"],R:["Rouge","Red"],G:["Vert","Green"],Bch:["Bleu","Blue"],n:["Pixels valides","Valid pixels"],coverage:["Surface valide","Valid area"],median:["Médiane du rapport","Median ratio"],masked:["Pixels masqués","Masked pixels"],gray:["Gris : pixel écarté","Grey: pixel left out"],
 pix:["pixels","pixels"],time:["Calcul","Compute"],pending:["Calcul en cours…","Computing…"],saturated:["Maximum 16 bits atteint. Vérifier la saturation.","16-bit maximum reached. Check saturation."],empty:["Aucun pixel valide","No valid pixels"],cut:["hors échelle","over scale"],removed:["pixels rognés en bas / à droite","pixels trimmed at bottom / right"],
 infoA:["Codes d’image uniquement. Vérifier les canaux, le recalage et les gains. Y nul est masqué.","Image codes only. Check channels, registration and gains. Zero Y is masked."],
 infoB:["B exige des coups Poisson indépendants, non traités et à expositions comparables. Gris si signal nul, effectif insuffisant ou u/R excessif. Aucune correction du fond ni test chimique.","B requires independent raw Poisson counts at comparable exposure. Grey for zero signal, low effective counts or excessive u/R. No background correction or chemical test."],
 phase:["Phase","Phase"],cutOn:["Seuiller","Threshold on"],side:["Garder","Keep"],above:["Au-dessus","Above"],below:["En dessous","Below"],auto:["Auto","Auto"],spots:["Enlever les taches sous (px)","Remove spots under (px)"],holes:["Boucher les trous jusqu’à (px)","Fill holes up to (px)"],plain:["Noir et blanc","Black and white"],
 share:["Part de la surface","Share of the surface"],particles:["Particules","Particles"],touching:["dont coupées par le bord","of which cut by the edge"],diameter:["Diamètre médian¹","Median diameter¹"],spread:["Si le seuil bouge de ±10 %","If the threshold moves by ±10%"],
 phaseHist:["Histogramme","Histogram"],logScale:["échelle verticale log","log vertical scale"],phaseFoot:["¹ Disque de même surface, particules entières seulement. La part mesurée est une surface sur ce champ, pas une fraction massique.","¹ Disc of equal area, whole particles only. The share is an area on this field, not a weight fraction."],same:["Choisir deux cartes différentes.","Select two different maps."],shape:["Grilles incompatibles. Aligner les originaux avant division.","Different grid sizes. Register the source maps before dividing."],params:["Vérifier les réglages numériques.","Check numeric settings."],size:["Bloc plus grand que la carte.","Bin exceeds map size."],values:["Valeurs de signal incompatibles.","Invalid signal values."],large:["Limite par carte dépassée (8 Mpx, 160 Mio).","Map limit exceeded (8 Mpx, 160 MiB)."],format:["Format non pris en charge.","Unsupported format."],
 csv:["CSV attendu sans en-tête, rectangulaire, coups entiers positifs ou nuls.","Expected a rectangular CSV of nonnegative integer counts, without header."],tiff:["TIFF attendu sans compression, gris 8/16 bits ou RVB 8 bits, une seule image en bandes.","Expected single uncompressed stripped TIFF, 8/16-bit greyscale or 8-bit RGB."],png16:["PNG 16 bits refusé pour éviter la perte de précision. Utiliser TIFF ou CSV.","16-bit PNG rejected to avoid precision loss. Use TIFF or CSV."],alpha:["Transparence détectée. Fournir une image opaque.","Transparency detected. Provide an opaque image."],
 bRequired:["Niveau B réservé aux coups bruts TIFF gris 16 bits ou CSV. Vérifier la provenance.","B requires raw counts in 16-bit greyscale TIFF or CSV. Verify provenance."],aRequired:["CSV de coups réservé au niveau B.","Count CSV requires level B."],missing:["Importer d’abord les deux cartes d’origine correspondant au JSON.","Load both original maps matching this JSON first."],
 invalid:["Réglages ou fichier non reconnus.","Unrecognised settings or file."],sameFile:["Les deux sources ont la même empreinte.","The two sources have identical checksums."],channel:["Canal","Channel"],unconfirmed:["Vérifier les unités et l’alignement.","Verify units and alignment."],classes:["classes","bins"],signal:["Rapport","Ratio"],abs:["Incertitude-type u(X/Y)","Standard uncertainty u(X/Y)"],sample:["Alliage Cr-Nb-Ti-Zr, "+EXAMPLE_CREDIT,"Cr-Nb-Ti-Zr alloy, "+EXAMPLE_CREDIT],
 pick:["Choisir les éléments","Pick the elements"],pickHelp:["Nom lu dans le nom du fichier : clique dessus pour le corriger. Rapport = haut ÷ bas.","Name read from the file name: click it to correct it. Ratio = top ÷ bottom."],top:["Haut","Top"],bottom:["Bas","Bottom"],resized:["Tailles un peu différentes : carte du bas ajustée à celle du haut. Alignement à vérifier.","Slightly different sizes: bottom map fitted to the top one. Check alignment."],strip:["Couper le bas de l’image","Crop the image bottom"],stripHelp:["Pour les PNG Bruker : l’étiquette, le texte et la barre d’échelle fausseraient le rapport.","For Bruker PNG files: the label, text and scale bar would distort the ratio."],startHere:["Dépose ici toutes les cartes d’un même champ, puis choisis deux éléments.","Drop all the maps of one field here, then pick two elements."],map:["Carte","Map"],
 floor:["Signal minimal du bas","Minimum bottom signal"],floorHelp:["Masque les zones où le dénominateur est trop faible (trous, ombres).","Hides areas where the denominator is too weak (holes, shadows)."],
 autoCap:["échelle auto à 99 %","auto scale at 99%"]
};
const tr=k=>words[k]?.[lang==="fr"?0:1]||k;
const fmt=(x,n=3)=>!Number.isFinite(x)?"—":x.toLocaleString(lang,{maximumSignificantDigits:n,notation:Math.abs(x)>99999||x!==0&&Math.abs(x)<.0001?"scientific":"standard"});
const percent=x=>Number.isFinite(x)?(100*x).toLocaleString(lang,{maximumFractionDigits:2})+" %":"—";
const count=x=>x.toLocaleString(lang);
const level=()=>$("level").value;
const SYMBOLS=new Set(("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Th U").split(" "));
const isImage=n=>/(^|[^a-z])(meb|sem|bse|se2?)([^a-z]|$)/i.test(n);
// Element symbol read from the file name; the name itself when there is none or when two maps share it.
function symbol(name){
  const t=name.replace(/\.[^.]+$/,"").split(/[^A-Za-z0-9]+/);
  if(isImage(name.replace(/_/g," ")))return lang==="fr"?"MEB":"SEM";
  return t.filter(v=>SYMBOLS.has(v)).pop()||name.replace(/\.[^.]+$/,"");
}
function label(m){
  if(m.label)return m.label;
  const s=symbol(m.name);
  return maps.filter(v=>symbol(v.name)===s).length>1?m.name.replace(/\.[^.]+$/,""):s;
}
// Own colour of an exported map (green, magenta...), as a black-to-colour ramp. Greyscale maps stay grey.
const TINTS=[[60,220,90],[235,60,235],[70,120,255],[255,90,60],[40,215,225],[255,170,40],[200,230,60],[255,120,170]];
function ramp(m){
  if(!m.ramp){
    const sum=[0,0,0];
    if(m.stride>1)for(let i=0;i<m.data.length;i+=m.stride*5)for(let k=0;k<3;k++)sum[k]+=m.data[i+k];
    const grey=isImage(m.name.replace(/_/g," "))||m.stride>1;
    const tint=TINTS[Math.max(0,maps.filter(v=>!isImage(v.name.replace(/_/g," "))).indexOf(m))%TINTS.length];
    const top=Math.max(...sum),c=top?sum.map(v=>v/top):grey?[1,1,1]:tint.map(v=>v/255);
    m.ramp=Array.from({length:256},(_,i)=>c.map(v=>Math.round(v*i)));
  }
  return m.ramp;
}
// Images only: bilinear fit of a hand-cropped export onto the grid of the other map.
function fit(v,w,h,W,H){
  const out=new Float64Array(W*H);
  for(let j=0;j<H;j++){
    const y=Math.max(0,Math.min(h-1,(j+.5)*h/H-.5)),y0=Math.floor(y),y1=Math.min(h-1,y0+1),fy=y-y0;
    for(let i=0;i<W;i++){
      const x=Math.max(0,Math.min(w-1,(i+.5)*w/W-.5)),x0=Math.floor(x),x1=Math.min(w-1,x0+1),fx=x-x0;
      out[j*W+i]=(v[y0*w+x0]*(1-fx)+v[y0*w+x1]*fx)*(1-fy)+(v[y1*w+x0]*(1-fx)+v[y1*w+x1]*fx)*fy;
    }
  }
  return out;
}
const similar=(a,b)=>Math.abs(a.w*b.h/(a.h*b.w)-1)<.025;
function cards(){
  $("cards").replaceChildren(...maps.map((m,i)=>{
    const card=document.createElement("div"),c=document.createElement("canvas"),b=document.createElement("input"),file=document.createElement("small"),row=document.createElement("div");
    card.className="card";c.width=160;c.height=120;b.value=label(m);b.maxLength=24;b.setAttribute("aria-label",tr("map")+" "+m.name);file.textContent=file.title=m.name;
    b.onkeydown=e=>{if(e.key==="Enter")b.blur()};
    b.onchange=()=>{m.label=b.value.trim()||null;rename();schedule(0)};
    const v=intensity(m,"M"),g=c.getContext("2d"),im=g.createImageData(160,120);
    const grey=isImage(m.name.replace(/_/g," "));
    const seen=Float64Array.from(v.filter((_,k)=>k%7===0)).sort();
    // Percentiles keep the printed text and scale bar from darkening the thumbnail.
    const low=grey?seen[Math.floor(seen.length*.02)]:0,top=seen[Math.floor((seen.length-1)*(grey?.97:.998))]||1;
    const z=Math.min(m.w/160,m.h/120),x0=(m.w-160*z)/2,y0=(m.h-120*z)/2;
    for(let y=0;y<120;y++)for(let x=0;x<160;x++){
      const t=Math.max(0,Math.min(255,Math.round((v[Math.min(m.h-1,Math.floor(y0+y*z))*m.w+Math.min(m.w-1,Math.floor(x0+x*z))]-low)/(top-low||1)*255)));
      const q=grey?[t,t,t]:ramp(m)[t],k=(y*160+x)*4;
      im.data[k]=q[0];im.data[k+1]=q[1];im.data[k+2]=q[2];im.data[k+3]=255;
    }
    g.putImageData(im,0,0);
    for(const id of ["x","y"]){
      const k=document.createElement("button");k.textContent=tr(id==="x"?"top":"bottom");k.dataset.role=id;k.setAttribute("aria-label",label(m)+" → "+k.textContent);
      k.onclick=()=>choose(id,i);row.append(k);
    }
    card.append(c,b,file,row);return card;
  }));
  mark();
}
function choose(id,i){
  const other=id==="x"?"y":"x",before=$(id).value;
  if(+$(other).value===i){$(other).value=before;$("c"+other).replaceChildren();channel(other)}
  $(id).value=i;$("c"+id).replaceChildren();channel(id);schedule(0);
}
// Plain words for both ends of the colour bar.
function barWords(){
  const fr=lang==="fr",e=label(res.a)+"/"+label(res.b);
  if(view==="u")return fr?["Moins précis","Plus précis"]:["Less precise","More precise"];
  if(view!=="ratio")return fr?["Signal fort","Signal faible"]:["Strong signal","Weak signal"];
  return fr?[e+" élevé",e+" faible"]:["High "+e,"Low "+e];
}
function reading(){
  const a=maps[$("x").selectedIndex],b=maps[$("y").selectedIndex];
  if(!a||!b)return tr("startHere");
  const [x,y]=[label(a),label(b)],fr=lang==="fr";
  const lost=res&&$("cutOn").value==="ratio"?1-res.s.n/res.s.total:0;
  if(view==="phase"&&lost>.01)return fr?"Attention : "+percent(lost)+" de l’image est écartée et ne compte pas. La part peut être fausse. Regroupe les pixels (2 × 2, 4 × 4).":"Careful: "+percent(lost)+" of the image is left out and not counted. The share may be wrong. Group pixels (2 × 2, 4 × 4).";
  if(view==="phase")return fr?"Rouge : pixels gardés par le seuil. Déplace le curseur jusqu’à ce que le rouge couvre bien la phase.":"Red: pixels kept by the threshold. Move the slider until red covers the phase.";
  if(view==="mask"){
    if(!res)return "";
    const out=res.s.total-res.s.n;
    if(!out)return fr?"Aucun pixel écarté : toute l’image sert au calcul.":"No pixel left out: the whole image is used.";
    return (fr?"Vert : pixel utilisé. Gris : pixel écarté, ":"Green: pixel used. Grey: pixel left out, ")+percent(out/res.s.total)+(fr?" de l’image.":" of the image.");
  }
  if(view==="u")return fr?"Jaune : rapport peu précis. Bleu : rapport plus précis.":"Yellow: less precise ratio. Blue: more precise ratio.";
  if(view!=="ratio"){const e=view==="x"?x:y;return fr?"Carte seule de "+e+". Clair : signal fort. Noir : signal faible.":e+" map alone. Bright: strong signal. Black: weak signal."}
  return (fr?"Couleur = carte "+x+" ÷ carte "+y+". Jaune : rapport élevé. Bleu : rapport faible.":"Colour = "+x+" map ÷ "+y+" map. Yellow: high ratio. Blue: low ratio.");
}
function mark(){
  $("reading").textContent=reading();
  [...$("cards").children].forEach((c,i)=>{
    let on=false;
    c.querySelectorAll("button").forEach(b=>{const p=+$(b.dataset.role).value===i&&$(b.dataset.role).value!=="";b.setAttribute("aria-pressed",p);on=on||p});
    c.classList.toggle("on",on);
  });
  for(const id of ["x","y"]){const m=maps[$(id).selectedIndex];document.querySelector('[data-view="'+id+'"]').textContent=m?label(m):id.toUpperCase()}
}
function header(){
  $("levelTag").textContent=tr("level"+level());
  $("context").textContent=(demo?tr("synth"):tr("own"))+"   /   "+tr("level"+level());
  $("maskControls").hidden=level()==="A";$("floorControls").hidden=$("stripControls").hidden=level()==="B";$("floorval").textContent=$("floor").value+" %";$("stripval").textContent=$("strip").value+" %";mark();
  document.querySelector('[data-view="u"]').disabled=level()==="A";
  if(level()==="A"&&view==="u")view="ratio";
  document.querySelectorAll("[data-view]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.view===view));
  document.querySelectorAll("[data-b]").forEach(b=>b.setAttribute("aria-pressed",+b.dataset.b===block));
  $("sigval").textContent=fmt(+$("sigma").value)+" px";
  $("explain").textContent=tr(view==="phase"?"phaseFoot":"info"+level());
  $("phaseControls").hidden=view!=="phase";
  $("histTitle").textContent=tr(view==="phase"?"phaseHist":"hist")+(view==="phase"&&res?" · "+sourceName():"");
}
function channel(id){
  const m=maps[+$(id).value],select=$("c"+id),old=select.value;
  select.replaceChildren();
  if(m?.stride>1){
    for(const c of ["M","R","G","B","L"])select.add(new Option(tr(c==="B"?"Bch":c),c));
    select.value=old||"M";
  }else select.add(new Option(tr("mono"),""));
  select.hidden=!(m?.stride>1);
}
function sources(){
  const old=$("cutOn").value;
  $("cutOn").replaceChildren(new Option(tr("ratio"),"ratio"),...maps.map((m,i)=>new Option(label(m),""+i)));
  $("cutOn").value=old;
  if($("cutOn").selectedIndex<0)$("cutOn").value="ratio";
}
const sourceName=()=>$("cutOn").value==="ratio"?label(res.a)+"/"+label(res.b):label(maps[+$("cutOn").value]);
// Plane to threshold, on the same grid, crop and smoothing as the ratio map.
function plane(){
  const {a,p,o}=res,k=$("cutOn").value;
  if(k==="ratio")return o.ratio_masque;
  const m=maps[+k],other=m.w!==a.w||m.h!==a.h;
  if(other&&!similar(a,m))throw Error("shape");
  const raw=intensity(m,"M"),v=(other?fit(raw,m.w,m.h,a.w,a.h):raw).subarray(0,a.w*p.used);
  return ratioCore(v,v,{...p,h:p.used,level:"A"}).x;
}
function phase(){
  const {o}=res,key=$("cutOn").value,whole=k=>{const v=+$(k).value;if(!(v>=0)||!Number.isInteger(v))throw Error("params");return v};
  if(res.phase?.key!==key){
    const v=plane(),seen=Float64Array.from(v.filter(Number.isFinite)).sort();
    const top=seen.length?seen[Math.floor((seen.length-1)*.995)]||seen[seen.length-1]||1:1,hist=new Uint32Array(80);
    for(const t of seen)hist[Math.min(79,Math.floor(t/top*80))]++;
    res.phase={key,v,top,hist,n:seen.length,auto:otsu(v,top)};
  }
  const f=res.phase,typed=$("threshold").value;
  f.threshold=typed===""?f.auto:+typed;
  if(!(f.threshold>=0))throw Error("params");
  f.below=$("below").getAttribute("aria-pressed")==="true";f.spots=whole("spots");f.holes=whole("holes");
  const cut=t=>segment(f.v,o.W,o.H,{...f,threshold:t});
  f.out=cut(f.threshold);
  f.range=[cut(f.threshold*.9).fraction,cut(f.threshold*1.1).fraction].sort((a,b)=>a-b);
  $("slide").value=Math.round(f.threshold/f.top*1000);
  $("threshold").placeholder=fmt(f.auto);
  $("autoCut").setAttribute("aria-pressed",typed==="");
  return f;
}
function side(below){$("below").setAttribute("aria-pressed",below);$("above").setAttribute("aria-pressed",!below)}
function rename(){
  sources();
  for(const id of ["x","y"])[...$(id).options].forEach((v,i)=>v.textContent=label(maps[i]));
  cards();
}
function translate(){
  document.documentElement.lang=lang;
  document.querySelectorAll("[data-t]").forEach(e=>e.textContent=tr(e.dataset.t));
  $("language").textContent=lang==="fr"?"EN":"FR";
  rename();
  channel("x");channel("y");header();
}
function loadMaps(a,generated){
  maps=a;demo=generated;
  for(const id of ["x","y"]){
    $(id).replaceChildren();
    a.forEach((v,i)=>$(id).add(new Option(label(v),""+i)));
    const pool=a.map((v,i)=>i).filter(i=>!isImage(a[i].name.replace(/_/g," ")));
    const pair=pool.length>1?pool:a.map((v,i)=>i);
    $(id).selectedIndex=pair[id==="x"?0:1]??-1;
    $("c"+id).replaceChildren();channel(id);
  }
  cards();sources();$("cutOn").value="ratio";
  $("level").value=generated||a.some(m=>m.csv)?"B":"A";
  reset();
}
function reset(){
  block=1;view="ratio";$("blockSize").value=1;
  for(const [k,v] of Object.entries({sigma:0,limit:35,minimum:10,cap:"",threshold:"",pitch:demo?EXAMPLE_PITCH:"",width:90,floor:0,strip:0,cutOn:"ratio",spots:0,holes:0}))$(k).value=v;
  side(false);$("plain").checked=false;schedule(0);
}
function settings(){
  if(!$("blockSize").value||!$("blockSize").checkValidity())throw Error("params");
  const p={level:level(),block,sigma:+$("sigma").value,minimum:+$("minimum").value,limit:+$("limit").value/100,floor:level()==="A"?+$("floor").value:0,strip:level()==="A"?+$("strip").value:0};
  for(const k of ["cap","pitch"]){
    p[k]=+$(k).value===0?null:+$(k).value; // empty or 0: automatic scale, no scale bar
    if(p[k]!==null&&!(p[k]>0&&Number.isFinite(p[k])))throw Error("params");
  }
  if(!$("minimum").checkValidity()||!$("limit").checkValidity())throw Error("params");
  return p;
}
function enable(ok){for(const k of ["png","svg","json"])$(k).disabled=!ok}
function hideOutput(){
  res=null;enable(false);$("numbers").replaceChildren();$("histLabel").textContent="";$("map").parentElement.hidden=true;
  $("hist").getContext("2d").clearRect(0,0,$("hist").width,$("hist").height);
  for(const k of ["cursor","legend","timer","sourceInfo"])$(k).textContent="";
}
function fail(e){
  hideOutput();$("error").hidden=false;$("error").textContent=tr(words[e.message]?e.message:"invalid");
}
function schedule(ms=80){
  clearTimeout(timer);header();enable(false);$("error").hidden=true;$("timer").textContent=tr("pending");
  timer=setTimeout(run,ms);
}
function run(){
  try{
    const a=maps[$("x").selectedIndex],b=maps[$("y").selectedIndex];
    $("title").textContent=a&&b?label(a)+" / "+label(b):tr("choose");
    if(!a||!b){hideOutput();$("sourceInfo").textContent=tr("choose");return}
    if(a===b)throw Error("same");
    const p={...settings(),w:a.w,h:a.h},other=a.w!==b.w||a.h!==b.h;
    if(p.level==="A"&&a.counts!==b.counts&&(a.csv||b.csv))throw Error("aRequired");
    if(other&&(p.level==="B"||!similar(a,b)))throw Error("shape");
    if(p.level==="B"&&(!a.counts||!b.counts))throw Error("bRequired");
    if(p.level==="A"&&(a.csv||b.csv))throw Error("aRequired");
    if(!demo&&p.level==="B"&&((a.sha&&a.sha===b.sha)||(a.data.length===b.data.length&&a.data.every((v,i)=>v===b.data[i]))))throw Error("sameFile");
    const t=performance.now(),x=intensity(a,$("cx").value),yy=intensity(b,$("cy").value),y=other?fit(yy,b.w,b.h,a.w,a.h):yy;
    p.used=Math.max(1,Math.floor(a.h*(1-p.strip/100)));
    const keep=v=>v.subarray(0,a.w*p.used),o=ratioCore(keep(x),keep(y),{...p,h:p.used}),elapsed=performance.now()-t;
    if(p.floor){
      let top=0;for(let i=0;i<o.y.length;i++)if(o.y[i]>top)top=o.y[i];
      for(let i=0;i<o.y.length;i++)if(o.y[i]<top*p.floor/100){o.code[i]|=32;o.valide[i]=0;o.ratio_masque[i]=NaN}
    }
    const s=scaled(o,p);
    const warning=p.level==="B"&&(x.includes(65535)||y.includes(65535))?tr("saturated"):other?tr("resized"):"";
    res={o,p,s,a,b,elapsed,warning};
    $("sourceInfo").textContent=a.w+" × "+a.h+" px · "+(demo?tr("sample"):tr("unconfirmed"))+" "+warning;
    $("timer").textContent=tr("time")+" "+fmt(elapsed)+" ms";
    $("map").parentElement.hidden=false;
    $("error").hidden=true;draw();enable(true);
  }catch(e){fail(e)}
}
// A few pixels with almost no Y would flatten the colours: the automatic scale stops at the 99th percentile.
function scaled(o,p){
  const v=Float64Array.from(o.ratio_masque.filter(Number.isFinite)).sort();
  const cap=p.cap||(v.length?v[Math.floor((v.length-1)*.99)]:0)||null;
  const s=summarize(o,cap,null);
  s.max=s.top;s.hist=new Uint32Array(50);
  for(const r of v){if(r>s.top)break;s.hist[Math.min(49,Math.floor(r/s.top*50))]++}
  return s;
}
function color(t){
  const stops=[[0,34,78],[13,52,110],[53,69,108],[79,87,108],[102,105,112],[125,124,120],[148,142,119],[173,163,111],[200,184,102],[229,207,82],[254,232,56]];
  const f=Math.max(0,Math.min(1,t))*10,i=Math.min(9,Math.floor(f));
  return stops[i].map((a,k)=>Math.round(a+(stops[i+1][k]-a)*(f-i)));
}
const palette=Array.from({length:256},(_,i)=>color(i/255));
function draw(){
  if(!res)return;
  const f=view==="phase"?phase():null;
  header();
  const {o,s,p}=res,canvas=$("map"),ctx=canvas.getContext("2d");
  let max=s.top;
  const plane=view==="x"||view==="y";
  if(plane){max=0;for(const t of o[view])if(t>max)max=t;max=max||1}
  if(view==="u"){max=0;for(let i=0;i<o.u.length;i++)if(o.valide[i])max=Math.max(max,o.u[i]);max=max||1}
  res.h=f?{hist:f.hist,max:f.top,n:f.n,line:f.threshold,log:true,below:f.below}:{hist:s.hist,max:s.max,n:s.n,mid:s.mid};
  res.max=max;const pal=res.pal=plane?ramp(view==="x"?res.a:res.b):palette;
  canvas.width=o.W;canvas.height=o.H;
  const image=ctx.createImageData(o.W,o.H),d=image.data;
  const v=plane?o[view]:view==="u"?o.u:o.ratio;
  for(let i=0;i<o.code.length;i++){
    const c=o.code[i]&&!plane?[208,208,208]:view==="mask"?[52,140,100]:pal[Math.min(255,Math.round(v[i]/max*255))];
    d[i*4]=c[0];d[i*4+1]=c[1];d[i*4+2]=c[2];d[i*4+3]=255;
  }
  if(f){
    const bw=$("plain").checked;
    for(let i=0;i<o.code.length;i++){
      const g=bw?0:Number.isFinite(f.v[i])?Math.min(225,Math.round(f.v[i]/f.top*225)):0;
      const c=f.out.mask[i]?bw?[255,255,255]:[232,84,56]:[g,g,g];
      d[i*4]=c[0];d[i*4+1]=c[1];d[i*4+2]=c[2];
    }
  }
  ctx.putImageData(image,0,0);
  canvas.style.height="auto";
  const sc=$("scale").getContext("2d");
  for(let i=0;i<256;i++){sc.fillStyle="rgb("+pal[255-i].join(",")+")";sc.fillRect(0,i,12,1)}

  $("scale").parentElement.hidden=view==="mask"||view==="phase";
  fitMap();
  [$("barTop").textContent,$("barBottom").textContent]=barWords();
  $("cap").step=10**Math.floor(Math.log10(s.top||1));
  $("ticks").replaceChildren();
  for(let j=4;j>=0;j--){const a=document.createElement("span");a.textContent=fmt(j*max/4);$("ticks").append(a)}
  const notes=[];
  if(f)notes.push(sourceName()+(f.below?" < ":" > ")+fmt(f.threshold));
  else if(plane)notes.push(tr("map")+" "+label(view==="x"?res.a:res.b));
  else{
    if(view==="u")notes.push(tr("abs"));
    if(s.n<s.total)notes.push(tr("gray"));
    if(view==="ratio"&&s.clipped)notes.push(count(s.clipped)+" "+tr("cut")+(p.cap?"":" ("+tr("autoCap")+")"));
  }
  $("legend").textContent=notes.join(" · ");
  $("cursor").textContent=o.W+" × "+o.H+" px";
  const size=p.pitch*block||0,stats=f?[[tr("share"),percent(f.out.fraction)],[tr("spread"),f.range.map(v=>percent(v)).join(" – ")],[tr("particles"),count(f.out.count)],[tr("touching"),count(f.out.cut)],
    [tr("diameter"),Number.isFinite(f.out.diameter)?fmt(f.out.diameter*(size||1))+(size?" µm":" px"):"—"]]:[[tr("n"),count(s.n)],[tr("coverage"),percent(s.n/s.total)],[tr("median"),fmt(s.mid,5)],[tr("masked"),count(s.total-s.n)]];
  if(p.used%block||p.w%block)stats.push([tr("removed"),p.used%block+" / "+p.w%block]);
  $("numbers").replaceChildren(...stats.map(([a,b])=>{
    const row=document.createElement("div"),k=document.createElement("dt"),v=document.createElement("dd");
    k.textContent=a;v.textContent=b;row.append(k,v);return row;
  }));
  $("histLabel").textContent=f?tr("logScale"):s.hist.length+" "+tr("classes");
  histogram();
}
// Redraw without computing the ratio again. A bad phase setting leaves the other views usable.
function paint(){
  if(!res)return schedule(0);
  try{$("error").hidden=true;draw();enable(true)}
  catch(e){$("error").hidden=false;$("error").textContent=tr(words[e.message]?e.message:"invalid");enable(false)}
}
function fitMap(){
  const cv=$("map");
  if(!res||cv.parentElement.hidden)return;
  const room=cv.parentElement.clientWidth-(view==="mask"||view==="phase"?0:$("scale").parentElement.offsetWidth+15);
  const fraction=innerWidth<=740 ? .45 : .53;
  cv.style.width=Math.max(1,Math.floor(Math.min(room,innerHeight*fraction*cv.width/cv.height)))+"px";
}
function histogram(){
  if(!res)return;
  const s=res.h,bar=v=>s.log?Math.log1p(v):v,cv=$("hist"),w=Math.floor(cv.clientWidth),h=cv.clientHeight;
  cv.width=w*2;cv.height=h*2;
  const c=cv.getContext("2d");c.scale(2,2);c.font="11px Arial";c.fillStyle="#b4bac4";
  if(!s.n){c.fillText(tr("empty"),5,50);return}
  const ymax=Math.max(...s.hist),left=c.measureText(count(ymax)).width+10,span=w-left-19,dy=h-33,base=h-21;
  c.fillText(count(ymax),0,13);c.fillText("0",left-13,base);
  c.fillStyle="#2b303a";c.fillRect(left,12,span,1);c.fillRect(left,base-dy/2,span,1);
  c.fillStyle="#b4bac4";c.fillRect(left,base,span,1);
  s.hist.forEach((v,j)=>{const m=(j+.5)/s.hist.length*s.max;c.fillStyle=s.line!==undefined&&(s.below?m<s.line:m>s.line)?"#e85438":"#b4bac4";c.fillRect(left+j*span/s.hist.length,base,Math.max(1,span/s.hist.length-.6),-dy*bar(v)/bar(ymax))});c.fillStyle="#b4bac4";
  c.textAlign="center";
  for(let i=0;i<=4;i++)c.fillText(fmt(i*s.max/4),left+i*span/4,h-4);
  if(s.mid!==undefined){c.fillStyle="#e8674c";c.fillRect(left+span*s.mid/s.max,5,1.8,base-5)}
  if(s.line<=s.max){c.fillStyle="#fff";for(let i=8;i<base;i+=6)c.fillRect(left+span*s.line/s.max,i,1.5,3)}
}
function record(){
 const {a,b,p,o,s,phase:f}=res,k=$("cutOn").value;
 const cut={source:k==="ratio"?"ratio":maps[+k].name,threshold:$("threshold").value===""?null:+$("threshold").value,below:$("below").getAttribute("aria-pressed")==="true",spots:+$("spots").value,holes:+$("holes").value,
   ...(view==="phase"?{used:f.threshold,fraction:f.out.fraction,particles:f.out.count,cut_by_edge:f.out.cut}:{})};
 return {format:"RatioNaut-1",version:"1.2",example:demo,credit:demo?EXAMPLE_CREDIT:null,language:lang,view,width:+$("width").value,
   sources:[a,b].map((m,i)=>({name:m.name,label:label(m),hash:m.sha||null,channel:$(i?"cy":"cx").value})),
   ...p,phase:cut,output:[o.W,o.H],palette:"cividis-11",bins:s.hist.length,valid:s.n,median:s.mid,
   assumptions:"square pixels; no background subtraction; independent raw counts only in B; no registration; images of slightly different size fitted to X by bilinear interpolation"};
}
function restore(c){
 if(c.format!=="RatioNaut-1"||!["fr","en"].includes(c.language)||!["A","B"].includes(c.level)||
   !(Number.isInteger(c.block)&&c.block>=1&&c.block<=256)||![90,190].includes(c.width)||!["ratio","x","y","u","mask","phase"].includes(c.view)||!(c.floor===undefined||Number.isFinite(c.floor)&&c.floor>=0&&c.floor<=50)||!(c.strip===undefined||Number.isFinite(c.strip)&&c.strip>=0&&c.strip<=25)||
   ![c.minimum,c.limit,c.sigma].every(Number.isFinite)||c.sigma<0||c.sigma>6||
   ![c.pitch,c.cap,(c.phase??c).threshold].every(k=>k===null||Number.isFinite(k))||c.sources?.length!==2)throw Error("invalid");
 if(c.example)loadMaps(sampleMaps(),true);
 const ids=c.sources.map((s,i)=>maps.findIndex(m=>m.name===s.name&&(m.sha||null)===s.hash&&(i&&c.level==="A"||m.w===c.w&&m.h===c.h)));
 if(ids.some(i=>i<0)||demo!==c.example)throw Error("missing");
 ids.forEach((v,i)=>{const t=c.sources[i].label;if(typeof t==="string"&&t&&t!==label(maps[v]))maps[v].label=t.slice(0,24)});
 lang=c.language;block=c.block;$("blockSize").value=c.block;view=c.view;
 for(const [k,v] of Object.entries({level:c.level,width:c.width,sigma:c.sigma,minimum:c.minimum,limit:+(c.limit*100).toFixed(8),pitch:c.pitch,threshold:(c.phase??c).threshold,spots:c.phase?.spots??0,holes:c.phase?.holes??0,cap:c.cap,floor:c.floor??0,strip:c.strip??0}))$(k).value=v??"";
 ids.forEach((v,i)=>{const k=i?"y":"x";$(k).value=v;channel(k);$("c"+k).value=c.sources[i].channel;
   if($("c"+k).selectedIndex<0)throw Error("invalid")});
 translate();side(c.phase?.below===true);
 const at=maps.findIndex(m=>m.name===c.phase?.source);$("cutOn").value=at<0?"ratio":""+at;
 schedule(0);
}
function xml(s){return String(s).replace(/[&<>"']/g,x=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&apos;"}[x]))}
function figure(){
  const {p,s,o,a,b,max,h:q,phase:ph}=res,cutView=view==="phase",bar=v=>q.log?Math.log1p(v):v,c=record(),W=c.width===90?680:1180,L=30,R=112,mapWidth=W-L-R;
  const scale=Math.min(mapWidth/o.W,1.08*W/o.H),w=scale*o.W,h=scale*o.H,H=Math.round(Math.max(h,180)+358),Y=118,X=L+(mapWidth-w)/2;
  const f=(x,y,text,size=16,align="start",weight=400)=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" text-anchor="'+align+'" font-weight="'+weight+'">'+xml(text)+'</text>';
  const rect=(x,y,w,h,fill)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>';
  let g=rect(0,0,W,H,"white")+f(L,29,(demo?tr("synth")+" · ":"")+tr("level"+p.level)+"  /  EDX RatioNaut",16,"start",700);
  const clip=x=>x.length>24?x.slice(0,21)+"…":x;
  g+=f(L,61,(view==="x"||view==="y"?tr("map")+" "+clip(label(view==="x"?a:b)):tr(view)+"  ·  "+clip(label(a))+" / "+clip(label(b))),19,"start",600);
  if(cutView)g+=f(L,87,$("legend").textContent+"    ·    "+percent(ph.out.fraction)+" "+(lang==="fr"?"de la surface":"of the surface")+"    ·    "+count(ph.out.count)+" "+tr("particles").toLowerCase()+"    ·    "+p.block+" × "+p.block,15);
  else g+=f(L,87,"σ "+p.sigma+" px    ·    "+p.block+" × "+p.block+"    ·    "+tr("coverage")+" "+percent(s.n/s.total)+(p.level==="B"?"    ·    N_eff ≥ "+p.minimum+"    ·    u/R ≤ "+fmt(p.limit):p.floor?"    ·    "+clip(label(b))+" ≥ "+p.floor+" %":""),15);
  g+='<image x="'+X+'" y="'+Y+'" width="'+w+'" height="'+h+'" preserveAspectRatio="none" style="image-rendering:pixelated" href="'+$("map").toDataURL()+'"/>';
  if(view!=="mask"&&!cutView){
    const K=W-R+14,vh=Math.max(h,160),words=barWords().map(clip);
    g+=f(W-6,Y-9,words[0],13,"end",600)+f(W-6,Y+vh+17,words[1],13,"end",600);
    for(let i=0;i<256;i++)g+=rect(K,Y+i*vh/256,14,vh/256+.35,"rgb("+res.pal[255-i].join(",")+")");
    for(let i=0;i<5;i++)g+=f(K+22,Y+7+i*(vh-14)/4,fmt(max*(4-i)/4),14);
  }
  if(demo)g+=f(L,H-10,EXAMPLE_CREDIT,11);
  if(p.pitch){
    const target=o.W*p.pitch*p.block*.27,pow=10**Math.floor(Math.log10(target));
    const dist=(target>=5*pow?5:target>=2*pow?2:1)*pow,len=dist/(p.pitch*p.block)*scale;
    const k=Y+h+21;
    g+=rect(X,k-4,len,4,"#151515")+f(X+len+8,k,fmt(dist)+" µm",15);
  }
  let y=H-184;
  if(!cutView)g+=f(L,y,$("legend").textContent,15);
  y+=30;
  g+=f(L,y,cutView?tr("phaseHist")+" · "+sourceName()+"    ·    "+tr("logScale"):tr("hist")+"    ·    "+tr("median")+" "+fmt(s.mid,4),16,"start",600);
  const span=W-135,x0=85,peak=Math.max(1,...q.hist),base=y+91;
  g+=f(x0-9,y+24,count(peak),13,"end")+f(x0-9,base,"0",13,"end")+rect(x0,base,span,1,"black");
  if(q.n){
    q.hist.forEach((v,i)=>{const hh=bar(v)/bar(peak)*73,m=(i+.5)/q.hist.length*q.max;g+=rect(x0+i*span/q.hist.length,base-hh,span/q.hist.length-1,hh,q.line!==undefined&&(q.below?m<q.line:m>q.line)?"#b5371f":"#535353")});
    if(q.mid!==undefined)g+=rect(x0+span*q.mid/q.max,base-77,2,77,"#b5371f");
    if(q.line<=q.max)for(let i=0;i<75;i+=8)g+=rect(x0+span*q.line/q.max,base-76+i,2,4,"black");
    for(let i=0;i<=4;i++)g+=f(x0+i*span/4,base+19,fmt(i*q.max/4),14,"middle");
  }else g+=f(W/2,base-28,tr("empty"),16,"middle");
  g+=f(demo?W-30:W/2,H-10,clip(label(a))+" / "+clip(label(b)),14,demo?"end":"middle");
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+c.width+'mm" height="'+(H*c.width/W)+'mm" viewBox="0 0 '+W+' '+H+'" font-family="Arial,sans-serif"><metadata>'+xml(JSON.stringify(c))+'</metadata>'+g+'</svg>';
}
function download(blob,ext,stem){
  const u=URL.createObjectURL(blob),el=document.createElement("a");
  el.href=u;el.download=stem+"."+ext;el.click();setTimeout(()=>URL.revokeObjectURL(u),15000);
}
async function exportFigure(ext){
 const stem=(demo?"example_":"")+"RatioNaut_"+view;
 if(ext==="json")return download(new Blob([JSON.stringify(record(),null,2)],{type:"application/json"}),ext,stem);
 const svg=figure(),blob=new Blob([svg],{type:"image/svg+xml;charset=utf-8"});
 if(ext==="svg")return download(blob,ext,stem);
 const img=new Image(),url=URL.createObjectURL(blob);
 const w=Math.round(+$("width").value*450/25.4);
 try{
   img.src=url;await img.decode();
   const c=document.createElement("canvas");c.width=w;c.height=Math.round(w*(+svg.match(/viewBox="0 0 (\d+) (\d+)"/)[2])/(+svg.match(/viewBox="0 0 (\d+) (\d+)"/)[1]));
   c.getContext("2d").drawImage(img,0,0,c.width,c.height);
   const png=await new Promise(r=>c.toBlob(r,"image/png"));if(!png)throw Error("invalid");
   download(png,"png",stem);
 }finally{URL.revokeObjectURL(url)}
}
async function importFiles(files){
 if(!files.length)return;
 if(files.length===1&&/\.json$/i.test(files[0].name)){
   try{restore(JSON.parse(await files[0].text()))}catch(e){fail(e)}return;
 }
 const token=++serial;
 clearTimeout(timer);hideOutput();$("timer").textContent=tr("pending");
 try{
   const fresh=[];
   for(const f of files){fresh.push(await readFile(f));if(token!==serial)return}
   const combined=demo?fresh:maps.concat(fresh);
   loadMaps(combined,false);
   
 }catch(e){if(token===serial)fail(e)}
}
function start(){
 $("zone").onclick=()=>$("files").click();
 $("files").onchange=e=>{importFiles([...e.target.files]);e.target.value=""};
 for(const ev of ["dragover","dragleave","drop"])document.addEventListener(ev,e=>{
   e.preventDefault();document.body.classList.toggle("drag",ev==="dragover");
   if(ev==="drop")importFiles([...e.dataTransfer.files]);
 });
 $("loadConfig").onclick=()=>$("configFile").click();
 $("configFile").onchange=async e=>{try{restore(JSON.parse(await e.target.files[0].text()))}catch(err){fail(err)}e.target.value=""};
 $("clear").onclick=()=>{serial++;loadMaps([],false)};
 $("example").onclick=()=>{serial++;loadMaps(sampleMaps(),true)};
 $("language").onclick=()=>{lang=lang==="fr"?"en":"fr";translate();schedule(0)};
 $("reset").onclick=reset;
 $("blockSize").oninput=()=>{block=+$("blockSize").value;schedule(150)};
 $("swap").onclick=()=>{
   const [x,y,cx,cy]=["x","y","cx","cy"].map(k=>$(k).value);
   $("x").value=y;$("y").value=x;channel("x");channel("y");$("cx").value=cy;$("cy").value=cx;schedule();
 };
 for(const k of ["floor","strip","x","y","level","cx","cy","sigma","minimum","limit","pitch","cap"]){
   $(k).oninput=()=>{if(k==="x"||k==="y"){ $("c"+k).replaceChildren();channel(k) }schedule(120)};
 }
 document.querySelectorAll("[data-b]").forEach(b=>b.onclick=()=>{block=+b.dataset.b;$("blockSize").value=block;schedule(0)});
 document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>{view=b.dataset.view;header();paint()});
 for(const k of ["cutOn","threshold","spots","holes","plain"])$(k).oninput=()=>{if(k==="cutOn")$("threshold").value="";paint()};
 $("slide").oninput=()=>{if(res?.phase){$("threshold").value=+(res.phase.top*$("slide").value/1000).toPrecision(3);paint()}};
 $("autoCut").onclick=()=>{$("threshold").value="";paint()};
 $("above").onclick=()=>{side(false);paint()};$("below").onclick=()=>{side(true);paint()};
 for(const ext of ["png","svg","json"])$(ext).onclick=()=>exportFigure(ext).catch(fail);
 $("map").onpointermove=e=>{
   if(!res)return;
   const o=res.o,r=$("map").getBoundingClientRect();
   const w=Math.min(r.width,r.height*o.W/o.H),h=w*o.H/o.W;
   const x=Math.floor((e.clientX-r.left-(r.width-w)/2)*o.W/w),y=Math.floor((e.clientY-r.top-(r.height-h)/2)*o.H/h);
   if(x<0||x>=o.W||y<0||y>=o.H)return;
   const i=y*o.W+x;
   $("cursor").textContent=x+", "+y+"   ·   "+label(res.a)+" "+fmt(o.x[i])+"   ·   "+label(res.b)+" "+fmt(o.y[i])+"   ·   "+(o.code[i]?tr("masked")+" ["+o.code[i]+"]":tr("ratio")+" "+fmt(o.ratio[i],4)+(o.u?" ± "+fmt(o.u[i]):""));
 };
 $("map").onpointerleave=()=>{if(res)$("cursor").textContent=res.o.W+" × "+res.o.H+" px"};
 window.addEventListener("resize",()=>{fitMap();histogram()});
 translate();loadMaps([],false);
}
start();

