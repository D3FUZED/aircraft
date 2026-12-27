// The underside of the A380 has room of its own in the picture (belly.mjs), so the name of an airline can stand there. Close up and from afar.
import { readFileSync } from 'node:fs';
import { expect, test } from 'vitest';
import * as THREE from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { bytes } from '../../assets/pack/pack.js';

test('the underside of the A380 lies flat in its picture, each half in a place of its own', async () => {
  const { glb } = JSON.parse(readFileSync('assets/aircraft/a388/model.json', 'utf8')) as { glb: string }; await MeshoptDecoder.ready;
  const { scene } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(new Uint8Array(bytes(glb)).buffer, ''); scene.updateMatrixWorld(true);
  for (const level of [0, 1, 2]) {
    const parts = [scene.getObjectByName(`body${level}`)!, scene.getObjectByName(`move${level}`)!];
    // Seen from the ground, past the wheels: the first skin higher than 1.6 m. In points of the picture, 2048 by 1024.
    const at = (x: number, z: number): [number, number] => { const { uv } = new THREE.Raycaster(new THREE.Vector3(x, 1.6, z), new THREE.Vector3(0, 1, 0)).intersectObjects(parts, false)[0]!; return [uv!.x * 2048, uv!.y * 1024]; };
    for (let z = -13.5; z <= 9.5; z += 1) for (const side of [-1, 1]) {
      const where = `level ${level}, ${side} at ${z}`, [u, v] = at(side * 0.4, z), [, w] = at(side * 1.4, z), [along] = at(side * 0.4, z + 0.5);
      expect(v, where).toBeGreaterThan(920); expect(w - v, where).toBeCloseTo(18.5, 0); expect((along - u) * 2, where).toBeCloseTo(29.5, 0); expect(u > 1024, where).toBe(side > 0);
    }
  }
});
