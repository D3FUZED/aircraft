// A shape says how large each of its pieces is, and the game goes by that when it leaves out what is not on the screen. With wrong numbers an aircraft vanishes as soon as its middle is off the screen.
import { existsSync, readFileSync } from 'node:fs';
import { expect, test } from 'vitest';
import * as THREE from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { bytes } from '../../assets/pack/pack.js';

test('every piece of a small aircraft is as large as its shape says', async () => {
  await MeshoptDecoder.ready;
  // Shapes that we don't give away are named in a file of their own, which the public copy of this kit does not have.
  const ours = existsSync('tools/paint/private.json') ? Object.keys(JSON.parse(readFileSync('tools/paint/private.json', 'utf8')) as object) : [];
  for (const id of ['cl60', 'e35l', 'pc24', 'pc12', 'b190', 'dh8a', 'f2th', 'f900', 'f90p', 'c56x', 'c56p', 'e55p', ...ours, 'b350', 'da62']) {
    const { glb } = JSON.parse(readFileSync(`assets/aircraft/${id}/model.json`, 'utf8')) as { glb: string }, { scene } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(new Uint8Array(bytes(glb)).buffer, ''); let pieces = 0;
    scene.traverse((o) => {
      const g = (o as THREE.Mesh).geometry as THREE.BufferGeometry | undefined; if (!g) return; pieces++;
      const real = new THREE.Box3().setFromBufferAttribute(g.attributes.position as THREE.BufferAttribute), said = g.boundingBox!;
      expect(Math.max(said.min.distanceTo(real.min), said.max.distanceTo(real.max)), `${id} ${o.name}`).toBeLessThan(0.001);
    });
    expect(pieces, id).toBeGreaterThan(5);
  }
});
