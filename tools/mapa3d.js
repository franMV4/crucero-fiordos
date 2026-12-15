const M3=/*M3META*/{}/*END*/, RUTA=/*RUTA*/{}/*END*/;
const EXAG=6, KM=M3.km, A=M3.aspect;                       // 10 unidades de ancho = KM km
const YM=EXAG*10/(KM*1000);                                 // metros -> unidades (con exageración)
const wx=u=>(u-.5)*10, wz=v=>(v-.5)*10*A;
const PINS=[['Copenhague','Días 1 y 8',0,'d1'],['Hellesylt','Día 3',1,'d3'],['Geiranger','Día 3',2,'d3'],['Ålesund','Día 4',3,'d4'],['Flåm','Día 5',4,'d5'],['Kiel','Día 7',5,'d7']];
// [botón, u, v, distancia, inclinación, giro]
const VIEWS=[['Ruta completa',.5,.47,21,.95,0],['Geiranger',.5*(RUTA.ports[1][1]+RUTA.ports[2][1])+.004,.5*(RUTA.ports[1][2]+RUTA.ports[2][2]),1.35,.5,-1.75],
 ['Ålesund',RUTA.ports[3][1]+.01,RUTA.ports[3][2]+.004,1.6,.62,.5],['Flåm',RUTA.ports[4][1],RUTA.ports[4][2]-.012,1.3,.5,Math.PI],
 ['Kiel',RUTA.ports[5][1],RUTA.ports[5][2],3.2,.85,0],['Copenhague',RUTA.ports[0][1],RUTA.ports[0][2],3.2,.85,0]];
const m3html=()=>`<section class="sec m3s"><div class="w"><h2>La ruta, <em>en relieve</em></h2><p class="lead">El relieve real de Dinamarca y Noruega, con la altura multiplicada por seis para que se aprecien las montañas y los fiordos. Arrastrad para girar, usad la rueda o pellizcad para acercar, o elegid un puerto.</p>
<div class="m3" id="m3"><canvas role="img" aria-label="Mapa en 3D del recorrido: Copenhague, Hellesylt, Geiranger, Ålesund, Flåm, Kiel y vuelta a Copenhague"></canvas><div class="m3l">${PINS.map(p=>`<a class="pin" href="#${p[3]}"><i></i><span><b>${p[0]}</b>${p[1]}</span></a>`).join('')}</div>
<div class="m3load">Cargando el relieve…</div><div class="m3z"><button type="button" data-z="-1" aria-label="Acercar">+</button><button type="button" data-z="1" aria-label="Alejar">−</button></div>
<div class="m3v" role="group" aria-label="Ir a">${VIEWS.map((v,i)=>`<button type="button" data-v="${i}" ${i?'':'aria-pressed="true"'}>${v[0]}</button>`).join('')}</div></div>
<p class="note">Relieve: Terrain Tiles de Mapzen en AWS Open Data (SRTM, GMTED, ETOPO1 y Kartverket, entre otras). La línea es una ruta aproximada por mar; el barco que se mueve sobre ella es orientativo.</p></div></section>`;

function mapa3d(){
 const box=document.getElementById('m3'); if(!box) return;
 const cv=box.querySelector('canvas'), gl=cv.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:false});
 if(!gl){box.querySelector('.m3load').textContent='Vuestro navegador no puede mostrar el mapa en 3D.';return}
 const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const load=src=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src='img/'+src});
 const pix=i=>{const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,i.width,i.height).data};
 const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o};
 const prog=(v,f)=>{const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,'#version 300 es\n'+v));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;\n'+f));gl.linkProgram(p);
  const U={};for(let i=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i--;){const n=gl.getActiveUniform(p,i).name;U[n]=gl.getUniformLocation(p,n)}return{p,U}};
 const FOG=[.043,.106,.122];
 const T=prog(`in vec3 p;uniform mat4 M;uniform vec4 B;out vec2 uv;out vec3 wp;void main(){uv=(p.xz-B.xy)/(B.zw-B.xy);wp=p;gl_Position=M*vec4(p,1.);}`,
  `in vec2 uv;in vec3 wp;uniform sampler2D S;uniform vec4 R;uniform vec3 C,F;uniform float E,G;out vec4 o;
  void main(){if(wp.x>R.x&&wp.x<R.z&&wp.z>R.y&&wp.z<R.w)discard;
   vec3 c=texture(S,uv).rgb;float f=smoothstep(E*.7,E*2.6,distance(wp,C));
   vec2 e=min(uv,1.-uv);float k=mix(1.,smoothstep(0.,.05,min(e.x,e.y/${A.toFixed(3)})),G);
   o=vec4(mix(F,c,(1.-f*.9)*k),1.);}`);
 const L=prog(`in vec4 a;in vec2 b;uniform mat4 M;uniform float W;out float s;out float d;void main(){s=b.x;d=b.y;gl_Position=M*vec4(a.x+a.z*W,.004,a.y+a.w*W,1.);}`,
  `in float s;in float d;uniform float t,al,sp;out vec4 o;void main(){float e=1.-smoothstep(.55,1.,abs(d));float q=fract(s/sp-t);
   float g=smoothstep(.82,.97,q)*(1.-smoothstep(.97,1.,q));o=vec4(mix(vec3(.85,.27,.19),vec3(1.,.93,.82),g),e*al);}`);
 const P=prog(`uniform mat4 M;uniform vec3 X;uniform float Z;void main(){gl_Position=M*vec4(X,1.);gl_PointSize=Z;}`,
  `out vec4 o;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;vec3 c=r<.45?vec3(1.):vec3(.85,.27,.19);o=vec4(c,(1.-smoothstep(.85,1.,r)));}`);

 // ---- ruta: cinta con anchura en pantalla constante
 const pts=RUTA.pts.map(([u,v])=>[wx(u),wz(v)]), cum=[0];
 for(let i=1;i<pts.length;i++)cum.push(cum[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));
 const rv=new Float32Array(pts.length*12);
 pts.forEach((p,i)=>{const a=pts[Math.max(i-1,0)],b=pts[Math.min(i+1,pts.length-1)];let nx=-(b[1]-a[1]),nz=b[0]-a[0];const l=Math.hypot(nx,nz)||1;nx/=l;nz/=l;
  rv.set([p[0],p[1],nx,nz,cum[i],1,p[0],p[1],-nx,-nz,cum[i],-1],i*12)});
 const rb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,rb);gl.bufferData(gl.ARRAY_BUFFER,rv,gl.STATIC_DRAW);
 const rva=gl.createVertexArray();gl.bindVertexArray(rva);
 let loc=gl.getAttribLocation(L.p,'a');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,4,gl.FLOAT,false,24,0);
 loc=gl.getAttribLocation(L.p,'b');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,24,16);
 const along=s=>{s=((s%cum.at(-1))+cum.at(-1))%cum.at(-1);let lo=0,hi=cum.length-1;while(hi-lo>1){const m=(lo+hi)>>1;cum[m]<=s?lo=m:hi=m}
  const f=(s-cum[lo])/((cum[hi]-cum[lo])||1);return[pts[lo][0]+(pts[hi][0]-pts[lo][0])*f,.004,pts[lo][1]+(pts[hi][1]-pts[lo][1])*f]};

 // ---- terreno
 const meshes=[];
 function grid(hp,w,h,u0,v0,u1,v1,tex,isBase){
  const V=new Float32Array(w*h*3);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=j*w+i;V[k*3]=wx(u0+(u1-u0)*i/(w-1));V[k*3+1]=hp[k*4]/255*2200*YM;V[k*3+2]=wz(v0+(v1-v0)*j/(h-1))}
  const I=new Uint32Array((w-1)*(h-1)*6);let n=0;
  for(let j=0;j<h-1;j++)for(let i=0;i<w-1;i++){const a=j*w+i,b=a+1,c=a+w,d=c+1;I[n++]=a;I[n++]=c;I[n++]=b;I[n++]=b;I[n++]=c;I[n++]=d}
  const va=gl.createVertexArray();gl.bindVertexArray(va);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,V,gl.STATIC_DRAW);
  const l=gl.getAttribLocation(T.p,'p');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,I,gl.STATIC_DRAW);
  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,tex);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  const r=M3.rect, pad=.6/M3.base[0];
  meshes.push({va,n,t,B:[wx(u0),wz(v0),wx(u1),wz(v1)],R:isBase?[wx(r[0]+pad),wz(r[1]+pad),wx(r[2]-pad),wz(r[3]-pad)]:[1e9,1e9,-1e9,-1e9],G:isBase?1:0});
 }

 // ---- cámara
 const cam={u:VIEWS[0][1],v:VIEWS[0][2],d:VIEWS[0][3],p:VIEWS[0][4],y:VIEWS[0][5]};let fly=null,dirty=true;
 const fit=()=>Math.max(1,1.45/(cv.clientWidth/cv.clientHeight));
 const persp=(f,a,n,fa)=>{const t=1/Math.tan(f/2);return[t/a,0,0,0,0,t,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0]};
 const look=(e,c)=>{let z=[e[0]-c[0],e[1]-c[1],e[2]-c[2]],l=Math.hypot(...z);z=z.map(x=>x/l);let x=[z[2],0,-z[0]];l=Math.hypot(...x)||1;x=x.map(q=>q/l);
  const y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];return[x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-(x[0]*e[0]+x[1]*e[1]+x[2]*e[2]),-(y[0]*e[0]+y[1]*e[1]+y[2]*e[2]),-(z[0]*e[0]+z[1]*e[1]+z[2]*e[2]),1]};
 const mul=(a,b)=>{const o=new Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+j]*b[i*4+k];o[i*4+j]=s}return o};
 let MVP,EYE,TGT;
 function matrices(){const w=cv.clientWidth,h=cv.clientHeight;TGT=[wx(cam.u),0,wz(cam.v)];
  EYE=[TGT[0]+cam.d*Math.sin(cam.y)*Math.cos(cam.p),cam.d*Math.sin(cam.p),TGT[2]+cam.d*Math.cos(cam.y)*Math.cos(cam.p)];
  MVP=mul(persp(.7,w/h,cam.d*.02,cam.d*6),look(EYE,TGT))}
 const proj=p=>{const m=MVP,x=m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],y=m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];
  return w<=0?null:[(x/w*.5+.5)*cv.clientWidth,(.5-y/w*.5)*cv.clientHeight]};
 const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
 function go(i){const v=VIEWS[i],a={...cam};let dy=v[5]-a.y;dy=Math.atan2(Math.sin(dy),Math.cos(dy));
  const b={u:v[1],v:v[2],d:v[3]*(i?1:fit()),p:v[4],y:a.y+dy};fly=reduce?null:{a,b,t0:performance.now(),T:1700};if(reduce)Object.assign(cam,b);dirty=true;
  box.querySelectorAll('.m3v button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.v==i))}

 // ---- controles
 const ptr=new Map();let pinch=0;
 const clampCam=()=>{cam.p=Math.min(1.45,Math.max(.18,cam.p));cam.d=Math.min(30,Math.max(.35,cam.d));cam.u=Math.min(1,Math.max(0,cam.u));cam.v=Math.min(1,Math.max(0,cam.v));dirty=true};
 const pan=(dx,dy)=>{const k=cam.d*1.1/cv.clientHeight,c=Math.cos(cam.y),s=Math.sin(cam.y);const mx=(-dx*c-dy*s)*k,mz=(dx*s-dy*c)*k;cam.u+=mx/10;cam.v+=mz/(10*A)};
 cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);ptr.set(e.pointerId,{x:e.clientX,y:e.clientY,b:e.button||e.shiftKey});fly=null;
  box.querySelectorAll('.m3v button').forEach(x=>x.setAttribute('aria-pressed',false))});
 cv.addEventListener('pointermove',e=>{const q=ptr.get(e.pointerId);if(!q)return;const dx=e.clientX-q.x,dy=e.clientY-q.y;
  if(ptr.size===1){if(q.b)pan(dx,dy);else{cam.y-=dx*.006;cam.p+=dy*.005}}
  else{q.x+=dx;q.y+=dy;const [a,b]=[...ptr.values()],dd=Math.hypot(a.x-b.x,a.y-b.y);if(pinch)cam.d*=pinch/dd;pinch=dd;pan(dx/2,dy/2);clampCam();return}
  q.x=e.clientX;q.y=e.clientY;clampCam()});
 const up=e=>{ptr.delete(e.pointerId);pinch=0};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
 cv.addEventListener('contextmenu',e=>e.preventDefault());
 cv.addEventListener('wheel',e=>{e.preventDefault();fly=null;cam.d*=Math.exp(e.deltaY*.0012);clampCam()},{passive:false});
 box.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{fly=null;cam.d*=b.dataset.z>0?1.5:1/1.5;clampCam()});
 box.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>go(+b.dataset.v));

 // ---- dibujo
 const pins=[...box.querySelectorAll('.pin')];
 const ro=new ResizeObserver(()=>{const r=Math.min(devicePixelRatio,2);cv.width=Math.round(cv.clientWidth*r);cv.height=Math.round(cv.clientHeight*r);dirty=true});ro.observe(cv);
 let vis=true;const io=new IntersectionObserver(es=>{vis=es[0].isIntersecting;if(vis)requestAnimationFrame(frame)});io.observe(box);
 let ready=false,running=false;
 function frame(now){
  if(!cv.isConnected){ro.disconnect();io.disconnect();gl.getExtension('WEBGL_lose_context')?.loseContext();return}
  if(!vis||!ready||document.hidden){running=false;return}running=true;
  if(fly){const k=Math.min(1,(now-fly.t0)/fly.T),e=ease(k),h=Math.sin(k*Math.PI);for(const q in fly.b)cam[q]=fly.a[q]+(fly.b[q]-fly.a[q])*e;
   cam.d*=1+h*Math.min(1.2,Math.abs(Math.log(fly.b.d/fly.a.d))*.15+Math.hypot(fly.b.u-fly.a.u,fly.b.v-fly.a.v)*3);if(k>=1)fly=null}
  matrices();const r=Math.min(devicePixelRatio,2);gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.useProgram(T.p);gl.uniformMatrix4fv(T.U.M,false,MVP);gl.uniform3fv(T.U.C,EYE);gl.uniform3fv(T.U.F,FOG);gl.uniform1f(T.U.E,cam.d);
  for(const m of meshes){gl.bindVertexArray(m.va);gl.bindTexture(gl.TEXTURE_2D,m.t);gl.uniform4fv(T.U.B,m.B);gl.uniform4fv(T.U.R,m.R);gl.uniform1f(T.U.G,m.G);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_INT,0)}
  const t=reduce?0:now/1000;gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.useProgram(L.p);gl.bindVertexArray(rva);
  gl.uniformMatrix4fv(L.U.M,false,MVP);gl.uniform1f(L.U.W,cam.d*.0042*(900/Math.max(cv.clientHeight,300)));gl.uniform1f(L.U.t,t*.35);gl.uniform1f(L.U.sp,cam.d*.22);
  gl.depthMask(false);gl.disable(gl.DEPTH_TEST);gl.uniform1f(L.U.al,.32);gl.drawArrays(gl.TRIANGLE_STRIP,0,pts.length*2);
  gl.enable(gl.DEPTH_TEST);gl.uniform1f(L.U.al,1);gl.drawArrays(gl.TRIANGLE_STRIP,0,pts.length*2);gl.depthMask(true);
  const ship=along(reduce?cum.at(-1)*.3:t*cum.at(-1)/70);gl.disable(gl.DEPTH_TEST);gl.useProgram(P.p);gl.uniformMatrix4fv(P.U.M,false,MVP);gl.uniform3fv(P.U.X,ship);gl.uniform1f(P.U.Z,15*r);gl.drawArrays(gl.POINTS,0,1);
  const shown=[];
  PINS.forEach((p,i)=>{const q=RUTA.ports[p[2]],s=proj([wx(q[1]),.004,wz(q[2])]),el=pins[i];
   if(!s||s[0]<-40||s[1]<-40||s[0]>cv.clientWidth+40||s[1]>cv.clientHeight+40){el.hidden=true;return}el.hidden=false;
   el.style.transform=`translate(${s[0].toFixed(1)}px,${s[1].toFixed(1)}px)`;const hit=shown.some(o=>Math.abs(o[0]-s[0])<120&&Math.abs(o[1]-s[1])<44);el.classList.toggle('lite',hit);if(!hit)shown.push(s)});
  requestAnimationFrame(frame)}
 Promise.all(['alt.png','mapa.jpg','alt2.png','mapa2.jpg'].map(load)).then(([a,b,c,d])=>{
  grid(pix(a),M3.base[0],M3.base[1],0,0,1,1,b,1);const r=M3.rect;grid(pix(c),M3.det[0],M3.det[1],r[0],r[1],r[2],r[3],d,0);
  ready=true;box.classList.add('ok');cam.d=VIEWS[0][3]*fit();if(!running)requestAnimationFrame(frame)})
 .catch(e=>{box.querySelector('.m3load').textContent='No se ha podido cargar el relieve.';console.error(e)});
}
