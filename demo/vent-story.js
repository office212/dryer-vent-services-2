/*
 * "How a cleaning works": a pinned, scroll-driven 3D scene.
 * Three.js draws a cut-away vent line. GSAP ScrollTrigger scrubs one timeline:
 * clogged line -> rotary brush passes through -> clear line, air moving freely.
 *
 *  - Desktop: the section pins and the three steps advance with scroll.
 *  - Phones: shorter pin, fewer lint pieces and air streaks, lower pixel ratio.
 *  - "Reduce motion": nothing pins or moves. All three steps are shown and the
 *    scene is one still frame of the finished, clear line.
 *  - No WebGL: the steps stay as a plain list.
 * Three.js is only fetched when the section comes near the screen.
 */
const section = document.getElementById('how-it-works');
const canvas = document.getElementById('vent-scene');
const gsap = window.gsap;
const ScrollTrigger = window.ScrollTrigger;

if (section && canvas) init();

function init() {
  const steps = Array.from(section.querySelectorAll('.demo-step'));
  const bar = section.querySelector('.demo-progress span');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const phone = window.matchMedia('(max-width: 767px)');

  // one object holds the whole story; the timeline only moves these numbers
  const state = { brush: 0, air: 0.12, cam: 0, progress: 0 };
  let scene3d = null;
  let activeStep = -1;

  function setStep(i) {
    if (i === activeStep) return;
    activeStep = i;
    steps.forEach((el, n) => el.classList.toggle('is-active', n === i));
  }

  function onStory() {
    const p = state.progress;
    setStep(p < 0.3 ? 0 : p < 0.74 ? 1 : 2);
    if (bar) bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    if (scene3d) scene3d.invalidate();
  }

  // the site header is sticky, so the pinned stage starts under it
  const header = document.querySelector('.site-header');
  function headerHeight() {
    const h = header && getComputedStyle(header).position === 'sticky' ? header.offsetHeight : 0;
    section.style.setProperty('--demo-header', h + 'px');
    return h;
  }
  headerHeight();

  /* ---------- scroll choreography ---------- */
  let mm = null;
  function buildMotion() {
    if (mm) mm.revert();
    if (!gsap || !ScrollTrigger) return staticMode();
    gsap.registerPlugin(ScrollTrigger);
    mm = gsap.matchMedia();

    mm.add({
      any: 'all',   // so this runs on every screen, not only when a condition below matches
      reduce: '(prefers-reduced-motion: reduce)',
      phone: '(max-width: 767px)'
    }, (ctx) => {
      if (ctx.conditions.reduce) { staticMode(); return; }
      const isPhone = ctx.conditions.phone;
      section.classList.remove('is-static');
      section.classList.add('is-story');
      state.brush = 0; state.air = 0.12; state.cam = 0; state.progress = 0;
      activeStep = -1;

      const tl = gsap.timeline({
        defaults: { ease: 'none' },
        scrollTrigger: {
          trigger: section,
          start: () => 'top top+=' + headerHeight(),   // pin below the sticky header
          end: isPhone ? '+=140%' : '+=220%',
          pin: section.querySelector('.demo-story-stage'),
          scrub: isPhone ? true : 0.6,
          anticipatePin: 1,
          invalidateOnRefresh: true
        },
        onUpdate: onStory
      });
      tl.addLabel('assess', 0)
        .to(state, { cam: 0.35, duration: 0.3 }, 'assess')
        .addLabel('brush', 0.3)
        .to(state, { brush: 1, duration: 0.44, ease: 'power1.inOut' }, 'brush')
        .to(state, { air: 0.5, duration: 0.44 }, 'brush')
        .addLabel('verify', 0.74)
        .to(state, { air: 1, cam: 1, duration: 0.26, ease: 'power1.out' }, 'verify')
        .to(state, { progress: 1, duration: 1 }, 0);

      onStory();
      return () => { section.classList.remove('is-story'); };
    });
  }

  // Reduced motion, or no GSAP: straight to the result, nothing moves.
  function staticMode() {
    section.classList.remove('is-story');
    section.classList.add('is-static');
    state.brush = 1; state.air = 1; state.cam = 1; state.progress = 1;
    steps.forEach((el) => el.classList.add('is-active'));
    activeStep = -1;
    if (scene3d) scene3d.invalidate();
  }

  buildMotion();
  window.addEventListener('load', () => { if (ScrollTrigger) ScrollTrigger.refresh(); });

  /* ---------- load the 3D scene only when it is needed ---------- */
  let asked = false;
  function loadScene() {
    if (asked) return;
    asked = true;
    import('./vendor/three.module.min.js').then((THREE) => {
      try {
        scene3d = createScene(THREE, canvas, state, { reduce, phone });
        section.classList.add('has-3d');
        scene3d.setVisible(true);
        scene3d.invalidate();
      } catch (err) {
        section.classList.add('no-3d');
      }
    }).catch(() => section.classList.add('no-3d'));
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries, io) => {
      if (entries[0].isIntersecting) { loadScene(); io.disconnect(); }
    }, { rootMargin: '800px 0px' }).observe(section);
    new IntersectionObserver((entries) => {
      if (scene3d) scene3d.setVisible(entries[0].isIntersecting);
    }).observe(section);
  } else {
    loadScene();
  }

  window.__ventStory = { state, scene: () => scene3d };
}

/* =====================================================================
   The scene
   ===================================================================== */
function createScene(THREE, canvas, state, media) {
  const isPhone = media.phone.matches;
  const LINT = isPhone ? 110 : 320;       // lint pieces
  const STREAKS = isPhone ? 70 : 220;     // air streaks
  const HALF = 3.4;                       // half the duct length
  const RADIUS = 1;

  const renderer = new THREE.WebGLRenderer({
    canvas, alpha: true, antialias: !isPhone, powerPreference: 'low-power'
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, isPhone ? 1.5 : 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 80);

  scene.add(new THREE.HemisphereLight(0xdfe8f5, 0x0a1220, 1.15));
  const key = new THREE.DirectionalLight(0xffffff, 2.1);
  key.position.set(3, 5, 6);
  scene.add(key);
  const warm = new THREE.PointLight(0xff9a4d, 0, 9, 1.6);   // lights the far end once air moves
  warm.position.set(HALF - 0.4, 0, 0);
  scene.add(warm);

  const duct = new THREE.Group();
  scene.add(duct);

  // cut-away pipe: about two thirds of a cylinder, open toward the viewer
  const shellGeo = new THREE.CylinderGeometry(RADIUS, RADIUS, HALF * 2, isPhone ? 40 : 72, 1, true, Math.PI * 0.62, Math.PI * 1.36);
  shellGeo.rotateZ(Math.PI / 2);
  const shell = new THREE.Mesh(shellGeo, new THREE.MeshStandardMaterial({
    color: 0xaab4c2, metalness: 0.85, roughness: 0.38, side: THREE.DoubleSide
  }));
  duct.add(shell);

  // seams, like the ribs of a rigid metal line
  const ribMat = new THREE.MeshStandardMaterial({ color: 0x7d8897, metalness: 0.9, roughness: 0.3 });
  const ribGeo = new THREE.TorusGeometry(RADIUS + 0.012, 0.022, 8, isPhone ? 40 : 72, Math.PI * 1.36);
  for (let i = -3; i <= 3; i++) {
    const rib = new THREE.Mesh(ribGeo, ribMat);
    rib.rotation.y = Math.PI / 2;
    rib.rotation.x = Math.PI * 0.62 - Math.PI / 2;
    rib.position.x = i * (HALF * 2 / 7);
    duct.add(rib);
  }

  /* ----- lint: densest in the middle of the line, clinging to the wall ----- */
  let seed = 7411;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

  const lintGeo = new THREE.IcosahedronGeometry(1, 0);
  const lintMat = new THREE.MeshStandardMaterial({ color: 0x9a948c, roughness: 1, metalness: 0, flatShading: true });
  const lint = new THREE.InstancedMesh(lintGeo, lintMat, LINT);
  const lintData = [];
  const tint = new THREE.Color();
  for (let i = 0; i < LINT; i++) {
    // two random numbers averaged: clusters toward the centre of the run
    const along = ((rnd() + rnd()) / 2 - 0.5) * 2;             // -1..1
    const x = along * (HALF - 0.5);
    const clog = 1 - Math.abs(along);                           // 1 at the worst of it
    const depth = rnd() * (0.25 + clog * 0.75);                 // how far it reaches into the pipe
    const ang = Math.PI * 0.62 + rnd() * Math.PI * 1.36 + Math.PI / 2;
    const rad = RADIUS * (1 - depth * 0.92) - 0.04;
    lintData.push({
      x, y: Math.cos(ang) * rad, z: Math.sin(ang) * rad,
      s: 0.07 + rnd() * 0.13 + clog * 0.07,
      rx: rnd() * 6.28, ry: rnd() * 6.28,
      spin: (rnd() - 0.5) * 4
    });
    tint.setHSL(0.09, 0.07, 0.5 + rnd() * 0.22);
    lint.setColorAt(i, tint);
  }
  lint.instanceColor.needsUpdate = true;
  duct.add(lint);

  /* ----- rotary brush on a rod ----- */
  const brush = new THREE.Group();
  const hub = new THREE.Mesh(
    new THREE.CylinderGeometry(0.13, 0.13, 0.62, 16),
    new THREE.MeshStandardMaterial({ color: 0x1b365d, roughness: 0.5, metalness: 0.3 })
  );
  hub.rotation.z = Math.PI / 2;
  brush.add(hub);
  const BR = isPhone ? 60 : 130;
  const bristles = new THREE.InstancedMesh(
    new THREE.CylinderGeometry(0.012, 0.012, RADIUS * 0.86, 4),
    new THREE.MeshStandardMaterial({ color: 0xe0762a, roughness: 0.6 }),
    BR
  );
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), pos = new THREE.Vector3(), scl = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < BR; i++) {
    const a = (i / BR) * Math.PI * 2 * 5;                       // five turns of a spiral
    const bx = (i / BR - 0.5) * 0.56;
    e.set(a, 0, 0);
    q.setFromEuler(e);
    pos.set(0, RADIUS * 0.43, 0).applyQuaternion(q);
    pos.x = bx;
    m4.compose(pos, q, scl);
    bristles.setMatrixAt(i, m4);
  }
  brush.add(bristles);
  const rod = new THREE.Mesh(
    new THREE.CylinderGeometry(0.035, 0.035, HALF * 2.4, 8),
    new THREE.MeshStandardMaterial({ color: 0x3a4658, roughness: 0.6, metalness: 0.4 })
  );
  rod.rotation.z = Math.PI / 2;
  rod.position.x = -HALF * 1.2 - 0.3;
  brush.add(rod);
  duct.add(brush);

  /* ----- air: short streaks that travel the line ----- */
  const streakPos = new Float32Array(STREAKS * 6);
  const streakData = [];
  for (let i = 0; i < STREAKS; i++) {
    const a = rnd() * 6.28, r = Math.sqrt(rnd()) * RADIUS * 0.78;
    streakData.push({ x: (rnd() * 2 - 1) * HALF, y: Math.cos(a) * r, z: Math.sin(a) * r, v: 0.6 + rnd() * 0.8 });
  }
  const streakGeo = new THREE.BufferGeometry();
  streakGeo.setAttribute('position', new THREE.BufferAttribute(streakPos, 3));
  const streakMat = new THREE.LineBasicMaterial({ color: 0xffb37a, transparent: true, opacity: 0.2, depthWrite: false });
  const streaks = new THREE.LineSegments(streakGeo, streakMat);
  duct.add(streaks);

  /* ----- per-frame updates ----- */
  const dummy = new THREE.Object3D();
  const BRUSH_FROM = -HALF - 0.9, BRUSH_TO = HALF + 1.6;

  function applyState() {
    const bx = BRUSH_FROM + (BRUSH_TO - BRUSH_FROM) * state.brush;
    brush.position.x = bx;
    brush.rotation.x = state.brush * 46;

    for (let i = 0; i < LINT; i++) {
      const d = lintData[i];
      // a piece comes loose as the brush reaches it, then is drawn away
      let gone = (bx - d.x + 0.15) / 0.9;
      gone = gone < 0 ? 0 : gone > 1 ? 1 : gone;
      const k = gone * gone;
      dummy.position.set(d.x + k * 0.9, d.y * (1 - k * 0.7), d.z * (1 - k * 0.7));
      dummy.rotation.set(d.rx + gone * d.spin, d.ry + gone * d.spin, 0);
      dummy.scale.setScalar(d.s * (1 - gone));
      dummy.updateMatrix();
      lint.setMatrixAt(i, dummy.matrix);
    }
    lint.instanceMatrix.needsUpdate = true;

    streakMat.opacity = 0.14 + state.air * 0.6;
    warm.intensity = state.air * 9;

    // camera: side-on three-quarter view to start, swinging round to look down a clear line.
    // Distance is worked out from the canvas shape so the whole line always fits.
    const c = state.cam;
    const theta = (52 - c * 30) * Math.PI / 180;            // angle between view and the line
    const need = HALF * 2 * Math.sin(theta) + 3.4 + c * 1.2;          // width that has to fit
    const byWidth = need / (2 * Math.tan(camera.fov * Math.PI / 360) * Math.min(camera.aspect, 1.9));
    const byHeight = HALF * Math.cos(theta) + 5.6;          // keeps the near mouth inside a short canvas
    const dist = Math.max(byWidth, byHeight);
    camera.position.set(-Math.cos(theta) * dist + 0.5, 1.9 - c * 1.1, Math.sin(theta) * dist);
    camera.lookAt(0.5, -0.05, 0);
    duct.rotation.x = 0.12 - c * 0.1;
  }

  function moveAir(dt) {
    const speed = state.air * 5.2;
    const len = 0.1 + state.air * 0.55;
    for (let i = 0; i < STREAKS; i++) {
      const d = streakData[i];
      d.x += d.v * speed * dt;
      if (d.x > HALF) d.x = -HALF;
      const o = i * 6;
      streakPos[o] = d.x; streakPos[o + 1] = d.y; streakPos[o + 2] = d.z;
      streakPos[o + 3] = Math.max(d.x - len * d.v, -HALF); streakPos[o + 4] = d.y; streakPos[o + 5] = d.z;
    }
    streakGeo.attributes.position.needsUpdate = true;
  }

  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    const pr = renderer.getPixelRatio();
    if (canvas.width !== Math.round(w * pr) || canvas.height !== Math.round(h * pr)) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
  }

  let visible = false, raf = 0, last = 0, dirty = true;

  function render(now) {
    raf = 0;
    const dt = Math.min((now - last) / 1000, 0.05) || 0.016;
    last = now;
    resize();
    applyState();
    const still = media.reduce.matches;
    moveAir(still ? 0 : dt);
    renderer.render(scene, camera);
    dirty = false;
    // keep looping only while the air has somewhere to go and someone can see it
    if (visible && !still && !document.hidden) raf = requestAnimationFrame(render);
  }
  function invalidate() {
    dirty = true;
    if (!raf && visible) { last = performance.now(); raf = requestAnimationFrame(render); }
  }
  function setVisible(v) {
    visible = v;
    if (v) invalidate();
    else if (raf) { cancelAnimationFrame(raf); raf = 0; }
  }

  window.addEventListener('resize', invalidate);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) invalidate(); });
  const onReduce = () => invalidate();
  if (media.reduce.addEventListener) media.reduce.addEventListener('change', onReduce);

  // seed the streak buffer so a still frame shows air in the line too
  moveAir(0);

  return {
    invalidate, setVisible,
    looping: () => raf !== 0,
    counts: { lint: LINT, streaks: STREAKS },
    dispose() {
      if (raf) cancelAnimationFrame(raf);
      window.removeEventListener('resize', invalidate);
      scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
      renderer.dispose();
    }
  };
}
