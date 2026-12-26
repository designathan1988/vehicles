// One vehicle on the page: its nodes, the parts that move, and its other levels.
import * as THREE from 'three';

const AXIS = new THREE.Vector3(), TURN = new THREE.Quaternion();

export function dressMeshes(root, mats) {
  root.traverse(o => {
    if (!o.isMesh) return;
    const g = o.geometry, name = o.material.name;
    if (!g.attributes.mark) g.setAttribute('mark', g.attributes.uv1 || new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
    o.material = mats.get(name);
    o.castShadow = !name.startsWith('glass'); o.receiveShadow = true;
    if (name.startsWith('glass')) o.renderOrder = name === 'glass_lamp' ? 2 : 3;
  });
}

export class Vehicle {
  constructor(gltf, info, mats) {
    this.root = gltf.scene;
    this.info = info;
    this.parts = Object.fromEntries(info.parts.map(p => [p.node, p]));
    this.nodes = {};
    this.root.traverse(o => { if (o.name && !this.nodes[o.name]) this.nodes[o.name] = o; });
    this.rest = {};
    for (const n of Object.keys(this.nodes)) this.rest[n] = this.nodes[n].position.clone();
    dressMeshes(this.root, mats);
    this.steer = 0; this.roll = 0; this.share = {};
    this.triangles = 0; this.draws = 0;
    this.root.traverse(o => { if (o.isMesh) { this.triangles += o.geometry.index.count / 3; this.draws++; } });
  }
  open(node, share) {
    const p = this.parts[node], o = this.nodes[node];
    if (!p || !o) return;
    this.share[node] = share;
    if (p.leaves) { for (const leaf of p.leaves) this.open(leaf, share); return; }  // the doors of a bus: all their leaves at once
    AXIS.fromArray(p.axis);
    if (p.moves === 'hinge') o.quaternion.setFromAxisAngle(AXIS, p.open_deg * share * Math.PI / 180);
    else {  // a sliding door first steps out of its frame
      o.position.copy(this.rest[node]).addScaledVector(AXIS, (p.open_m || 0) * (p.first ? Math.max(0, (share - .06) / .94) : share));
      if (p.first) o.position.addScaledVector(AXIS.fromArray(p.first), Math.min(1, share / .14));
    }
  }
  pose(roll, steer, bounce) {
    this.roll = roll; this.steer = steer;
    for (const [n, p] of Object.entries(this.parts)) {
      const o = this.nodes[n];
      if (!o) continue;
      if (p.moves === 'wheel') {
        o.quaternion.setFromAxisAngle(AXIS.set(1, 0, 0), roll);
        if (p.steers) o.quaternion.premultiply(TURN.setFromAxisAngle(AXIS.set(0, 1, 0), steer));
        o.position.copy(this.rest[n]).y -= bounce.y * (this.rest[n].z > 0 ? 1 + bounce.pitch : 1 - bounce.pitch);
      } else if (p.moves === 'steer') {
        o.quaternion.setFromAxisAngle(AXIS.fromArray(p.axis), steer * p.ratio);
        if (n.startsWith('carrier')) o.position.copy(this.rest[n]).y -= bounce.y * (1 + bounce.pitch);
      } else if (p.moves === 'crank') o.quaternion.setFromAxisAngle(AXIS.set(1, 0, 0), roll * p.ratio);
    }
    for (const n of ['carrier_rl', 'carrier_rr']) if (this.nodes[n]) this.nodes[n].position.copy(this.rest[n]).y -= bounce.y * (1 - bounce.pitch);
    this.root.position.y = bounce.y;
    this.root.rotation.x = -bounce.y * bounce.pitch * .7;
  }
  // rotors, fans and propellers: parts that `spin`
  spin(angle) {
    this.turned = (this.turned || 0) + angle;
    for (const [n, p] of Object.entries(this.parts)) if (p.moves === 'spin' && this.nodes[n]) this.nodes[n].quaternion.setFromAxisAngle(AXIS.fromArray(p.axis), this.turned * (p.ratio || 1));
  }
  place(node, out = new THREE.Vector3()) { this.root.updateWorldMatrix(true, true); return this.nodes[node].getWorldPosition(out); }
}

// The fleet's levels: one mesh, colours and marks at the corners.
export function fleetMaterial() {
  const u = { uPaint: { value: new THREE.Color() }, uLit: { value: new THREE.Vector4() } };
  const m = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .36, metalness: .15, clearcoat: .8, clearcoatRoughness: .05 });
  m.userData = u;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1; varying float vPart;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPart = uv1.y < -.5 ? 0. : uv1.x;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vPart; uniform vec3 uPaint; uniform vec4 uLit;')
      .replace('#include <color_fragment>', '#include <color_fragment>\nfloat part = floor(vPart + .5); if (part == 1. || part == 6.) diffuseColor.rgb *= uPaint;')
      .replace('#include <emissivemap_fragment>', `
        if (part == 2.) totalEmissiveRadiance += vec3(1., .96, .9) * uLit.x * 6.;
        if (part == 3.) totalEmissiveRadiance += vec3(1., .02, .01) * uLit.y * 4.;
        if (part == 8.) totalEmissiveRadiance += vec3(1., .36, .02) * uLit.z * 8.;
        if (part == 9.) totalEmissiveRadiance += vec3(1., .36, .02) * uLit.w * 8.;`);
  };
  return m;
}
