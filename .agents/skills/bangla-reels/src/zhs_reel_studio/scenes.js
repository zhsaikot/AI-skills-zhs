// Native vector scenes. Rebuild every frame from timeline time, including seeks.
const canvas=document.querySelector("canvas"), c=canvas.getContext("2d"),
  ink="#11142c", white="#fffef8", aqua="#6cffff", lemon="#ffdf22",
 colors=["#151c57","#ff512c","#a390ff","#159e87","#da4e91"],
 TAU=Math.PI*2, images={};
let tall=canvas.width<canvas.height,W=tall?900:1600,H=tall?1600:900;
for(const key of ["image","mobile","cutout"]){
 if(/^data:image\/(png|jpeg|webp);base64,/.test(spec[key])){
   images[key]=new Image(); images[key].src=spec[key];
 }
}
window.sceneReady=Promise.all(Object.values(images).map(i=>i.decode()));
const clamp=x=>Math.min(1,Math.max(0,x)), ease=x=>1-(1-clamp(x))**3;
function grad(x,y,u,v,...cols){
 const g=c.createLinearGradient(x,y,u,v);
 cols.forEach((col,i)=>g.addColorStop(i/(cols.length-1),col));return g;
}
function rect(x,y,w,h,col,r=0){
 c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=col;c.fill();
}
function circle(x,y,r,col){
 c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,TAU);c.fill();
}
function line(points,col,w=2,fill=false){
 c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
 if(fill){c.closePath();c.fillStyle=col;c.fill()}
 else{c.strokeStyle=col;c.lineWidth=w;c.stroke()}
}
function txt(s,x,y,size,col,max=W-160,align="center",family="Arial",weight=800){
 c.font=weight+" "+size+'px '+family+', "Hind Siliguri Local",sans-serif';
 c.textAlign=align;c.textBaseline="middle";c.fillStyle=col;
 c.fillText(String(s),x,y,max)
}
function at(x,y,k,angle,fn){
 c.save();c.translate(x,y);c.scale(k,k);c.rotate(angle);fn();c.restore()
}
function glow(color,blur,y,fn){
 c.save();c.shadowColor=color;c.shadowBlur=blur*canvas.width/W;c.shadowOffsetY=y*canvas.width/W;fn();c.restore()
}
function bloom(x,y,r,col){
 const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,"transparent");circle(x,y,r,g)
}
function art(img,x,y,w,h){
 const k=Math.min(w/img.width,h/img.height);
 c.drawImage(img,x+(w-img.width*k)/2,y+(h-img.height*k)/2,img.width*k,img.height*k)
}
function browser(p){
 rect(0,0,W,H,grad(0,0,W,H,"#fffef6","#e9ece1","#afc4b3"));
 for(let i=0;i<7;i++)at(W-200,0,1,.52,()=>glow("#33463044",55,0,()=>rect(i*90,-50,22,530,"#3346300c")));
 function device(w,h,m){
  glow("#263e3499",55,34,()=>rect(-7,-7,w+14,h+14,m?"#1e2529":"#fff",m?43:24));
  c.save();c.beginPath();c.roundRect(0,0,w,h,m?37:20);c.clip();
  rect(0,0,w,h,"#f4f4ee");
  const shot=m?images.mobile||images.image:images.image;
  if(shot){
   const k=w/shot.width;
   c.drawImage(shot,0,48-Math.max(0,shot.height*k-h+48)*p*.35,w,shot.height*k)
  }else{
   rect(0,48,w,h,grad(0,50,0,h,"#ecede5","#bcd9de","#456a74","#edd0ae"));
   circle(w*.73,h*.39,w*.09,"#fff1c5");
   for(let j=0;j<4;j++){
    const pts=[[0,h],[0,h*.7]];
    for(let i=0;i<=100;i++)pts.push([i*w/100,h*(.58+j*.085+.08*Math.sin(i*.06+j*5)+.03*Math.cos(i*.15+j))]);
    line([...pts,[w,h]],["#638387","#345867","#193e43","#102f31"][j],1,true)
   }
   txt(spec.title||"Portfolio",w*.08,h*.33,w*.145,ink,w*.85,"left","Georgia",500);
   rect(w*.08,h*.46,w*.22,40,"#b95637",23);txt("→",w*.19,h*.46+18,32,white,45)
  }
  rect(0,0,w,48,"#fffefb");["#fd6b5a","#ffbf47","#54bf83"].forEach((v,i)=>circle(23+i*23,24,7,v));
  txt(spec.url||"Preview",w*.55,25,19,ink,w*.53);c.restore()
 }
 at(tall?87:235,(tall?275:87)+70*(1-p),tall?.74:1,.053,()=>device(930,550,false));
 at(tall?471:1110,(tall?562:126)+100*(1-p),tall?.87:.96,-.06,()=>device(292,568,true));
 at(tall?236:615,(tall?610:472)+110*(1-p),1,-.24,()=>{
  const a=[[0,0],[0,106],[27,82],[44,122],[62,112],[44,73],[83,73],[0,0]];
  line(a,white,11);line(a,"#101315",1,true)
 })
}
function code(p){
 rect(0,0,W,H,"#090919");bloom(W*.96,H*.25,490,"#7d2ccc88");bloom(0,H*.65,540,"#007d9955");
 const parts=String(spec.code).split("\n"),rows=[];
 for(const s of parts){
  const chars=Array.from(s),n=tall?24:43;
  if(!chars.length)rows.push("");
  for(let i=0;i<chars.length;i+=n)rows.push(chars.slice(i,i+n).join(""))
 }
 const font=Math.min(tall?49:64,(tall?500:360)/rows.length,(W-210)/(.62*Math.max(1,...rows.map(s=>s.length))));
 const x=tall?104:190,y=(tall?500:300)-rows.length*font*.61;
 let left=Math.ceil(rows.join("").length*p);
 rows.forEach((row,i)=>{
  let xx=x,yy=y+i*font*1.48;
  txt(i+1,x-36,yy,font*.66,"#9891b4",54,"right","monospace");
  for(const token of row.slice(0,Math.max(0,left)).split(/(\b(?:const|let|return|function|class|def|import|from)\b|=>|[0-9]+|[(){}=+])/)){
   if(!token)continue;
   const color=/^(const|let|return|function|def|class|import|from|=>)$/.test(token)?"#ca88ff":/^[0-9]+$/.test(token)?"#ffae76":/^[A-Za-z]/.test(token)?"#74f8ce":white;
   txt(token,xx,yy,font,color,W,"left","monospace",600);xx+=c.measureText(token).width
  }
  if(left>=0&&left<=row.length)rect(xx+5,yy-font*.53,4,font,white);
  left-=row.length
 });
 if(spec.output!=null)glow("#32ffc880",25,0,()=>txt("→ "+spec.output,x,tall?917:567,100*ease((p-.54)*3),"#73ffc3",W-x-65,"left","monospace"));
}
function grid(p){
 rect(0,0,W,H,"#1438ed");
 if(tall)txt("CSS GRID",422,255,155,white,700,"center","Impact");
 else ["CSS","GRID"].forEach((s,i)=>txt(s,116,230+i*248,270,white,535,"left","Impact"));
 at(tall?100:798,tall?391:45,tall?1.04:.97,0,()=>{
  for(let i=0;i<9;i++){
   const x=i%3*208,y=Math.floor(i/3)*195;
   c.setLineDash([9,9]);c.strokeStyle="#ffffffaa";c.lineWidth=3;c.strokeRect(x,y,204,191);c.setLineDash([]);
   at(x+102+(i===5?-130*(1-p):0),y+96+(i===5?100*(1-p):0),ease(p*1.7-i*.065),i===5?-.15:0,()=>{
    if(i===5)glow("#071e8d",18,13,()=>rect(-88,-80,176,160,lemon));
    else if(i===6)line([[-88,-80],[-88,80],[88,80]],lemon,0,true);
    else rect(-89,-81,178,162,i%2?"#ff8120":lemon,[84,1,25,1,75,1,1,39,85][i])
   })
  }
  at(538-130*(1-p),322+100*(1-p),1,0,()=>line([[0,0],[10,104],[37,70],[89,59]],white,1,true))
 })
}
function clay(p){
 rect(0,0,W,H,grad(0,0,W,H,"#ff9669","#ffd8bc","#ee996d"));
 const X=tall?241:347,Y=tall?320:350,U=tall?604:1240,V=tall?888:370;
 function lump(x,y,w,h,col,r){
  glow("#762b254a",26,18,()=>rect(x,y+10,w,h,col[2],r));
  rect(x,y,w,h,grad(x,y,x+w,y+h,...col),r)
 }
 const cream=["#fff1dc","#e5b2a0","#af6d64"],teal=["#7ef2d2","#1faca3","#105967"];
 line([[X,Y],[U,V]],"#d39072",34);line([[X,Y-7],[U,V-7]],"#ffdfbe",24);
 at(X,Y,tall?.77:1,-.1,()=>{
  lump(-190,-140,380,267,cream,36);rect(-164,-115,328,215,"#362742",21);
  txt("</>",0,-5,107,"#ffe2ab",265,"center","monospace");
  lump(-206,130,412,79,cream,29);
  for(let i=0;i<20;i++)rect(-172+(i%10)*35,143+Math.floor(i/10)*25,29,19,"#574151",6)
 });
 at(U,V,tall?.8:1,.08,()=>{
  for(let i=2;i>=0;i--){
   lump(-147,-168+i*113,294,102,teal,38);circle(98,-119+i*113,12,white)
  }
 });
 const q=.19+.38*p;
 at(X+(U-X)*q,Y+(V-Y)*q-110*Math.sin(q*3.14),1,-.22,()=>{
  lump(-127,-87,254,174,["#fff690","#ffc226","#e18b1c"],21);
  line([[-116,-63],[0,21],[116,-63]],"#ed9700",7);
  txt("API",0,-37,58,"#60310b",180)
 })
}
function holo(p){
 const x=tall?410:(spec.side==="left"?360:1225),y=tall?435:305;
 at(x,y,.7+.3*p,0,()=>{
  bloom(0,0,350,"#011329ef");bloom(0,0,222,"#00faff45");
  for(let j=0;j<3;j++){
   at(0,0,1,j*1.04+p*.7,()=>{
    c.beginPath();c.ellipse(0,0,232,178,0,0,TAU*p);
    c.lineWidth=2;c.strokeStyle="#6ffaff88";c.stroke();
    glow(aqua,22,0,()=>circle(232*Math.cos(p*6),178*Math.sin(p*6),8,aqua))
   })
  }
  glow(aqua,40,0,()=>art(images.image,-114,-114,228,228));
  glow("#000",15,4,()=>txt(spec.title||"",0,279,67,white,552))
 })
}
function cpu(p){
 rect(0,0,W,H,"#100f13");bloom(W/2,H*.48,650,"#ab53094d");
 at(tall?375:680,tall?600:365,tall?.77:1,0,()=>{
  for(let j=2;j>=0;j--){
   const h=(j-1)*(38+146*p);
   at(0,h,1,0,()=>{
    const q=(x,y,z=0)=>[x-y*.75,(x*.75+y)*.37+z];
    const a=q(-220,-170),b=q(220,-170),d=q(-220,170),e=q(220,170);
    line([d,e,b,[b[0],b[1]+31],[e[0],e[1]+31],[d[0],d[1]+31]],grad(-270,0,272,0,"#292127","#e79038","#37262a","#ffd88e","#31201b"),1,true);
    line([a,b,e,d],j?"#462c20":grad(-300,0,301,0,"#383a41","#8c8d8c","#292a34"),1,true);
    line([a,b,e,d,a],"#e4c49b",3);
    if(j){
     for(let i=0;i<12;i++)for(let k=0;k<9;k++){
      const x=-210+i*35,y=-156+k*35;
      line([q(x,y),q(x+29,y),q(x+29,y+29),q(x,y+29)],(k*i)%4?"#cc731b":"#ffd886",1,true)
     }
     for(let i=-1;i<2;i++){
      const x=i*103;
      line([q(x-45,-90),q(x+45,-90),q(x+45,90),q(x-45,90)],"#22242b",1,true)
     }
    }else at(0,0,1,.25,()=>{c.scale(1,.62);txt("CPU",0,0,136,white,300)})
   })
  }
  const tags=spec.labels||["Lid","Die","Package"];
  tags.slice(0,3).forEach((t,i)=>{
   const y=(i-1)*(38+146*p),x=tall?380:480;
   circle(210,y,6,white);line([[210,y],[x-75,y-60],[x,y-60]],white,2);
   txt(t,x,y-92,38,white,tall?174:246,"right")
  })
 })
}
function type(p){
 const parts=String(spec.title).split(/\s+/),k=Math.ceil(parts.length/2);
 const top=parts.slice(0,k).join(" "),bottom=parts.slice(k).join(" ");
 const x=tall?410:800,y=tall?540:335;
 bloom(x,y,730,"#7032a7a8");
 at(x,y,1,-.07,()=>{
  glow("#1a082b",18,7,()=>txt(top,-170*(1-p),bottom?-99:0,tall?183:246,white,tall?694:1330,"center","Impact"))
 });
 if(images.cutout)art(images.cutout,x-355,y-300,710,695);
 if(bottom)at(x,y+146,.75+.25*p,-.06,()=>{
   glow("#060312",15,9,()=>txt(bottom,0,0,tall?148:189,"#d8ff26",tall?695:1130,"center","Impact"));
   line([[-239,97],[-88,86],[316*p,84]],"#d8ff26",9)
 })
}
function inkFlow(p){
 rect(0,0,W,H,"#fbf5e6");
 for(let i=0;i<Math.max(W,H);i+=39){
  line([[i,0],[i,H]],"#8d7a6229");line([[0,i],[W,i]],"#8d7a6229")
 }
 const labels=spec.labels||["Client","Server","Data"];
 for(let j=0;j<3;j++){
  const x=tall?401:307+j*485,y=tall?240+j*329:342;
  at(x,y,ease(1.7*p-.33*j)*(tall?.71:1),j*.052-.055,()=>{
   c.lineWidth=7;c.strokeStyle=ink;
   if(j===0){
    c.strokeRect(-134,-90,268,176);line([[-134,-46],[134,-46]],ink,6);
    for(let i=0;i<3;i++)circle(i*21-112,-68,6,ink);txt("</>",0,21,67,ink,211)
   }else if(j===1){
    c.stroke(new Path2D("M-85 67 C-175 65 -168 -47 -92 -36 C-72 -154 64 -124 78 -42 C169 -45 167 67 91 67 Z"))
   }else{
    for(const y of [-72,-18,36]){c.beginPath();c.ellipse(0,y,107,35,0,0,TAU);c.stroke()}
    for(const x of [-107,107])line([[x,-72],[x,35]],ink,6)
   }
   line([[-92,155],[84,151]],"#ff4a9888",22);txt(labels[j],0,142,58,ink,371,"center","Comic Sans MS")
  });
  if(j<2)at(x+(tall?0:174),y+(tall?145:0),ease(2*p-.5*j)*(tall?.61:1),tall?Math.PI/2:0,()=>{
    c.setLineDash([12,10]);line([[0,0],[130,0]],"#e44535",6);c.setLineDash([]);
    line([[108,-15],[132,0],[108,15]],"#e44535",6)
  })
 }
}
function trend(p){
 rect(0,0,W,H,"#f6f1e7");
 const v=spec.values,hi=Math.max(...v),lo=Math.min(...v),left=tall?90:130,span=tall?665:1340,
 y=tall?1010:608,h=tall?445:310;
 txt(spec.headline||String(v.at(-1))+(spec.unit||""),left,tall?280:150,144,ink,640,"left","Georgia");
 txt(spec.title||"",left,tall?398:257,52,ink,705,"left","Georgia",500);
 for(let i=0;i<5;i++)line([[left,y-h*i/4],[left+span,y-h*i/4]],"#54432a33");
 const pts=v.map((z,i)=>[left+span*i/(v.length-1),y-h*(hi===lo?.5:(z-lo)/(hi-lo))]);
 const n=p*(v.length-1),j=Math.floor(n),some=pts.slice(0,j+1);
 if(j+1<v.length)some.push(pts[j].map((x,k)=>x+(pts[j+1][k]-x)*(n-j)));
 const [xx,yy]=some.at(-1);
 line([...some,[xx,y],[left,y]],grad(0,y-h,0,y,"#ff513c66","#ff513c00"),1,true);
 line(some,"#ff3c1a",9);circle(xx,yy,14,"#ff3c1a");
 txt(String(v[0])+(spec.unit||""),left,y+39,28,ink,260,"left");
 if(spec.labels)txt(spec.labels.at(-1),left+span,y+39,28,ink,330,"right")
}
function compare(p){
 rect(0,0,W,H,"#070712");const y=tall?909:563,bar=tall?470:(spec.title?315:390);
 for(let i=-8;i<9;i++)line([[W/2+i*97,y-90],[W/2+i*310,H]],"#8789ed36");
 for(let i=0;i<12;i++)line([[0,y-90+i*i*5],[W,y-90+i*i*5]],"#8789ed35");
 if(spec.title)txt(spec.title,tall?410:800,tall?232:66,51,white,W-190);
 spec.values.forEach((v,i)=>{
  const x=tall?235+i*349:527+i*537,col=i?"#56ffe1":"#ca80ff",w=tall?181:254;
  const h=bar*v/Math.max(...spec.values)*ease(p*1.18-i*.18);
  bloom(x,y-h*.46,370,col+"40");
  at(x-w/2,y,1,0,()=>{
   if(h>0){
    rect(0,0,w,195,grad(0,0,0,195,col+"59","transparent"));
    glow(col,25,0,()=>{
     rect(0,-h,w,h,grad(0,0,w,0,col+"c7",col+"38",col+"7d"));
     line([[0,-h],[39,-h-31],[w+39,-h-31],[w,-h]],col,1,true);
     line([[w,0],[w+39,-31],[w+39,-h-31],[w,-h]],col+"aa",1,true);
     line([[0,0],[0,-h],[w,-h],[w,0],[0,0]],white,3)
    })
   }
   txt(v+(spec.unit||""),w/2,-h-83,53,white,305);
   txt(spec.labels[i],w/2,60,48,white,tall?280:408)
  })
 })
}
function donut(p){
 rect(0,0,W,H,grad(0,0,W,H,"#fff5be","#ffe27a"));
 const sum=spec.values.reduce((s,v)=>s+v,0),x=tall?410:1090,y=tall?527:377,r=tall?204:217;
 let angle=-TAU/4;
 txt(spec.title||"Breakdown",tall?420:115,tall?173:164,79,ink,tall?686:562,tall?"center":"left");
 spec.values.forEach((v,i)=>{
  const arc=v/sum*TAU*p,mid=angle+arc/2;
  c.beginPath();c.arc(x,y,r,angle,angle+arc);c.strokeStyle=colors[i];c.lineWidth=120;c.lineCap="butt";c.stroke();
  let cy=(tall?843:282)+i*66;
  circle(tall?142:132,cy,16,colors[i]);txt(spec.labels[i],tall?182:178,cy,42,ink,340,"left");
  const pct=+(v/sum*100).toFixed(1)+"%";
  txt(pct,tall?721:661,cy,40,ink,155,"right");
  if(arc>1)txt(pct,x+r*Math.cos(mid),y+r*Math.sin(mid),31,i===2?ink:white,105);
  angle+=arc
 })
}
function network(p){
 const total=Math.max(...spec.starts.map((s,i)=>s+spec.values[i]));
 const x=tall?241:340,w=tall?474:907,y=tall?475:223;
 rect(0,0,W,H,grad(0,0,0,H,"#020f1944","#020c18d9","#02101a00"));
 const t=(spec.unit||"ms");
 txt(total.toFixed(3).replace(/\.?0+$/,"")+" "+t,x+w,y-101,73,white,411,"right");
 c.setLineDash([5,11]);line([[x+w,y-48],[x+w,y+spec.values.length*95-40]],white,3);c.setLineDash([]);
 spec.values.forEach((v,i)=>{
  const a=spec.starts[i],b=clamp((total*p-a)/(v||1)),cy=y+i*95;
  glow("#000",8,1,()=>txt(spec.labels[i],x-25,cy,39,white,tall?158:241,"right"));
  if(v*b>0)glow("#00fff9",24,0,()=>rect(x+w*a/total,cy-21,w*v*b/total,42,grad(0,cy-21,0,cy+21,"#bfffff","#14cccb"),6))
 })
}
window.__setTime=(t,d)=>{
 c.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);c.clearRect(0,0,W,H);
 c.save();c.lineJoin="round";c.lineCap="round";
 const p=ease(t/Math.min(1.08,d*.64));
 const alpha=clamp(t/.12)*clamp((d-t)/.27);
 [browser,code,grid,clay,holo,cpu,type,inkFlow,trend,compare,donut,network][scene-1](p);
 c.globalCompositeOperation="destination-in";
 if([5,7,12].includes(scene))rect(0,0,W,H,grad(0,H*(tall?.68:.77),0,H*(tall?.76:.88),"#fff","transparent"));
 c.globalAlpha=alpha;rect(0,0,W,H,"white");c.restore();
 // Keep Chromium PNG output consistently RGBA, even on opaque hold frames.
 c.clearRect(0,0,2,2)
};
