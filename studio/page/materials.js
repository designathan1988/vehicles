// The shared materials of the game, rebuilt for three.js from vehicles/materials/materials.json.
import * as THREE from 'three';

export const world = { uDirt: { value: 0 }, uWet: { value: 0 }, uTime: { value: 0 }, uDirtMap: { value: null }, uDropMap: { value: null }, uZebra: { value: 0 } };

const color = c => new THREE.Color().setRGB(c[0], c[1], c[2], THREE.LinearSRGBColorSpace);

export async function openMaterials(base) {
  const book = await (await fetch(base + 'materials/materials.json')).json();
  const loader = new THREE.TextureLoader();
  const texture = async (file, srgb) => {
    const t = await loader.loadAsync(base + 'materials/' + file);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.flipY = false;
    t.anisotropy = 8;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    return t;
  };
  const files = new Map();
  const want = (file, srgb) => { if (file && !files.has(file)) files.set(file, texture(file, srgb)); return file; };
  for (const e of Object.values(book.materials)) { want(e.detail); want(e.normal); want(e.mask); want(e.picture, true); }
  Object.values(book.textures).forEach(f => want(f));
  const ready = new Map(await Promise.all([...files].map(async ([k, v]) => [k, await v])));
  world.uDirtMap.value = ready.get(book.textures.dirt);
  world.uDropMap.value = ready.get(book.textures.drops);
  return new Materials(book, ready);
}

const HEAD = `
varying vec3 vPlace;
varying vec2 vMark;
varying vec2 vFlat;
uniform float uDirt, uWet, uTime, uZebra;
uniform sampler2D uDirtMap, uDropMap;
float dirtAt(vec3 p) {
  vec3 a = texture2D(uDirtMap, p.zy * .9).rgb, b = texture2D(uDirtMap, p.xz * .8 + .3).rgb;
  float cloud = mix(a.r, b.r, .4), speck = mix(a.g, b.g, .4);
  float low = smoothstep(.95, .10, p.y), wheel = 0.0;
  for (int i = 0; i < 2; i++) { float z = i == 0 ? 1.18 : -1.35; wheel = max(wheel, smoothstep(.75, .30, distance(p.zy, vec2(z - .12, .34)))); }
  float base = low * .75 + wheel * .5 + .16;
  return clamp(uDirt * smoothstep(.30, .85, base * (.55 + cloud) + speck * .18 * uDirt) * 1.25, 0., 1.);
}`;

export class Materials {
  constructor(book, textures) { this.book = book; this.t = textures; this.made = new Map(); this.night = 0; }

  tex(file, repeat = 1, clamp = false) {
    const key = file + repeat;
    if (!this.t.has(key)) {
      const t = this.t.get(file).clone();
      t.repeat.set(repeat, repeat);
      if (clamp) t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
      t.needsUpdate = true;
      this.t.set(key, t);
    }
    return this.t.get(key);
  }

  get(name) {
    if (!this.made.has(name)) this.made.set(name, this.make(name));
    return this.made.get(name);
  }

  make(name) {
    const e = this.book.materials[name] || {};
    const m = new THREE.MeshPhysicalMaterial({ name, vertexColors: true, roughness: e.roughness ?? .5, metalness: e.metallic ?? 0, side: THREE.DoubleSide, shadowSide: THREE.FrontSide });
    if (e.coat) { m.clearcoat = e.coat; m.clearcoatRoughness = e.coat_roughness ?? .03; }
    if (e.color) m.color = color(e.color);
    if (e.detail) {
      m.map = this.tex(e.detail, 1 / e.tile);
      m.roughnessMap = m.map;
      m.roughness = Math.min(2, e.roughness * 2);
      m.normalMap = this.tex(e.normal, 1 / e.tile);
      m.normalScale.set(.8, .8);
    }
    if (name === 'paint' || name === 'paint_roof') { m.normalMap = this.tex(this.book.textures.flakes, 28); m.normalScale.set(.3, .3); }
    if (name === 'tyre') { m.normalMap = this.tex(e.normal); m.map = this.tex(e.mask); m.normalScale.set(1.1, 1.1); }
    if (e.glow) { m.emissive = new THREE.Color(1, 1, 1); m.emissiveMap = this.tex(e.picture, 1, true); m.color.setScalar(.015); m.emissiveIntensity = e.glow; }
    if (name === 'livery') { m.map = this.tex(e.picture, 1, true); m.alphaTest = .5; m.polygonOffset = true; m.polygonOffsetFactor = -2; m.clearcoat = .6; m.clearcoatRoughness = .05; }
    if (name.startsWith('lamp_')) { m.emissive = color(e.emission); m.emissiveIntensity = 0; m.userData.power = e.power; }
    if (name.startsWith('glass')) {
      m.transparent = true;
      m.color = color(e.tint).multiplyScalar(.02);
      m.side = THREE.DoubleSide;
      m.depthWrite = false;
      m.blending = THREE.CustomBlending;
      m.blendSrc = THREE.OneFactor;
      m.blendDst = THREE.OneMinusSrcAlphaFactor;
      m.userData.block = 1 - e.through;
    }
    this.patch(m, name, e);
    return m;
  }

  patch(m, name, e) {
    const glass = name.startsWith('glass'), thread = name === 'leather' || name === 'carpet', outside = ['paint', 'paint_roof', 'gloss_black', 'chrome', 'plastic', 'rubber', 'rim', 'tyre', 'glass_front', 'glass_side', 'glass_lamp', 'plate', 'livery'].includes(name);
    m.userData.thread = { value: color(e.thread || [.3, .3, .3]) };
    m.userData.blockU = { value: m.userData.block || 0 };
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, world, { uThread: m.userData.thread, uBlock: m.userData.blockU });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPlace; varying vec2 vMark; varying vec2 vFlat;\nattribute vec2 mark;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          mat4 toWorld = modelMatrix;
          #ifdef USE_INSTANCING
          toWorld = modelMatrix * instanceMatrix;
          #endif
          vPlace = (toWorld * vec4(position, 1.)).xyz; vMark = mark; vFlat = uv;
          ${name === 'tyre' ? 'float y1 = max(0., vPlace.y - .0065 * smoothstep(.10, 0., vPlace.y)); transformed += (vec4(0., y1 - vPlace.y, 0., 0.) * toWorld).xyz;' : ''}`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + HEAD + '\nuniform vec3 uThread; uniform float uBlock;')
        .replace('#include <map_fragment>', name === 'tyre' ? 'diffuseColor.rgb *= texture2D(map, vMapUv).r;' : e.detail ? 'diffuseColor.rgb *= texture2D(map, vMapUv).r * 2.;' : name === 'livery' ? 'diffuseColor *= texture2D(map, vMapUv);' : '')
        .replace('#include <color_fragment>', `diffuseColor.rgb *= vColor.rgb; float occ = vColor.a;
          float seam = 0.;
          ${thread ? 'if (vMark.x > .5) { seam = step(fract(vFlat.x / .0075), .66) * step(abs(vFlat.y - .5), .24); diffuseColor.rgb = mix(diffuseColor.rgb * .55, uThread, seam); }' : ''}
          float dust = ${outside ? 'dirtAt(vPlace)' : '0.'}; float wet = ${outside ? 'uWet' : '0.'};
          ${outside && !glass ? 'diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.15, .117, .082), dust * .85);' : ''}`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
          roughnessFactor = mix(roughnessFactor, .95, dust); roughnessFactor = mix(roughnessFactor, roughnessFactor * .55, wet * (1. - dust));`)
        .replace('#include <clearcoat_normal_fragment_begin>', `#include <clearcoat_normal_fragment_begin>
          vec3 beads = vec3(0., 0., 1.);
          if (wet > 0.) {
            vec2 q = abs(nonPerturbedNormal.y) > .8 ? vPlace.xz : vec2(vPlace.x + vPlace.z, vPlace.y);
            q.y += abs((viewMatrix * vec4(0., 1., 0., 0.)).y) * 0.;
            vec4 d0 = texture2D(uDropMap, q * 5.), d1 = texture2D(uDropMap, q * 2.3 + vec2(0., uTime * .05));
            beads = mix(vec3(0., 0., 1.), d0.rgb * 2. - 1., d0.a) + mix(vec3(0.), (d1.rgb * 2. - 1.) * vec3(1., 1., 0.), d1.a);
            vec3 t1 = normalize(cross(nonPerturbedNormal, vec3(.13, .9, .3))), t2 = cross(nonPerturbedNormal, t1);
            vec3 bent = normalize(nonPerturbedNormal + (t1 * beads.x + t2 * beads.y) * wet * .8);
            #ifdef USE_CLEARCOAT
            clearcoatNormal = bent;
            #else
            normal = normalize(mix(normal, bent, ${glass ? '1.' : '.4'}));
            #endif
          }`)
        .replace('#include <emissivemap_fragment>', name.startsWith('lamp_') ? `vec3 hue = vColor.rgb / max(max(vColor.r, max(vColor.g, vColor.b)), .001);
          if (vMark.x > .5 || (min(emissive.g, emissive.b) > .3 * emissive.r && min(hue.r, min(hue.g, hue.b)) < .3)) totalEmissiveRadiance = hue * max(emissive.r, max(emissive.g, emissive.b));`
          : e.glow ? `#include <emissivemap_fragment>
          if (vMark.x > .5) totalEmissiveRadiance = emissive * vColor.rgb;` : '#include <emissivemap_fragment>')
        .replace('#include <aomap_fragment>', `
          reflectedLight.indirectDiffuse *= occ;
          float dotNV2 = saturate(dot(geometryNormal, geometryViewDir));
          reflectedLight.indirectSpecular *= saturate(pow(dotNV2 + occ, 1.6) - 1. + occ);
          #ifdef USE_CLEARCOAT
          clearcoatSpecularIndirect *= mix(occ, 1., .25) * (1. - dust);
          #endif`)
        .replace('#include <opaque_fragment>', glass ? `
          float edge = pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 5.);
          float cover = clamp(uBlock + (1. - uBlock) * (edge * .8 + dust * .55), 0., 1.);
          gl_FragColor = vec4(min(outgoingLight, vec3(6.)) + vec3(.15, .117, .082) * dust * .30, cover);` : `#include <opaque_fragment>
          ${name.startsWith('lamp_') || e.glow ? '' : 'gl_FragColor.rgb = min(gl_FragColor.rgb, vec3(2.5));  // a glint thinner than a pixel would break the edges into dots'}
          if (uZebra > .5) { ${['paint', 'paint_roof', 'gloss_black', 'plastic'].includes(name) ? `
            vec3 r = inverseTransformDirection(reflect(-normalize(vViewPosition), nonPerturbedNormal), viewMatrix);
            float w = fract(asin(clamp(r.y, -1., 1.)) * 22. / 3.14159); float k = fwidth(w) < .5 ? smoothstep(.47, .53, w) - smoothstep(.97, 1., w) : .5;
            gl_FragColor = vec4(vec3(k * .85 + .02), 1.);` : ''} }`);
    };
    m.customProgramCacheKey = () => name;
  }

  paint(rgb, finish, flake) {
    for (const n of ['paint', 'paint_roof']) {
      const m = this.get(n);
      m.color = Array.isArray(rgb) ? color(rgb) : new THREE.Color(rgb);
      const f = { solid: 0, metallic: Math.max(flake, .55), pearl: .45, matte: .25 }[finish];
      m.metalness = f * .75;
      m.normalScale.setScalar(finish === 'matte' ? .1 : f * .42);
      m.roughness = finish === 'matte' ? .52 : .34;
      m.clearcoat = finish === 'matte' ? 0 : 1;
      m.iridescence = finish === 'pearl' ? .9 : 0;
      m.iridescenceIOR = 1.7;
      m.iridescenceThicknessRange = [160, 420];
      m.needsUpdate = true;
    }
  }
  rim(rgb) { this.get('rim').color = color(rgb); }
  interior(look) {
    this.get('leather').color = color(look.leather);
    this.get('fabric').color = color(look.fabric);
    this.get('leather').userData.thread.value = color(look.thread);
    this.get('carpet').userData.thread.value = color(look.thread);
  }
  lamps(on, blink) {
    for (const k of ['low', 'high', 'drl', 'tail', 'brake', 'turn_l', 'turn_r', 'reverse', 'fog', 'plate', 'cabin', 'beacon']) {
      const m = this.get('lamp_' + k);
      const lit = k === 'turn_l' ? (on.left || on.hazard) && blink : k === 'turn_r' ? (on.right || on.hazard) && blink : k === 'plate' ? on.tail : on[k];
      m.emissiveIntensity = lit ? m.userData.power * (this.night ? .42 : .8) : 0;
    }
    for (const k of ['dash', 'screen']) this.get(k).emissiveIntensity = on.panel ? this.book.materials[k].glow * (this.night ? .55 : 1) : 0;
  }
  plate(text) {
    const src = this.t.get('plate.png').image, W = src.width, H = src.height / 2;
    const c = this.canvas ||= document.createElement('canvas');
    c.width = 1024; c.height = 333;
    const g = c.getContext('2d'), k = c.width / W;
    g.drawImage(src, 0, 0, W, H, 0, 0, W * k, H * k);
    const signs = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
    [...text.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 7)].forEach((ch, n) => {
      const i = signs.indexOf(ch), x = i % 18 * W / 18 + 2, y = H + Math.floor(i / 18) * H / 2 + 4;
      g.drawImage(src, x, y, W / 18 - 4, H / 2 - 8, (74 + n * 186) * k, 142 * k, 158 * k, 300 * k);
    });
    const m = this.get('plate');
    if (!m.map) { m.map = new THREE.CanvasTexture(c); m.map.flipY = false; m.map.colorSpace = THREE.SRGBColorSpace; m.map.anisotropy = 8; m.needsUpdate = true; m.onBeforeCompile = keepMap(m.onBeforeCompile); m.customProgramCacheKey = () => 'plate_map'; }
    m.map.needsUpdate = true;
  }
}

const keepMap = before => s => {
  s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.rgb *= texture2D(map, vMapUv).rgb;');
  before(s);
};
