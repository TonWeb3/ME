// Shared 3D kit for the blocky and painted renderers: props, masks, outfits, powers, vehicles, weather.
// All sizes are in metres; each renderer passes a material factory M(colour, glow) and anchor points on its characters.
import * as T from '/three.module.js';
export const POWER_COLOURS={speed:0xffe27a,flight:0xdff3ff,electric:0x9fd8ff,water:0x4aa8ff,fire:0xff7a2a,ice:0xbfeaff,wind:0xe6f2f2,earth:0x9a7a4a,darkness:0x6a3aa8,light:0xfff2b0,heal:0x7aff9a};
const B=(w,h,d,m,x=0,y=0,z=0,p=null)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(x,y,z);o.castShadow=true;if(p)p.add(o);return o};
const Cy=(r0,r1,h,m,x=0,y=0,z=0,p=null,seg=10)=>{const o=new T.Mesh(new T.CylinderGeometry(r0,r1,h,seg),m);o.position.set(x,y,z);o.castShadow=true;if(p)p.add(o);return o};
const Sp=(r,m,x=0,y=0,z=0,p=null,sx=1,sy=1,sz=1)=>{const o=new T.Mesh(new T.SphereGeometry(r,14,10),m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=true;if(p)p.add(o);return o};
function textTex(txt,bg='#f5f0e2',fg='#141820'){
 const c=document.createElement('canvas');c.width=256;c.height=160;const q=c.getContext('2d');
 q.fillStyle=bg;q.fillRect(0,0,256,160);q.strokeStyle='#3a6a8a';q.lineWidth=8;q.strokeRect(8,8,240,144);
 q.fillStyle=fg;q.textAlign='center';q.textBaseline='middle';
 let px=46;do{q.font=`800 ${px}px Montserrat,Arial,sans-serif`;px-=2}while(q.measureText(txt).width>220&&px>16);
 q.fillText(txt,128,82,226);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}
// ---------- hand-held props: grip at origin, the long end points DOWN (-y) so it points forward when the arm is raised ----------
export function prop(kind,M,label=''){
 const g=new T.Group(),steel=M(0xc9d2da),wood=M(0x7a5232),dark=M(0x2a2a30),gold=M(0xd9a441);
 switch(kind){
  case'sword':B(.07,.1,.03,gold,0,.09,0,g);B(.3,.05,.05,gold,0,0,0,g);B(.06,.95,.018,steel,0,-.52,0,g);Cy(.001,.04,.1,steel,0,-1.03,0,g,4).rotation.x=Math.PI;Sp(.04,gold,0,.17,0,g);break;
  case'axe':Cy(.025,.025,1.1,wood,0,-.4,0,g,6);B(.06,.3,.34,steel,0,-.88,.15,g);B(.05,.1,.12,dark,0,-.85,-.02,g);break;
  case'spear':Cy(.02,.02,1.9,wood,0,.5,0,g,6);Cy(.001,.05,.3,steel,0,1.6,0,g,6);break;
  case'shield':{const s=Cy(.38,.38,.05,M(0x8a3a3a),0,-.15,.22,g,20);s.rotation.x=Math.PI/2;Sp(.09,gold,0,-.15,.26,g);const r=Cy(.4,.4,.04,gold,0,-.15,.215,g,20);r.rotation.x=Math.PI/2;break}
  case'bow':{const a=new T.Mesh(new T.TorusGeometry(.5,.025,6,20,Math.PI),wood);a.rotation.z=Math.PI/2;a.position.set(0,-.55,.05);g.add(a);B(.005,1,.005,dark,.0,-.55,.05,g).position.x=-.0;break}
  case'staff':Cy(.03,.03,1.8,wood,0,.6,0,g,6);Sp(.1,M(0x7ad8ff,1.2),0,1.55,0,g);break;
  case'hammer':Cy(.03,.03,1.0,wood,0,-.4,0,g,6);B(.2,.2,.38,steel,0,-.9,0,g);break;
  case'pistol':B(.04,.1,.07,dark,0,-.03,-.01,g);B(.045,.045,.28,dark,0,-.1,.12,g);break;
  case'rifle':B(.05,.12,.07,dark,0,-.03,0,g);B(.05,.06,.9,dark,0,-.1,.28,g);B(.05,.1,.25,wood,0,-.12,-.3,g);B(.03,.07,.2,dark,0,-.2,.1,g);break;
  case'torch':Cy(.025,.03,.7,wood,0,.2,0,g,6);Sp(.1,M(0xff9a2a,1.5),0,.65,0,g,1,1.5,1);break;
  case'lantern':B(.16,.2,.16,M(0xffd27a,1),0,-.2,0,g);B(.2,.03,.2,dark,0,-.1,0,g);B(.2,.03,.2,dark,0,-.3,0,g);break;
  case'wrench':Cy(.025,.025,.7,steel,0,-.3,0,g,6);Cy(.09,.09,.04,steel,0,-.7,0,g,6).rotation.x=Math.PI/2;break;
  case'shovel':Cy(.025,.025,1.3,wood,0,-.4,0,g,6);B(.22,.3,.03,steel,0,-1.1,0,g);break;
  case'book':B(.2,.28,.05,M(0x6a3a2a),0,-.15,.05,g);B(.17,.25,.04,M(0xf3ead8),0,-.15,.06,g);break;
  case'flag':{Cy(.02,.02,1.8,wood,0,.5,0,g,6);const fm=label?new T.MeshBasicMaterial({map:textTex(label,'#c2453b','#ffffff')}):M(0xc2453b);B(.5,.32,.01,fm,.27,1.2,0,g);break}
  case'briefcase':B(.42,.3,.1,M(0x4a3a2a),0,-.3,0,g);B(.1,.03,.03,dark,0,-.13,0,g);break;
  case'phone':B(.06,.2,.05,dark,0,-.06,.04,g);B(.07,.06,.06,dark,0,.04,.06,g);B(.07,.06,.06,dark,0,-.16,.06,g);break;
  case'paper':{if(label){const pm=new T.MeshBasicMaterial({map:textTex(label)});B(.38,.24,.012,pm,0,-.08,.06,g)}else{B(.34,.22,.01,M(0xf5f0e2),0,-.08,.06,g);B(.24,.02,.012,M(0x3a6a8a),0,-.02,.065,g);B(.18,.015,.012,M(0x7a7a7a),-.03,-.09,.065,g)}break}
  case'key':Cy(.05,.05,.015,gold,0,.04,0,g,12).rotation.x=Math.PI/2;B(.025,.16,.015,gold,0,-.08,0,g);B(.05,.02,.015,gold,.03,-.13,0,g);break;
  case'coffee':Cy(.065,.055,.15,M(0xf2ece1),0,-.06,.02,g,12);Cy(.058,.058,.02,M(0x4a2c1a),0,.01,.02,g,10);break;
  case'bag':Sp(.18,M(0x7a5636),0,-.22,0,g,1,1.15,.85);Cy(.06,.08,.08,gold,0,-.04,0,g,8);break;
  case'gem':new T.Mesh(new T.OctahedronGeometry(.11),M(0x55e8ff,1.4));{const q=new T.Mesh(new T.OctahedronGeometry(.11),M(0x55e8ff,1.4));q.position.set(0,-.08,.05);g.add(q);break}
  case'potion':Sp(.1,M(0x78ff8a,1.1),0,-.16,.02,g);Cy(.03,.04,.09,M(0xd8e8f0),0,-.04,.02,g,8);Cy(.035,.035,.03,wood,0,.02,.02,g,8);break;
  case'camera':B(.22,.14,.12,dark,0,-.06,.04,g);Cy(.055,.055,.08,M(0x5a6270),0,-.06,.12,g,12).rotation.x=Math.PI/2;B(.06,.04,.04,steel,.06,.03,.04,g);break;
  case'microphone':Cy(.022,.022,.22,dark,0,-.1,0,g,8);Sp(.055,steel,0,.04,0,g);break;
  case'flashlight':Cy(.035,.045,.26,dark,0,-.08,.06,g,10).rotation.x=Math.PI/2;Cy(.048,.048,.02,M(0xfff4b0,1.5),0,-.08,.2,g,10).rotation.x=Math.PI/2;break;
  case'map':{const mm=label?new T.MeshBasicMaterial({map:textTex(label,'#ebd8b0','#4a3018')}):M(0xebd8b0);B(.44,.3,.012,mm,0,-.08,.06,g);Cy(.02,.02,.32,wood,-.22,-.08,.06,g,8);Cy(.02,.02,.32,wood,.22,-.08,.06,g,8);break}
 }
 return g}
// ---------- head items. D = {top,half,front,chin}: the head box of the host character, in metres, origin at eye level ----------
export function headItem(kind,M,D,accent=0xd9a441){
 const g=new T.Group();const metal=M(0x9aa3ad),olive=M(0x4a5a30),dark=M(0x1d1d24);
 switch(kind){
  case'cap':{Sp(D.half*1.08,olive,0,D.top-.01,0,g,1,.5,1.05);B(D.half*1.5,.014,.1,olive,0,D.top-.045,D.front+.04,g);B(.05,.04,.01,M(accent,.5),0,D.top-.05,D.front+.001,g);break}
  case'helmet':{const h=new T.Mesh(new T.SphereGeometry(D.half*1.2,18,12,0,Math.PI*2,0,Math.PI*.6),metal);h.position.set(0,D.top-.09,0);h.scale.set(1,.55,1.05);h.castShadow=true;g.add(h);B(.02,.1,.02,metal,0,D.top-.02,D.front+.04,g);break}
  case'hood':{const m=M(0x2a2733),h=new T.Mesh(new T.SphereGeometry(D.half*1.35,18,12,0,Math.PI*2,0,Math.PI*.55),m);h.position.set(0,D.top-.09,-.01);h.scale.set(1,.7,1.12);h.castShadow=true;g.add(h);B(D.half*2.3,.38,.14,m,0,-.06,-D.half*1.05,g);B(.1,.3,.08,m,D.half*1.15,-.05,0,g);B(.1,.3,.08,m,-D.half*1.15,-.05,0,g);break}
  case'crown':{Cy(D.half*1.05,D.half*1.05,.05,M(0xd9a441),0,D.top,0,g,16);for(let i=0;i<6;i++){const a=i/6*6.283,t=Cy(.001,.022,.07,M(0xd9a441),Math.cos(a)*D.half*1.05,D.top+.06,Math.sin(a)*D.half*1.05,g,5)}break}
  case'eye_mask':B(D.half*2.15,.05,.03,dark,0,.01,D.front+.004,g);break;
  case'half_mask':B(D.half*1.9,.09,.03,dark,0,-.06,D.front+.004,g);break;
  case'full_mask':{const m=Sp(D.half*1.12,M(0xe8e4dc),0,-.01,.01,g,1,1.12,.95);B(.035,.012,.02,M(0x111111),-D.half*.45,.02,D.front+.02,g);B(.035,.012,.02,M(0x111111),D.half*.45,.02,D.front+.02,g);B(.015,.015,.02,M(0x111111,.8),0,-.09,D.front+.02,g);break}
  case'gas_mask':{B(D.half*1.9,.09,.03,dark,0,.01,D.front+.004,g);B(D.half*1.5,.1,.05,M(0x3a4030),0,-.07,D.front+.02,g);Cy(.03,.03,.06,dark,0,-.09,D.front+.07,g,8).rotation.x=Math.PI/2;break}
 }
 return g}
// ---------- outfits ----------
export const OUTFIT_COLOURS={uniform:[0x5a6b3a,0x3f4a2a],armor:[0x9aa3ad,0x6a717a],hero_suit:[0x2a4fb8,0x1f3a8a],suit:[0x23262e,0x1b1d24],robe:[0x6a3a8a,0x6a3a8a],rags:[0x5a4a3a,0x4a3a2a]};
export function outfitItems(style,M,D,accent=0xd9a441){
 const out={chest:null,shL:null,shR:null,hips:null,shinL:null,shinR:null};const sh=()=>{const g=new T.Group();return g};
 const c=new T.Group(),hp=new T.Group(),l=sh(),r=sh(),sL=sh(),sR=sh();
 switch(style){
  case'uniform':B(.07,.09,.02,M(accent),.1,.14,D.chestFront,c);B(.07,.09,.02,M(0x3f4a2a),-.1,.0,D.chestFront,c);B(.16,.015,.02,M(0xe0d8c0),-.1,.07,D.chestFront+.002,c);B(D.hipHalf*2.15,.07,D.hipFront*2.1,M(0x2a2218),0,0,0,hp);B(.05,.05,.02,M(accent,.5),0,0,D.hipFront+.005,hp);for(const g of[l,r])B(.1,.025,.1,M(accent),0,.02,0,g);break;
  case'armor':{const m=M(0x9aa3ad),t=M(accent,.3);B(D.chestHalf*2.1,D.chestH*.92,.07,m,0,.02,D.chestFront,c);B(.08,.12,.02,t,0,.05,D.chestFront+.04,c);for(const g of[l,r])Sp(.11,m,0,.02,0,g,1.15,.75,1.1);for(const g of[sL,sR]){B(.1,.3,.1,m,0,-.2,.0,g)}break}
  case'hero_suit':{const e=Sp(.08,M(accent,.8),0,.06,D.chestFront+.005,c,1,1.15,.2);B(D.hipHalf*2.1,.06,D.hipFront*2.1,M(accent),0,0,0,hp);break}
  case'suit':B(.045,.2,.02,M(0xf2f2f2),0,.06,D.chestFront+.003,c);B(.035,.16,.02,M(0xc0392b),0,.03,D.chestFront+.015,c);B(.12,.04,.02,M(0x1a1c22),-.1,.15,D.chestFront-.01,c).rotation.z=.4;B(.12,.04,.02,M(0x1a1c22),.1,.15,D.chestFront-.01,c).rotation.z=-.4;break;
  case'robe':{const k=Cy(D.hipHalf*1.4,D.hipHalf*2.5,.95,M(0x6a3a8a),0,-.44,0,hp,18);k.material=M(0x6a3a8a);B(D.hipHalf*2.2,.06,D.hipFront*2.3,M(accent),0,0,0,hp);break}
 }
 return{chest:c,hips:hp,shL:l,shR:r,shinL:sL,shinR:sR}}
export function cape(M,colour,D){const g=new T.Group(),m=M(colour);const p=B(D.chestHalf*2.1,.95,.03,m,0,-.38,-D.chestBack,g);p.userData.cape=true;return g}
// ---------- powers ----------
const glow=(c,o=.9)=>new T.MeshBasicMaterial({color:c,transparent:true,opacity:o,depthWrite:false,fog:false});
export function power(kind){
 const col=POWER_COLOURS[kind]||0xffffff,g=new T.Group(),it=[];const add=(m,d={})=>{g.add(m);it.push({m,...d});return m};
 const N=kind=='electric'?0:kind=='speed'||kind=='wind'?12:16;
 for(let i=0;i<N;i++){const r=Math.random()*6.28,h=Math.random();let m;
  if(kind=='speed'){m=new T.Mesh(new T.BoxGeometry(.015,.015,.9+Math.random()*.8),glow(col,.7));add(m,{a:r,h,s:1+Math.random()})}
  else if(kind=='flight'||kind=='wind'){m=new T.Mesh(new T.TorusGeometry(.35+Math.random()*.3,.012,4,16,Math.PI*1.2),glow(col,.6));m.rotation.x=Math.PI/2;add(m,{a:r,h,s:1+Math.random()})}
  else if(kind=='earth'){m=new T.Mesh(new T.DodecahedronGeometry(.07+Math.random()*.08),new T.MeshBasicMaterial({color:i%2?0x8a6a3a:0x6a5a4a}));add(m,{a:r,h,s:.6+Math.random()*.6})}
  else if(kind=='ice'){m=new T.Mesh(new T.OctahedronGeometry(.08),glow(col,.85));m.scale.set(.5,1.8,.5);add(m,{a:r,h,s:.7+Math.random()*.6})}
  else if(kind=='fire'){m=new T.Mesh(new T.ConeGeometry(.07,.28,5),glow(i%2?0xff8a2a:0xffc34a,.9));add(m,{a:r,h,s:.8+Math.random()})}
  else if(kind=='darkness'){m=new T.Mesh(new T.SphereGeometry(.1+Math.random()*.1,8,6),new T.MeshBasicMaterial({color:i%3?0x2a1048:0x6a3aa8,transparent:true,opacity:.7,depthWrite:false}));add(m,{a:r,h,s:.6+Math.random()*.5})}
  else if(kind=='heal'){m=new T.Mesh(new T.BoxGeometry(.05,.05,.01),glow(col,.9));const q=new T.Mesh(new T.BoxGeometry(.015,.05,.01),glow(col,.9));q.rotation.z=Math.PI/2;m.add(q);add(m,{a:r,h,s:.5+Math.random()*.4})}
  else{m=new T.Mesh(new T.SphereGeometry(.045+Math.random()*.03,8,6),glow(col,.85));add(m,{a:r,h,s:.8+Math.random()})}}
 if(kind=='electric')for(let i=0;i<5;i++){const geo=new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(new Float32Array(9*3),3));const l=new T.Line(geo,new T.LineBasicMaterial({color:i%2?0xffffff:col,fog:false}));add(l,{arc:true})}
 if(kind=='light'||kind=='electric'||kind=='fire'||kind=='darkness'||kind=='heal'){const L=new T.PointLight(col,0,5);g.add(L);g.userData.light=L}
 g.userData={kind,items:it,col,light:g.userData.light};return g}
export function updatePower(g,t,on=1){
 const{kind,items,col,light}=g.userData;g.visible=on>0;if(!on)return;
 items.forEach((q,i)=>{const m=q.m,tt=t*q.s+q.h*6.28;
  if(q.arc){const p=m.geometry.attributes.position,a=(Math.floor(t*14)+i*7)*1.7,r0=.25+(i%3)*.12;let x=Math.cos(a)*r0,y=.35+i*.28+(i%2)*.15,z=Math.sin(a)*r0;for(let k=0;k<9;k++){p.setXYZ(k,x,y,z);x+=(Math.random()-.5)*.28;y+=(Math.random()-.4)*.16;z+=(Math.random()-.5)*.28}p.needsUpdate=true;m.visible=Math.sin(t*37+i*5)>-.3;return}
  const R=.45+q.h*.2;
  switch(kind){
   case'speed':m.position.set(Math.cos(q.a)*.35,.2+q.h*1.5,-.7-((t*3*q.s+q.h)%1)*.8);m.material.opacity=.7*(1-((t*3*q.s+q.h)%1));break;
   case'flight':case'wind':m.position.set(0,.2+((tt*.15)%1)*1.6,0);m.rotation.z=tt*2;m.scale.setScalar(.6+((tt*.15)%1)*.5);break;
   case'earth':m.position.set(Math.cos(tt)*R,.15+((t*.35*q.s+q.h)%1)*1.4,Math.sin(tt)*R);m.rotation.set(tt,tt*.7,0);break;
   case'ice':m.position.set(Math.cos(tt*.8)*R,.4+q.h*1.2+Math.sin(tt)*.05,Math.sin(tt*.8)*R);m.rotation.set(0,tt,Math.sin(tt)*.5);break;
   case'fire':{const y=((t*.9*q.s+q.h)%1);m.position.set(Math.cos(q.a+t)*R*.9,.1+y*1.6,Math.sin(q.a+t)*R*.9);m.scale.setScalar(1-y*.8);break}
   case'darkness':{const y=((t*.3*q.s+q.h)%1);m.position.set(Math.cos(q.a+t*.5)*(R+y*.4),.1+y*1.8,Math.sin(q.a+t*.5)*(R+y*.4));m.scale.setScalar(.6+y);m.material.opacity=.7*(1-y);break}
   case'heal':{const y=((t*.35*q.s+q.h)%1);m.position.set(Math.cos(q.a)*R*.8,.1+y*1.8,Math.sin(q.a)*R*.8);m.scale.setScalar(Math.sin(y*3.14)+.1);break}
   default:m.position.set(Math.cos(tt*1.5)*R,.2+((t*.4*q.s+q.h)%1)*1.5,Math.sin(tt*1.5)*R)}});
 if(light)light.intensity=(kind=='electric'?(Math.sin(t*40)>0?3:1):kind=='fire'?2+Math.sin(t*20):1.8)*on,light.position.set(0,1.1,.4)}
// ---------- vehicles: front faces +z, wheels on y=0 ----------
export function vehicle(kind,M,colour){
 const g=new T.Group(),body=M(colour),dark=M(0x1a1c22),glass=M(0x7fa8c8),lamp=M(0xfff0b0,1.2),rot=[];glass.transparent=true;glass.opacity=.4;
 const wheel=(x,y,z,r=.34,w=.22)=>{const c=Cy(r,r,w,dark,x,y,z,g,14);c.rotation.z=Math.PI/2;rot.push(c);Cy(r*.55,r*.55,w+.02,M(0xb8bcc4),x,y,z,g,10).rotation.z=Math.PI/2};
 if(kind=='car'||kind=='sports_car'||kind=='truck'){
  const L=kind=='truck'?2.2:4.2,H=kind=='sports_car'?.42:.55;
  if(kind=='truck'){B(1.9,1.2,1.6,body,0,.95,1.6,g);B(1.7,.5,.1,glass,0,1.2,2.42,g);B(2.1,.12,6,dark,0,.4,-.8,g);B(2.1,1.7,3.4,M(0xd8d2c4),0,1.3,-1.2,g);for(const z of[1.7,-.6,-1.9])for(const x of[-.95,.95])wheel(x,.45,z,.45,.3)}
  else{B(1.8,H,L,body,0,.45+H/2,0,g);B(1.5,H*.9,L*.45,body,0,.45+H+H*.4,-.15,g);B(1.4,H*.7,L*.4,glass,0,.45+H+H*.4,-.15,g);if(kind=='sports_car'){B(1.7,.05,.4,dark,0,1.12,-L/2+.15,g)}
   for(const x of[-.9,.9])for(const z of[L*.32,-L*.32])wheel(x,.34,z)}
  for(const x of[-.6,.6])B(.3,.12,.05,lamp,x,.75,kind=='truck'?2.42:L/2+.01,g)}
 else if(kind=='bike'){wheel(0,.34,.75,.34,.1);wheel(0,.34,-.75,.34,.1);B(.12,.1,1.2,body,0,.7,0,g);B(.3,.3,.55,body,0,.95,.2,g);B(.22,.07,.6,dark,0,.9,-.4,g);B(.5,.04,.04,dark,0,1.15,.55,g);Cy(.03,.03,.5,dark,0,.9,.65,g,6).rotation.x=.4;B(.14,.12,.05,lamp,0,.95,.8,g)}
 else if(kind=='jet'){const f=Cy(.55,.4,7,body,0,1.4,0,g,14);f.rotation.x=Math.PI/2;const n=Cy(.001,.55,2,body,0,1.4,4.4,g,14);n.rotation.x=Math.PI/2;B(8.2,.08,1.8,body,0,1.35,-.4,g).geometry.translate(0,0,0);B(2.6,.08,1,body,0,1.5,-3.2,g);B(.08,1.2,1.2,body,0,2.1,-3,g);Sp(.4,glass,0,1.85,1.6,g,1,.7,2);Cy(.3,.38,.6,M(0xff8a2a,1.5),0,1.4,-3.8,g,10).rotation.x=Math.PI/2}
 else if(kind=='helicopter'){Sp(1,body,0,1.5,0,g,.9,.9,1.5);Cy(.14,.07,3.6,body,0,1.7,-3.2,g,8).rotation.x=Math.PI/2;B(.06,.9,.6,body,0,2.1,-4.9,g);Sp(.8,glass,0,1.65,1.1,g,.85,.7,.8);B(.1,.08,3,dark,.6,.5,0,g);B(.1,.08,3,dark,-.6,.5,0,g);B(.08,.7,.08,dark,.6,.95,.7,g);B(.08,.7,.08,dark,-.6,.95,.7,g);B(.08,.7,.08,dark,.6,.95,-.7,g);B(.08,.7,.08,dark,-.6,.95,-.7,g)
  const r=new T.Group();r.position.set(0,2.55,0);g.add(r);B(6.4,.04,.22,dark,0,0,0,r);B(.22,.04,6.4,dark,0,0,0,r);Cy(.08,.08,.2,dark,0,0,0,r,6);g.userData.rotor=r;const tr=new T.Group();tr.position.set(.1,2,-4.9);g.add(tr);B(.03,1.2,.1,dark,0,0,0,tr);g.userData.tail=tr}
 g.userData.wheels=rot;g.userData.kind=kind;
 g.userData.seat=kind=='bike'?[0,.95,-.35]:kind=='car'||kind=='sports_car'?[.45,.9,.35]:kind=='truck'?[.45,1.5,1.5]:[0,1.4,1.1];
 return g}
export function updateVehicle(g,t,speed){g.userData.wheels.forEach(w=>w.rotation.x=t*speed);if(g.userData.rotor)g.userData.rotor.rotation.y=t*28;if(g.userData.tail)g.userData.tail.rotation.x=t*30}
// ---------- weather ----------
export class Weather{
 constructor(S){this.S=S;const n=420,g=new T.BufferGeometry();this.base=new Float32Array(n*3).map(()=>Math.random());g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*6),3));this.rain=new T.LineSegments(g,new T.LineBasicMaterial({color:0xcfe0f0,transparent:true,opacity:.55,fog:false}));
  const sg=new T.BufferGeometry();sg.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3),3));this.snow=new T.Points(sg,new T.PointsMaterial({color:0xffffff,size:.07,fog:false,transparent:true,opacity:.9}));this.n=n;S.add(this.rain,this.snow);this.flash=0}
 update(kind,t,cam,fog){const r=this.rain,s=this.snow,n=this.n,b=this.base;r.visible=kind=='rain'||kind=='storm';s.visible=kind=='snow';
  if(r.visible){const p=r.geometry.attributes.position;for(let i=0;i<n;i++){const x=cam.x+(b[i*3]-.5)*16,z=cam.z-1-b[i*3+2]*14,y=((b[i*3+1]*10-t*(kind=='storm'?16:11))%10+10)%10-.5;p.setXYZ(i*2,x,y,z);p.setXYZ(i*2+1,x-.08,y+.5,z)}p.needsUpdate=true}
  if(s.visible){const p=s.geometry.attributes.position;for(let i=0;i<n;i++){const y=((b[i*3+1]*10-t*1.2)%10+10)%10-.5;p.setXYZ(i,cam.x+(b[i*3]-.5)*16+Math.sin(t+i)*.2,y,cam.z-1-b[i*3+2]*14)}p.needsUpdate=true}
  const k=Math.sin(t*1.3)*Math.sin(t*3.7)*Math.sin(t*0.37);this.flash=kind=='storm'&&k>.86?1:0;
  if(kind=='fog'||kind=='storm'||kind=='rain')fog.far=kind=='fog'?22:kind=='storm'?55:90,fog.near=kind=='fog'?3:fog.near;return this.flash}}

// ---------- Dress: puts a form (outfit, mask, headgear, cape), a held prop and a power on one character ----------
export const AIM=new Set(['sword','axe','hammer','wrench','shovel']);   // these point along the arm; everything else is carried facing forward
export class Dress{
 constructor(rig,M){this.rig=rig;this.M=M;this.key='';this.parts=[];this.prop=null;this.pw=null;this.burst=-9;this.sw=new T.Mesh(new T.SphereGeometry(1,16,12),glow(0xffffff,.0));rig.scene.add(this.sw);this.bl=new T.PointLight(0xffffff,0,6);rig.scene.add(this.bl)}
 clear(){for(const p of this.parts)p.parent&&p.parent.remove(p);this.parts=[];if(this.prop){this.rig.scene.remove(this.prop);this.prop=null}if(this.pw){this.pw.parent.remove(this.pw);this.pw=null}}
 hide(){if(this.prop)this.prop.visible=false;if(this.pw)this.pw.visible=false;this.sw.visible=false;this.bl.intensity=0;this.rig.sync&&this.rig.sync()}
 set(form,holds,pw,t,label=''){const f=form||{},key=JSON.stringify([f,holds||'none',pw||'none',label||'']);if(key==this.key)return;
  const first=this.key==='';const prevForm=this.formKey;this.key=key;this.formKey=JSON.stringify(f);this.clear();
  const{rig,M}=this,A=rig.anchors,D=rig.D,acc=f.accent?+('0x'+f.accent.slice(1)):0xd9a441,add=(o,a)=>{if(o&&a){a.add(o);this.parts.push(o)}};
  if(f.headgear&&f.headgear!='none')add(headItem(f.headgear,M,D,acc),A.head);
  if(f.mask&&f.mask!='none')add(headItem(f.mask,M,D,acc),A.head);
  const o=outfitItems(f.outfit_style,M,D,acc);add(o.chest,A.chest);add(o.hips,A.hips);add(o.shL,A.shL);add(o.shR,A.shR);add(o.shinL,A.shinL);add(o.shinR,A.shinR);
  if(f.cape)add(cape(M,f.outfit_style=='hero_suit'?acc:0x8a2a2a,D),A.back);
  rig.recolor&&rig.recolor(f);
  if(holds&&holds!='none'){this.prop=prop(holds,M,label);this.prop.scale.setScalar(rig.k);rig.scene.add(this.prop);this.hand=holds=='shield'?0:1}
  if(pw&&pw!='none'){this.pw=power(pw);this.pw.scale.setScalar(rig.k);rig.root.add(this.pw)}
  if(!first&&prevForm!==this.formKey)this.burst=t}
 update(t,fwd){const{rig}=this;
  if(this.prop){this.prop.visible=true;this.prop.scale.setScalar(rig.kNow?rig.kNow():rig.k);const h=rig.hand(this.hand),yaw=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),Math.atan2(fwd.x,fwd.z));this.prop.position.copy(h);
   if(AIM.has(this.holdsKind())){const d=h.clone().sub(rig.shoulder(this.hand)).normalize().multiplyScalar(.5).addScaledVector(fwd,.9).addScaledVector(new T.Vector3(0,1,0),.15).normalize();this.prop.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),d)}else this.prop.quaternion.copy(yaw)}
  if(this.pw)updatePower(this.pw,t,1);
  const b=t-this.burst,on=b>=0&&b<.8;this.sw.visible=on;this.bl.intensity=on?25*(1-b/.8):0;
  if(on){const c=rig.anchors.chest.getWorldPosition(new T.Vector3());this.sw.position.copy(c);this.sw.scale.setScalar(rig.k*(.3+b*5));this.sw.material.opacity=.8*(1-b/.8);this.sw.material.color.set(this.pw?power_col(this.pw):0xfff2b0);this.bl.position.copy(c)}}
 holdsKind(){return JSON.parse(this.key)[1]}}
function power_col(pw){return pw.userData.col}
export function burstLight(){}

// where a vehicle is at time u of a shot (len seconds): x/z in scene units, yaw about y. span = half-width of the area the camera sees.
export function vehiclePose(kind,move,sx,sz,u,len,span,k){const f=Math.min(1,Math.max(0,u/len)),air=kind=='jet'||kind=='helicopter';
 let x=sx,y=0,z=sz,yaw=.55,pitch=0;
 if(move=='drive_by'||move=='fly_over'){x=-span*1.5+span*3*f;yaw=Math.PI/2;if(move=='fly_over'&&air){y=(kind=='jet'?3.2:2.6)*k;x=-span*2+span*4*f}}
 else if(move=='approach'){z=-26*k/1.8+(sz+26*k/1.8)*(1-Math.pow(1-f,2));yaw=0;if(air){y=(1.5+f*1.5)*k;pitch=-.1}}
 else if(move=='hover'){y=(air?3:0)*k+Math.sin(u*2)*.12*k;yaw=.4}
 else if(air&&move=='parked'){yaw=.55}
 return{x,y,z,yaw,pitch}}

// ---------- extra locations (metres; the stage is x -4..4, z -3..3; the back wall is near z=-7) ----------
export const SET_INFO={city:{indoor:false,floor:0x55595f},interior:{indoor:true,bg:0x2a2430,floor:0x8a6a4a},lab:{indoor:true,bg:0x1d2630,floor:0xcfd6dc},spaceship:{indoor:true,bg:0x05070d,floor:0x4a5260},battlefield:{indoor:false,floor:0x6a5a40},dungeon:{indoor:true,bg:0x14121a,floor:0x3a3a40},office:{indoor:true,bg:0x262934,floor:0x7a6552},stage:{indoor:true,bg:0x2b0b12,floor:0x5a3a26}};
export function buildSet(name,M,rnd,withFloor){
 const g=new T.Group(),m=(c,e)=>M(c,e);const b=(w,h,d,c,x,y,z,e)=>B(w,h,d,m(c,e),x,y,z,g);
 if(withFloor)b(220,.4,220,SET_INFO[name].floor,0,-.2,-40);
 if(name=='city'){
  b(8,.05,90,0x3b3e44,0,.03,-35);for(let z=-60;z<6;z+=4)b(.18,.02,1.6,0xe8e2c0,0,.06,z);
  for(const sd of[-1,1]){b(3,.18,90,0x8a8d92,sd*5.5,.09,-35);
   for(let i=0;i<14;i++){const h=8+rnd()*26,w=5+rnd()*4,z=4-i*5.6,x=sd*(9+w/2),c=[0x7a7f8c,0x9a8f84,0x6a7480,0xa6a39a][i%4];b(w,h,5,c,x,h/2,z);
    for(let r=1;r<h/2.6;r++)for(let k=0;k<3;k++)if(rnd()<.6)b(.9,1.1,.06,0xffd88a,sd*(9+w/2)+(k-1)*w*.3,r*2.6,z+2.53,rnd()<.5?1:0)}
   for(let z=-2;z>-40;z-=9){const L=new T.Group();L.position.set(sd*4.2,0,z);g.add(L);B(.12,4.5,.12,m(0x2a2d33),0,2.25,0,L);B(.6,.14,.14,m(0x2a2d33),-sd*.3,4.5,0,L);B(.28,.2,.28,m(0xfff0b0,1.2),-sd*.6,4.4,0,L)}}
  for(let i=0;i<8;i++){const h=30+rnd()*30;b(8,h,6,[0x5f6672,0x6d6a78][i%2],-30+i*9,h/2,-62)}
 }else if(name=='interior'){
  b(14,.05,12,0x7a4f32,0,.03,-2);b(14,6,.3,0xd8c9b0,0,3,-7);b(.3,6,12,0xcdbda2,-7,3,-1);b(.3,6,12,0xcdbda2,7,3,-1);
  b(3,2.2,.08,0xbfe0ff,-2.2,3,-6.8,1);b(3.3,.15,.12,0x6a4a30,-2.2,4.15,-6.75);b(3.3,.15,.12,0x6a4a30,-2.2,1.85,-6.75);b(.1,2.4,.12,0x6a4a30,-2.2,3,-6.75);
  b(2.4,.1,1.2,0x6a4529,3.5,.95,-5);for(const x of[-1,1])for(const z of[-.5,.5])b(.1,.95,.1,0x6a4529,3.5+x*1.1,.47,-5+z);
  b(1.6,.8,.9,0x4a5a7a,0,.4,-5.5);b(1.6,.8,.2,0x3d4b66,0,1.1,-5.9);b(3,.02,2,0x9c3a3a,0,.06,-2);
  b(.9,4,.45,0x5a3d26,5.5,2,-6.5);for(let i=0;i<4;i++)b(.8,.06,.4,0x3b2718,5.5,.8+i*.9,-6.45);
  b(.25,.3,.25,0xfff0b0,3.5,1.25,-5,1.2);
 }else if(name=='lab'){
  b(16,.05,14,0xdfe5ea,0,.03,-2);b(16,6,.3,0xaab6c2,0,3,-7);b(.3,6,14,0xaab6c2,-8,3,-1);b(.3,6,14,0xaab6c2,8,3,-1);
  for(const x of[-5,-1.5,2]){b(2.2,1.2,.1,0x121a24,x,3.4,-6.8);b(2,1,.05,0x4ad8ff,x,3.4,-6.74,1.1)}
  for(const x of[-5,5]){b(3,.1,1,0x8a96a3,x,1,-4.5);b(3,.9,.9,0x6f7b88,x,.45,-4.5);for(let i=0;i<3;i++){const c=new T.Mesh(new T.CylinderGeometry(.14,.14,.6,12),m([0x57ff9a,0xff6a9a,0x6ab4ff][i],1));c.position.set(x-1+i*1,1.4,-4.5);g.add(c)}}
  const t=new T.Mesh(new T.CylinderGeometry(.9,.9,3.4,20),m(0x9fe8ff,1));t.position.set(0,1.9,-5.2);g.add(t);b(2.2,.3,2.2,0x45505c,0,.15,-5.2);b(2.2,.3,2.2,0x45505c,0,3.7,-5.2);
 }else if(name=='spaceship'){
  b(10,.05,16,0x3d4350,0,.03,-3);b(10,.3,16,0x2a2f3a,0,5.8,-3);b(.3,6,16,0x555d6c,-5,3,-3);b(.3,6,16,0x555d6c,5,3,-3);b(10,6,.3,0x2a2f3a,0,3,-9);
  b(6,3,.1,0x02030a,0,3.2,-8.8);for(let i=0;i<70;i++)b(.04,.04,.02,0xffffff,(rnd()-.5)*5.6,1.8+rnd()*2.9,-8.72,1);const p=new T.Mesh(new T.SphereGeometry(.9,18,12),m(0x4a7ac8));p.position.set(1.4,3.7,-8.6);g.add(p);
  for(const sd of[-1,1]){for(let z=-8;z<3;z+=2.4){b(.08,3.6,.5,0x7ad8ff,sd*4.8,3,z,1)}b(1.2,1,1.4,0x59627a,sd*3.8,.5,-6);b(1,.3,.8,0x7ad8ff,sd*3.8,1.1,-6,.9)}
  b(.1,.02,16,0x7ad8ff,0,.08,-3,1);
 }else if(name=='battlefield'){
  for(let i=0;i<9;i++){const c=new T.Mesh(new T.CylinderGeometry(1+rnd()*1.6,1.4+rnd()*1.6,.12,18),m(0x3f3426));c.position.set((rnd()-.5)*20,.06,-1-rnd()*14);g.add(c)}
  b(3.6,1,1.8,0x4a5238,-4,.7,-5);b(2.2,.6,1.6,0x424a32,-4,1.5,-5);b(2.4,.16,.16,0x2f3524,-2.3,1.6,-5).rotation.z=.12;b(3.8,.4,.5,0x2a2a2a,-4,.25,-4.1);b(3.8,.4,.5,0x2a2a2a,-4,.25,-5.9);
  for(let x=-8;x<=8;x+=1.6){b(.1,1.3,.1,0x4a3a2a,x,.65,-9);b(1.6,.04,.04,0x555,x+.8,.9,-9);b(1.6,.04,.04,0x555,x+.8,1.2,-9)}
  for(const x of[5,-7]){const f=new T.Group();f.position.set(x,0,-6);g.add(f);B(.07,3.2,.07,m(0x5a4a3a),0,1.6,0,f);B(1,.6,.02,m(x>0?0x3a6ab8:0xc2453b),.5,2.9,0,f)}
  for(let i=0;i<7;i++){const s=new T.Mesh(new T.SphereGeometry(1.2+rnd()*1.3,10,8),new T.MeshBasicMaterial({color:0x4a4846,transparent:true,opacity:.5,depthWrite:false}));s.position.set(-14+i*5+rnd()*2,4+rnd()*6,-14-rnd()*8);s.scale.y=2.2;g.add(s)}
  for(let i=0;i<7;i++){const h=3+rnd()*5;const c=new T.Mesh(new T.ConeGeometry(6,h,5),m(0x5b5a52));c.position.set(-30+i*10,h/2,-30);g.add(c)}
 }else if(name=='dungeon'){
  b(12,.05,16,0x3a3a40,0,.03,-3);b(12,6,.5,0x4a4a52,0,3,-8);b(.5,6,16,0x44444c,-6,3,-2);b(.5,6,16,0x44444c,6,3,-2);b(12,.3,16,0x2a2a30,0,6,-2);
  for(let r=0;r<9;r++)for(let c=0;c<10;c++)if((r+c)%2==0)b(1.1,.5,.1,0x5a5a62,-5.5+c*1.2,.5+r*.65,-7.7);
  for(const x of[-4,4]){b(.12,.7,.12,0x3a2a1a,x,2.8,-7.6);b(.3,.3,.3,0xffa83a,x,3.3,-7.6,1.6)}
  for(let x=-2;x<=2;x+=.5)b(.07,3.6,.07,0x1f1f24,x,1.9,-6);b(5,.1,.1,0x1f1f24,0,3.7,-6);b(5,.1,.1,0x1f1f24,0,.15,-6);
  for(const [x,z] of[[-5,-1],[-5.1,-2.2],[5,-3]]){const c=new T.Mesh(new T.CylinderGeometry(.5,.5,.9,12),m(0x6a4529));c.position.set(x,.45,z);g.add(c)}
  for(let i=0;i<5;i++)b(.05,.7,.05,0x3a3a3a,2.5,5-i*.35,-7.5);
 }else if(name=='office'){
  b(14,.05,12,0x7a6552,0,.03,-2);b(14,6,.3,0xd6d2c8,0,3,-7);b(.3,6,12,0xc8c4ba,-7,3,-1);b(.3,6,12,0xc8c4ba,7,3,-1);
  b(4.2,2.8,.08,0xb8d8ee,-1.5,3.2,-6.8,.9);for(let i=0;i<9;i++)b(4.2,.12,.14,0x8a8278,-1.5,2+i*.3,-6.72);
  b(3.2,.12,1.4,0x5a3e28,0,.95,-2.8);b(.12,.95,1.3,0x4a3220,-1.45,.47,-2.8);b(.12,.95,1.3,0x4a3220,1.45,.47,-2.8);
  b(.8,.9,.1,0xf4efe4,3.4,3.4,-6.8);b(.8,.22,.12,0xc2453b,3.4,3.75,-6.78);
  b(.9,2.2,.6,0x5a626e,-5.2,1.1,-5.5);b(.24,.28,.24,0x3a8a4a,5.2,.14,-5.2);Sp(.55,m(0x3a7a42),5.2,.8,-5.2,g);
 }else if(name=='stage'){
  b(16,.1,14,0x6e472d,0,.05,-2);b(16,7,.4,0x3d0d16,0,3.5,-7);
  for(let x=-6.5;x<=6.5;x+=1.3)b(.9,7,.25,x%2?0x4f121e:0x350911,x,3.5,-6.75);
  const pool=new T.Mesh(new T.CircleGeometry(2.6,32),new T.MeshBasicMaterial({color:0xfff2cc,transparent:true,opacity:.22,depthWrite:false}));pool.rotation.x=-Math.PI/2;pool.position.set(0,.12,0);g.add(pool);
  const cone=new T.Mesh(new T.ConeGeometry(2.8,7,24,1,true),new T.MeshBasicMaterial({color:0xffeec0,transparent:true,opacity:.09,side:T.DoubleSide,depthWrite:false}));cone.position.set(0,3.5,0);g.add(cone);
  const sp=new T.PointLight(0xfff0c8,3.2,18);sp.position.set(0,5.5,.8);g.add(sp);
 }
 return g}

// ---------- creatures: face +z, feet on y=0 ----------
export function creature(kind,M,colour){
 const g=new T.Group(),body=M(colour),dark=M(0x1a1a1e),legs=[],wings=[];
 const leg=(x,y,z,l,w)=>{const p=new T.Group();p.position.set(x,y,z);g.add(p);B(w,l,w,body,0,-l/2,0,p);legs.push({p,ph:legs.length%2?0:Math.PI});return p};
 const eye=(x,y,z,c=0x111111)=>B(.04,.04,.02,M(c,c==0x111111?0:1.2),x,y,z,g);
 if(kind=='dog'||kind=='wolf'||kind=='cat'){
  const s=kind=='cat'?.55:kind=='wolf'?1.25:1;
  B(.3*s,.3*s,.7*s,body,0,.55*s,0,g);for(const x of[-1,1])for(const z of[-1,1])leg(x*.1*s,.4*s,z*.26*s,.4*s,.09*s);
  B(.24*s,.24*s,.3*s,body,0,.78*s,.42*s,g);B(.12*s,.1*s,.14*s,dark,0,.74*s,.6*s,g);B(.08*s,.14*s,.05*s,body,-.08*s,.96*s,.38*s,g);B(.08*s,.14*s,.05*s,body,.08*s,.96*s,.38*s,g);
  const tl=B(.06*s,.06*s,.4*s,body,0,.7*s,-.5*s,g);tl.rotation.x=kind=='cat'?-.9:-.5;g.userData.tail=tl;eye(-.06*s,.82*s,.58*s,kind=='wolf'?0xffd23a:0x111111);eye(.06*s,.82*s,.58*s,kind=='wolf'?0xffd23a:0x111111)}
 else if(kind=='horse'){
  B(.6,.6,1.4,body,0,1.1,0,g);for(const x of[-1,1])for(const z of[-1,1])leg(x*.2,.8,z*.55,.8,.14);
  const n=B(.25,.8,.3,body,0,1.6,.75,g);n.rotation.x=.5;B(.22,.25,.55,body,0,1.95,1.05,g).rotation.x=.3;B(.07,.14,.05,body,-.08,2.15,.9,g);B(.07,.14,.05,body,.08,2.15,.9,g);
  B(.08,.7,.3,dark,0,1.75,.62,g).rotation.x=.5;g.userData.tail=B(.1,.7,.1,dark,0,.95,-.78,g);eye(-.1,2,1.15);eye(.1,2,1.15);g.userData.seat=[0,1.55,0]}
 else if(kind=='dragon'){
  B(.9,.8,2.2,body,0,1.3,0,g);const nk=B(.4,.4,1.2,body,0,1.9,1.5,g);nk.rotation.x=-.6;B(.5,.4,.8,body,0,2.5,2.1,g);B(.3,.15,.4,M(0xff7a2a,1),0,2.35,2.6,g);
  const tl=B(.4,.4,2.2,body,0,1.2,-2.1,g);tl.rotation.x=.25;g.userData.tail=tl;for(let i=0;i<6;i++)B(.1,.3,.2,dark,0,1.85-(i>3?i*.02:0),1.2-i*.5,g);
  for(const sd of[-1,1]){const w=new T.Group();w.position.set(sd*.45,1.75,.1);g.add(w);B(2.4,.06,1.5,M(colour),sd*1.2,0,0,w);B(2.4,.07,.2,dark,sd*1.2,.02,.65,w);wings.push({w,sd})}
  for(const x of[-1,1])leg(x*.4,.9,.5,.9,.2);eye(-.15,2.6,2.45,0xffd23a);eye(.15,2.6,2.45,0xffd23a)}
 else if(kind=='robot'){
  B(.7,.9,.45,body,0,1.15,0,g);B(.45,.4,.4,body,0,1.85,0,g);B(.3,.1,.02,M(0x4ad8ff,1.5),0,1.88,.21,g);B(.04,.3,.04,dark,.15,2.2,0,g);Sp(.06,M(0xff5a5a,1.2),.15,2.4,0,g);
  B(.5,.14,.4,dark,0,1.1,.0,g);for(const sd of[-1,1]){const a=new T.Group();a.position.set(sd*.5,1.5,0);g.add(a);B(.14,.7,.16,dark,0,-.3,0,a);legs.push({p:a,ph:sd>0?0:Math.PI,arm:true});const l=leg(sd*.18,.7,0,.7,.22);}
  g.userData.seat=null}
 g.userData={...g.userData,legs,wings,kind};return g}
export function updateCreature(g,t,move){const u=g.userData;const fast=move=='run',fly=move=='fly',moving=move=='walk'||fast||fly;
 u.legs.forEach(l=>{l.p.rotation.x=moving&&!fly?Math.sin(t*(fast?14:7)+l.ph)*(fast?.9:.5):(l.arm?Math.sin(t*2+l.ph)*.08:0)});
 u.wings.forEach(w=>{w.w.rotation.z=w.sd*(fly?Math.sin(t*7)*.7:.25+Math.sin(t*1.2)*.05)});
 if(u.tail)u.tail.rotation.y=Math.sin(t*(moving?9:4))*.5;g.userData.bob=moving&&!fly?Math.abs(Math.sin(t*(fast?14:7)))*.05:Math.sin(t*1.5)*.012}
export function creaturePose(kind,move,sx,sz,u,len,span,k){const f=Math.min(1,Math.max(0,u/len));let x=sx,y=0,z=sz,yaw=.5;
 if(move=='walk'){x=sx-1.8*k+3.6*k*f;yaw=Math.PI/2}else if(move=='run'){x=-span*1.4+span*2.8*f;yaw=Math.PI/2}else if(move=='fly'||kind=='dragon'&&move!='idle'){x=-span*1.6+span*3.2*f;y=2.6*k+Math.sin(u*2)*.2*k;yaw=Math.PI/2;if(move!='fly')y=0}
 return{x,y,z,yaw}}

// ---------- explosion ----------
export class Explosion{
 constructor(S,rnd){const g=this.g=new T.Group();S.add(g);g.visible=false;this.p=[];
  for(let i=0;i<12;i++){const m=new T.Mesh(new T.SphereGeometry(1,10,8),new T.MeshBasicMaterial({color:[0xfff2a0,0xffa23a,0xff5a1f][i%3],transparent:true,opacity:.9,depthWrite:false,fog:false}));g.add(m);this.p.push({m,k:'fire',d:new T.Vector3(rnd()-.5,rnd()*.7,rnd()-.5).normalize().multiplyScalar(.5+rnd()*1.3),r:.5+rnd()*.5})}
  for(let i=0;i<14;i++){const m=new T.Mesh(new T.BoxGeometry(.18,.18,.18),new T.MeshBasicMaterial({color:i%2?0x5a4a3a:0x2a2a2e}));g.add(m);this.p.push({m,k:'deb',d:new T.Vector3((rnd()-.5)*8,4+rnd()*6,(rnd()-.5)*8),s:new T.Vector3(rnd()*9,rnd()*9,rnd()*9)})}
  for(let i=0;i<9;i++){const m=new T.Mesh(new T.SphereGeometry(1,10,8),new T.MeshBasicMaterial({color:0x3a3836,transparent:true,opacity:.6,depthWrite:false}));g.add(m);this.p.push({m,k:'smoke',d:new T.Vector3((rnd()-.5)*1.6,.8+rnd()*1.2,(rnd()-.5)*1.6),r:.8+rnd()*.8})}
  this.ring=new T.Mesh(new T.TorusGeometry(1,.06,6,40),new T.MeshBasicMaterial({color:0xfff0c0,transparent:true,opacity:.8,depthWrite:false,fog:false}));this.ring.rotation.x=Math.PI/2;g.add(this.ring);
  this.L=new T.PointLight(0xffa040,0,40);g.add(this.L)}
 // tau = seconds since the blast; returns shake strength 0..1
 update(tau,pos,k){const g=this.g;g.visible=tau>=0&&tau<2.6;if(!g.visible){this.L.intensity=0;return 0}
  g.position.copy(pos);g.scale.setScalar(k);const e=1-Math.exp(-tau*4);
  for(const q of this.p){if(q.k=='fire'){q.m.position.copy(q.d).multiplyScalar(e*2.2);q.m.scale.setScalar(q.r*(.4+e*1.6)*Math.max(0,1-tau/1.3));q.m.visible=tau<1.3}
   else if(q.k=='deb'){q.m.position.set(q.d.x*tau*.8,.2+q.d.y*tau-4.9*tau*tau,q.d.z*tau*.8);q.m.position.y=Math.max(.09,q.m.position.y);q.m.rotation.set(q.s.x*tau,q.s.y*tau,q.s.z*tau)}
   else{q.m.position.set(q.d.x*tau,.5+q.d.y*tau*1.3,q.d.z*tau);q.m.scale.setScalar(q.r*(.5+tau*1.4));q.m.material.opacity=Math.max(0,.6*(1-tau/2.6))}}
  this.ring.scale.setScalar(.3+tau*9);this.ring.material.opacity=Math.max(0,.8*(1-tau/.9));this.ring.visible=tau<.9;
  this.L.intensity=Math.max(0,60*(1-tau/.8))*k;this.L.position.set(0,2,0);return Math.max(0,1-tau/1.1)}}

// ---------- placeable scene objects: base at y=0, front faces +z ----------
export function sceneObject(kind,M,colour=0x8a6a4a,label=''){
 const g=new T.Group(),wood=M(0x6e4b2e),stone=M(0x7c8088),steel=M(0x9aa3ad),dark=M(0x23262e),gold=M(0xd9a441),col=M(colour);
 const anim=[];
 switch(kind){
  case'atm':B(.95,2.05,.7,M(0x2f6a7a),0,1.02,0,g);B(.72,.52,.06,M(0x6ef0ff,1.1),0,1.42,.35,g);B(.64,.24,.08,steel,0,.95,.36,g);B(.22,.06,.04,M(0x55ff88,.9),.22,1.16,.37,g);B(.78,.18,.04,dark,0,1.88,.35,g);break;
  case'desk':B(1.8,.1,1.0,wood,0,.85,0,g);for(const x of[-.8,.8])for(const z of[-.42,.42])B(.1,.85,.1,wood,x,.42,z,g);B(.35,.04,.26,M(0xf5f0e2),-.35,.92,.1,g);Cy(.04,.09,.28,gold,.58,1.04,-.2,g,10);Sp(.12,M(0xfff0a0,1.2),.58,1.22,-.2,g);break;
  case'table':B(1.9,.1,1.1,wood,0,.82,0,g);for(const x of[-.82,.82])for(const z of[-.44,.44])B(.1,.82,.1,wood,x,.41,z,g);break;
  case'chair':B(.55,.08,.55,wood,0,.5,0,g);B(.55,.65,.08,wood,0,.85,-.24,g);for(const x of[-.22,.22])for(const z of[-.22,.22])B(.07,.5,.07,wood,x,.25,z,g);break;
  case'bed':B(1.5,.45,2.2,wood,0,.22,0,g);B(1.42,.26,2.08,M(0xe8e4dc),0,.55,0,g);B(1.44,.22,1.45,col,0,.6,.28,g);B(.95,.16,.42,M(0xffffff),0,.74,-.72,g);B(1.5,.9,.12,wood,0,.65,-1.08,g);break;
  case'tv':{B(1.3,.85,.18,dark,0,1.15,0,g);const sm=label?new T.MeshBasicMaterial({map:textTex(label,'#162238','#8ef0ff')}):M(0x66c8ff,1.0);B(1.16,.68,.04,sm,0,1.17,.09,g);B(.22,.5,.14,dark,0,.45,0,g);B(.7,.08,.36,dark,0,.04,0,g);break}
  case'computer':{B(1.4,.08,.8,wood,0,.8,0,g);for(const x of[-.62,.62])B(.08,.8,.72,dark,x,.4,0,g);const sm=label?new T.MeshBasicMaterial({map:textTex(label,'#0f1a28','#6ef0ff')}):M(0x55d8ff,1.1);B(.75,.48,.06,dark,0,1.22,-.1,g);B(.68,.42,.04,sm,0,1.22,-.06,g);B(.55,.04,.22,steel,0,.86,.18,g);break}
  case'sign':{Cy(.06,.06,2.1,wood,0,1.05,0,g,8);const sm=new T.MeshBasicMaterial({map:textTex(label||'NOTICE','#f5ebd2','#18181e')});B(1.45,.75,.08,wood,0,1.85,0,g);B(1.36,.66,.02,sm,0,1.85,.045,g);break}
  case'clock_tower':{B(2.1,5.2,2.1,stone,0,2.6,0,g);const rf=new T.Mesh(new T.ConeGeometry(1.75,1.8,4),M(0x4a3530));rf.position.set(0,6.1,0);rf.rotation.y=Math.PI/4;rf.castShadow=true;g.add(rf);
   const face=Cy(.76,.76,.08,M(0xfff5dc,.8),0,4.2,1.06,g,24);face.rotation.x=Math.PI/2;
   const rim=new T.Mesh(new T.TorusGeometry(.78,.06,8,28),gold);rim.position.set(0,4.2,1.1);g.add(rim);
   const h1=new T.Group();h1.position.set(0,4.2,1.12);g.add(h1);B(.06,.45,.03,dark,0,.2,0,h1);
   const h2=new T.Group();h2.position.set(0,4.2,1.14);g.add(h2);B(.04,.62,.03,dark,0,.28,0,h2);
   anim.push(t=>{h1.rotation.z=-t*.25;h2.rotation.z=-t*1.6});break}
  case'door':B(1.35,2.45,.18,wood,0,1.22,0,g);B(1.1,2.28,.2,col,0,1.16,0,g);Sp(.06,gold,.4,1.1,.13,g);break;
  case'safe':{B(1.15,1.35,1.0,dark,0,.67,0,g);B(1.0,1.2,.08,steel,0,.67,.5,g);const dl=Cy(.18,.18,.08,gold,0,.74,.56,g,16);dl.rotation.x=Math.PI/2;B(.08,.36,.08,gold,.32,.67,.56,g);if(label){const sm=new T.MeshBasicMaterial({map:textTex(label,'#23262e','#ffd27a')});B(.7,.22,.02,sm,0,1.12,.55,g)}break}
  case'crate':B(1.05,1.05,1.05,wood,0,.52,0,g);B(1.1,.12,1.1,M(0x4f351e),0,.1,0,g);B(1.1,.12,1.1,M(0x4f351e),0,.95,0,g);break;
  case'barrel':Cy(.42,.42,1.05,wood,0,.52,0,g,14);Cy(.44,.44,.08,dark,0,.25,0,g,14);Cy(.44,.44,.08,dark,0,.8,0,g,14);break;
  case'mailbox':Cy(.06,.06,1.2,dark,0,.6,0,g,8);B(.46,.38,.66,M(0x3a6ab8),0,1.35,0,g);B(.05,.25,.05,M(0xd9453b),.25,1.45,.1,g);break;
  case'bench':B(2.0,.1,.62,wood,0,.5,0,g);B(2.0,.48,.08,wood,0,.82,-.28,g);for(const x of[-.82,.82])B(.1,.5,.56,dark,x,.25,0,g);break;
  case'chest':B(1.1,.6,.72,wood,0,.3,0,g);Cy(.36,.36,1.1,wood,0,.6,0,g,12).rotation.z=Math.PI/2;B(1.14,.08,.76,gold,0,.58,0,g);B(.16,.18,.08,M(0xffe066,1.1),0,.52,.38,g);break;
  case'portal':{const r1=new T.Mesh(new T.TorusGeometry(1.25,.14,12,32),M(0x8a5cff,1.4));r1.position.set(0,1.6,0);g.add(r1);
   const core=new T.Mesh(new T.CircleGeometry(1.15,28),new T.MeshBasicMaterial({color:0x5ce8ff,transparent:true,opacity:.65,side:T.DoubleSide}));core.position.set(0,1.6,0);g.add(core);
   const r2=new T.Mesh(new T.TorusGeometry(.85,.06,8,24),M(0xd8b4ff,1.5));r2.position.set(0,1.6,.04);g.add(r2);
   const L=new T.PointLight(0x8866ff,2.5,8);L.position.set(0,1.6,.6);g.add(L);
   anim.push(t=>{r1.rotation.z=t*1.2;r2.rotation.z=-t*2.1;core.scale.setScalar(.94+.08*Math.sin(t*4))});break}
  case'throne':B(1.2,.6,1.0,stone,0,.3,0,g);B(1.2,2.1,.22,stone,0,1.35,-.42,g);B(.18,1.0,1.0,gold,-.55,.8,0,g);B(.18,1.0,1.0,gold,.55,.8,0,g);B(1.0,.18,.9,M(0x9c2f35),0,.65,0,g);Sp(.2,gold,0,2.5,-.42,g);break;
  case'statue':B(1.1,.8,1.1,stone,0,.4,0,g);Cy(.32,.4,1.3,stone,0,1.45,0,g,12);Sp(.28,stone,0,2.35,0,g);break;
  case'altar':B(1.6,.95,.9,stone,0,.47,0,g);B(1.8,.12,1.05,stone,0,.98,0,g);const cr=new T.Mesh(new T.OctahedronGeometry(.32),M(0x6ef0ff,1.4));cr.position.set(0,1.5,0);g.add(cr);anim.push(t=>{cr.rotation.y=t*1.6;cr.position.y=1.5+Math.sin(t*2.4)*.08});break;
  case'campfire':{for(let i=0;i<6;i++){const a=i/6*6.28;Sp(.16,stone,Math.cos(a)*.55,.12,Math.sin(a)*.55,g)}
   for(let i=0;i<3;i++){const lg=Cy(.08,.09,.85,wood,0,.18,0,g,6);lg.rotation.z=1.1;lg.rotation.y=i*2.1}
   const fs=[];for(let i=0;i<5;i++){const fl=new T.Mesh(new T.ConeGeometry(.16,.55,6),M(i%2?0xff7a2a:0xffd84a,1.6));fl.position.set((i-2)*.09,.42,(i%2-.5)*.08);g.add(fl);fs.push(fl)}
   const L=new T.PointLight(0xff9a3a,3.2,9);L.position.set(0,.8,0);g.add(L);
   anim.push(t=>{fs.forEach((fl,i)=>{fl.scale.y=.75+.45*Math.sin(t*11+i*1.7);fl.rotation.y=t*3+i});L.intensity=2.8+.8*Math.sin(t*14)});break}
  case'tombstone':B(.85,1.25,.22,stone,0,.62,0,g);Cy(.42,.42,.22,stone,0,1.25,0,g,14).rotation.x=Math.PI/2;B(1.05,.18,.42,stone,0,.09,0,g);break;
  case'console':{B(1.7,1.0,.85,dark,0,.5,0,g);const sm=label?new T.MeshBasicMaterial({map:textTex(label,'#0a1a2a','#55ffaa')}):M(0x4ad8ff,1.2);const sc=B(1.5,.68,.06,sm,0,1.35,-.28,g);sc.rotation.x=-.2;
   const led=Sp(.06,M(0xff4455,1.6),.65,1.04,.2,g);anim.push(t=>{led.visible=Math.sin(t*6)>0});break}
  case'rocket':Cy(.55,.72,3.4,M(0xe8ecf2),0,1.9,0,g,16);Cy(.01,.55,1.1,M(0xc2453b),0,4.15,0,g,16);Sp(.25,M(0x6ef0ff,1.2),0,2.5,.56,g);for(let i=0;i<3;i++){const a=i*2.094;const f=B(.12,.9,.55,M(0xc2453b),Math.cos(a)*.75,.45,Math.sin(a)*.75,g);f.rotation.y=-a}break;
  case'bomb':{Sp(.38,dark,0,.38,0,g);Cy(.1,.1,.14,steel,0,.78,0,g,10);const led=Sp(.09,M(0xff2a3a,1.8),0,.45,.36,g);anim.push(t=>{led.visible=Math.sin(t*10)>0});break}
 }
 g.userData.anim=anim;return g}
export function updateObject(g,t){(g.userData.anim||[]).forEach(fn=>fn(t))}
