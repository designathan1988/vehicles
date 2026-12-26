import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { GroundedSkybox } from 'three/addons/objects/GroundedSkybox.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { openMaterials, world } from './materials.js';
import { Vehicle, fleetMaterial, dressMeshes } from './vehicle.js';
import { words } from './words.js';
import { rails, sea } from './setting.js';

const $ = id => document.getElementById(id);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const state = Object.assign({ id: 'caure_lume', lang: 'pt', tab: 'fleet', place: 'street', view: 'front34', seat: null, zebra: false, open: {}, lamps: { drl: true, panel: true }, paint: 0, custom: null, finish: 'metallic', rim: 0, cabin: 0, plate: 'CLM4E27', dirt: 0, rain: 0, who: {}, speed: 0, steer: 0, bounce: 0, wipers: false, level: 'close', crowd: false }, window.claude?.hot?.data?.state);
window.claude?.hot?.snapshot?.(() => ({ state }));
const T = k => words[state.lang][k] ?? k;

let base = 'vehicles/', people = 'people/';
try { if (!(await fetch(base + 'vehicles.json')).ok) throw 0; } catch { base = '../../vehicles/'; }

// ------------------------------------------------------------ stage
const stage = $('stage');
const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
stage.append(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, .04, 400);
const orbit = new OrbitControls(camera, renderer.domElement);
orbit.enableDamping = true; orbit.dampingFactor = .08; orbit.maxPolarAngle = 1.56; orbit.minDistance = .5; orbit.maxDistance = 60;
const target = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, target);
const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .22, .55, 1.6);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(bloom);
composer.addPass(new OutputPass());
function fit() {
  const w = stage.clientWidth, h = stage.clientHeight, r = Math.min(devicePixelRatio, 2);
  renderer.setPixelRatio(r); renderer.setSize(w, h, false); composer.setPixelRatio(r); composer.setSize(w, h);
  camera.aspect = w / h; camera.updateProjectionMatrix();
}
const watch = new ResizeObserver(fit); watch.observe(stage);

// ------------------------------------------------------------ loading, with real progress
const manager = new THREE.LoadingManager();
const got = {}, sum = () => { const a = Object.values(got); const t = a.reduce((x, y) => x + y[1], 0); return t ? a.reduce((x, y) => x + y[0], 0) / t : 0; };
async function bytes(url, size) {
  got[url] = [0, size];
  const r = await fetch(url);
  if (!r.ok) throw new Error(url);
  const reader = r.body.getReader(), parts = [];
  let n = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); n += value.length; got[url] = [n, Math.max(size, n)];
    $('percent').textContent = Math.round(sum() * 100) + '%';
  }
  got[url][1] = n;
  return new Blob(parts).arrayBuffer();
}
const gltf = new GLTFLoader(manager);
const load = async (url, size) => gltf.parseAsync(await bytes(url, size), '');

const skies = {}, pmrem = new THREE.PMREMGenerator(renderer);
async function sky(name) {
  if (!skies[name]) {
    const t = await new HDRLoader().loadAsync('sky/' + name + (name.startsWith('wide') ? '_2k.hdr' : '_1k.hdr'));
    t.mapping = THREE.EquirectangularReflectionMapping;
    // the sun is where the picture is brightest
    const d = t.image.data, W = t.image.width, H = t.image.height;
    let top = -1, at = 0;
    for (let i = 0; i < W * H / 2; i++) { const q = d[i * 4] + d[i * 4 + 1] + d[i * 4 + 2]; if (q > top) { top = q; at = i; } }
    const y = Math.floor(at / W), lon = ((at % W + .5) / W - .5) * Math.PI * 2, lat = Math.PI / 2 - (y + .5) / H * Math.PI;
    skies[name] = { t, env: pmrem.fromEquirectangular(t).texture, sun: new THREE.Vector3(Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)) };
  }
  return skies[name];
}
const PLACES = {
  street: { sky: 'wide_street_01', env: 1.15, turn: 2.75, exposure: 1.0, ground: 'sky', sun: 2.6, head: '#fff' },
  studio: { sky: 'studio_small_09', env: 1.25, turn: .6, exposure: .95, ground: '#b9bbb7', head: '#15171a' },
  dusk: { sky: 'qwantani_dusk_2', env: 1.7, turn: 1.4, exposure: 1.35, ground: 'sky', head: '#fff' },
  night: { sky: 'qwantani_dusk_2', env: .16, turn: 1.4, exposure: 1.35, ground: 'dark', head: '#fff' }
};
const sun = new THREE.DirectionalLight('#fff1dc', 0);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 3; sun.shadow.bias = -.0004; sun.shadow.normalBias = .012;
Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 30 });
scene.add(sun, sun.target);
const veil = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .55, color: '#0a0d12' }));
veil.receiveShadow = true; veil.position.y = .001; veil.renderOrder = 1; scene.add(veil);
const floor = new THREE.Mesh(new THREE.CircleGeometry(90, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ roughness: .82, color: '#b9bbb7' }));
floor.position.y = -.004; scene.add(floor);
let dome = null, under = null;
// Rails for what runs on rails, water for what floats, an open sky for what floats or flies.
const medium = () => { const g = info ? group(info.base) : 'cars'; return g === 'rail' || g === 'water' || g === 'air' ? g : 'road'; };
async function setPlace(name) {
  const on = medium(), open = on === 'water' || on === 'air';
  const p = name === 'street' && open ? { ...PLACES.street, sky: 'kloppenheim_06_puresky', env: 1.0, open, head: '#15171a' } : { ...PLACES[name] }, s = await sky(p.sky);
  state.place = name;
  // the sun is turned to light the side that is seen first
  if (p.sun && !state.crowd) p.turn = (dim.L > 7 ? .75 : .55) - Math.atan2(s.sun.x, s.sun.z);
  if (under) { scene.remove(under); under.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.normalMap?.dispose(); o.material.dispose(); } }); under = null; }
  const flush = info?.base === 'tram', low = on === 'rail' && !flush ? -.19 : 0;
  if (on === 'water') under = sea(Math.max(400, dim.R * 14));
  if (on === 'rail') under = rails(info.rail?.gauge_m || 1.435, Math.max(80, dim.L * 5), flush);
  if (under) scene.add(under);
  scene.environment = s.env; scene.environmentIntensity = p.env; scene.environmentRotation.y = scene.backgroundRotation.y = p.turn;
  renderer.toneMappingExposure = p.exposure;
  sun.intensity = p.sun || 0; sun.visible = !!p.sun; veil.visible = !!p.sun && on !== 'water'; veil.position.y = low + .001; veil.scale.setScalar(Math.max(1, dim.R / 12)); floor.position.y = low - .004;
  if (shadowPlane) { shadowPlane.position.y = low + .002; shadowPlane.visible = on !== 'water' && !state.crowd; }
  sun.position.copy(s.sun).applyAxisAngle(new THREE.Vector3(0, 1, 0), p.turn).multiplyScalar(14);
  const span = state.crowd ? 34 : Math.max(4, dim.R * 1.25), big = dim.R > 14; Object.assign(sun.shadow.camera, { left: -span, right: span, top: span, bottom: -span, far: Math.max(state.crowd ? 80 : 30, dim.R * 5) }); sun.shadow.camera.updateProjectionMatrix();
  if (state.crowd) sun.position.multiplyScalar(3); else if (dim.R > 4) sun.position.setLength(dim.R * 2.6);
  document.querySelector('header').style.color = p.head;
  if (dome) { scene.remove(dome); dome.geometry.dispose(); dome = null; }
  const night = name === 'night';
  mats.night = night ? 1 : 0;
  if (p.ground === 'sky' && !state.crowd && !big && !open) { dome = new GroundedSkybox(s.t, 2.2, 60, 96); dome.position.y = low + 2.19; dome.rotation.y = p.turn; scene.add(dome); }
  floor.visible = !dome && on !== 'water';
  floor.material.color.set(night ? '#3a3b3d' : p.open ? '#a39c90' : p.ground === 'sky' ? '#2b2c2e' : p.ground);
  const far_ = new THREE.Color(night ? '#070a10' : name === 'dusk' ? '#75656a' : p.open ? '#b4c0cc' : p.ground === 'sky' ? '#a9b2b8' : '#c3c5c1');
  scene.background = p.ground === 'sky' && !state.crowd ? s.t : far_;
  floor.scale.setScalar(Math.max(1, dim.R / 12));
  const far = Math.max(1, dim.R / 8);
  scene.fog = night || state.crowd || big || open ? new THREE.Fog(far_, 25 * far, 85 * far) : name === 'studio' ? new THREE.Fog(far_, 14 * far, 42 * far) : null;
  bloom.strength = night ? .34 : name === 'dusk' ? .20 : .06; bloom.threshold = night ? 1.1 : 4;
  document.documentElement.toggleAttribute('data-night', night);
  beams.forEach(b => b.intensity = 0);
}

// ------------------------------------------------------------ vehicle
let mats, car, book, info, shadowPlane, all_ = [];
const levels = {}, riders = {}, playing = [];
const dim = { L: 4, W: 1.7, H: 1.5, R: 2.3, mid: new THREE.Vector3(0, .7, 0) };  // of the vehicle on stage
const fleet = fleetMaterial();
const beams = [0, 1].map(() => { const l = new THREE.SpotLight('#fff3e0', 0, 45, .52, .75, 1.6); scene.add(l, l.target); return l; });
const glow = [new THREE.PointLight('#ff1408', 0, 5, 2), new THREE.PointLight('#ffe2b8', 0, 2.2, 2)];
glow.forEach(g => scene.add(g));

async function boot() {
  $('wait').firstElementChild.textContent = T('loading');
  book = await (await fetch(base + 'vehicles.json')).json();
  all_ = [...book.vehicles, ...(book.transport || [])];
  [mats] = await Promise.all([openMaterials(base), sky(PLACES[state.place].sky)]);
  await openVehicle(all_.some(q => q.id === state.id) ? state.id : all_[0].id, true);
  $('wait').hidden = true;
  renderer.setAnimationLoop(tick);
  for (const [seat, who] of Object.entries(state.who)) if (who && levels.close.nodes['seat_' + seat]) seatPerson(seat, who);
}

// Puts another vehicle on the stage. Everything that depends on its size is set here.
async function openVehicle(id, first) {
  $('wait').hidden = false; $('percent').textContent = '0%';
  for (const k of Object.keys(got)) delete got[k];
  const next = all_.find(q => q.id === id), loaded = new Vehicle(await load(`${base}models/${id}/close.glb`, 5e6), next, mats);
  if (state.crowd) await setCrowd(false);
  for (const seat of Object.keys(riders)) dropPerson(seat);
  if (car) { scene.remove(car.root); for (const k of Object.keys(levels)) { if (k === 'close' || k === 'near') levels[k].root.traverse(o => o.isMesh && o.geometry.dispose()); delete levels[k]; } }
  if (!first) Object.assign(state, { open: {}, who: {}, paint: 0, custom: null, rim: 0, cabin: 0, level: 'close', seat: null, view: 'front34', speed: 0, steer: 0 });
  for (const k of Object.keys(goal)) delete goal[k];
  playing.length = 0; boardingClips = null; crowd = null; wipe = 0;
  state.id = id; info = next; car = levels.close = loaded;
  scene.add(car.root);
  const box = new THREE.Box3().setFromObject(car.root), size = box.getSize(new THREE.Vector3());
  const wheel = info.parts.find(p => p.moves === 'wheel'); dim.wheel = wheel ? (car.nodes[wheel.node]?.position.y || 0) - box.min.y : 0;
  Object.assign(dim, { L: size.z, W: size.x, H: size.y, R: size.length() / 2, low: box.min.y }); box.getCenter(dim.mid);
  makeViews();
  orbit.maxDistance = Math.max(60, dim.R * 7); camera.far = Math.max(400, dim.R * 24); camera.updateProjectionMatrix();
  if (shadowPlane) { scene.remove(shadowPlane); shadowPlane.geometry.dispose(); shadowPlane.material.dispose(); shadowPlane = null; }
  const st = await new THREE.TextureLoader().loadAsync(`shadow_${id}.png`).catch(() => null);
  if (st) {
    shadowPlane = new THREE.Mesh(new THREE.PlaneGeometry(...(info.shadow || [5.2, 7])).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: st, transparent: true, depthWrite: false, opacity: .96 }));
    st.flipY = true; shadowPlane.scale.z = -1; shadowPlane.material.side = THREE.DoubleSide; shadowPlane.position.y = .002; shadowPlane.renderOrder = 1;
    scene.add(shadowPlane);
  }
  await setPlace(state.place);
  applyLook();
  for (const [n, q] of Object.entries(state.open)) car.open(n, q);
  $('name').textContent = `${info.brand || ''} ${info.name}`.trim();
  draw(); goto(VIEWS[state.view] ? state.view : 'front34', true);
  $('wait').hidden = true;
}

function facts() { $('facts').textContent = `${T('hint')}`; }

async function setLevel(name) {
  if (!levels[name]) {
    const g = await gltf.loadAsync(`${base}models/${info.id}/${name}.glb`);
    if (name === 'near') levels.near = new Vehicle(g, info, mats);
    else {
      let n = 0;
      g.scene.traverse(o => { if (o.isMesh) { o.material = fleet; o.castShadow = true; n += o.geometry.index.count / 3; } });
      levels[name] = { root: g.scene, triangles: n, draws: 1, open() {}, pose() {} };
    }
  }
  scene.remove(car.root);
  car = levels[name]; state.level = name;
  scene.add(car.root);
  for (const [n, v] of Object.entries(state.open)) car.open(n, v);
}

function applyLook() {
  const p = info.paints?.[state.paint] || { color: [.6, .6, .6], flake: 0 }, c = state.custom || p.color;
  mats.paint(c, state.finish, state.custom ? .5 : p.flake);
  const col = Array.isArray(c) ? new THREE.Color().setRGB(...c, THREE.LinearSRGBColorSpace) : new THREE.Color(c);
  fleet.userData.uPaint.value.copy(col);
  if (info.rims?.length) mats.rim(info.rims[state.rim].color);
  if (info.interiors?.length) mats.interior(info.interiors[state.cabin]);
  mats.plate(state.plate);
  world.uDirt.value = state.dirt; world.uWet.value = state.rain; world.uZebra.value = state.zebra ? 1 : 0;
}

// ------------------------------------------------------------ people
const seats = () => Object.keys(levels.close.nodes).filter(n => n.startsWith('seat_')).map(n => n.slice(5)).slice(0, 12);
const clipOf = seat => info.seat_clips?.['seat_' + seat] || info.boarding?.[`enter_${seat}_m`]?.seated || (seat === 'driver' ? 'carDrive' : 'carRide');
const CLOTHES = { driver: '#27405f', front: '#7b2b22', rear_l: '#5d5a4c', rear_c: '#2f5b45', rear_r: '#8a6a24' };
let boardingClips;
async function person(who) {
  const g = await gltf.loadAsync(`${people}${{ m: 'man', f: 'woman', c: 'child' }[who]}.glb`);
  g.scene.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.material = o.material.clone(); o.material.envMapIntensity = .8; o.material.side = THREE.FrontSide; o.castShadow = o.receiveShadow = true; } });
  return g;
}
const seatAt = seat => levels.close.nodes['seat_' + seat];
async function seatPerson(seat, who) {
  dropPerson(seat);
  state.who[seat] = who;
  if (!who) return;
  const g = await person(who);
  if (state.who[seat] !== who) return;
  g.scene.traverse(o => { if (o.isMesh && o.material.name === 'cloth') o.material.color.set(CLOTHES[seat] || '#4a5a6a'); });
  const r = riders[seat] = { root: g.scene, mixer: new THREE.AnimationMixer(g.scene), clips: g.animations, who, seat };
  car.root.add(r.root);
  sit(r);
}
function sit(r) {
  r.mixer.stopAllAction();
  r.root.position.set(0, 0, 0);
  r.mixer.clipAction(r.clips.find(c => c.name === clipOf(r.seat)) || r.clips[0]).reset().play();
  r.mixer.update(0);
  r.root.updateWorldMatrix(true, true);
  const hip = new THREE.Vector3(); r.root.getObjectByName('pelvis').getWorldPosition(hip); car.root.worldToLocal(hip);
  r.root.position.copy(seatAt(r.seat).position).sub(hip);
}
function dropPerson(seat) { const r = riders[seat]; if (r) { r.root.removeFromParent(); delete riders[seat]; } }
async function board(seat, way) {
  if (!state.who[seat] || (seat === 'driver' && state.who[seat] === 'c')) { state.who[seat] = 'm'; draw(); }
  if (!riders[seat]) await seatPerson(seat, state.who[seat]);
  boardingClips ||= (await gltf.loadAsync(`${base}models/${info.id}/boarding.glb`)).animations;
  const r = riders[seat], name = `${way}_${seat}_${r.who}`, clip = boardingClips.find(c => c.name === name), plan = info.boarding?.[name];
  if (!clip || !plan) return;
  if (state.seat) goto('front34');
  const s = !plan.door || plan.door.endsWith('l') ? 1 : -1, z = seat.startsWith('rear') ? -.7 : -.1;
  const e = car.nodes['enter_' + seat]?.position || new THREE.Vector3(s * 1.2, 0, z), k = Math.max(1, dim.H / 1.6);
  fly(new THREE.Vector3(e.x + s * 3.8 * k, 1.75 * k, e.z - 1.9 * k), new THREE.Vector3(e.x - s * .4, .8 * k, e.z + .1));
  r.mixer.stopAllAction(); r.root.position.set(0, 0, 0);
  const a = r.mixer.clipAction(clip).reset(); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.play();
  playing.splice(0, playing.length, { r, plan, way, t: 0 });
}
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };

// ------------------------------------------------------------ camera
let VIEWS = {};
const HATCH = {
  front34: [[4.3, 1.45, 5.6], [0, .62, .1]], rear34: [[4.3, 1.6, -5.6], [0, .66, -.1]], profile: [[8.2, 1.0, 0], [0, .72, 0]], nose: [[1.75, .98, 3.35], [.55, .68, 1.62]], tail: [[1.95, 1.1, -3.4], [.45, .80, -1.75]],
  wheel: [[2.5, .55, 2.25], [.80, .36, 1.17]], engine: [[1.0, 2.0, 3.6], [0, .68, 1.42], { hood: 1 }], trunk: [[1.1, 1.65, -4.3], [0, .80, -1.4], { tailgate: 1 }], top: [[.01, 8.6, .6], [0, 0, 0]]
};
function makeViews() {
  if (info.base === 'hatch') { VIEWS = HATCH; return; }
  const { L, W, H, R, mid } = dim, n = car.nodes, at = [mid.x, mid.y * .96, mid.z], away = R * 3.05, eye = (x, y, z, d = away) => { const k = d / Math.hypot(x, y, z); return [at[0] + x * k, Math.max(dim.low + .3, at[1] + y * k), at[2] + z * k]; };
  const lean = Math.min(1, W * 2.6 / L) * .9 + .12;  // long vehicles are seen more from the side
  VIEWS = { front34: [eye(.62, .13, lean), at], rear34: [eye(.62, .16, -lean), at], profile: [eye(1, .04, 0, Math.max(L / 1.05, H * 2) + W), at] };
  const place = k => n[k]?.getWorldPosition(new THREE.Vector3()), lamp = place('light_low_l') || place('light_low'), wheel = info.parts.find(p => p.moves === 'wheel');
  const plate = place('plate_rear');
  if (lamp) VIEWS.nose = [[lamp.x + 1.2, lamp.y + .35, lamp.z + 1.8], [lamp.x, lamp.y, lamp.z - .1]];
  if (plate) VIEWS.tail = [[W / 2 + .9, plate.y + .5, plate.z - 1.9], [W / 4, plate.y + .1, plate.z + .1]];
  if (wheel && n[wheel.node]) { const w = place(wheel.node), r = Math.max(.3, w.y - dim.low); VIEWS.wheel = [[Math.max(w.x, W / 2) + r * 5, w.y + r * .6, w.z + r * 3.4], [w.x, w.y, w.z]]; }
  if (n.hood) VIEWS.engine = [[1.0, H + .6, L / 2 + 1.7], [0, H * .5, L / 2 - .55], { hood: 1 }];
  const lid = ['tailgate', 'trunk', 'dropgate', 'door_cargo_l', 'cargo_l'].find(k => n[k]);
  if (lid) VIEWS.trunk = [[1.1, H + .3, -L / 2 - 2.4], [0, H * .5, -L / 2 + .6], Object.fromEntries(info.parts.filter(p => p.node === lid || p.node.startsWith(lid.replace(/_l$/, '_'))).map(p => [p.node, 1]))];
  VIEWS.top = [[.01, dim.mid.y + Math.max(L, W * 1.4) * 1.95, .1], at];
}
let flight = null, look = { yaw: 0, pitch: 0 };
function fly(eye, at, now) {
  if (now || calm) { camera.position.copy(eye); orbit.target.copy(at); flight = null; return; }
  flight = { t: 0, e0: camera.position.clone(), a0: orbit.target.clone(), e1: eye, a1: at };
}
function goto(name, now) {
  const [e, a, parts] = VIEWS[name] || VIEWS.front34;
  state.view = name; state.seat = null;
  orbit.enabled = true; camera.fov = 32; camera.near = .04; camera.updateProjectionMatrix();
  const wide = Math.max(1, 1.25 / camera.aspect), at = new THREE.Vector3(...a);
  fly(new THREE.Vector3(...e).sub(at).multiplyScalar(wide).add(at), at, now);
  for (const [n, v] of Object.entries(parts || {})) move(n, v);
  $('facts').textContent = T('hint');
}
function sitDown(seat) {
  state.seat = seat; state.view = null; orbit.enabled = false; flight = null;
  camera.fov = 62; camera.near = .03; camera.updateProjectionMatrix();
  look = { yaw: 0, pitch: -.12 };
  $('facts').textContent = T('hintIn');
}
let drag = null;
renderer.domElement.addEventListener('pointerdown', e => { if (state.seat) { drag = [e.clientX, e.clientY]; renderer.domElement.setPointerCapture(e.pointerId); } });
renderer.domElement.addEventListener('pointermove', e => { if (drag) { look.yaw += (e.clientX - drag[0]) * .004; look.pitch = Math.max(-1.3, Math.min(1.2, look.pitch + (e.clientY - drag[1]) * .004)); drag = [e.clientX, e.clientY]; } });
for (const n of ['pointerup', 'pointercancel']) renderer.domElement.addEventListener(n, () => { drag = null; });

// ------------------------------------------------------------ moving parts
const goal = {};
function move(node, share) { goal[node] = share; state.open[node] = share; const s = $('p_' + node); if (s) s.value = share; }

// ------------------------------------------------------------ sixty in a street
let crowd = null;
async function setCrowd(on) {
  state.crowd = on;
  if (on && !crowd) {
    const g = await gltf.loadAsync(`${base}models/${info.id}/near.glb`);
    g.scene.updateMatrixWorld(true);
    crowd = new THREE.Group();
    const places = [], step = dim.L + 2.6, q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
    for (let k = 0; k < 60; k++) {
      const lane = k % 6, row = Math.floor(k / 6), side = lane < 3 ? 1 : -1;
      const x = [-13.4, -9.2, -5.6, -2.0, 1.6, 5.8][lane] + 3.8, z = 14 - row * step - (lane * 37 % 11) * .28;
      places.push({ m: new THREE.Matrix4().compose(new THREE.Vector3(x, 0, z), q.setFromAxisAngle(up, side > 0 ? 0 : Math.PI).clone(), new THREE.Vector3(1, 1, 1)), c: info.paints[(k * 7 + 3) % info.paints.length].color });
    }
    dressMeshes(g.scene, mats);
    g.scene.traverse(o => {
      if (!o.isMesh) return;
      const paint = o.material.name === 'paint', mat = o.material.clone();
      mat.onBeforeCompile = o.material.onBeforeCompile; mat.customProgramCacheKey = o.material.customProgramCacheKey; mat.userData = o.material.userData;
      if (paint) mat.color.set('#ffffff');
      const i = new THREE.InstancedMesh(o.geometry, mat, 60), m = new THREE.Matrix4();
      places.forEach((p, k) => { i.setMatrixAt(k, m.multiplyMatrices(p.m, o.matrixWorld)); if (paint) i.setColorAt(k, new THREE.Color().setRGB(...p.c, THREE.LinearSRGBColorSpace)); });
      i.frustumCulled = false; i.renderOrder = o.renderOrder; i.castShadow = !o.material.transparent; i.receiveShadow = true; crowd.add(i);
    });
    if (shadowPlane) { const sh = new THREE.InstancedMesh(shadowPlane.geometry, shadowPlane.material, 60), f = new THREE.Matrix4().makeScale(1, 1, -1).setPosition(0, .003, 0);
    places.forEach((p, k) => sh.setMatrixAt(k, new THREE.Matrix4().multiplyMatrices(p.m, f))); sh.frustumCulled = false; crowd.add(sh); }
  }
  if (on) { scene.remove(car.root); scene.add(crowd); } else { scene.remove(crowd); scene.add(car.root); }
  await setPlace(state.place);
  if (on) fly(new THREE.Vector3(10.5, 6.2, 24), new THREE.Vector3(-1.2, .4, 2)); else goto('front34');
}

// ------------------------------------------------------------ every frame
const clock = new THREE.Clock(), v = new THREE.Vector3(), w = new THREE.Vector3();
let roll = 0, frames = 0, since = 0, wipe = 0, swing = 0, swingSpeed = 0;
function tick() {
  const dt = Math.min(clock.getDelta(), .05), now = clock.elapsedTime;
  world.uTime.value = now;
  if (!calm) under?.userData.flow?.(now);
  for (const [n, to] of Object.entries(goal)) {
    const from = car.share?.[n] ?? 0, p = info.parts.find(q => q.node === n), step = dt / (p?.seconds || 1);
    const next = Math.abs(to - from) <= step ? to : from + Math.sign(to - from) * step;
    car.open(n, next);
    if (next === to) delete goal[n];
  }
  // a lane of rest: speed turns the wheels, steering turns the wheel, bumps work the springs
  roll += state.speed / 3.6 / Math.max(.25, dim.wheel || .3184) * dt;
  const force = -swing * 160 - swingSpeed * 11; swingSpeed += force * dt; swing += swingSpeed * dt;
  const road = state.speed > 2 && !calm ? Math.sin(now * 9.3) * .0016 + Math.sin(now * 23.1) * .0007 : 0;
  car.pose(roll, state.steer, { y: Math.max(-.045, Math.min(.045, swing + road + state.bounce)), pitch: .25 });
  if (car.nodes?.needle_speed) { car.open('needle_speed', Math.min(1, state.speed / 200)); car.open('needle_rpm', state.lamps.panel ? .1 + (state.speed % 45) / 45 * .42 : 0); }
  wipe = state.wipers ? wipe + dt : wipe > 0 && wipe % 1.4 > .05 ? wipe + dt : 0;
  const a = (1 - Math.cos(wipe / 1.4 * Math.PI * 2)) / 2;
  car.open('wiper_l', a); car.open('wiper_r', a);
  if (state.speed > 0 && car.spin) car.spin(state.speed / 160 * dt * 40);
  // people
  for (const p of playing) {
    p.t += dt;
    p.r.mixer.update(dt);
    if (p.plan.door) car.open(p.plan.door, ease((p.t - p.plan.door_opens_at) / .9) - ease((p.t - p.plan.door_closes_at) / .9));
    else car.open('stand', p.way === 'enter' ? 1 - ease((p.t - p.plan.stand_folds_at) / .5) : ease((p.t - p.plan.stand_drops_at) / .5));
    if (p.t > p.plan.length + .1) { playing.length = 0; if (p.way === 'enter') sit(p.r); else p.gone = true; }
  }
  // lights
  const blink = now * 1.5 % 1 < .5;
  mats.lamps(state.lamps, blink);
  fleet.userData.uLit.value.set(state.lamps.low || state.lamps.high ? 1 : state.lamps.drl ? .25 : 0, state.lamps.brake ? 1 : state.lamps.tail ? .35 : 0, (state.lamps.left || state.lamps.hazard) && blink ? 1 : 0, (state.lamps.right || state.lamps.hazard) && blink ? 1 : 0);
  const beam = (state.lamps.high ? 420 : 0) + (state.lamps.low ? 210 : 0), dark = state.place === 'night' ? 1 : .15;
  beams.forEach((b, i) => {
    b.intensity = beam * dark;
    const s = i ? -1 : 1, h = levels.close?.nodes?.[i ? 'light_low_r' : 'light_low_l'] || levels.close?.nodes?.light_low;
    if (!h) { b.intensity = 0; return; }
    b.position.set(h.position.x, h.position.y, h.position.z + .12); b.target.position.set(h.position.x + s * .15, state.lamps.high ? h.position.y * .8 : .05, h.position.z + 14);
  });
  glow[0].intensity = dark * ((state.lamps.brake ? 1.5 : 0) + (state.lamps.tail ? .35 : 0)); glow[0].position.set(0, .55, -dim.L / 2 - 1.3);
  glow[1].intensity = state.lamps.cabin ? (dark > .5 ? .55 : .8) : 0; glow[1].position.set(0, Math.min(dim.H * .9, dim.H - .15), .1);
  // camera
  if (state.seat && levels.close.nodes) {
    seatAt(state.seat).getWorldPosition(v); v.y += .68; v.z -= .10;
    camera.position.copy(v);
    w.set(Math.sin(look.yaw) * Math.cos(look.pitch), Math.sin(look.pitch), Math.cos(look.yaw) * Math.cos(look.pitch));
    camera.lookAt(v.add(w));
    const me = riders[state.seat]; if (me) me.root.visible = false;
  } else {
    for (const r of Object.values(riders)) r.root.visible = true;
    if (flight) {
      flight.t = Math.min(1, flight.t + dt / .9);
      const e = ease(flight.t);
      camera.position.lerpVectors(flight.e0, flight.e1, e); orbit.target.lerpVectors(flight.a0, flight.a1, e);
      if (flight.t === 1) flight = null;
    }
    orbit.update();
  }
  composer.render(dt);
  frames++; since += dt;
  if (since > 1) { const f = $('fps'); if (f) f.textContent = Math.round(frames / since); frames = since = 0; }
}

// ------------------------------------------------------------ panel
const TABS = ['fleet', 'views', 'open', 'lights', 'look', 'people', 'motion', 'data'];
const press = (id, label, on) => `<button id="${id}" aria-pressed="${!!on}">${label}</button>`;
const slide = (id, label, val, min = 0, max = 1, step = .01) => `<label class="slide"><span>${label}</span><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}"></label>`;
const LAMPS = ['low', 'high', 'drl', 'tail', 'brake', 'left', 'right', 'hazard', 'reverse', 'fog', 'cabin', 'panel'];
const css = c => '#' + new THREE.Color().setRGB(...c, THREE.LinearSRGBColorSpace).getHexString();
const placeName = k => T(k === 'street' && medium() !== 'road' ? 'day' : k);
const opens = () => info.parts.filter(p => (p.moves === 'hinge' || p.moves === 'slide') && !/^(wiper|needle)/.test(p.node));
const group = b => /^(moto$|bicycle|scooter)/.test(b) ? 'two' : /^(bus|coach|truck)/.test(b) ? 'heavy' : /^(metro|tram|train)/.test(b) ? 'rail' : /plane|liner|heli/.test(b) ? 'air' : /ship|ferry|boat/.test(b) ? 'water' : 'cars';
const PAGES = {
  fleet: () => Object.entries(Object.groupBy(all_, q => T('g_' + group(q.base)))).map(([g, l]) => `<h2>${g}</h2><div class="list">${l.map(q => `<button id="g_${q.id}" aria-pressed="${q.id === state.id}"><b>${q.name}</b><span>${T('b_' + q.base)}${/_(cab|middle)$/.test(q.id) ? ', ' + T('car' + q.id.match(/_(cab|middle)$/)[0]) : ''}</span></button>`).join('')}</div>`).join(''),
  views: () => `<h2>${T('outside')}</h2><div class="row">${Object.keys(VIEWS).map(k => press('v_' + k, T(k), state.view === k)).join('')}</div>
    <h2>${T('inside')}</h2><div class="row">${seats().map(k => press('s_' + k, name(k), state.seat === k)).join('')}</div>
    <h2>${T('place')}</h2><div class="row">${Object.keys(PLACES).map(k => press('l_' + k, placeName(k), state.place === k)).join('')}</div>
    <h2>${T('zebra')}</h2><div class="row">${press('zebra', state.zebra ? T('off') : T('on'), state.zebra)}</div>
    <h2>Idioma / Language</h2><div class="row">${press('lang', T('language'), false)}</div>`,
  open: () => `<div class="row">${press('allOpen', T('allOpen'))}${press('allShut', T('allShut'))}</div>
    <h2>${T('doors')}</h2>${opens().filter(p => !p.node.startsWith('glass')).map(p => slide('p_' + p.node, name(p.node), state.open[p.node] || 0)).join('')}
    ${opens().some(p => p.node.startsWith('glass')) ? `<h2>${T('glasses')}</h2>` + opens().filter(p => p.node.startsWith('glass')).map(p => slide('p_' + p.node, name(p.node), state.open[p.node] || 0)).join('') : ''}`,
  lights: () => `<div class="row">${LAMPS.map(k => press('k_' + k, T(k === 'tail' ? 'tail_' : k), state.lamps[k])).join('')}</div><h2>${T('place')}</h2><div class="row">${['street', 'night'].map(k => press('l_' + k, placeName(k), state.place === k)).join('')}${press('allOff', T('allOff'))}</div>`,
  look: () => `<h2>${T('paint')}</h2><div class="dots">${(info.paints || []).map((p, i) => `<button id="c_${i}" title="${p.name}" aria-label="${p.name}" aria-pressed="${!state.custom && state.paint === i}" style="background:${css(p.color)}"></button>`).join('')}<input type="color" id="custom" aria-label="${T('custom')}" value="${state.custom || '#8f2f2a'}"></div>
    <h2>${T('finish')}</h2><div class="row">${['solid', 'metallic', 'pearl', 'matte'].map(k => press('f_' + k, T(k), state.finish === k)).join('')}</div>
    <h2>${T('rims')}</h2><div class="dots">${(info.rims || []).map((p, i) => `<button id="r_${i}" title="${p.name}" aria-label="${p.name}" aria-pressed="${state.rim === i}" style="background:${css(p.color)}"></button>`).join('')}</div>
    <h2>${T('cabinLook')}</h2><div class="dots">${(info.interiors || []).map((p, i) => `<button id="i_${i}" title="${p.name}" aria-label="${p.name}" aria-pressed="${state.cabin === i}" style="background:linear-gradient(90deg,${css(p.leather)} 50%,${css(p.fabric)} 50%)"></button>`).join('')}</div>
    <h2>${T('plate')}</h2><input id="plate" maxlength="7" value="${state.plate.replace(/[^A-Z0-9]/gi, '')}" aria-label="${T('plate')}">
    <h2>${T('weather')}</h2>${slide('dirt', T('dirt'), state.dirt)}${slide('rain', T('rain'), state.rain)}`,
  people: () => `${seats().map(k => `<div class="seat"><select id="w_${k}" aria-label="${name(k)}"><option value="">${name(k)}: ${T('nobody')}</option>${(k === 'driver' ? ['m', 'f'] : ['m', 'f', 'c']).map(x => `<option value="${x}" ${state.who[k] === x ? 'selected' : ''}>${name(k)}: ${T(x)}</option>`).join('')}</select><div>${!info.boarding?.[`enter_${k}_m`] ? '' : `<button id="in_${k}">${T('enter')}</button><button id="out_${k}">${T('exit')}</button>`}</div></div>`).join('')}<p class="note">${T('peopleNote')}</p>`,
  motion: () => `${slide('speed', T('speed'), state.speed, 0, 160, 1)}${slide('steer', T('steer'), state.steer, -.6, .6, .01)}${slide('bounce', T('bounce'), state.bounce, -.04, .04, .002)}<h2>${T('wipers')}</h2><div class="row">${press('wipers', state.wipers ? T('off') : T('on'), state.wipers)}</div>`,
  data: () => `<h2>${T('level')}</h2><div class="row">${['close', 'near', 'medium', 'far', 'distant'].map(k => press('n_' + k, T(k), state.level === k)).join('')}</div>
    <h2>${info.brand} ${info.name}</h2><dl><dt>${T('triangles')}</dt><dd>${Math.round(car.triangles).toLocaleString(state.lang === 'pt' ? 'pt-BR' : 'en')}</dd><dt>${T('draws')}</dt><dd>${car.draws}</dd><dt>${T('size')}</dt><dd>${[dim.L, dim.W, dim.H].map(x => x.toLocaleString(state.lang === 'pt' ? 'pt-BR' : 'en', { maximumFractionDigits: 2, minimumFractionDigits: 2 })).join(' × ')} m</dd><dt>${T('fps')}</dt><dd id="fps">–</dd></dl><p class="note">${T('levelNote')}</p>
    ${dim.L < 13 && info.paints?.length && !['air', 'water', 'rail'].includes(group(info.base)) ? `<h2>${T('crowd')}</h2><div class="row">${press('crowd', state.crowd ? T('crowdOff') : T('crowd'), state.crowd)}</div>` : ''}`
};
function draw() {
  document.documentElement.lang = state.lang === 'pt' ? 'pt-BR' : 'en';
  const at = $('body').scrollTop;
  $('tabs').innerHTML = TABS.map(k => `<button role="tab" id="t_${k}" aria-selected="${state.tab === k}">${T(k)}</button>`).join('');
  $('body').innerHTML = PAGES[state.tab]();
  $('body').scrollTop = at;
  facts(); if (state.seat) $('facts').textContent = T('hintIn');
}
const all = share => opens().filter(p => !p.node.startsWith('glass') && !p.apart).forEach(p => move(p.node, share));
// The name of a part or seat: from the list of words, or put together from its pieces.
function name(node) {
  const w = words[state.lang];
  if (w[node]) return w[node];
  const s = node.split('_').map(x => { const m = x.match(/^([a-z]+?)(\d*)$/); return m ? [w['n_' + m[1]] ?? m[1], m[2]].filter(Boolean).join(' ') : x; }).join(' ');
  return s[0].toUpperCase() + s.slice(1);
}
$('panel').addEventListener('click', async e => {
  const b = e.target.closest('button');
  if (!b || !car) return;
  const [k, ...rest] = b.id.split('_'), n = rest.join('_');
  if (k === 't') { state.tab = n; $('body').scrollTop = 0; }
  else if (k === 'g') { if (n !== state.id) await openVehicle(n).catch(err => { console.error(err); $('percent').textContent = T('failed'); }); }
  else if (k === 'v') goto(n);
  else if (k === 's') sitDown(n);
  else if (k === 'l') await setPlace(n);
  else if (k === 'zebra') { state.zebra = !state.zebra; applyLook(); }
  else if (k === 'lang') state.lang = state.lang === 'pt' ? 'en' : 'pt';
  else if (k === 'allOpen') all(1);
  else if (k === 'allShut') { all(0); opens().filter(p => p.node.startsWith('glass')).forEach(p => move(p.node, 0)); }
  else if (k === 'allOff') state.lamps = {};
  else if (k === 'k') { state.lamps[n] = !state.lamps[n]; if (n === 'left' && state.lamps.left) state.lamps.right = false; if (n === 'right' && state.lamps.right) state.lamps.left = false; }
  else if (k === 'c') { state.paint = +n; state.custom = null; applyLook(); }
  else if (k === 'f') { state.finish = n; applyLook(); }
  else if (k === 'r') { state.rim = +n; applyLook(); }
  else if (k === 'i') { state.cabin = +n; applyLook(); }
  else if (k === 'in') { await board(n, 'enter'); return; }
  else if (k === 'out') { await board(n, 'exit'); return; }
  else if (k === 'wipers') state.wipers = !state.wipers;
  else if (k === 'n') { if (state.crowd) await setCrowd(false); await setLevel(n); if (n !== 'close' && n !== 'near') state.seat && goto('front34'); }
  else if (k === 'crowd') await setCrowd(!state.crowd);
  draw(); $(b.id)?.focus({ preventScroll: true });
});
$('panel').addEventListener('input', e => {
  const id = e.target.id, val = +e.target.value;
  if (id.startsWith('p_')) { delete goal[id.slice(2)]; state.open[id.slice(2)] = val; car.open(id.slice(2), val); }
  else if (id === 'custom') { state.custom = e.target.value; applyLook(); }
  else if (id === 'plate') { state.plate = e.target.value; mats.plate(state.plate); }
  else if (id === 'dirt' || id === 'rain') { state[id] = val; applyLook(); }
  else if (id === 'speed' || id === 'steer') state[id] = val;
  else if (id === 'bounce') { state.bounce = val; }
});
$('panel').addEventListener('change', e => {
  if (e.target.id.startsWith('w_')) seatPerson(e.target.id.slice(2), e.target.value);
  if (e.target.id === 'bounce') { swing = state.bounce; swingSpeed = 0; state.bounce = 0; e.target.value = 0; }
});
window.studio = { state, openVehicle, dim, get list() { return all_; }, setPlace, setLevel, goto, sitDown, seatPerson, board, applyLook, setCrowd, move, camera, orbit, fly, tick, THREE, get car() { return car; }, step(t) { for (const p of playing) { p.t = 0; p.r.mixer.setTime(0); } } };
boot().catch(err => { console.error(err); const p = $('wait'); if (p) p.textContent = T('failed'); });
