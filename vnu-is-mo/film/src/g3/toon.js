// Cel renderer: flat two-tone light with cast shadows, a depth-found rim, ink outlines grown from the mesh itself.
import { THREE, G, mat, pass, set, rt, ADD } from '../gl.js';
import { W, H, hexv } from '../core.js';
export const MAT = { skin: 0, face: 1, hair: 2, hairIn: 3, cloth: 4, lining: 5, pant: 6, bow: 7, bag: 8, badge: 9, shoe: 10, sole: 11, trim: 12, wood: 13, felt: 14, red: 15, gold: 16, hide: 17, nail: 18, cuff: 19 }, NM = 20;
// palette row: [lit, shade, deep shade, line, shade threshold, rim, spec]   spec: 0 none, 1 hair, 2 gloss
export const DAY = {
  skin: ['#ffe3cf', '#f2b39c', '#d98a7c', '#8a3b3a', .46, .7, 0], face: ['#ffe3cf', '#f2b39c', '#d98a7c', '#8a3b3a', .40, .5, 0], hair: ['#2c3870', '#171d45', '#0e1230', '#090c20', .57, .9, 1], hairIn: ['#1a2149', '#10142f', '#0a0c20', '#090c20', .6, .3, 1],
  cloth: ['#ffffff', '#c3cff0', '#93a4dc', '#3c4784', .48, .5, 0], lining: ['#e9eefc', '#b3c0e8', '#8a9bd6', '#3c4784', .52, .2, 0], pant: ['#f3f6ff', '#b9c6ec', '#8d9ed8', '#3c4784', .48, .4, 0], bow: ['#ffbe45', '#e58a22', '#b8611a', '#6b3212', .48, .7, 0],
  bag: ['#274b8f', '#152c60', '#0d1c42', '#0a1230', .5, .8, 2], badge: ['#ffc65a', '#e5962e', '#b8611a', '#6b3212', .4, 0, 0], shoe: ['#ffffff', '#bfcbec', '#93a4dc', '#333c70', .48, .5, 0], sole: ['#f4efe2', '#c9bfc4', '#a096ac', '#333c70', .5, .2, 0], trim: ['#f8b040', '#dd8222', '#b8611a', '#6b3212', .5, .3, 0],
  wood: ['#d9a05c', '#a8683a', '#7a4226', '#47220f', .5, .5, 0], felt: ['#e8452f', '#ab2433', '#7a1530', '#420c1c', .5, .7, 0], red: ['#dd3f2b', '#a02030', '#6c1230', '#3a0a1c', .5, .7, 2], gold: ['#ffc14d', '#d98424', '#a5581a', '#5a2a10', .5, .6, 2], hide: ['#fff0cd', '#e5bd8c', '#c08e62', '#5a2a18', .5, .3, 0], nail: ['#ffd070', '#c97a22', '#8c4a14', '#4a2210', .5, .3, 0], cuff: ['#ffffff', '#c3cff0', '#93a4dc', '#3c4784', .48, .5, 0],
};
const K = '#0a0a0c', P = '#ffffff', R = '#e5402c';
export const INK = Object.fromEntries(Object.keys(MAT).map(k => [k, [P, K, K, K, .47, 0, 0]])); for (const k of ['bow', 'trim', 'felt', 'red', 'badge', 'gold', 'nail']) INK[k] = [R, K, K, K, .45, 0, 0]; for (const k of ['hair', 'hairIn']) INK[k] = [K, K, K, K, .5, 0, 1]; INK.face = [P, K, K, K, .16, 0, 0]; INK.skin = [P, K, K, K, .36, 0, 0]; INK.sole = [P, P, K, K, .4, 0, 0]; INK.wood = [P, K, K, K, .45, 0, 0]; INK.hide = [P, P, P, K, .2, 0, 0]; INK.red = [R, K, K, K, .34, 0, 0];
const BUF = {}, FAR = new THREE.Color(1e3, 1e3, 1e3), COMMON = `attribute vec4 aux; uniform vec2 jit;`;
export class Stage {
  constructor({ shadow = 1536 } = {}) {
    const arr = () => Array.from({ length: NM }, () => new THREE.Vector3()), U = this.U = { cL: { value: arr() }, cS: { value: arr() }, cD: { value: arr() }, cK: { value: arr() }, fx: { value: arr() }, L: { value: new THREE.Vector3(0, 1, 0) }, Lv: { value: new THREE.Vector3() }, rimC: { value: new THREE.Vector3(1, 1, 1) }, rimW: { value: 3 }, rimK: { value: 1 }, rimA: { value: 0 }, tZ: { value: null }, tS: { value: null }, tF: { value: null }, shM: { value: new THREE.Matrix4() }, shK: { value: 1 }, shB: { value: .0016 }, shR: { value: 1.3 / shadow }, res: { value: new THREE.Vector2(W, H) }, jit: { value: new THREE.Vector2() }, lw: { value: 2 }, lwRef: { value: 3 }, zb: { value: 0 }, tint: { value: new THREE.Vector3(1, 1, 1) }, hi: { value: new THREE.Vector3(.56, .70, 1) }, hi2: { value: new THREE.Vector3(.8, .9, 1) }, ring: { value: new THREE.Vector4(.60, .10, 0, 1) }, thr: { value: 0 }, grade: { value: new THREE.Vector4(0, 1, 0, 0) }, gradeC: { value: new THREE.Vector3(.5, .6, 1) }, ink: { value: 0 }, lamp: { value: new THREE.Vector4(0, 0, 0, 0) }, lampC: { value: new THREE.Vector3(1, .62, .26) }, lampR: { value: .30 }, wd: { value: new THREE.Vector4(.34, .80, .011, .0028) } };
    const sm = (vs, fs, o = {}) => new THREE.ShaderMaterial({ uniforms: U, vertexShader: COMMON + vs, fragmentShader: 'precision highp float;\n' + fs, ...o });
    this.main = sm(`varying vec3 vN,vP,vQ; varying vec2 vUV; flat varying float vM; varying float vZ,vY; void main(){ vec4 w=modelMatrix*vec4(position,1.), m=viewMatrix*w; vP=w.xyz; vN=mat3(modelMatrix)*normal; vQ=(viewMatrix*vec4(vN,0.)).xyz; vUV=aux.zw; vM=aux.x; vZ=-m.z; vY=w.y; gl_Position=projectionMatrix*m; gl_Position.xy+=jit*gl_Position.w; }`,
      `uniform vec3 cL[${NM}],cS[${NM}],cD[${NM}],cK[${NM}],fx[${NM}]; uniform vec3 L,Lv,rimC,tint,hi,hi2,gradeC; uniform float rimW,rimK,rimA,shK,shB,shR,thr,ink; uniform vec2 res; uniform vec4 ring,grade,wd,lamp; uniform vec3 lampC; uniform float lampR; uniform sampler2D tZ,tS,tF; uniform mat4 shM;
      varying vec3 vN,vP,vQ; varying vec2 vUV; flat varying float vM; varying float vZ,vY;
      float shade(vec3 p,vec3 n){ vec4 s=shM*vec4(p+n*shB*3.,1.); vec3 q=s.xyz*.5+.5; if(q.x<.001||q.y<.001||q.x>.999||q.y>.999) return 1.; float a=0.; for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++) a+=step(q.z-shB*.5,texture2D(tS,q.xy+vec2(float(i),float(j))*shR).r); return smoothstep(.30,.62,a/9.); }
      void main(){ int m=int(vM+.5); vec3 N=normalize(vN); vec3 B=cL[m],S=cS[m],D=cD[m],F=fx[m]; float l=dot(N,L)*.5+.5, w=fwidth(l)*.9+.006, k=F.x+thr;
        float sh=F.z>.5&&F.z<1.5?1.:mix(1.,shade(vP,N),shK), lit=smoothstep(k-w,k+w,l)*sh, dp=smoothstep(.20+w*2.,.20-w*2.,l);
        if(ink>0.&&B.g>.15&&S.g<.2){ vec2 g=mat2(.7071,-.7071,.7071,.7071)*gl_FragCoord.xy/ink; float d=length(fract(g)-.5), r=mix(.52,.31,clamp((l-.2)/max(k-.2,.05),0.,1.)); S=mix(B,S,smoothstep(r+.7/ink,r-.7/ink,d)); } // printed page: shade is screentone
        vec3 c=mix(S,B,lit); c=mix(c,D,dp*(ink>0.?1.:.75));
        if(F.z>.5&&F.z<1.5){ // hair: a broken ring of light around the crown, and a breath of sky toward the tips
          float a=abs(vUV.y), r=vUV.x, e=ring.x+Lv.x*.06*sign(vQ.x), up=e+ring.y*(.35+.65*(1.-a*a)), dn=e-ring.y*(.15+1.05*pow(1.-a,1.5)), f=fwidth(r)+.004, g=smoothstep(dn-f,dn+f,r)*smoothstep(up+f,up-f,r); g*=smoothstep(.02,.35,vQ.z*.5+.5)*mix(.35,1.,lit);
          c=mix(c,mix(hi,hi2,smoothstep(.25,.75,(r-dn)/(up-dn+1e-4))*lit),g*ring.w); c+=hi*.10*smoothstep(-.4,-2.6,r)*lit; c=mix(c,D*.8,smoothstep(.86-fwidth(a),.93,a)*.85); }
        if(F.z>1.5){ vec3 h=normalize(Lv+vec3(0.,0.,1.)); float g=smoothstep(.965,.975,dot(normalize(vQ),h)); c=mix(c,mix(c,vec3(1.),.55),g*lit); }
        if(m==${MAT.cloth}&&vUV.x>-1.){ float e=min(min(vUV.x,1.-vUV.x)*wd.x,(1.-vUV.y)*wd.y), q=fwidth(e), g=smoothstep(wd.z-wd.w-q,wd.z-wd.w+q,e)*smoothstep(wd.z+wd.w+q,wd.z+wd.w-q,e); int tr=${MAT.trim}; c=mix(c,mix(cS[tr],cL[tr],lit),g); }
        if(m==${MAT.face}){ vec4 f=texture2D(tF,vUV); c=c*(1.-f.a)+f.rgb*(ink>0.?vec3(1.):mix(mix(vec3(1.),S/max(B,vec3(.05)),.85),vec3(1.),lit)); }
        if(rimK>0.){ vec2 d=normalize(vQ.xy+1e-4); float z=texture2D(tZ,(gl_FragCoord.xy+d*rimW)/res).r; float r=smoothstep(.035,.06,z-vZ)*mix(smoothstep(-.05,.35,dot(d,normalize(Lv.xy+1e-4))),1.,rimA)*F.y*rimK; vec3 rc=F.z>.5&&F.z<1.5?mix(hi,rimC,.35):rimC; c=mix(c,rc,r*(1.-.35*lit)); }
        c=mix(c,c*gradeC,grade.z*smoothstep(grade.x,grade.y,vY));
        if(lamp.w>0.){ vec3 q=lamp.xyz-vP; float d=length(q), e=dot(N,q/max(d,1e-3)), g=smoothstep(-.10,.16,e)*.62+smoothstep(.34,.50,e)*.38, a=lamp.w/(1.+pow(d/lampR,2.2)); c+=(B*.72+.28)*lampC*g*a; } // light held in the hand, in two flat steps
        gl_FragColor=vec4(c*tint,1.); }`);
    this.hull = sm(`uniform vec2 res; uniform float lw,lwRef,zb; flat varying float vM; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); if(aux.x>.5&&aux.x<1.5) m.z-=.005; vec3 n=normalize(mat3(modelViewMatrix)*normal); vec4 c=projectionMatrix*m; float px=lw*aux.y*clamp(lwRef/-m.z,.3,3.); c.xy+=n.xy/max(length(n.xy),.3)*px*2./res*c.w; c.z+=zb*c.w; vM=aux.x; c.xy+=jit*c.w; gl_Position=c; }`,
      `uniform vec3 cK[${NM}],tint; flat varying float vM; void main(){ gl_FragColor=vec4(cK[int(vM+.5)]*tint,1.); }`, { side: THREE.BackSide });
    this.zmat = sm(`varying float vZ; flat varying float vM; void main(){ vM=aux.x; vec4 m=modelViewMatrix*vec4(position,1.); vZ=-m.z; gl_Position=projectionMatrix*m; gl_Position.xy+=jit*gl_Position.w; }`, `varying float vZ; flat varying float vM; void main(){ gl_FragColor=vec4(vZ,vM,0.,1.); }`);
    this.smat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: `uniform mat4 shM; void main(){ gl_Position=shM*modelMatrix*vec4(position,1.); }`, fragmentShader: `void main(){ gl_FragColor=vec4(1.); }`, side: THREE.DoubleSide, colorWrite: false });
    // eyes and brows stay readable through the fringe, as animators draw them
    this.over = sm(`varying vec2 vUV; void main(){ vUV=aux.zw; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.xy+=jit*gl_Position.w; }`, `uniform sampler2D tO,tZ; uniform vec2 res; uniform float ov; uniform vec3 tint; varying vec2 vUV; void main(){ float m=texture2D(tZ,gl_FragCoord.xy/res).g; if(m<1.5||m>3.5) discard; vec4 f=texture2D(tO,vUV)*ov; if(f.a<.004) discard; gl_FragColor=vec4(f.rgb*tint,f.a); }`, { uniforms: { ...U, tO: { value: null }, ov: { value: .4 } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, depthFunc: THREE.GreaterDepth, depthWrite: false });
    this.fill = new THREE.Scene(); this.lines = new THREE.Scene(); this.top = new THREE.Scene(); this.parts = [];
    this.ms = BUF.ms ||= rt(W, H, { samples: 4, depth: true }); this.zt = BUF.zt ||= rt(W, H, { depth: true, filter: THREE.NearestFilter }); this.acc = BUF.acc ||= rt(); this.out = BUF.out ||= rt(); // one set of picture-sized buffers serves every stage
    this.sh = rt(shadow, shadow, { depth: true, type: THREE.UnsignedByteType, filter: THREE.NearestFilter }); this.sh.depthTexture = new THREE.DepthTexture(shadow, shadow, THREE.UnsignedIntType); this.lcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 10);
    this.add1 = mat(`uniform sampler2D t;uniform float w;void main(){vec4 c=texture2D(t,vUv);vec3 q=c.rgb/max(c.a,1e-4);gl_FragColor=vec4(pow(max(q,0.),vec3(2.2))*c.a,c.a)*w;}`, { t: null, w: 1 }, ADD);
    this.res1 = mat(`uniform sampler2D t;void main(){vec4 c=texture2D(t,vUv);vec3 q=c.rgb/max(c.a,1e-4);gl_FragColor=vec4(pow(max(q,0.),vec3(1./2.2))*c.a,c.a);}`, { t: null });
  }
  palette(P, { rim = '#fff2cf', hi = '#7f9df0', hi2 = '#cfe0ff', tint = [1, 1, 1] } = {}) { for (const k in MAT) { const r = P[k] || DAY[k], i = MAT[k]; this.U.cL.value[i].set(...hexv(r[0])); this.U.cS.value[i].set(...hexv(r[1])); this.U.cD.value[i].set(...hexv(r[2])); this.U.cK.value[i].set(...hexv(r[3])); this.U.fx.value[i].set(r[4], r[5], r[6]); } this.U.rimC.value.set(...hexv(rim)); this.U.hi.value.set(...hexv(hi)); this.U.hi2.value.set(...hexv(hi2)); this.U.tint.value.set(...tint); return this; }
  add(soup, { line = true, face = false, hull = false } = {}) {
    const g = new THREE.BufferGeometry(), pos = new Float32Array(soup.p), nor = new Float32Array(soup.n), I = soup.i.slice();
    // wind every triangle the way its normals look, so hulls and culling can trust it
    for (let k = 0; k < I.length; k += 3) { const a = I[k] * 3, b = I[k + 1] * 3, c = I[k + 2] * 3, ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2]; if ((uy * vz - uz * vy) * (nor[a] + nor[b] + nor[c]) + (uz * vx - ux * vz) * (nor[a + 1] + nor[b + 1] + nor[c + 1]) + (ux * vy - uy * vx) * (nor[a + 2] + nor[b + 2] + nor[c + 2]) < 0) { const q = I[k + 1]; I[k + 1] = I[k + 2]; I[k + 2] = q; } }
    const ap = new THREE.BufferAttribute(pos, 3), an = new THREE.BufferAttribute(nor, 3), ax = new THREE.BufferAttribute(new Float32Array(soup.a), 4); ap.usage = an.usage = THREE.DynamicDrawUsage; g.setAttribute('position', ap); g.setAttribute('normal', an); g.setAttribute('aux', ax); g.setIndex(I);
    let g2 = g, ah = null; if (hull) { g2 = new THREE.BufferGeometry(); ah = new THREE.BufferAttribute(new Float32Array(nor), 3); ah.usage = THREE.DynamicDrawUsage; g2.setAttribute('position', ap); g2.setAttribute('normal', ah); g2.setAttribute('aux', ax); g2.setIndex(g.index); }
    const o = { geo: g, pos, nor, hul: ah?.array, aux: ax, touch() { ap.needsUpdate = an.needsUpdate = true; if (ah) ah.needsUpdate = true; } }, mk = (m, s, e = g) => { const q = new THREE.Mesh(e, m); q.frustumCulled = false; s.add(q); return q; }; if (Array.isArray(hull)) o.hul.set(hull); o.fill = mk(this.main, this.fill); if (line) o.line = mk(this.hull, this.lines, g2); if (face) o.over = mk(this.over, this.top); this.parts.push(o); return o;
  }
  cast(cam, focus) {
    const r = G.r, U = this.U, L = U.L.value, c = this.lcam, R = focus[3]; c.left = c.bottom = -R; c.right = c.top = R; c.near = 0; c.far = R * 6; c.position.set(focus[0] + L.x * R * 3, focus[1] + L.y * R * 3, focus[2] + L.z * R * 3); c.up.set(0, 1, .01); c.lookAt(focus[0], focus[1], focus[2]); c.updateMatrixWorld(); c.updateProjectionMatrix(); U.shM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.fill.overrideMaterial = this.smat; r.setRenderTarget(this.sh); r.setClearColor(0, 0); r.clear(true, true, true); r.render(this.fill, cam); U.tS.value = this.sh.depthTexture; this.fill.overrideMaterial = null;
  }
  // one exposure: shadow map, depth, ink, colour
  shot(cam, focus, { jit = [0, 0], shadow = true } = {}) {
    const r = G.r, U = this.U, L = U.L.value; U.jit.value.set(jit[0] * 2 / W, jit[1] * 2 / H); U.Lv.value.copy(L).transformDirection(cam.matrixWorldInverse);
    if (shadow) this.cast(cam, focus);
    U.tZ.value = null; this.fill.overrideMaterial = this.zmat; r.setRenderTarget(this.zt); r.setClearColor(FAR, 1); r.clear(true, true, true); r.render(this.fill, cam); this.fill.overrideMaterial = null; U.tZ.value = this.zt.texture;
    r.setRenderTarget(this.ms); r.setClearColor(0, 0); r.clear(true, true, true); r.render(this.fill, cam); r.render(this.lines, cam); if (this.over.uniforms.ov.value > 0 && this.over.uniforms.tO.value) r.render(this.top, cam); return this.ms;
  }
  begin() { G.r.setRenderTarget(this.acc); G.r.setClearColor(0, 0); G.r.clear(); }
  expose(w) { pass(set(this.add1, { t: this.ms.texture, w }), this.acc); }
  end() { pass(set(this.res1, { t: this.acc.texture }), this.out, true); return this.out; }
}
// well spread sub-pixel offsets
export const jitter = (i, n) => n <= 1 ? [0, 0] : [((i * .7548776662 + .5) % 1) - .5, ((i * .5698402910 + .5) % 1) - .5];
