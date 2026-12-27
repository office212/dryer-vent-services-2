/* Thermal Drift: the live background of every page.
   A seeded stream function (uniform flow bent by slow noise) is drawn as thin streamlines over a heat haze.
   The page runs hot at the top and cools as you scroll, the way a vent line does once it is cleared.
   Budgets: phones draw fewer lines, at a lower resolution, at half the frame rate.
   Reduced motion: one still frame, no animation loop. */
(function () {
  'use strict';
  var canvas = document.getElementById('air');
  if (!canvas) return;

  var params = {
    seed: 20200,
    linesDesktop: 64,
    linesTablet: 44,
    linesPhone: 24,
    speed: 0.05,
    scaleDesktop: 0.75, // canvas pixels per CSS pixel
    scalePhone: 0.5
  };

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var gl = null;
  try { gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' }); } catch (e) { gl = null; }
  if (!gl) { canvas.style.display = 'none'; return; }

  var VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var FRAG = [
    'precision mediump float;',
    'uniform vec2 uRes;uniform float uT;uniform float uCool;uniform float uLines;uniform float uSeed;uniform float uOct;',
    'float hash(vec2 p){p=fract(p*vec2(123.34,456.21)+uSeed);p+=dot(p,p+45.32);return fract(p.x*p.y);}',
    'float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);',
    ' return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}',
    'float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){if(float(i)>=uOct)break;s+=a*noise(p);p=p*2.03+vec2(7.1,3.7);a*=.5;}return s;}',
    'void main(){',
    ' vec2 uv=gl_FragCoord.xy/uRes.xy;float asp=uRes.x/uRes.y;vec2 q=vec2(uv.x*asp,uv.y);',
    ' float t=uT;',
    // stream function: straight flow, bent by slow noise and by one unseen obstruction
    ' vec2 c=vec2(asp*.74,.62);vec2 d=q-c;float r2=dot(d,d)+.02;',
    ' float psi=q.y+ .22*(fbm(q*vec2(.9,1.9)+vec2(-t*.6,t*.15))-.5)*2. - .055*d.y/r2*.35;',
    ' float haze=fbm(q*vec2(1.2,2.6)+vec2(-t*1.4,0.)+psi*1.5);',
    ' float n=psi*uLines;float id=floor(n);float f=abs(fract(n)-.5);',
    ' float px=uLines/uRes.y;float line=1.-smoothstep(.0,px*1.6+.03,f);',
    // dashes that travel along each line, each at its own pace
    ' float h=hash(vec2(id,3.7));float run=fract(q.x*(.35+h*.5)-t*(2.+h*5.)+h*9.);',
    ' float dash=smoothstep(.0,.08,run)*(1.-smoothstep(.25,.9,run));',
    ' float keep=step(.42,h);',
    ' vec3 hot=mix(vec3(1.,.36,.12),vec3(1.,.70,.24),h);',
    ' vec3 cold=mix(vec3(.36,.66,.86),vec3(.56,.86,1.),h);',
    ' vec3 tint=mix(hot,cold,uCool);',
    ' vec3 base=vec3(.027,.035,.051);',
    ' float glow=smoothstep(.35,.95,haze)*(1.-uv.y*.55);',
    ' vec3 col=base+tint*glow*mix(.34,.16,uCool);',
    ' col+=tint*line*keep*(.10+.55*dash);',
    ' col+=tint*line*(1.-keep)*.045;',
    ' float v=smoothstep(1.25,.25,length((uv-vec2(.62,.5))*vec2(1.,1.15)));',
    ' col=mix(base,col,v);',
    ' gl_FragColor=vec4(col,1.);}'
  ].join('\n');

  function compile(type, src) {
    var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
  }
  var vs = compile(gl.VERTEX_SHADER, VERT), fs = compile(gl.FRAGMENT_SHADER, FRAG);
  if (!vs || !fs) { canvas.style.display = 'none'; return; }
  var prog = gl.createProgram(); gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { canvas.style.display = 'none'; return; }
  gl.useProgram(prog);
  var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var loc = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['uRes', 'uT', 'uCool', 'uLines', 'uSeed', 'uOct'].forEach(function (n) { U[n] = gl.getUniformLocation(prog, n); });

  var state = { lines: 0, phone: false, running: false, cool: 0, frame: 0 };

  function budget() {
    var w = window.innerWidth;
    state.phone = w < 720;
    state.lines = w < 720 ? params.linesPhone : (w < 1100 ? params.linesTablet : params.linesDesktop);
    var scale = state.phone ? params.scalePhone : params.scaleDesktop;
    canvas.width = Math.max(2, Math.round(w * scale));
    canvas.height = Math.max(2, Math.round(window.innerHeight * scale));
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform2f(U.uRes, canvas.width, canvas.height);
    gl.uniform1f(U.uLines, state.lines);
    gl.uniform1f(U.uSeed, (params.seed % 997) / 997);
    gl.uniform1f(U.uOct, state.phone ? 3 : 4);
  }

  function coolTarget() {
    var max = document.documentElement.scrollHeight - window.innerHeight;
    return max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
  }

  function draw(time) {
    gl.uniform1f(U.uT, time * params.speed);
    gl.uniform1f(U.uCool, state.cool);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  var raf = 0, last = 0;
  function loop(now) {
    raf = requestAnimationFrame(loop);
    if (state.phone && now - last < 30) return; // about 30 frames a second on phones
    last = now;
    state.cool += (coolTarget() - state.cool) * 0.06;
    state.frame++;
    draw(now / 1000);
  }
  function start() { if (!state.running && !reduce.matches && !document.hidden) { state.running = true; raf = requestAnimationFrame(loop); } }
  function stop() { state.running = false; cancelAnimationFrame(raf); }
  function still() { state.cool = coolTarget(); draw(40); }

  function apply() {
    stop(); budget();
    if (reduce.matches) still(); else start();
  }
  var rt = 0;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(apply, 150); });
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else if (!reduce.matches) start(); });
  if (reduce.addEventListener) reduce.addEventListener('change', apply);
  window.addEventListener('scroll', function () { if (reduce.matches) still(); }, { passive: true });
  canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); stop(); });
  apply();

  window.__air = {
    lines: function () { return state.lines; },
    running: function () { return state.running; },
    frames: function () { return state.frame; },
    size: function () { return [canvas.width, canvas.height]; }
  };
})();
