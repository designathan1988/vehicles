// What lies under a vehicle that does not stand on a road: rails, water. Everything is drawn by code.
import * as THREE from 'three';

const plain = (color, roughness, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness, metalness });

// Rails whose upper face is at height 0. A tram's rails lie flush in the road; the others stand on sleepers.
export function rails(gauge, length, flush) {
  const g = new THREE.Group(), shine = plain('#b9b6b0', .28, 1), rust = plain('#4a3a30', .85), half = gauge / 2 + .036;
  const bar = (w, h, x, y, mat) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, length), mat); m.position.set(x, y, 0); m.receiveShadow = true; g.add(m); };
  for (const s of [1, -1]) {
    if (flush) { bar(.066, .01, s * half, -.001, shine); bar(.045, .008, s * (half - .056), .001, plain('#0c0c0d', .9)); }
    else { bar(.07, .035, s * half, -.0175, shine); bar(.018, .12, s * half, -.09, rust); bar(.14, .02, s * half, -.16, rust); }
  }
  if (!flush) {
    const n = Math.round(length / .6), m = new THREE.InstancedMesh(new THREE.BoxGeometry(2.6, .13, .24), plain('#8f8b84', .9), n), at = new THREE.Matrix4();
    for (let i = 0; i < n; i++) m.setMatrixAt(i, at.setPosition(0, -.235, (i - n / 2) * .6));
    m.receiveShadow = true; g.add(m);
  }
  return g;
}

// A sea whose waves are the sum of small ripples with whole periods, so that the picture repeats without a seam.
export function sea(size) {
  const N = 256, h = new Float32Array(N * N), data = new Uint8Array(N * N * 4), T = Math.PI * 2 / N;
  let seed = 7; const chance = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let k = 0; k < 46; k++) {
    const f = 1 + chance() ** 2 * 22, turn = (chance() - .5) * 2.4, a = Math.round(Math.cos(turn) * f), b = Math.round(Math.sin(turn) * f), phase = chance() * 6.28, high = 1 / (Math.hypot(a, b) + .6) ** 1.15;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) h[y * N + x] += high * Math.sin((a * x + b * y) * T + phase);
  }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N], dy = h[(y + 1) % N * N + x] - h[(y + N - 1) % N * N + x], v = new THREE.Vector3(-dx * 2.2, -dy * 2.2, 1).normalize();
    data.set([v.x * 127 + 128, v.y * 127 + 128, v.z * 127 + 128, 255], (y * N + x) * 4);
  }
  const t = new THREE.DataTexture(data, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; t.needsUpdate = true;
  const m = new THREE.Mesh(new THREE.CircleGeometry(size, 96).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#0b3a44', roughness: .12, normalMap: t, normalScale: new THREE.Vector2(.55, .55) }));
  t.repeat.setScalar(size * 2 / 14);
  m.receiveShadow = true;
  m.userData.flow = time => t.offset.set(time * .012, time * .019);
  return m;
}
