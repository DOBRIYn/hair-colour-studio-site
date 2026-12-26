// Studio Ansatz: das Haar. Ein WebGL-Bild rechnet Ansatz, Ton und Länge je Strähne, gezeichnet wird in normale Canvas-Flächen.
(function () {
  const H = window.HAAR = { da: false, B: 1200, H: 1440 }; let gl, U = {}, c;
  const FS = `#version 300 es
precision highp float;uniform sampler2D K3,K5,K7,K0,D,E,Q;uniform float W,B,S,G,C,Z,A,nt,zl;uniform vec3 tz;in vec2 v;out vec4 o;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float P(float i){return texture(D,vec2(v.x,(clamp(v.y,.001,.999)+i)/5.)).r;}
// Zufall je Haar, längs der Strähne geglättet: sonst rieselt es in den Längen
float RS(float k){float a=0.,y=clamp(v.y,.012,.988);for(int i=-8;i<9;i++)a+=texture(D,vec2(v.x,(y+float(i)*.0014+k)/5.)).r;return a/17.;}
// vier gerenderte Haartöne, dazwischen gemischt
vec3 T(float n){vec3 a=L(texture(K3,v).rgb),b=L(texture(K5,v).rgb),c=L(texture(K7,v).rgb),d=L(texture(K0,v).rgb)*vec3(1.17,1.,.86)*(1.+.28*smoothstep(.3,.6,v.y));return n<5.?mix(a,b,(n-3.)/2.):n<7.?mix(b,c,(n-5.)/2.):mix(c,d,clamp((n-7.)/3.,0.,1.));}
void main(){vec4 e=texture(E,v);float cm=P(0.)*46.,rnd=mix(P(1.),clamp(.5+(RS(1.)-.5)*1.8,0.,1.),smoothstep(.12,.24,v.y)),lock=P(2.),g=W*.245,nah=P(3.)*8.,d=P(4.);
 float alt=clamp(A,0.,1.)*(.55+.45*rnd);
 vec3 nat=T(nt),farbe=T(min(10.,zl+alt*.7))*mix(tz,vec3(1.05,.99,.88),alt);
 float jit=(rnd-.5)*(.5+g*.30)+(lock-.5)*g*.10;float voll=smoothstep(-.40,.40,min(nah,cm+.3)-g-jit);
 float st=1.+pow(lock,.9)*13.+rnd*.8+g;float hell=smoothstep(st-2.,st+10.,cm)*mix(.45,1.,smoothstep(.10,.55,lock))*(.93+.07*rnd);
 float fein=voll*mix(mix(.10,.50,smoothstep(.12,.38,v.y)),mix(.95,.78,smoothstep(.12,.38,v.y)),smoothstep(.2,.8,abs(fract(RS(2.)*3.+rnd*.45)*2.-1.)));
 voll=max(voll,smoothstep(.36,.43,v.y));
 vec3 haar=mix(nat,farbe,mix(mix(voll,hell,B),fein,S)*Z);haar+=G*nat*vec3(.35,.22,.12);
 float sch=L(vec3(texture(Q,v).r)).r;
 if(C<1.){float q=(v.x-.5)/.2,yc=C-.045*q*q+(lock-.5)*.030+(rnd-.5)*.016,s=smoothstep(-.004,.004,v.y-yc);d*=1.-s;sch=mix(sch,1.-.45*exp(-max(0.,v.y-yc)/.018)*smoothstep(1.02,.86,abs(q)),s);}
 vec3 x=pow(max(haar,0.),vec3(1./2.2)),k=pow(L(e.rgb)*sch,vec3(1./2.2));
 o=vec4(x*d+k*e.a*(1.-d),d+e.a*(1.-d));}`;
  const laden = src => new Promise((k, e) => { const m = new Image; m.onload = () => k(m); m.onerror = e; m.src = src });
  const TON = { kuehl: [.94, 1, 1.16], neutral: [1, 1, 1], warm: [1.09, .97, .80] };
  H.start = async () => {
    c = document.createElement('canvas'); c.width = H.B; c.height = H.H; gl = c.getContext('webgl2', { alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true }); K.haltGL(c); if (!gl || new URLSearchParams(location.search).has('ohne')) return false;
    await K.skript('tex.js'); const sh = (t, x) => { const q = gl.createShader(t); gl.shaderSource(q, x); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); return q }, p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, `#version 300 es
out vec2 v;void main(){vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);v=vec2(q.x,1.-q.y);gl_Position=vec4(q*2.-1.,0,1);}`)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); gl.useProgram(p);
    for (const n of ['W', 'B', 'S', 'G', 'C', 'Z', 'A', 'nt', 'zl', 'tz']) U[n] = gl.getUniformLocation(p, n);
    const b = await Promise.all(['k3', 'k5', 'k7', 'k10', 'karte', 'leer', 'schatten'].map(k => laden(TEX[k])));
    b.forEach((m, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, m); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.LINEAR); for (const q of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, q, gl.CLAMP_TO_EDGE); gl.uniform1i(gl.getUniformLocation(p, ['K3', 'K5', 'K7', 'K0', 'D', 'E', 'Q'][i]), i) });
    gl.viewport(0, 0, c.width, c.height); H.da = true; return true
  };
  // o: { w Woche, b 0..1 Balayage, t Leistung, nat, ziel, ton, len }
  H.rechne = o => {
    const t = o.t || 'voll', ton = o.ton || 'neutral', b = o.b ?? (t === 'balayage' ? 1 : 0), halt = R.halt('balayage', ton) * (1.6 - .6 * b);
    gl.uniform1f(U.W, o.w || 0); gl.uniform1f(U.B, b); gl.uniform1f(U.S, t === 'straehnen' ? 1 : 0); gl.uniform1f(U.Z, t === 'glossing' ? 0 : 1); gl.uniform1f(U.G, t === 'glossing' ? Math.exp(-(o.w || 0) / halt) : 0);
    gl.uniform1f(U.A, (1 - Math.exp(-(o.w || 0) / halt)) * 1.35); gl.uniform1f(U.C, { kurz: .455, schulter: .60 }[o.len] || 2);
    gl.uniform1f(U.nt, o.nat || 5); gl.uniform1f(U.zl, o.ziel || 7); gl.uniform3fv(U.tz, TON[ton]);
    gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3)
  };
  // Ausschnitt [x,y,b,h] in Anteilen des Bildes
  H.mal = (z, o, a = [0, 0, 1, 1]) => { if (!H.da || !z) return; H.rechne(o); const d = Math.min(2, devicePixelRatio || 1), b = Math.round(Math.min(H.B * a[2], (z.clientWidth || z.width) * d)), h = Math.round(b * (a[3] * H.H) / (a[2] * H.B)); if (z.width !== b || z.height !== h) { z.width = b; z.height = h } const x = z.getContext('2d'); x.clearRect(0, 0, b, h); x.drawImage(c, a[0] * H.B, a[1] * H.H, a[2] * H.B, a[3] * H.H, 0, 0, b, h) };
})();
