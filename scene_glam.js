import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const FPS=25;let NF=0;const W=1920,H=1080,UP='#2ff0b8',DN='#ff5a7d',CY='#62d8ff',GOLD='#ffb545';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),out=x=>1-Math.pow(1-cl(x),4),io=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
const nl=(n,d=0)=>n.toLocaleString('nl-NL',{minimumFractionDigits:d,maximumFractionDigits:d});
let R=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(77);
let r,s,cam,comp,TL,M,morphs=[],B={},rest={},panel,pc,pt,cand=[],ring=[],dust,fc,fx,av,streaks=[];
const V=(x,y,z)=>new T.Vector3(x,y,z);
function canv(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]}
function recolor(map,fn){const im=map.image,[c,x]=canv(im.width,im.height);x.drawImage(im,0,0);const d=x.getImageData(0,0,c.width,c.height),p=d.data;for(let i=0;i<p.length;i+=4)fn(p,i);x.putImageData(d,0,0);const t=new T.CanvasTexture(c);t.flipY=map.flipY;t.colorSpace=T.SRGBColorSpace;t.wrapS=map.wrapS;t.wrapT=map.wrapT;t.channel=map.channel;t.anisotropy=8;return t}
function skyline(){const[c,x]=canv(4096,1400);let g=x.createLinearGradient(0,0,0,1400);g.addColorStop(0,'#03040f');g.addColorStop(.5,'#101a4a');g.addColorStop(.8,'#46308a');g.addColorStop(1,'#b0508e');x.fillStyle=g;x.fillRect(0,0,4096,1400);
 for(let L=0;L<3;L++){for(let i=0;i<4096;){const w=60+R()*130,h=(260+R()*620)*(1-.18*(2-L)*-1)*(.62+.19*(2-L)),y=1400-h;x.fillStyle=['#2b2c6e','#171c4c','#090d2a'][L];x.fillRect(i,y,w,h);if(R()>.6){x.fillRect(i+w/2-3,y-80,6,80);x.fillStyle='#ff6a8a';x.fillRect(i+w/2-5,y-84,10,10)}
  for(let a=i+8;a<i+w-10;a+=14)for(let b=y+12;b<1400;b+=20)if(R()>.62){x.fillStyle=R()>.75?'rgba(255,196,120,.85)':'rgba(120,205,255,'+(.25+R()*.5)+')';x.fillRect(a,b,7,9)}i+=w+R()*26}}
 const[c2,y]=canv(2048,700);y.filter='blur(3px)';y.drawImage(c,0,0,2048,700);const t=new T.CanvasTexture(c2);t.colorSpace=T.SRGBColorSpace;return t}
const glow=(c,k)=>new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k)});
window.init=async()=>{
 [TL,M]=await Promise.all(['build/timeline.json','build/market.json'].map(u=>fetch(u).then(q=>q.json())));
 NF=TL.frames;await document.fonts.load('600 40px Inter');
 r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setSize(W,H);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
 s=new T.Scene();s.background=new T.Color('#050818');s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment()).texture;s.environmentIntensity=.38;s.fog=new T.Fog('#0a1030',6,22);
 cam=new T.PerspectiveCamera(28,W/H,.05,60);
 // lights: soft key, cyan + magenta rims
 const add=(l,x,y,z,tx=0,ty=1.5)=>{l.position.set(x,y,z);if(l.target){l.target.position.set(tx,ty,0);s.add(l.target)}s.add(l)};
 add(new T.DirectionalLight('#ffe9d8',1.9),1.1,2.4,2.6);add(new T.DirectionalLight('#7fb8ff',.55),-2,1.5,2);add(new T.DirectionalLight('#35c8ff',3.2),-2,2.3,-1.8);add(new T.DirectionalLight('#ff4fb4',2.2),2,2.1,-1.8);
 // world
 const sky=new T.Mesh(new T.PlaneGeometry(26,8.9),new T.MeshBasicMaterial({map:skyline(),fog:false,color:'#b8b8d0'}));sky.position.set(0,3.1,-11);s.add(sky);
 const wall=new T.Group();s.add(wall);
 for(let i=0;i<=8;i++){const a=(i/8-.5)*2.3,x=Math.sin(a)*6.5,z=-Math.cos(a)*6.5+.5;const m=new T.Mesh(new T.BoxGeometry(.13,5,.2),new T.MeshStandardMaterial({color:'#141a30',metalness:.8,roughness:.35}));m.position.set(x,2.2,z);m.rotation.y=-a;wall.add(m);const e=new T.Mesh(new T.BoxGeometry(.018,5,.02),glow(i%2?'#3a6bff':'#22d5ff',2.2));e.position.set(x*.985,2.2,z*.985+.06);wall.add(e)}
 for(const[y,rad]of[[3.35,3.1],[3.6,2.5]]){const m=new T.Mesh(new T.TorusGeometry(rad,.022,8,120),glow('#6fdcff',2.4));m.rotation.x=Math.PI/2;m.position.set(0,y,-2.2);s.add(m);ring.push(m)}
 for(const[rad,a,c]of[[1.02,4.6,'#2bd0ff'],[1.16,1.5,'#ff4fb4'],[1.3,2.6,'#4a7dff']]){const m=new T.Mesh(new T.TorusGeometry(rad,.011,8,120,a),glow(c,2.3));m.position.set(0,1.55,-1.9);s.add(m);ring.push(m)}
 const fl=new T.Mesh(new T.CircleGeometry(9,64),new T.MeshStandardMaterial({color:'#03050f',metalness:.2,roughness:.45,envMapIntensity:.25,transparent:true,opacity:.86}));fl.rotation.x=-Math.PI/2;s.add(fl);
 const grid=new T.PolarGridHelper(9,24,14,128,'#1c4d86','#143a70');grid.position.y=.004;s.add(grid);
 // real candles as architecture behind her
 const lo=48181,hi=50681,Y=v=>.55+(v-lo)/(hi-lo)*2.0;
 M.candles.forEach((c,i)=>{const a=(i/23-.5)*2.1,x=Math.sin(a)*4.6,z=-Math.cos(a)*4.6+.3,col=c[3]>=c[0]?UP:DN,g=new T.Group();
  const b=new T.Mesh(new T.BoxGeometry(.2,1,.2),new T.MeshStandardMaterial({color:col,emissive:col,emissiveIntensity:.42,roughness:.3}));const h=Math.max(.05,Math.abs(Y(c[3])-Y(c[0])));b.scale.y=h;b.position.y=(Y(c[0])+Y(c[3]))/2;
  const w=new T.Mesh(new T.BoxGeometry(.022,Y(c[1])-Y(c[2]),.022),glow(col,1.3));w.position.y=(Y(c[1])+Y(c[2]))/2;g.add(b,w);g.position.set(x,0,z);g.rotation.y=-a;s.add(g);const m=g.clone();m.scale.y=-1;s.add(m);cand.push([g,m])});
 const n=260,p=new Float32Array(n*3);for(let i=0;i<n;i++){p[i*3]=(R()-.5)*7;p[i*3+1]=R()*3.4;p[i*3+2]=-4+R()*4.6}const pg=new T.BufferGeometry();pg.setAttribute('position',new T.BufferAttribute(p,3));dust=new T.Points(pg,new T.PointsMaterial({color:'#8fdcff',size:.012,transparent:true,opacity:.6,blending:T.AdditiveBlending,depthWrite:false}));s.add(dust);
 // hologram panel
 [pc,fx]=[...canv(1320,960)];pt=new T.CanvasTexture(pc);pt.colorSpace=T.SRGBColorSpace;pt.anisotropy=8;
 panel=new T.Mesh(new T.PlaneGeometry(.76,.553),new T.MeshBasicMaterial({map:pt,transparent:true,toneMapped:false,fog:false,depthWrite:false}));s.add(panel);
 const rt=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4});comp=new EffectComposer(r,rt);comp.addPass(new RenderPass(s,cam));comp.addPass(new UnrealBloomPass(new T.Vector2(W/2,H/2),.42,.55,1.0));comp.addPass(new OutputPass());
 const[c,x]=canv(W,H);fc=c;window.F=x;document.body.appendChild(c);
 return {frames:NF}
};
function aim(b,c,dir){const o=B[b],k=B[c];if(!o||!k)return;o.updateWorldMatrix(true,true);const a=o.getWorldPosition(V()),e=k.getWorldPosition(V()).sub(a).normalize();const q=new T.Quaternion().setFromUnitVectors(e,dir.clone().normalize());const pw=o.parent.getWorldQuaternion(new T.Quaternion()),ow=o.getWorldQuaternion(new T.Quaternion());o.quaternion.copy(pw.invert().multiply(q.multiply(ow)))}
function rot(b,x,y,z){B[b]&&B[b].quaternion.multiply(new T.Quaternion().setFromEuler(new T.Euler(x,y,z)))}
const seg=t=>{let i=0;TL.segs.forEach((q,j)=>{if(t>=q.start-.25)i=j});return i};
function visemes(t){const o={};for(const[a,d,v]of TL.vis){const c=a+d/2-.035,w=d/2+.075;const k=1-Math.abs(t-c)/w;if(k>0)o[v]=Math.max(o[v]||0,k*k*(3-2*k))}let sum=0;for(const k in o)sum+=o[k];if(sum>1)for(const k in o)o[k]/=sum;return o}
const blinks=[.35,2.9,5.6,8.7,11.4,13.7,16.9,19.6,21.0,24.4,27.2,28.5,31.6,34.0,35.6,38.4,40.9];
function face(t,si){const f=TL.fps,i=t*f|0,e=(TL.env[i]||0)*.5+(TL.env[Math.max(0,i-1)]||0)*.25+(TL.env[i+1]||0)*.25;const v=visemes(t),W_={};const amp={aa:.85,E:.7,I:.6,O:.85,U:.8,PP:.95,FF:.9,DD:.6,SS:.6,CH:.7,kk:.5,nn:.55,RR:.55};for(const k in v)W_['viseme_'+k]=v[k]*amp[k]*(k==='PP'||k==='FF'?1:.75+.35*e);
 let jaw=0;const J={aa:.42,O:.3,E:.28,I:.14,U:.12,kk:.12,nn:.1,RR:.14,DD:.08};for(const k in v)jaw+=(J[k]||0)*v[k];W_.jawOpen=jaw*(.45+.75*e);
 let b=0;for(const q of blinks){const d=t-q;if(d>0&&d<.22)b=Math.max(b,d<.07?d/.07:1-(d-.07)/.15)}
 const smile=[.42,.26,.2,.2,.06,.42][si]+(t>TL.segs[5].end-.6?.2*io((t-TL.segs[5].end+.6)/.5):0);
 W_.eyeBlinkLeft=W_.eyeBlinkRight=b;W_.mouthSmileLeft=W_.mouthSmileRight=smile*.8;W_.cheekSquintLeft=W_.cheekSquintRight=smile*.4;W_.eyeSquintLeft=W_.eyeSquintRight=smile*.25;W_.browInnerUp=.12+.25*(si===4)+.18*cl(Math.sin(t*1.7+1))*e;W_.browOuterUpLeft=W_.browOuterUpRight=.1+.15*cl(Math.sin(t*1.1));
 for(const o of morphs){o.morphTargetInfluences.fill(0);for(const k in W_){const j=o.morphTargetDictionary[k];if(j!=null)o.morphTargetInfluences[j]=W_[k]}}}
function pose(t,si){for(const k in rest)B[k].quaternion.copy(rest[k]);const n=(a,b)=>Math.sin(t*a+b)*.6+Math.sin(t*a*1.73+b*2.1)*.4;
 rot('Spine',.012*Math.sin(t*1.5),.025*n(.5,1),.012*n(.6,0));rot('Spine2',.014*Math.sin(t*1.5+.4),.02*n(.7,2),0);
 let look=0;for(const q of TL.segs.slice(1,5)){const d=t-q.start;look=Math.max(look,io((d+.15)/.35)*(1-io((d-.75)/.45)))}
 rot('Neck',.02*n(1.3,.3),.07*look+.03*n(.8,3),0);rot('Head',.03*n(1.9,1)-.01,.16*look+.04*n(.9,5),.03*n(.7,4));
 for(const e of['LeftEye','RightEye'])rot(e,0,.16*look,0);
 // left arm (screen right) presents the panel, right arm relaxed
 let g=0;TL.segs.slice(1,5).forEach((q,i)=>{const d=t-q.start;g=Math.max(g,io((d+.1)/.6)*(1-io((d-[3.1,3.6,3.1,3.4][i])/.8)))});
 const w=.03*Math.sin(t*2.3),L=(a,b)=>a.clone().lerp(b,g);
 aim('LeftArm','LeftForeArm',L(V(.3,-1,.04),V(.5,-.86,.2)));aim('LeftForeArm','LeftHand',L(V(.1,-1,.22),V(.5,.42+w,.75)));aim('LeftHand','LeftHandMiddle1',L(V(.02,-1,.25),V(.62,.55+w,.5)));
 aim('RightArm','RightForeArm',V(-.3,-1,.04));aim('RightForeArm','RightHand',V(-.1,-1,.22+.03*n(.6,1)));aim('RightHand','RightHandMiddle1',V(-.02,-1,.25));
 for(const S of['Left','Right'])for(const[f,k]of[['Index',.12],['Middle',.2],['Ring',.27],['Pinky',.32]])for(let j=1;j<4;j++)rot(S+'Hand'+f+j,k,0,0)}
// ---------- hologram contents
const txt=(q,x,y,sz,c='#fff',al='left',w=600)=>{fx.font=`${w} ${sz}px Inter`;fx.fillStyle=c;fx.textAlign=al;fx.fillText(q,x,y)};
function chart(x,y,w,h,k,mark){const lo=48000,hi=50900,Y=v=>y+h-(v-lo)/(hi-lo)*h;fx.lineWidth=2;for(const v of[48000,49000,50000]){fx.strokeStyle='rgba(120,200,255,.2)';fx.beginPath();fx.moveTo(x,Y(v));fx.lineTo(x+w-110,Y(v));fx.stroke();txt(nl(v),x+w,Y(v)+10,28,'#9fc3e6','right',500)}
 const st=(w-130)/24;M.candles.forEach((c,i)=>{const a=out((k*1.5-i/24)*2.2);if(a<=0)return;const X=x+st*(i+.5),col=c[3]>=c[0]?UP:DN;fx.globalAlpha*=1;fx.strokeStyle=fx.fillStyle=col;const m=(c[1]+c[2])/2;const z=v=>Y(m+(v-m)*a);fx.lineWidth=3;fx.beginPath();fx.moveTo(X,z(c[1]));fx.lineTo(X,z(c[2]));fx.stroke();const t0=z(Math.max(c[0],c[3])),t1=z(Math.min(c[0],c[3]));fx.fillRect(X-st*.34,t0,st*.68,Math.max(4,t1-t0))});
 if(mark>0){const X=x+st*14.5,yy=Y(50681);fx.globalAlpha=cl(mark);fx.strokeStyle=GOLD;fx.lineWidth=4;fx.beginPath();fx.arc(X,yy,14+30*(1-out(mark)),0,7);fx.stroke();fx.globalAlpha=1}
 return Y}
function drawPanel(t,si){const q=TL.segs[si],d=t-q.start+.2;fx.setTransform(1,0,0,1,0,0);fx.globalAlpha=1;fx.clearRect(0,0,1320,960);const X=70,Rr=1250;
 fx.save();const k=out(d/.5);fx.beginPath();fx.roundRect(8,8+470*(1-k),1304,4+940*k,34);fx.fillStyle='rgba(6,13,40,.975)';fx.fill();fx.strokeStyle='rgba(98,216,255,.85)';fx.lineWidth=4;fx.stroke();fx.clip();
 const c=q.caps[1]?q.caps[1][0]:q.start,d2=t-c;
 if(si===1){const v=mix(48500,M.price,out(d/1.3));txt('Bitcoin / USD',X,120,46,'#9fd8ff');txt('$ '+nl(Math.round(v/ (d<1.4?1:1))),X-4,300,172);const a=out(d2/.4);fx.globalAlpha=a;fx.fillStyle=UP;fx.beginPath();fx.moveTo(X+4,410);fx.lineTo(X+30,366);fx.lineTo(X+56,410);fx.fill();txt('2,0% in 24 uur',X+78+30*(1-a),412,58,UP);fx.globalAlpha=1;chart(X,490,Rr-X,390,cl((d-.3)/1.8),0)}
 if(si===2){const a=d2>0;txt(a?'Weer onder $ 50.000':'Hoogste koers vandaag',X,120,46,'#9fd8ff');const v=a?mix(50681,M.price,io(d2/.9)):mix(49412,50681,out((d-.2)/1.2));txt('$ '+nl(Math.round(v)),X-4,280,150,a?DN:GOLD);const Y=chart(X,360,Rr-X,520,1,cl((d-.9)/.5));if(a){fx.setLineDash([16,12]);fx.strokeStyle='#ffffff';fx.lineWidth=4;fx.beginPath();fx.moveTo(X,Y(50000));fx.lineTo(X+(Rr-X-120)*out(d2/.6),Y(50000));fx.stroke();fx.setLineDash([])}}
 if(si===3){txt('Rendement bitcoin',X,120,46,'#9fd8ff');const mid=500,row=(lab,v,y,a,col)=>{txt(lab,X,y-28,46,'#dcecff');const w=Math.abs(v)/18.02*760*out(a/.8);fx.fillStyle='rgba(120,200,255,.13)';fx.beginPath();fx.roundRect(X,y,760,96,16);fx.fill();fx.fillStyle=col;fx.beginPath();fx.roundRect(X,y,Math.max(16,w),96,16);fx.fill();txt((v>0?'+':'−')+nl(Math.abs(v)*out(a/.8),0)+'%',Rr,y+86,118,col,'right')};row('7 dagen',M.ch7,280,d-.3,UP);if(d2>-.1)row('30 dagen',M.ch30,560,d2,DN);else txt('30 dagen',X,532,46,'rgba(220,236,255,.4)')}
 if(si===4){txt('Angst- en hebzuchtindex',X,120,46,'#9fd8ff');const cx=660,cy=640,ra=400;const cs=['#ff4668','#ff9a4a','#ffd95a','#9be26b','#2ff0b8'];cs.forEach((c0,i)=>{const kk=out((d-.15-i*.07)/.5);fx.strokeStyle=c0;fx.lineWidth=60;fx.globalAlpha=(i===0||d2<1.6?1:.35)*kk;fx.beginPath();fx.arc(cx,cy,ra,Math.PI*(1+i/5)+.015,Math.PI*(1+(i+1)/5)-.015);fx.stroke()});fx.globalAlpha=1;const val=mix(70,M.fg,out((d-.3)/1.8))+.5*Math.sin(t*5)*cl(d/2),an=Math.PI*(1+val/100);fx.strokeStyle='#fff';fx.lineWidth=14;fx.lineCap='round';fx.beginPath();fx.moveTo(cx+Math.cos(an)*215,cy+Math.sin(an)*215);fx.lineTo(cx+Math.cos(an)*355,cy+Math.sin(an)*355);fx.stroke();txt(nl(Math.round(d>2.2?M.fg:val)),cx,cy+10,210,'#fff','center');const a=out((d2-2.3)/.4);fx.globalAlpha=a;txt('Extreme angst',cx,cy+160+20*(1-a),86,'#ff6a86','center');fx.globalAlpha=1;txt('0',cx-ra,cy+60,34,'#9fc3e6','center',500);txt('100',cx+ra,cy+60,34,'#9fc3e6','center',500)}
 fx.restore();pt.needsUpdate=true;
 const inn=si>0&&si<5?out(d/.5):0,ou=t>q.end+.12&&si===4?1-io((t-q.end-.12)/.2):1;panel.visible=false;window.PA=inn*ou;window.PI=inn;panel.material.opacity=inn*ou;panel.position.set(.835+.12*(1-inn),1.45+.006*Math.sin(t*1.2),.12);panel.rotation.y=-.13}
// ---------- camera per beat: [x,y,z, tx,ty] start -> end
const HOST=[[960,1.12,1.0],[470,1.0,1.03],[470,1.03,1.0],[470,1.0,1.03],[470,1.03,1.0],[960,1.04,1.1]];
const CAM=[[[1.3,1.25,3.6,0,1.55],[.1,1.56,2.6,0,1.6]],[[.5,1.5,2.5,.5,1.6],[.42,1.5,2.35,.42,1.6]],[[.62,1.5,2.4,.55,1.6],[.5,1.52,2.3,.45,1.6]],[[.3,1.6,2.5,.42,1.6],[.45,1.56,2.35,.45,1.6]],[[.6,1.5,2.35,.5,1.6],[.45,1.54,2.25,.42,1.6]],[[-.25,1.6,2.4,0,1.6],[.05,1.58,2.6,0,1.6]]];
const load=u=>new Promise((a,b)=>{const m=new Image();m.onload=()=>a(m);m.onerror=()=>b(Error(u));m.src=u});const [hc,hx]=canv(512,512),[hd,hy]=canv(512,512);
async function host(i){const n=String(Math.min(i,NF-1)).padStart(4,'0');const[f,a]=await Promise.all([load(`real/run/host/f${n}.jpg`),load(`real/run/host/a${n}.png`)]);hx.globalCompositeOperation='source-over';hx.drawImage(f,0,0);const d=hx.getImageData(0,0,512,512);hy.filter='blur(.8px)';hy.drawImage(a,0,0);const m=hy.getImageData(0,0,512,512).data,p=d.data;for(let y=0,k=0;y<512;y++)for(let x=0;x<512;x++,k+=4){let al=cl((m[k]/255-.38)/.58);if((x<105||x>405||y<45)&&p[k+2]>p[k]+8)al*=1-cl((p[k+2]-p[k]-8)/22);p[k]*=1.09;p[k+1]*=1.07;p[k+2]*=1.04;if(y>185&&y<300&&x>120&&x<375&&p[k+2]>p[k]-12){const q=cl((p[k+2]-p[k]+12)/12)*cl((165-p[k+1])/45),l=p[k+1];p[k]=mix(p[k],l*.72,.75*q);p[k+1]=mix(l,l*1.04,q);p[k+2]=mix(p[k+2],Math.min(255,l*1.36+6),.75*q)}const side=cl((x-330)/170),sl=cl((170-x)/170),L=(p[k]+p[k+1]+p[k+2])/765,r=.13*L;p[k]=cl(p[k]*(.97-.05*sl)+r*side*120,0,255);p[k+1]=cl(p[k+1]*.97+r*(sl*150+side*20),0,255);p[k+2]=cl(p[k+2]*1.05+r*(sl*255+side*190),0,255);p[k+3]=al*255}hx.clearRect(0,0,512,512);hx.putImageData(d,0,0)}
window.frame=async(i)=>{const t=i/FPS,si=seg(t),q=TL.segs[si],a=si?q.start-.25:0,b=si<5?TL.segs[si+1].start-.25:NF/FPS,k=(t-a)/(b-a),C=CAM[si],e=si?1-Math.pow(1-k,2):out(t/4.2),c=C[0].map((v,j)=>mix(v,C[1][j],e));
 cam.position.set(c[0]+.008*Math.sin(t*.9),c[1]+.005*Math.sin(t*1.3),c[2]);cam.lookAt(c[3],c[4],0);
 drawPanel(t,si);
 cand.forEach(([g,m],j)=>{const k=Math.max(.001,out((t-.05-j*.045)/.7)*(1+.035*Math.sin(t*2-j*.55)));g.scale.y=k;m.scale.y=-k});
 ring[2].rotation.z=t*.35;ring[3].rotation.z=-t*.5;ring[4].rotation.z=t*.22+2;dust.position.y=.08*Math.sin(t*.4);dust.rotation.y=t*.012;
 await host(i);comp.render();F.globalAlpha=1;F.drawImage(r.domElement,0,0);{const a1=TL.segs[1].start,a5=TL.segs[5].start,L=io((t-a1+.3)/.55)*(1-io((t-a5+.1)/.55)),big=1-L;const op=out((t-.1)/.6);
 const w=mix(830,900,big),h=mix(800,850,big)*mix(.02,1,op),x=mix(105,960-w/2,L===0?1:1-L),y=mix(122,88,big)+(mix(800,850,big)-h)/2,ph=(t*.02)%1;
 F.save();F.shadowColor='rgba(60,190,255,.6)';F.shadowBlur=46;F.beginPath();F.roundRect(x,y,w,h,40);F.fillStyle='#071436';F.fill();F.shadowBlur=0;F.clip();
 F.filter='blur(7px) brightness(.62)';F.drawImage(r.domElement,360+80*Math.sin(t*.12),60,1000,960,x-20,y-20,w+40,h+40);F.filter='none';
 const z=w*1.07*(1.0125+.0125*Math.sin(t*.35));F.imageSmoothingQuality='high';F.drawImage(hc,x+w/2-z/2+w*.032,y+h-z*.995+(z-w)*.2+ (h-w)*.0,z,z);
 const vg=F.createLinearGradient(0,y+h-170,0,y+h);vg.addColorStop(0,'rgba(3,8,30,0)');vg.addColorStop(1,'rgba(3,8,30,.55)');F.fillStyle=vg;F.fillRect(x,y,w,h);F.restore();
 F.lineWidth=3;F.strokeStyle='rgba(120,222,255,.95)';F.beginPath();F.roundRect(x,y,w,h,40);F.stroke();
 if(window.PA>0){F.globalAlpha=window.PA;F.shadowColor='rgba(60,190,255,.45)';F.shadowBlur=40;F.drawImage(pc,995+90*(1-window.PI),210+5*Math.sin(t*1.2),858,624);F.shadowBlur=0;F.globalAlpha=1}}
 // captions
 F.textAlign='center';let cap=null;for(const z of TL.segs)for(const y of z.caps)if(t>=y[0]-.05&&t<y[1]+.15)cap=y;
 if(cap){F.font='600 42px Inter';const w=F.measureText(cap[2]).width;F.globalAlpha=out((t-cap[0]+.05)/.2);F.fillStyle='rgba(4,8,26,.78)';F.beginPath();F.roundRect(960-w/2-30,962,w+60,72,18);F.fill();F.fillStyle='#fff';F.fillText(cap[2],960,1013)}
 F.globalAlpha=.7;F.fillStyle='#050a20';F.beginPath();F.roundRect(1452,20,440,42,21);F.fill();F.globalAlpha=1;F.textAlign='right';F.font='500 22px Inter';F.fillStyle='#c4dcf5';F.fillText('Stand 25 dec 2026, 20:24 · AI-avatar',1870,49);F.globalAlpha=1;
 const end=NF/FPS,f=Math.max(1-io(t/.25),io((t-end+.5)/.4));if(f>0){F.fillStyle=`rgba(3,5,16,${f})`;F.fillRect(0,0,W,H)}
 return fc.toDataURL('image/jpeg',.95).slice(23)};
