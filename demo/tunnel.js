/* The homepage 3D story: a flight through a dryer vent line while it is cleaned.
   One persistent Three.js world, one normalized scroll value (0..1) that drives camera, brush, lint, light and copy.
   Three.js is loaded only when the section comes near the screen.
   Reduced motion: no pin, no scrubbing, all chapters shown, one still frame of the clean line. */
const section = document.querySelector('[data-tunnel]');
const gsap = window.gsap;
const ScrollTrigger = window.ScrollTrigger;

const LEN = 64;          // length of the vent line, in world units
const RADIUS = 1;
const state = { p: 0 };  // the only state: scroll progress through the story
let world = null;

if (section) init();

function init() {
  const stage = section.querySelector('.tunnel-stage');
  const steps = Array.from(section.querySelectorAll('.tunnel-step'));
  const gauge = section.querySelector('.gauge');
  const word = section.querySelector('[data-gauge-word]');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const phone = window.matchMedia('(max-width: 720px)');

  function paintUI(p) {
    const n = steps.length;
    const idx = Math.min(n - 1, Math.floor(p * n * 0.999));
    steps.forEach((s, i) => s.classList.toggle('is-on', i === idx));
    const flow = clean(p);
    if (gauge) gauge.style.setProperty('--p', (0.08 + 0.92 * flow).toFixed(3));
    if (word) word.textContent = flow < 0.15 ? 'Restricted' : (flow < 0.85 ? 'Clearing' : 'Clear');
  }

  let trigger = null;
  function setup() {
    if (trigger) { trigger.kill(); trigger = null; }
    const isStatic = reduce.matches || !gsap || !ScrollTrigger;
    section.classList.toggle('is-static', isStatic);
    if (isStatic) {
      state.p = 1;
      steps.forEach((s) => s.classList.add('is-on'));
      if (world) world.render(true);
      return;
    }
    state.p = 0; paintUI(0);
    trigger = ScrollTrigger.create({
      trigger: stage,
      start: 'top top',
      end: () => '+=' + Math.round(window.innerHeight * (phone.matches ? 2.6 : 4)),
      pin: true,
      refreshPriority: 1,
      anticipatePin: 1,
      scrub: phone.matches ? true : 0.8,
      onUpdate: (self) => { state.p = self.progress; paintUI(state.p); if (world) world.invalidate(); }
    });
  }
  setup();
  if (ScrollTrigger) { ScrollTrigger.sort(); ScrollTrigger.refresh(); }
  [reduce, phone].forEach((m) => m.addEventListener && m.addEventListener('change', () => { setup(); if (world) world.resize(); ScrollTrigger && ScrollTrigger.refresh(); }));

  // load the 3D only when it is about to be seen
  const io = new IntersectionObserver((entries) => {
    if (!entries.some((e) => e.isIntersecting)) return;
    io.disconnect();
    import('./vendor/three.module.min.js').then((THREE) => {
      try {
        world = createWorld(THREE, section.querySelector('.tunnel-canvas'), { phone: phone.matches, reduce: () => reduce.matches });
        section.classList.add('has-3d');
        world.render(true);
      } catch (err) { section.classList.add('no-3d'); }
    }).catch(() => section.classList.add('no-3d'));
  }, { rootMargin: '120% 0px' });
  io.observe(section);

  window.__tunnel = {
    progress: () => state.p,
    isStatic: () => section.classList.contains('is-static'),
    pinned: () => !!trigger,
    looping: () => !!(world && world.looping()),
    counts: () => (world ? world.counts : null)
  };
}

/* how far the brush has travelled (0..1) and how clean the line is (0..1) for a scroll value */
function brushAt(p) { return smooth(0.22, 0.8, p); }
function clean(p) { return smooth(0.3, 0.86, p); }
function smooth(a, b, x) { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }

function createWorld(THREE, canvas, opts) {
  const phone = opts.phone;
  const counts = { lint: phone ? 520 : 1800, streaks: phone ? 70 : 240, ribs: phone ? 40 : 64 };
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: !phone, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, phone ? 1.5 : 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const fogHot = new THREE.Color(0x0d0705), fogCool = new THREE.Color(0x07121b);
  const lampHot = new THREE.Color(0xffd2ae), lampCool = new THREE.Color(0xd8f0ff);
  scene.background = fogHot.clone();
  scene.fog = new THREE.FogExp2(fogHot.clone(), 0.085);
  const camera = new THREE.PerspectiveCamera(72, 1, 0.05, 120);

  // seeded random so the line looks the same on every visit
  let s = 20200;
  const rnd = () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

  // the duct: galvanized pipe seen from the inside, with ribs
  const pipe = new THREE.Mesh(
    new THREE.CylinderGeometry(RADIUS, RADIUS, LEN, phone ? 32 : 56, 1, true),
    new THREE.MeshStandardMaterial({ color: 0x5d636b, metalness: 0.8, roughness: 0.5, side: THREE.BackSide })
  );
  pipe.rotation.x = Math.PI / 2; pipe.position.z = -LEN / 2 + 2;
  scene.add(pipe);
  const ribGeo = new THREE.TorusGeometry(RADIUS - 0.012, 0.022, 6, phone ? 32 : 56);
  const ribs = new THREE.InstancedMesh(ribGeo, new THREE.MeshStandardMaterial({ color: 0xaab0b8, metalness: 0.9, roughness: 0.3 }), counts.ribs);
  const m4 = new THREE.Matrix4();
  for (let i = 0; i < counts.ribs; i++) { m4.makeTranslation(0, 0, 2 - (i + 0.5) * (LEN / counts.ribs)); ribs.setMatrixAt(i, m4); }
  scene.add(ribs);

  // lint: soft clumps on the wall, thicker in the middle of the run where the line is nearly closed
  const lintGeo = new THREE.IcosahedronGeometry(1, 1);
  const lintMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0 });
  const lint = new THREE.InstancedMesh(lintGeo, lintMat, counts.lint);
  const lintData = [];
  const col = new THREE.Color();
  for (let i = 0; i < counts.lint; i++) {
    const z = -4 - Math.pow(rnd(), 0.8) * (LEN - 12);
    const clog = Math.exp(-Math.pow((z + LEN * 0.42) / 7, 2)); // the choke point
    const size = 0.03 + rnd() * 0.07 + clog * rnd() * 0.2;
    const thick = size * (0.5 + rnd() * 0.5) + clog * rnd() * rnd() * 0.55; // how far the mound stands off the wall
    const ang = rnd() * Math.PI * 2;
    const r = RADIUS - thick * 0.55;
    lintData.push({ x: Math.cos(ang) * r, y: Math.sin(ang) * r, z, ang, thick, wide: size * (1.1 + rnd() * 1.3), long: size * (1.3 + rnd() * 1.7), spin: (rnd() - 0.5) * 5 });
    const g = 0.2 + rnd() * 0.24;
    col.setRGB(g, g * 0.97, g * 0.93);
    lint.setColorAt(i, col);
  }
  lint.instanceColor.needsUpdate = true;
  scene.add(lint);

  // the rotary brush on its rod
  const brush = new THREE.Group();
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.42, 16), new THREE.MeshStandardMaterial({ color: 0x20242a, metalness: 0.6, roughness: 0.5 }));
  hub.rotation.x = Math.PI / 2; brush.add(hub);
  const bristleGeo = new THREE.CylinderGeometry(0.008, 0.008, RADIUS * 0.94, 4);
  bristleGeo.translate(0, RADIUS * 0.47, 0);
  const bristleCount = phone ? 90 : 200;
  const bristles = new THREE.InstancedMesh(bristleGeo, new THREE.MeshStandardMaterial({ color: 0xff6a2b, roughness: 0.6, emissive: 0x7a2408, emissiveIntensity: 0.7 }), bristleCount);
  const e = new THREE.Euler(), qn = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < bristleCount; i++) {
    e.set((rnd() - 0.5) * 0.5, 0, rnd() * Math.PI * 2, 'ZXY'); qn.setFromEuler(e);
    v.set(0, 0, (rnd() - 0.5) * 0.36); m4.compose(v, qn, sc); bristles.setMatrixAt(i, m4);
  }
  brush.add(bristles);
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, LEN, 8), new THREE.MeshStandardMaterial({ color: 0xd8dde2, metalness: 0.7, roughness: 0.35 }));
  rod.rotation.x = Math.PI / 2; rod.position.z = LEN / 2; brush.add(rod);
  scene.add(brush);

  // moving air: short streaks that only show once the line is open
  const streakPos = new Float32Array(counts.streaks * 6);
  const streakData = [];
  for (let i = 0; i < counts.streaks; i++) {
    const ang = rnd() * 6.28, r = 0.15 + rnd() * 0.72;
    streakData.push({ x: Math.cos(ang) * r, y: Math.sin(ang) * r, z: -rnd() * LEN, len: 0.5 + rnd() * 1.6, v: 6 + rnd() * 10 });
  }
  const streakGeo = new THREE.BufferGeometry();
  streakGeo.setAttribute('position', new THREE.BufferAttribute(streakPos, 3));
  const streakMat = new THREE.LineBasicMaterial({ color: 0x9fe2ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
  const streaks = new THREE.LineSegments(streakGeo, streakMat);
  streaks.frustumCulled = false;
  scene.add(streaks);

  // daylight at the far end: the exterior vent
  const exit = new THREE.Mesh(new THREE.CircleGeometry(RADIUS * 0.98, 40), new THREE.MeshBasicMaterial({ color: 0xcfefff, fog: false, transparent: true, opacity: 0 }));
  exit.position.z = 2 - LEN + 0.05; scene.add(exit);

  const headLamp = new THREE.PointLight(0xffd2ae, 4.5, 14, 1.5); scene.add(headLamp);
  const brushLamp = new THREE.PointLight(0xff5b1f, 0, 7, 2); scene.add(brushLamp);
  const exitLamp = new THREE.PointLight(0xaee6ff, 0, 60, 1.2); exitLamp.position.z = 4 - LEN; scene.add(exitLamp);
  scene.add(new THREE.AmbientLight(0x39404c, 0.5));

  const startZ = 0.6, endZ = -(LEN - 14);
  let dirty = true, time = 0, lastP = -1;

  function place(dt) {
    const p = state.p;
    const camZ = startZ + (endZ - startZ) * smooth(0, 1, p);
    const b = brushAt(p);
    const brushZ = camZ - 3.4 - b * 5.5 + (1 - smooth(0.12, 0.26, p)) * 9; // the brush enters from behind the camera
    const flow = clean(p);

    camera.position.set(Math.sin(time * 0.35) * 0.04, 0.34 + Math.cos(time * 0.28) * 0.03, camZ);
    camera.lookAt(0, 0.02, camZ - 7);
    camera.rotateZ(Math.sin(p * 5) * 0.06 + Math.sin(time * 0.2) * 0.012);
    headLamp.position.set(0, 0.3, camZ - 0.8);
    headLamp.intensity = 4.5 - flow * 1.5;
    headLamp.color.copy(lampHot).lerp(lampCool, flow);

    brush.position.set(0, 0, brushZ);
    brush.rotation.z = time * 9 + p * 60;
    brush.visible = p > 0.1 && p < 0.93;
    brushLamp.position.set(0, 0, brushZ + 0.5);
    brushLamp.intensity = brush.visible ? 4 : 0;

    scene.fog.color.copy(fogHot).lerp(fogCool, flow);
    scene.background.copy(scene.fog.color);
    scene.fog.density = 0.085 - flow * 0.045;
    exit.material.opacity = flow * 0.9;
    exitLamp.intensity = flow * 9;
    streakMat.opacity = flow * 0.75;

    // lint ahead of the brush stays; lint the brush has reached is swept off the wall
    if (p !== lastP) {
      for (let i = 0; i < counts.lint; i++) {
        const d = lintData[i];
        const passed = smooth(-0.2, 1.4, d.z - brushZ); // 0 = untouched, 1 = gone
        const k = 1 - passed;
        v.set(d.x * (1 - passed * 0.5), d.y * (1 - passed * 0.5) - passed * 0.3, d.z);
        e.set(0, 0, d.ang + passed * d.spin, 'ZXY'); qn.setFromEuler(e);
        sc.set(k * d.thick, k * d.wide, k * d.long);
        m4.compose(v, qn, sc); lint.setMatrixAt(i, m4);
      }
      lint.instanceMatrix.needsUpdate = true;
      lastP = p;
    }

    if (flow > 0.01) {
      for (let i = 0; i < counts.streaks; i++) {
        const d = streakData[i];
        d.z -= d.v * dt * (0.3 + flow);
        if (d.z < camZ - 26) d.z = camZ + 2;
        if (d.z > camZ + 2) d.z = camZ - 26 * rnd();
        const o = i * 6;
        streakPos[o] = d.x; streakPos[o + 1] = d.y; streakPos[o + 2] = d.z;
        streakPos[o + 3] = d.x; streakPos[o + 4] = d.y; streakPos[o + 5] = d.z - d.len * (0.4 + flow);
      }
      streakGeo.attributes.position.needsUpdate = true;
    }
  }

  function resize() {
    const w = canvas.clientWidth || canvas.parentElement.clientWidth, h = canvas.clientHeight || canvas.parentElement.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = w / h < 0.8 ? 86 : 72;
    camera.updateProjectionMatrix();
    dirty = true;
  }

  function render(force) {
    if (force) { resize(); lastP = -1; }
    place(0);
    renderer.render(scene, camera);
  }

  // the loop runs only while the stage is on screen, and never under reduced motion
  let visible = false, raf = 0, prev = 0;
  function tick(now) {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(0.05, (now - prev) / 1000 || 0); prev = now;
    time += dt;
    place(dt);
    renderer.render(scene, camera);
  }
  function update() {
    const should = visible && !opts.reduce() && !document.hidden;
    if (should && !raf) { prev = performance.now(); raf = requestAnimationFrame(tick); }
    if (!should && raf) { cancelAnimationFrame(raf); raf = 0; }
  }
  new IntersectionObserver((en) => { visible = en[0].isIntersecting; update(); if (visible && opts.reduce()) render(true); }).observe(canvas);
  document.addEventListener('visibilitychange', update);
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { resize(); if (!raf) render(false); }, 120); });
  resize();

  return { render, resize, invalidate: () => { dirty = true; }, looping: () => !!raf, counts };
}
