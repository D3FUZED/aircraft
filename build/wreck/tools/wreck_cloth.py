# Simulates crumpled cloth in Blender: insulation quilts hanging from a tear and lying on the ground. out: cloth.npz
import sys; from wreck_lib import *
W = sys.argv[1]; out = {}
def run(name, w, h, seed, hang, stiff=6, res=.075, frames_=70):
    rng = np.random.default_rng(seed); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; nx, ny = int(w / res) + 1, int(h / res) + 1; x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(0, h, ny), indexing='ij')
    P = np.stack([x, .02 * rng.normal(0, 1, x.shape), -y], -1).reshape(-1, 3); amp = .16 if hang else .3
    if hang: P[:, 1] += amp * noise(P * [1, 0, 1], .35, seed); P[:, 0] *= 1 - .25 * rng.random()
    else: # dropped: folded over itself, turned, half a metre above the ground
        f = rng.uniform(.25, .6) * h; o = np.maximum(-P[:, 2] - f, 0); P[:, 2] += o * 1.7; P[:, 1] += np.minimum(o * 2, .10); P = P @ rot('x', rng.uniform(1.1, 1.9)).T @ rot('y', rng.uniform(-.6, .6)).T; P += (np.stack([noise(P, .22, seed + i) for i in range(3)], -1)) * .13; P[:, 2] += .35 - P[:, 2].min()
    F = grid(nx, ny); me = bpy.data.meshes.new('c'); me.from_pydata(P.tolist(), [], F.tolist()); ob = bpy.data.objects.new('c', me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    if hang:
        g = ob.vertex_groups.new(name='pin'); k = [int(i * ny) for i in (range(nx) if hang == 1 else rng.choice(nx, 2, replace=False))]; g.add(k, 1, 'REPLACE')
    m = ob.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 8; c.mass = .25; c.tension_stiffness = c.compression_stiffness = 15; c.shear_stiffness = 6; c.bending_stiffness = stiff * .25; c.air_damping = 2
    if hang: c.vertex_group_mass = 'pin'
    m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .012; m.collision_settings.distance_min = .012
    gm = bpy.data.meshes.new('g'); gm.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)] if not hang else [(-3, -3, -9), (3, -3, -9), (3, 3, -9)], [], [(0, 1, 2, 3)] if not hang else [(0, 1, 2)]); go = bpy.data.objects.new('g', gm); sc.collection.objects.link(go); go.modifiers.new('x', 'COLLISION'); go.collision.thickness_outer = .012
    fx = bpy.data.objects.new('wind', None); sc.collection.objects.link(fx)
    sc.frame_end = frames_
    for f in range(1, frames_ + 1): sc.frame_set(f)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q = np.zeros(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', q); q = q.reshape(-1, 3)
    if not np.isfinite(q).all() or np.abs(q).max() > 6: print('bad', name); return
    q = np.c_[q[:, 0], q[:, 2], -q[:, 1]] # z up -> y up
    if not hang: q[:, 1] = np.maximum(q[:, 1] - .012, .004); q[:, [0, 2]] -= q[:, [0, 2]].mean(0)
    out[name + '_P'] = q; out[name + '_F'] = F; out[name + '_m'] = np.stack([x, y], -1).reshape(-1, 2); print(name, q.min(0).round(2), q.max(0).round(2))
for i in range(6): run(f'hang{i}', [.5, .5, .7, .4, .6, .5][i], [1.1, .8, 1.3, .7, 1.0, 1.5][i], 10 + i, 2 if i % 2 else 1)
for i in range(4): run(f'fall{i}', [.5, .8, .6, .5][i], [1.5, 1.2, 1.0, .8][i], 30 + i, 0)
for i in range(2): run(f'vest{i}', .38, .62, 50 + i, 0, stiff=2, res=.045)
np.savez(W + '/cloth.npz', **out)
