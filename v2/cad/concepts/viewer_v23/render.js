// A depth buffer keeps the shell and electronics independent for X-ray, even
// in embedded browsers without GPU acceleration. Coordinates remain in mm.
let buffer,depth,ids,scale,width,height,ratio
function draw(){
 queued=false
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(!w||!h)return
 ratio=moving?Math.min(1,850/w):Math.min(2,2100/w,1350/h)
 width=Math.round(w*ratio);height=Math.round(h*ratio)
 if(canvas.width!==width||canvas.height!==height){
  canvas.width=width;canvas.height=height
  buffer=ctx.createImageData(width,height);depth=new Float32Array(width*height);ids=new Uint8Array(width*height)
 }
 const A=az*rad,E=el*rad,c=Math.cos(A),s=Math.sin(A),u=Math.cos(E),t=Math.sin(E)
 let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity
 const travel=mode==='explode'?Number(slider.value)/100:0
 for(const o of active){
  const {v,p}=o,[dx,dy,tz]=o.travel.map(n=>n*travel)
  const dz=tz-(focus.value==='all'&&/^(mic|speaker)/.test(o.name)?(o.name.endsWith('Fix')?31:(o.name.endsWith('Disc')||o.name.endsWith('Tape'))?23:15)*travel:0)
  let l=Infinity,r=-Infinity,b=Infinity,a=-Infinity
  for(let i=0;i<v.length;i+=3){
   const x=v[i]+dx,y=v[i+1]+dy,z=v[i+2]+dz,d=s*x-c*y
   const X=p[i]=c*x+s*y,Y=p[i+1]=t*d-u*z
   p[i+2]=u*d+t*z
   if(X<l)l=X;if(X>r)r=X;if(Y<b)b=Y;if(Y>a)a=Y
  }
  o.box=[l,b,r,a];x0=Math.min(x0,l);x1=Math.max(x1,r);y0=Math.min(y0,b);y1=Math.max(y1,a)
 }
 const margin=labels.checked?Math.min(63,h*.18):22
 scale=zoom*Math.min((width-2*ratio*Math.min(38,w*.08))/(x1-x0),(height-2*ratio*margin)/(y1-y0))
 const ox=width/2-(x1+x0)*scale/2+pan[0]*ratio,oy=height/2-(y1+y0)*scale/2+pan[1]*ratio
 for(const o of active){
  const p=o.p
  for(let i=0;i<p.length;i+=3){p[i]=ox+p[i]*scale;p[i+1]=oy+p[i+1]*scale;p[i+2]*=scale}
 }
 const pixels=buffer.data
 pixels.fill(0);ids.fill(0);depth.fill(-Infinity)
 const xray=mode==='xray'
 const order=xray?[...active.filter(o=>!o.shell),...active.filter(o=>o.shell)]:active
 for(let no=0;no<order.length;no++){
  const {p,f,rgb,shell,mat}=order[no],ghost=shell&&xray
  for(let k=0;k<f.length;k+=3){
   const i=f[k]*3,j=f[k+1]*3,l=f[k+2]*3
   const x=p[i],y=p[i+1],z=p[i+2],bx=p[j]-x,by=p[j+1]-y,bz=p[j+2]-z,cx=p[l]-x,cy=p[l+1]-y,cz=p[l+2]-z
   const det=by*cx-bx*cy
   if(det<.00001)continue
   const xl=Math.max(0,Math.ceil(x+Math.min(0,bx,cx))),xr=Math.min(width-1,Math.floor(x+Math.max(0,bx,cx)))
   const yt=Math.max(0,Math.ceil(y+Math.min(0,by,cy))),yb=Math.min(height-1,Math.floor(y+Math.max(0,by,cy)))
   if(xl>xr||yt>yb)continue
   const nx=bz*cy-by*cz,ny=bx*cz-bz*cx,inv=1/Math.sqrt(nx*nx+ny*ny+det*det)
   const light=(det*.72-ny*.62-nx*.31)*inv,edge=1-det*inv
   const shade=.56+.57*Math.max(0,light)+.08*edge
   const shine=(mat==='metal'?88:34)*Math.pow(Math.max(0,(det*.912-ny*.38-nx*.15)*inv),20)+12*edge*edge
   const R=rgb[0]*shade+shine,G=rgb[1]*shade+shine,B=rgb[2]*shade+shine
   const ax=-cy/det,ay=cx/det,dx=by/det,dy=-bx/det
   for(let yy=yt;yy<=yb;yy++){
    let m=(xl-x)*ax+(yy-y)*ay,n=(xl-x)*dx+(yy-y)*dy,idx=yy*width+xl
    for(let xx=xl;xx<=xr;xx++,idx++,m+=ax,n+=dx){
     if(m<-.00001||n<-.00001||m+n>1.00001)continue
     const d=z+m*bz+n*cz
     if(d<=depth[idx])continue
     if(ghost&&ids[idx]&&!order[ids[idx]-1].shell)continue
     const a=idx*4
     depth[idx]=d;ids[idx]=no+1
     pixels[a]=R;pixels[a+1]=G;pixels[a+2]=B;pixels[a+3]=ghost?65+edge*70:255
    }
   }
  }
 }
 if(!moving){
  const r=Math.max(1,Math.round(ratio)),jump=r*width
  for(let i=jump;i<ids.length-jump;i++){
   if(!ids[i])continue
   const z=depth[i],a=i*4
   if(Math.abs(z-depth[i-r])>3*r||Math.abs(z-depth[i-jump])>3*r||Math.abs(z-depth[i+r])>3*r||Math.abs(z-depth[i+jump])>3*r){
    if(pixels[a+3]<255)pixels[a+3]=168
    else{pixels[a]*=.77;pixels[a+1]*=.8;pixels[a+2]*=.83}
   }
  }
 }
 ctx.putImageData(buffer,0,0)
 ctx.setTransform(ratio,0,0,ratio,0,0)
 const ink=getComputedStyle($('.details h3')).color,muted=getComputedStyle($('.details p')).color
 const background=getComputedStyle($('.space')).backgroundColor
 ctx.fillStyle=muted;ctx.strokeStyle=muted;ctx.lineWidth=1;ctx.font='11px system-ui';ctx.textAlign='left'
 const unit=[.01,.02,.05,.1,.2,.5,1,2,5,10,20,50,100].filter(v=>v*scale/ratio<Math.min(85,w*.17)).pop()||.01
 const end=16+unit*scale/ratio
 ctx.beginPath();ctx.moveTo(16,h-17);ctx.lineTo(16,h-12);ctx.lineTo(end,h-12);ctx.lineTo(end,h-17);ctx.stroke();ctx.fillText(unit+' mm',16,h-21)
 if(labels.checked&&!moving){
  const targets=leaders()
  const anchors=[]
  for(const [id,text] of targets[focus.value]||[[focus.value,notes[focus.value][0]]]){
   const o=active.find(a=>a.name===id)
   if(!o)continue
   const [l,b,r,a]=o.box
   let xx=(ox+(r+l)*.5*scale)/ratio,yy=(oy+(b+a)*.5*scale)/ratio
   if(xx<0||xx>w||yy<0||yy>h)continue
   // Anchor each leader on a projected vertex near the part centre.
   let dist=Infinity,sx=xx,sy=yy
   for(let i=0;i<o.p.length;i+=3){
    const X=o.p[i]/ratio,Y=o.p[i+1]/ratio,d=(X-xx)**2+(Y-yy)**2
    if(d<dist){dist=d;sx=X;sy=Y}
   }
   anchors.push({x:sx,y:sy,text})
  }
  ctx.font='500 '+(w<440?11:12)+'px system-ui';ctx.textAlign='center';ctx.textBaseline='middle'
  const top=[],bottom=[]
  for(const a of anchors.sort((a,b)=>a.x-b.x)){
   const limit=w<490?2:3
   if(((a.y<h*.48||a.text==='Mic body'||a.text==='Rim')&&top.length<limit)||bottom.length>=limit)top.push(a);else bottom.push(a)
  }
  for(const row of [top,bottom]){
   const upper=row===top,ty=upper?19:h-20,edge=upper?8:Math.min(w*.23,end+10)
   row.forEach(({x,y,text},i)=>{
    const tw=ctx.measureText(text).width/2+5
    const cell=(w-edge-6)/row.length
    const tx=Math.max(edge+i*cell+tw,Math.min(x,edge+(i+1)*cell-tw))
    ctx.strokeStyle=muted;ctx.globalAlpha=.66;ctx.beginPath();ctx.moveTo(tx,ty+(upper?10:-10));ctx.lineTo(tx,ty+(upper?16:-16));ctx.lineTo(x,y);ctx.stroke();ctx.globalAlpha=1
    ctx.fillStyle=background;ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fill();ctx.stroke()
    ctx.fillRect(tx-tw,ty-9,2*tw,18);ctx.fillStyle=ink;ctx.fillText(text,tx,ty)
   })
  }
  ctx.textBaseline='alphabetic'
 }
 ctx.resetTransform()
 status.hidden=true
}
function schedule(fast=false){
 if(fast){moving=true;clearTimeout(timer);timer=setTimeout(()=>{moving=false;schedule()},125)}
 if(!queued){queued=true;requestAnimationFrame(draw)}
}
function fit(){zoom=1;pan=[0,0]}
function aim(key){
 camera.value=key
 ;[az,el]=key==='iso'&&own[focus.value]?own[focus.value]:presets[key]
 fit()
}
