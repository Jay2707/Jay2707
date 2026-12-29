// Block scenes for the profile README. render.js serves this to a headless browser.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
let seed=7;const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const NAME=new URLSearchParams(location.search).get('s')||'island',HERO=NAME=='island';
const W=HERO?1696:880,H=HERO?1160:800;
const re=new T.WebGLRenderer({antialias:false,alpha:true,preserveDrawingBuffer:true});re.setSize(W,H,false);re.shadowMap.enabled=true;re.shadowMap.type=T.PCFShadowMap;re.toneMapping=T.NoToneMapping;
const sc=new T.Scene();const root=new T.Group();sc.add(root);
const hex=c=>[(c>>16)&255,(c>>8)&255,c&255];
function tex(fn){const c=document.createElement('canvas');c.width=c.height=16;const g=c.getContext('2d');for(let y=0;y<16;y++)for(let x=0;x<16;x++){const p=fn(x,y);g.fillStyle=`rgb(${p.map(v=>Math.max(0,Math.min(255,v|0))).join()})`;g.fillRect(x,y,1,1)}const t=new T.CanvasTexture(c);t.magFilter=T.NearestFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=8;t.colorSpace=T.SRGBColorSpace;return t}
const noise=(c,v)=>()=>{const k=1+(R()-.5)*v;return hex(c).map(q=>q*k)};
const mat=(t,o={})=>new T.MeshStandardMaterial({map:t,roughness:.95,...o});
const dirt=noise(0x7a5538,.32),grass=noise(0x6f9a45,.3),stone=noise(0x77757a,.22);
const M={};
const gs=mat(tex((x,y)=>y<3+((x*7)%5>2?1:0)+(x%3==0?1:0)?grass():dirt()));const gt=mat(tex(()=>grass())),dt=mat(tex(()=>dirt()));
M.grass=[gs,gs,gt,dt,gs,gs];M.dirt=dt;
M.stone=mat(tex((x,y)=>{const e=(y%8==0||(x+(y>>3)*5)%9==0)?.72:1;return stone().map(v=>v*e)}));
M.plank=mat(tex((x,y)=>{const e=(y%4==3||(x+((y>>2)%2)*8)%16==0)?.66:1;return noise(0xa8794a,.14)().map(v=>v*e)}));
const bark=mat(tex((x,y)=>noise(x%4==0?0x3c2a22:0x553b2d,.2)()));const ring=mat(tex((x,y)=>noise(Math.max(Math.abs(x-7.5),Math.abs(y-7.5))%3<1?0x8a6440:0xab8152,.1)()));
M.log=[bark,bark,ring,ring,bark,bark];
M.roof=mat(tex((x,y)=>noise(y%5==4?0x3a2930:0x5d4149,.16)()));
M.cherry=mat(tex(()=>R()<.16?[176,88,112]:noise(0xe89ab0,.2)()));
M.leaf=mat(tex(()=>R()<.2?[44,74,38]:noise(0x54803c,.3)()));
M.path=mat(tex(()=>noise(0xa08c6c,.25)()));
M.soil=mat(tex((x,y)=>noise(y%4<2?0x4b3222:0x5e4029,.15)()));
M.water=new T.MeshStandardMaterial({color:0x2f7f9c,roughness:.12,metalness:.1});
M.window=new T.MeshStandardMaterial({color:0x000000,emissive:0xff9440,emissiveIntensity:1.9});
M.lamp=new T.MeshStandardMaterial({color:0,emissive:0xffb566,emissiveIntensity:5});
M.fire=new T.MeshStandardMaterial({color:0,emissive:0xff7a1c,emissiveIntensity:6});
M.screen=new T.MeshStandardMaterial({color:0,emissive:0xbfe0ff,emissiveIntensity:1.5});
const lists={};const col={};
const put=(x,y,z,m)=>{(lists[m]??=[]).push([x,y,z])};
const cm=c=>col[c]??=new T.MeshStandardMaterial({color:c,roughness:.85});
function box(x,y,z,w,h,d,m,parent=root){const b=new T.Mesh(new T.BoxGeometry(w,h,d),typeof m=='number'?cm(m):M[m]);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;if(m=='lamp'||m=='fire'||m=='window'||m=='screen')b.castShadow=false;parent.add(b);return b}
const L=[];let view={r:46,y:23,at:[0,2.2,0],fov:26,a:.62};
// Small studio pieces, made of rounded blocks. v = block, lit = glowing block.
const V=[],glowV=[];
const v=(x,y,z,c,s=1)=>V.push([x,y,z,c,s]);const lit=(x,y,z,c,k=3)=>glowV.push([x,y,z,c,k]);
const pick=a=>a[R()*a.length|0];
const PIECES={
 stadium(){view={r:80,y:62,at:[0,2,0],fov:30,a:.62};
  for(let x=-17;x<=17;x++)for(let z=-13;z<=13;z++){const d=Math.hypot(x/17.4,z/13.4);if(d>1)continue;
   if(d<.56){const line=Math.abs(d-.53)<.03||x==0||Math.abs(Math.hypot(x,z)-3)<.5;v(x,0,z,line?0xe9efdc:(Math.floor((x+20)/3)%2?0x5f9b45:0x6fae52));continue}
   const h=Math.round((d-.56)*17)+1;for(let y=Math.max(0,h-2);y<h;y++)v(x,y,z,0x6d6a72);
   if(d<.93)v(x,h,z,R()<.5?0x37353c:pick([0xffba19,0xe9e4d8,0xd2553f,0x4f86ad,0xffba19]));
   else for(let y=0;y<=h+1;y++)v(x,y,z,y==h-3&&(x+z)%3?0xffc36a:0xd9d3c7)}
  for(const[x,z]of[[-15,-11],[15,-11],[-15,11],[15,11]]){for(let y=0;y<15;y++)v(x,y,z,0x3a3840);for(let i=-1;i<=1;i++)for(let j=0;j<2;j++)lit(x+i,15+j,z,0xffe2ae,4);L.push([x*.8,15,z*.8,0xffd9a0,190,60])}},
 dumpling(){view={r:80,y:40,at:[0,7.5,0],fov:24,a:.38};
  for(let x=-11;x<=11;x++)for(let y=0;y<=19;y++)for(let z=-8;z<=8;z++){const d=Math.hypot(x/8.8,(y-6.6)/7.2,z/7.6),tip=y>11&&Math.hypot(x,z)<(17.6-y)*.72;if((d<1&&d>.72)||tip)v(x,y,z,pick([0xffc02e,0xffc841,0xffba19,0xffcc52]))}
  for(const s of[-1,1]){for(const a of[3,4])for(const b of[7,8,9])v(s*a,b,7.5-(a-3)*.35,0x1d1614);v(s*3.35+.3,9.1,8.3,0xffffff,.55);for(const a of[5,6])v(s*a,5.3,6.6-(a-5)*.7,0xf38a68)}
  v(0,6,7.9,0x7a3a22,.8);
  for(let i=-14;i<=14;i++){const t=i/14*1.6;for(const z of[-2,-1.2])v(Math.sin(t)*9.9,8+Math.cos(t)*9.6,z,0x2b2930)}
  for(const s of[-1,1])for(let y=4;y<=11;y++)for(let z=-5;z<=2;z++){const e=Math.hypot(y-7.5,z+1.5);if(e<3.4){v(s*9.6,y,z,0x2b2930);v(s*10.5,y,z,e<1.8?0xffba19:0x3b3841)}}},
 clarus(){view={r:80,y:40,at:[0,12.5,0],fov:28,a:.42};
  for(let x=-7;x<=7;x++)for(let y=0;y<=17;y++){const row=17-y,hot=row==8;v(x,y,0,0xf1ece0);if(hot&&Math.abs(x)<6)lit(x,y,.7,0xffa92b,1.6);else if(row%2==0&&row>1&&row<16&&x>-6&&x<6-(row*7%4))v(x,y,.45,0x8f8b88,.92)}
  L.push([0,9.5,4,0xffb04a,60,22]);
  for(let x=-13;x<=13;x++)for(let z=-13;z<=13;z++){const d=Math.hypot(x,z);if(d>13.3)continue;const rib=Math.abs(Math.cos(Math.atan2(z,x)*4));if(d>11.2+rib*2.2)continue;const y=Math.round(19+Math.sqrt(1-(d/14)**2)*6),seg=Math.floor((Math.atan2(z,x)/Math.PI+1)*4+.5)%2;v(x,y,z,seg?0xffba19:0xf1ece0)}
  for(let y=0;y<28;y++)v(0,y,-1.6,0x4a4244,.95)},
 hunch(){view={r:80,y:58,at:[1.5,2,1],fov:23,a:.5};
  const ends=[6,8,5,7,8,4,7,3];
  for(let x=-9;x<=9;x++)for(let z=-11;z<=11;z++){v(x,0,z,0xf1ece0);if((z+11)%3==1&&x>-8){const n=(z+11)/3|0;if(x<ends[n]){if(n==4)lit(x,.75,z,0xff4a35,1.7);else v(x,.6,z,n%2?0x7f9f6a:0x98938d,.94)}}}
  L.push([1,3,2,0xff5a40,26,14]);
  for(let i=0;i<54;i++){const t=i/54*6.283;for(const r of[7.1,8])v(2+Math.cos(t)*r,5.5,2+Math.sin(t)*r,r<8?0x4a4448:0x2f2b30)}
  for(let i=0;i<11;i++)for(let j=-1;j<=1;j++)for(const k of[0,1])v(8+i*.72-j*.7,5+k-.3,8+i*.72+j*.7,i<2?0xffba19:0x8a5732)},
 linnet(){view={r:80,y:40,at:[0,7.5,0],fov:25,a:.95};
  for(const s of[-1,1])for(let x=0;x<=11;x++)for(let z=-8;z<=8;z++){const y=Math.round(Math.sin(x/11*2.6)*2.1);v(s*x,y,z,0xf1ece0);if(x==11||Math.abs(z)==8)v(s*x,y-1,z,0xd9d0be);if(x>1&&x<10&&(z+8)%3==1&&Math.abs(z)<7)v(s*x,y+.45,z,0x9c968f,.93)}
  for(let x=-12;x<=12;x++)for(let z=-9;z<=9;z++)v(x,-2,z,0x9c3f2e);
  for(let x=-5;x<=5;x++)for(let y=0;y<=15;y++)for(let z=-9;z<=11;z++){const b=Math.hypot(x/4.4,(y-5.6)/4.2,(z-1)/6.2),h=Math.hypot(x/3.5,(y-10.6)/3.3,(z-4.4)/3.6),tail=Math.abs(x)<=1.5&&z<-4&&z>-9&&Math.abs(y-(5.4-(z+4)*.35))<1;if(!(b<1||h<1||tail))continue;
   let c=pick([0x9a6242,0x94603f,0xa06a48]);if(z>3.2&&y<9.6&&y>4)c=pick([0xd9553d,0xe0634a]);else if(y<4.6)c=0xeed9bd;if(h<1&&y>12&&z>3.6)c=0xd9553d;if(b<1&&Math.abs(x)>=3&&y>4&&z<4)c=(z+20)%3?0x5b3b2c:0xc99c6e;if(tail)c=0x4a3026;v(x,y+3,z,c)}
  for(const s of[-1,1]){v(s*3.1,14.4,6.2,0x17110f,1.1);v(s*3.5,14.8,6.5,0xffffff,.4);for(let y=2;y<5;y++)v(s*1.6,y,2,0x4a3026,.6)}for(let i=0;i<3;i++)v(0,13.2-i*.15,8.3+i*.8,0x3f3a3c,1-i*.22)},
 foreshock(){view={r:80,y:52,at:[0,6,0],fov:26,a:.62};
  for(let x=-15;x<=15;x++)for(let z=-15;z<=15;z++){const d=Math.hypot(x,z);if(d>15.4)continue;if(d<13.6&&Math.abs(z-x*.35-Math.sin(x*.9)*1.7-6)<.75){lit(x,-.7,z,0xff6a1f,2.4);continue}v(x,Math.round(Math.max(0,Math.sin(d*.95))*Math.max(0,(d-6)/7)*2.4)*.5,z,pick([0x57525a,0x5f5a62,0x514c54]))}
  L.push([-7,1.5,4,0xff7a30,60,18],[6,1.5,9,0xff7a30,60,18]);
  for(let x=-4;x<=4;x++)for(let z=-5;z<=2;z++)for(let y=1;y<=17;y++){const face=z==2,edge=Math.abs(x)==4||y==1||y==17;if(!(face||edge||z==-5))continue;const X=x+y*.07;
   if(face&&!edge){if(y%4==1)v(X,y,z,0x8b8790);else if(y%4==3&&x>0)lit(X,y,z,y==11?0xff4a35:x==3?0x9fe07a:0xffb347,y==11?4:2);else v(X,y,z-.35,0x1f1d22)}else v(X,y,z,edge&&face?0xb9b4bb:0x3a3740)}},
 shoal(){view={r:80,y:40,at:[0,7.5,0],fov:26,a:.6};
  const fish=(x,y,z,f,c,b,s=.62)=>{for(const[i,j,k]of[[0,0,0],[1,0,0],[-1,0,0],[2,0,0],[0,1,0],[1,1,0],[0,-1,0],[1,-1,0],[-2,0,0],[-3,1,0],[-3,-1,0],[-3,0,0],[0,0,1],[1,0,1],[0,0,-1],[1,0,-1]])v(x+f*i*s,y+j*s,z+k*s,j==-1&&i>=0?b:c,s);for(const k of[-1,1])v(x+f*1.8*s,y+.35*s,z+k*.5*s,0x17110f,.26)};
  const at=[];for(let t=0;t<4000&&at.length<21;t++){const p=[(R()-.5)*15,2+R()*13,(R()-.5)*15];if(at.every(q=>Math.hypot((p[0]-q[0])*.75,(p[1]-q[1])*1.35,p[2]-q[2])>4)&&Math.hypot(p[0]-4,p[1]-9,p[2]-6)>5.4)at.push(p)}
  at.forEach(p=>fish(...p,1,pick([0xffd98a,0xffe6b4,0xffcb5c]),0xf0a83a));fish(4,9,6.4,-1,0xe5432f,0xb52c20,1);L.push([4,11,9,0xff8a60,16,10]);
  const g=new T.Mesh(new RoundedBoxGeometry(22,17.5,22,3,.5),new T.MeshPhysicalMaterial({color:0x4fb0c4,transparent:true,opacity:.23,roughness:.05,clearcoat:1,depthWrite:false}));g.position.y=8.4;g.renderOrder=5;root.add(g);
  for(let x=-10;x<=10;x++)for(let z=-10;z<=10;z++)v(x,-.6,z,pick([0xd8c49a,0xcdb88c,0xe0cda6]));
  for(const[x,z,h]of[[-8,-7,8],[-6,-8,5],[8,-8,7],[-9,7,4]])for(let y=0;y<h;y++)v(x+Math.sin(y*.9)*.7,y+.3,z,0x3f8f6a,.8)},
 signalbox(){view={r:80,y:40,at:[0,5,0],fov:29,a:.55};
  for(let x=-18;x<=18;x++){for(let z=-4;z<=4;z++)v(x,-1,z,pick([0x6a645f,0x736d67,0x625c58]));if((x+18)%3==0)for(let z=-3;z<=3;z++)v(x,-.1,z,0x6b4630);for(const z of[-2,2])v(x,.75,z,0xb9b4b0,.7)}
  const wheel=(x,z)=>{for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)v(x+i*.9,2.1+j*.9,z,i||j?0x26232a:0xffba19,.9)};
  for(let x=-6;x<=9;x++)for(let z=-2;z<=2;z++)v(x,3.4,z,0x26232a);
  for(let x=0;x<=9;x++)for(let y=4;y<=9;y++)for(let z=-3;z<=3;z++)if(Math.hypot(y-6.6,z)<3.1)v(x,y,z,x==9?0x3a3740:x%4==3?0xf6d58a:pick([0xffba19,0xf9b414]));
  for(let y=10;y<=13;y++)for(const a of[7,8])for(const b of[-.5,.5])v(a,y,b,0x26232a);for(let a=6;a<=9;a++)for(let b=-1;b<=2;b++)v(a,13.6,b-.5,0x3a3740);
  for(let x=-6;x<=-1;x++)for(let z=-3;z<=3;z++)for(let y=4;y<=11;y++){const side=Math.abs(z)==3,end=x==-6||x==-1;if(!side&&!end)continue;if(y>=8&&y<=10&&((side&&!end)||(end&&!side)))lit(x,y,z,0xffc070,1.4);else v(x,y,z,0xc7432f)}
  for(let x=-7;x<=0;x++)for(let z=-4;z<=4;z++)v(x,12,z,0x3a2f33);
  for(let x=-17;x<=-9;x++)for(let z=-3;z<=3;z++){v(x,3.4,z,0x26232a);if(Math.abs(z)==3||x==-17||x==-9)for(let y=4;y<=7;y++)v(x,y,z,0x4f86ad);else v(x,6.6+R()*1.2,z,pick([0x2b2930,0x39363d]))}v(-7.5,3.4,0,0x26232a);
  for(const z of[-3.3,3.3])for(const x of[-15,-11,-4,2,7])wheel(x,z);lit(10,7,0,0xffe2ae,5);L.push([13,6,0,0xffd9a0,40,14]);
  for(let y=0;y<=13;y++)v(15,y,6.5,0x26232a);for(let x=14;x<=16;x++)for(let y=12;y<=18;y++)v(x,y,6.5,0x26232a);lit(15,17,7.3,0xff3b28,5);v(15,13.6,7.3,0x23472d);L.push([15,16.5,10,0xff4a35,40,16]);for(let x=13;x<=17;x++)for(let z=5;z<=8;z++)v(x,-1,z,0x6a645f)},
};
function island(){
// island
const hmap={};const key=(x,z)=>x+','+z;
for(let x=-10;x<=10;x++)for(let z=-7;z<=7;z++){const n=Math.sin(x*1.3)*.5+Math.cos(z*1.7+x*.6)*.5;const d=Math.hypot(x/10.2,z/7.2)+n*.06;if(d>1)continue;
 let h=0;if(z<-2&&x<-3)h=1;if(z<-4&&x<-5)h=2;if(x>6&&z<-1)h=1;hmap[key(x,z)]=h;
 const depth=Math.round((1-d)*7+1+R()*1.6);for(let y=h-1;y>-depth;y--)put(x,y,z,y>h-3&&y>-3?'dirt':'stone');
 const pond=Math.hypot((x-6)/2.7,(z-2.6)/2)<1;const farm=x>=-8&&x<=-6&&z>=2&&z<=4;const path=(z==1&&x>-5&&x<3)||(x==-4&&z>-1&&z<2);
 if(pond){hmap[key(x,z)]=-1;box(x,h-.08,z,1,.8,1,'water')}else put(x,h,z,farm?'soil':path?'path':'grass');
 if(farm)for(let i=0;i<7;i++){const a=x-.42+R()*.84,b=z-.42+R()*.84,q=.55+R()*.35;box(a,.5+q/2,b,.07,q,.07,0xb98a2e);box(a,.5+q,b,.13,.32,.13,0xf0bb45)}
 else if(!pond&&!path&&R()<.2&&!(x<-2&&x>-9&&z<0)){const a=x+(R()-.5)*.6,b=z+(R()-.5)*.6;box(a,h+.66,b,.05,.32,.05,0x4d7a34);box(a,h+.86,b,.17,.15,.17,[0xf2e9d8,0xf5b83d,0xd9667c][R()*3|0])}
}
// waterfall

// cabin x -8..-3, z -5..-1, base on y=1
const by=1;for(let x=-8;x<=-3;x++)for(let z=-5;z<=-1;z++){for(let y=0;y<=by;y++)put(x,y,z,'stone');
 const edge=x==-8||x==-3||z==-5||z==-1;if(!edge)continue;const corner=(x==-8||x==-3)&&(z==-5||z==-1);
 for(let y=1;y<=3;y++){const door=z==-1&&x==-4&&y<3;const win=y==2&&((z==-1&&(x==-6||x==-7))||(x==-3&&(z==-3||z==-2)));
  if(door){box(x,by+y,z-.3,1,1,.15,0x5d3b28);continue}
  if(win){box(x,by+y,z,.86,.86,.86,'window');if(z==-1){box(x,by+y,z+.46,.09,1,.09,0x4a3123);box(x,by+y,z+.46,1,.09,.09,0x4a3123)}else{box(x+.46,by+y,z,.09,1,.09,0x4a3123);box(x+.46,by+y,z,.09,.09,1,0x4a3123)}continue}
  put(x,by+y,z,corner?'log':'plank')}}
for(let i=0;i<4;i++)for(let x=-9;x<=-2;x++){for(const z of[-6+i,0-i]){box(x,by+4+i-.25,z,1,.5,1,'roof');box(x,by+4+i+.25,z+(z<-3?.25:-.25),1,.5,.5,'roof')}if(i<3&&(x==-8||x==-3))for(let z=-5+i;z<=-1-i;z++)put(x,by+4+i,z,'plank')}
for(let y=4;y<8;y++)box(-7,by+y,-4,.9,1,.9,'stone');
box(-4,.75,0,1,.5,1,'stone');
// cherry tree
for(let y=1;y<=5;y++)put(4,y,-1,'log');put(5,5,-1,'log');put(3,4,-1,'log');
const puffs=[[4,7.6,-1.2,2.7,1.7,2.5],[1.9,6.2,-.4,2,1.4,1.9],[6.4,6.3,-1.8,2.1,1.5,2],[4.6,6,1.3,2,1.3,1.6],[3.6,6.4,-3.2,2,1.3,1.6]];
for(let x=-1;x<=9;x++)for(let y=3;y<=10;y++)for(let z=-6;z<=4;z++)if(puffs.some(([a,b,c,p,q,r])=>Math.hypot((x-a)/p,(y-b)/q,(z-c)/r)+(R()-.5)*.12<1))put(x,y,z,'cherry');
for(const[x,z,n]of[[1,1,1],[7,-1,1],[3,2,1],[0,-1,1]])for(let i=0;i<n;i++)put(x,4.6-i,z,'cherry');
for(let i=0;i<60;i++){const x=(R()*13-2)|0,z=(R()*8-4)|0,h=hmap[key(x,z)];if(h>=0)box(x+R()-.5,h+.52,z+R()-.5,.13,.03,.13,0xe89ab0)}
// lantern posts
function post(x,z,h=0){for(let y=0;y<3;y++)box(x,h+1+y,z,.22,1,.22,0x3a2a22);box(x+.35,h+3.4,z,.9,.16,.16,0x3a2a22);box(x+.7,h+2.95,z,.4,.5,.4,'lamp');box(x+.7,h+3.24,z,.5,.1,.5,0x26201d);box(x+.7,h+2.66,z,.5,.1,.5,0x26201d);L.push([x+.7,h+2.95,z,0xffbe78,17])}
post(-1.6,2.2);post(7.9,-2.2,1);
// campfire
box(2,.62,3.2,1,.22,.24,0x4b3426);box(2,.62,3.2,.24,.22,1,0x4b3426);box(2,.95,3.2,.42,.55,.42,'fire');box(2.05,1.3,3.18,.22,.3,.22,'lamp');L.push([2,1.6,3.2,0xffa35c,11]);
for(let i=0;i<8;i++)box(2+Math.cos(i*.785)*.78,.6,3.2+Math.sin(i*.785)*.78,.34,.24,.34,0x6d6a6c);
// Jay, sitting by the fire with a laptop
const J=new T.Group();J.position.set(-.1,.5,3.7);J.rotation.y=.75;root.add(J);
box(0,.2,-.1,1.7,.5,.62,'log',J);
box(0,.86,0,.62,.84,.36,0xf0a818,J);box(0,1.55,.02,.58,.56,.56,0xb98058,J);box(0,1.78,-.02,.62,.2,.62,0x211815,J);box(0,1.58,-.24,.62,.42,.14,0x211815,J);box(-.14,1.52,.31,.09,.09,.02,0x1b1412,J);box(.14,1.52,.31,.09,.09,.02,0x1b1412,J);box(0,1.38,.31,.16,.04,.02,0x7a4632,J);
for(const s of[-1,1]){box(s*.16,.52,.38,.25,.24,.8,0x2c3448,J);box(s*.16,.2,.72,.24,.5,.24,0x2c3448,J);box(s*.16,0,.8,.26,.16,.4,0xe9e4da,J);const a=box(s*.41,.86,.24,.18,.2,.62,0xd9930f,J);a.rotation.x=.35}
box(0,.68,.52,.62,.05,.42,0x9a9ca3,J);const lid=box(0,.92,.76,.62,.44,.04,0x9a9ca3,J);lid.rotation.x=.2;const scn=box(0,.92,.735,.54,.36,.02,'screen',J);scn.rotation.x=.2;
// Dumpling, in little blocks
const D=new T.Group();D.position.set(3.9,.5,3.9);D.rotation.y=.62;root.add(D);
for(let x=-5;x<=5;x++)for(let y=0;y<=9;y++)for(let z=-4;z<=4;z++){const d=Math.hypot(x/5.4,(y-3.6)/4.1,z/4.5);if((d<1&&d>.62)||(y>7&&Math.abs(x)<9.6-y&&Math.abs(z)<9.6-y))box(x*.125,y*.125+.07,z*.125,.125,.125,.125,R()<.25?0xffd15c:0xffc133,D)}
for(const s of[-1,1]){box(s*.25,.56,.56,.13,.24,.06,0x211815,D);box(s*.25+.03,.62,.6,.05,.07,.02,0xffffff,D);box(s*.44,.4,.5,.14,.08,.06,0xf08a6a,D)}
// skateboard leaning on the log
const B=new T.Group();B.position.set(-3.1,1.12,3.4);B.rotation.set(-.2,.35,.12);root.add(B);box(0,0,0,.52,1.5,.08,0xc8452f,B);box(0,.8,.03,.44,.2,.08,0xc8452f,B);box(0,-.8,.03,.44,.2,.08,0xc8452f,B);box(0,0,.05,.2,.2,.02,0xffba19,B);for(const y of[-.5,.5]){box(0,y,.1,.4,.08,.08,0x9a9ca3,B);for(const s of[-1,1])box(s*.23,y,.14,.13,.18,.18,0xf0ece2,B)}box(-3.1,.7,3.05,.9,.55,.4,'stone');
}
if(HERO)island();else PIECES[NAME]();
for(const m in lists){const l=lists[m],im=new T.InstancedMesh(new T.BoxGeometry(1,1,1),M[m],l.length);const q=new T.Matrix4();l.forEach((p,i)=>im.setMatrixAt(i,q.makeTranslation(...p)));im.castShadow=im.receiveShadow=true;root.add(im)}

if(!HERO){const g=new RoundedBoxGeometry(1,1,1,2,.09);const make=(list,m)=>{const im=new T.InstancedMesh(g,m,list.length),q=new T.Matrix4(),c=new T.Color();list.forEach(([x,y,z,k,s=1],i)=>{im.setMatrixAt(i,q.makeScale(s,s,s).setPosition(x,y,z));im.setColorAt(i,c.set(k).multiplyScalar(.95+R()*.1))});root.add(im);return im};
 const im=make(V,new T.MeshStandardMaterial({roughness:.42}));im.castShadow=im.receiveShadow=true;
 const by={};glowV.forEach(([x,y,z,c,k])=>(by[c+'_'+k]??=[]).push([x,y,z,0]));for(const n in by){const[c,k]=n.split('_');make(by[n],new T.MeshStandardMaterial({color:0,emissive:+c,emissiveIntensity:+k}))}}
const cam=new T.PerspectiveCamera(view.fov,W/H,1,900);
const key_=new T.DirectionalLight(0xffffff,1);key_.castShadow=true;key_.shadow.mapSize.set(2048,2048);const q_=HERO?15:30;Object.assign(key_.shadow.camera,{left:-q_,right:q_,top:q_,bottom:-q_,near:1,far:200});key_.shadow.bias=-.0004;key_.shadow.normalBias=HERO?.03:.06;sc.add(key_,key_.target);
const pts=L.map(([x,y,z,c,i,d=HERO?16:20])=>{const p=new T.PointLight(c,i,d,1.7);p.castShadow=true;p.shadow.mapSize.set(512,512);p.shadow.bias=-.004;p.shadow.normalBias=.05;p.userData=[x,y,z,i];root.add(p);return p});
const amb=new T.HemisphereLight(0xffffff,0x444444,.1);sc.add(amb);const fill=new T.DirectionalLight(0xffe3c2,.5);fill.position.set(26,10,40);sc.add(fill);
const inWin=new T.PointLight(0xffa85c,9,9,1.8);inWin.position.set(-6,2.7,.6);if(HERO)root.add(inWin);
let floor;if(!HERO){floor=new T.Mesh(new T.PlaneGeometry(600,600),new T.MeshStandardMaterial({roughness:.9}));floor.rotation.x=-Math.PI/2;floor.position.y=Math.min(...V.map(p=>p[1]-(p[4]??1)/2));floor.receiveShadow=true;sc.add(floor);sc.environment=new T.PMREMGenerator(re).fromScene(new RoomEnvironment(),.04).texture}
const rt=new T.WebGLRenderTarget(W,H,{type:T.FloatType});
// Averages N renders with jittered lights: soft shadows and sky occlusion for free.
// part 'fire' is the campfire's light alone, 'all' is everything else, so make.py can flicker the fire.
window.shoot=async(mode,N,part='all')=>{const night=mode=='night',only=part=='fire',sum=new Float32Array(W*H*4),buf=new Float32Array(W*H*4),j=()=>R()-.5;seed=99;
 if(floor){floor.material.color.set(night?0x1f1e1d:0xe9e1d2);sc.environmentIntensity=night?.1:.28}
 if(only)for(const m of[...Object.values(M).flat(),...Object.values(col)])if(m!==M.fire)m.emissiveIntensity=0;
 for(let n=0;n<N;n++){cam.position.set(Math.sin(view.a)*view.r,view.y,Math.cos(view.a)*view.r);cam.lookAt(view.at[0],view.at[1]-(HERO?0:4),view.at[2]);cam.setViewOffset(W,H,((n*.618)%1)-.5,((n*.382)%1)-.5,W,H);
 let p,c,i;if(n%3==0){p=HERO?(night?new T.Vector3(-24,24,-4):new T.Vector3(20,24,16)):(night?new T.Vector3(-34,44,10):new T.Vector3(-26,48,16));p.add(new T.Vector3(j(),j(),j()).multiplyScalar(HERO?4:12));c=HERO?(night?0x7f9be0:0xffe3b8):(night?0xffdcb0:0xfff0d8);i=HERO?(night?6:8.4):(night?4.2:5.4)}
 else{const u=R(),f=R()*6.283,s=Math.sqrt(1-u*u);p=new T.Vector3(s*Math.cos(f),u*.95+.06,s*Math.sin(f)).multiplyScalar(HERO?36:70);c=HERO?(night?0x55659a:0xb9d3ee):(night?0x6f7f9f:0xe4ecf5);i=HERO?(night?1.9:2.8):(night?1:2.3)}
 key_.position.copy(p);key_.color.set(c);key_.intensity=only?0:i;amb.color.set(night?0x2c3860:0xdbe6f2);amb.groundColor.set(night?0x1e181c:0x9a8a78);amb.intensity=only?0:HERO?(night?1.15:.75):(night?.25:.3);fill.intensity=only||!night?0:HERO?.55:.18;
 pts.forEach((l,k)=>{const[x,y,z,q]=l.userData,fire=HERO&&k==2;l.position.set(x+j()*.4,y+j()*.4,z+j()*.4);l.intensity=fire==only?(night?q*1.25:q*(HERO?.1:.22)):0});inWin.intensity=only?0:night?9:1;if(HERO)M.fire.emissiveIntensity=only?5:0;
 re.setRenderTarget(rt);re.setClearColor(0,0);re.clear();re.render(sc,cam);re.readRenderTargetPixels(rt,0,0,W,H,buf);for(let k=0;k<sum.length;k++)sum[k]+=buf[k];if(n%6==0)await new Promise(r=>setTimeout(r))}
 for(let k=0;k<sum.length;k++)sum[k]/=N;const u8=new Uint8Array(sum.buffer);let o='';for(let k=0;k<u8.length;k+=32768)o+=String.fromCharCode.apply(null,u8.subarray(k,k+32768));return btoa(o)};
window.ready=1;
