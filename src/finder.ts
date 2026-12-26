import * as THREE from 'three';
import { Pass, none } from './gpu';

/** The glass you look at: an eyepiece, a ground glass, or a small screen. They show finished colours, so no tone mapping. */
const VS = `varying vec2 u; varying vec3 r; varying vec3 n; varying vec3 v;
void main(){ u=vec2(uv.x,1.-uv.y); r=(modelMatrix*vec4(position,1.)).xyz-cameraPosition; vec4 m=modelViewMatrix*vec4(position,1.); v=-m.xyz; n=normalMatrix*normal; gl_Position=projectionMatrix*m; }`;   // glTF: v runs down

export const eyeU = {
  pic: { value: none as THREE.Texture }, field: { value: new THREE.Vector2(.3, .2) }, fm: { value: .85 }, kind: { value: 0 }, shut: { value: 0 }, lamp: { value: new THREE.Vector3() }, near: { value: 0 }, ax: { value: new THREE.Matrix3() }, aim: { value: new THREE.Vector2() }, sky: { value: new THREE.Vector3(.4, .45, .5) }, wander: { value: 0 },
};
export const eyeMat = new THREE.ShaderMaterial({
  uniforms: eyeU, vertexShader: VS, toneMapped: false,
  fragmentShader: `varying vec2 u; varying vec3 r; varying vec3 n; varying vec3 v;
  uniform sampler2D pic; uniform mat3 ax; uniform vec2 field,aim; uniform float fm,kind,shut,near,wander; uniform vec3 lamp,sky;
  float line(vec2 q,vec2 b,float w){ vec2 d=abs(abs(q)-b); vec2 in2=step(abs(q),b+w); float a=1.-smoothstep(w*.5,w,min(d.x+9.*(1.-in2.y),d.y+9.*(1.-in2.x))); return a; }
  void main(){
    vec3 l0=r*ax; vec2 a=vec2(l0.x,l0.y)/max(-l0.z,1e-6)-aim; vec2 q=a/field;                 /* the picture sits far away behind the glass */
    vec2 b=abs(q); vec2 co=max(b*field/field.y-field/field.y+.07,0.); float edge=smoothstep(1.,.985,max(b.x,b.y))*smoothstep(.07,.055,length(co)); vec2 w=q*(1.+.035*dot(q,q)); 
    vec3 c=texture2D(pic,.5+w*.5*.93).rgb; c=pow(c,vec3(1.02))*(1.-.16*dot(q,q)*.5);
    if(kind>1.5){ /* rangefinder: bright lines, and the little double picture in the middle */
      vec2 k=q/vec2(.13,.15); if(max(abs(k.x),abs(k.y))<1.){ vec3 c2=texture2D(pic,.5+(w+vec2(wander,0.))*.5*.93).rgb; c=mix(c,c2,.5)*vec3(1.12,1.06,.86)+.03; }
      vec2 f=vec2(fm); float on=line(q,f,.008); vec2 gap=smoothstep(.34,.36,abs(q)/f); on*=max(gap.x*step(f.y-.02,abs(q.y)),gap.y*step(f.x-.02,abs(q.x))); c=mix(c,vec3(1.,.97,.86),on*.85); }
    else if(kind>.5){ float d=length(q*vec2(field.x/field.y,1.)); float o=1.-smoothstep(.006,.012,abs(d-.14)); c=mix(c,vec3(.03),o*.75); vec2 f=vec2(fm); c=mix(c,vec3(.04),line(q,f,.007)*.55); }
    else { vec2 f=vec2(fm); float on=line(q,f,.006); vec2 cor=smoothstep(.72,.74,abs(q)/f); c=mix(c,vec3(.98,.93,.7),on*cor.x*cor.y*.9); float x=line(q,vec2(.07,.09),.006)*step(.035,abs(q.y)); c=mix(c,vec3(.98,.93,.7),x*.6); }
    c*=edge*(1.-shut);
    vec2 l=q-vec2(.9,-1.075); float g=exp(-dot(l*vec2(field.x/field.y,1.),l*vec2(field.x/field.y,1.))*900.); c+=lamp*g*1.4*near;
    vec3 N=normalize(n),V=normalize(v); float fr=.04+.96*pow(1.-max(dot(N,V),0.),5.); c+=sky*fr*(1.-near)*.9+sky*.05*(1.-near)*smoothstep(.2,1.,u.y);   /* what the glass itself reflects */
    gl_FragColor=vec4(c,1.);
  }`,
});

export const glassU = { pic: { value: none as THREE.Texture }, shut: { value: 0 }, sky: eyeU.sky };
export const glassMat = new THREE.ShaderMaterial({
  uniforms: glassU, vertexShader: VS, toneMapped: false,
  fragmentShader: `varying vec2 u; varying vec3 n; varying vec3 v; uniform sampler2D pic; uniform float shut; uniform vec3 sky;
  float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  void main(){ vec3 N=normalize(n),V=normalize(v); float a=max(dot(N,V),0.);
    vec3 c=texture2D(pic,u).rgb; vec2 q=u*2.-1.; float g=h(floor(u*900.));
    c*=(.95+.1*g)*mix(.35,1.02,smoothstep(.35,.95,a))*(1.-.38*dot(q,q)*.5)*(1.-shut*.97);      /* ground glass: brightest from straight above */
    c+=sky*(.018+.05*pow(1.-a,3.)); gl_FragColor=vec4(c,1.); }`,
});

export const lcdU = { pic: { value: none as THREE.Texture }, osd: { value: none as THREE.Texture }, on: { value: 1 }, sky: eyeU.sky };
export const lcdMat = new THREE.ShaderMaterial({
  uniforms: lcdU, vertexShader: VS, toneMapped: false,
  fragmentShader: `varying vec2 u; varying vec3 n; varying vec3 v; uniform sampler2D pic,osd; uniform float on; uniform vec3 sky;
  void main(){ vec3 N=normalize(n),V=normalize(v); float a=max(dot(N,V),0.);
    vec2 g=u*vec2(560.,420.); vec2 fw=fwidth(g); float fine=1.-smoothstep(.18,.5,max(fw.x,fw.y));
    vec2 s=mix(u,(floor(g)+.5)/vec2(560.,420.),fine); vec3 c=texture2D(pic,s).rgb; vec4 o=texture2D(osd,vec2(u.x,1.-u.y)); c=mix(c,o.rgb,o.a);
    float cell=fract(g.x+.5*mod(floor(g.y),2.)); vec3 sub=vec3(smoothstep(.36,.3,abs(cell-.17)),smoothstep(.36,.3,abs(cell-.5)),smoothstep(.36,.3,abs(cell-.83)))*step(.1,fract(g.y)); c*=mix(vec3(1.),sub*1.75,fine*.8);
    c=mix(c*vec3(.86,.93,1.1)+.05,c,smoothstep(.55,.92,a));                 /* old screens wash out from the side */
    c=c*.94*on+vec3(.028,.031,.036)+sky*(.01+.16*pow(1.-a,4.)); gl_FragColor=vec4(c,1.); }`,
});

/** What your own eye makes of the light, for the optical finders (AgX, the same as the rest of the scene). */
export const eyePass = new Pass(`uniform sampler2D t; uniform float expo;
vec3 agx(vec3 v){ const mat3 M=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
  const mat3 I=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);
  v=clamp((log2(max(M*v,1e-10))+12.47393)/16.5,0.,1.); vec3 a=v*v,b=a*a; v=15.5*b*a-40.14*b*v+31.96*b-6.868*a*v+.4298*a+.1191*v-.00232;
  float l=lum(v); v=max(l+(pow(max(v,0.),vec3(1.14))*1.05-l)*1.22,0.); return I*v; }
void main(){ O=vec4(agx(texture(t,uv).rgb*expo)+(h12(gl_FragCoord.xy)-.5)/255.,1.); }`, { t: { value: none as THREE.Texture }, expo: { value: 1 } });
