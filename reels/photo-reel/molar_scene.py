"""Back teeth in the user's look: real molar shapes (BodyParts3D), wet pink gum, navy background. scene.py <view> <samples> <scale%>"""
import time; T0 = time.time()
import bpy, sys, math, os, numpy as np
from mathutils import Vector, Matrix, noise
VIEW, SMP, PCT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data
SRC = '/tmp/claude-0/s/629680988869/scratchpad/bp3d/m/isa_BP3D_4.0_obj_99/'
def vn(p, seed=0): # cheap smooth noise for arrays of points
    q = np.random.default_rng(seed); o = 0
    for a in (1., 1.9, 3.7): d = q.normal(size=(3, 3))*a; f = q.uniform(0, 6, 3); o = o+np.prod(np.sin(p@d.T+f), 1)/a**.8
    return o
def nodes(mat): mat.use_nodes = True; return mat.node_tree.nodes, mat.node_tree.links
def load(f):
    bpy.ops.wm.obj_import(filepath=SRC+f+'.obj', forward_axis='Y', up_axis='Z'); o = bpy.context.selected_objects[0]; bpy.context.view_layer.objects.active = o
    V = np.array([v.co for v in o.data.vertices]); return o, V
def frame(V): # root-to-crown axis up, front-to-back along x
    c = V.mean(0); u, s, vt = np.linalg.svd(V-c); return c, vt
def tooth(f, x, y=0., size=11.2, fiss=1., rot=0., tilt=0.):
    o, V = load(f); c, vt = frame(V); up = vt[0]; Q = (V-c)@up
    if np.std((V-c)[Q > np.percentile(Q, 80)]@vt[1]) < np.std((V-c)[Q < np.percentile(Q, 20)]@vt[1]): up = -up # crown end is the wide end
    ref = np.array([0, 0, 1.]); ax = ref-up*(ref@up); ax /= np.linalg.norm(ax); ay = np.cross(up, ax); L = np.stack([(V-c)@ax, (V-c)@ay, (V-c)@up], 1)
    top = L[:, 2].max(); cr = L[L[:, 2] > top-5.5]; L[:, 0] -= (cr[:, 0].max()+cr[:, 0].min())/2; L[:, 1] -= (cr[:, 1].max()+cr[:, 1].min())/2; L[:, 2] -= top; k = size/(cr[:, 0].max()-cr[:, 0].min()); L *= k
    for v, q in zip(o.data.vertices, L): v.co = q
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = float(os.environ.get('VOX', .22)); m.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 9; s.factor = .5
    bpy.ops.object.modifier_apply(modifier='r'); bpy.ops.object.modifier_apply(modifier='s'); me = o.data; n = len(me.vertices); co = np.empty(n*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(n*3); me.vertex_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
    X, Y, Z = co.T; hw = size/2; wig = lambda a, p, q, h: h*np.sin(a*p+q)+.5*h*np.sin(a*p*2.3+q*1.7); g = lambda d, w: np.exp(-(d/w)**2)
    occ = np.clip((nr[:, 2]-.15)/.45, 0, 1)*np.clip((Z+4.2)/1.4, 0, 1)*np.clip((hw*1.02-np.abs(X))/1.6, 0, 1)*np.clip((hw*.93-np.abs(Y))/2.0, 0, 1); r = np.hypot(X, Y)
    central = g(Y-wig(X, 1.15, .4, .42), .2)*np.clip((hw*.78-np.abs(X))/.8, 0, 1); buc = g(X-(1.2+wig(Y, 1.1, 1., .3)), .19)*(Y < .2); buc2 = g(X+(2.4+wig(Y, 1.2, 2., .25)), .17)*(Y < .2)*.8; lin = g(X-(-.4+wig(Y, 1.1, 2.2, .3)), .19)*(Y > -.2)
    small = sum(g((X-a)*math.sin(t)+(Y-b)*math.cos(t)-.12*np.sin(3*X+t), .11)*np.exp(-((X-a)**2+(Y-b)**2)/1.6) for a, b, t in ((-3.2, 1.4, .7), (-3.2, -1.3, -.8), (3.2, 1.3, -.6), (3.1, -1.4, .8), (.3, 2., 1.2), (.2, -2., 1.9), (-1.6, 1.7, .3), (2.2, 2.2, 1.4), (1.9, -2.4, .4)))
    gr = np.maximum.reduce([central, buc, buc2, lin, .55*small]); wide = np.maximum.reduce([g(Y-wig(X, 1.15, .4, .42), .85), .8*g(X-1.2, .8)*(Y < .2), .8*g(X+.4, .8)*(Y > -.2)])
    co = co-nr*(occ*fiss*(.42*gr+.34*wide))[:, None]
    b = vn(co*.5)*.06+vn(co*np.array([1.1, 1.1, 3.6]), 3)*.014; co = co+nr*b[:, None]
    me.vertices.foreach_set('co', co.ravel()); a = me.attributes.new('groove', 'FLOAT', 'POINT'); a.data.foreach_set('value', (occ*np.clip(gr, 0, 1)).astype(np.float32)); a = me.attributes.new('h', 'FLOAT', 'POINT'); a.data.foreach_set('value', co[:, 2].astype(np.float32)); me.update()
    o.location = (x, y, 0); o.rotation_euler = (tilt, 0, rot); o.data.materials.clear(); o.data.materials.append(enamel()); o['size'] = size; return o
EN = None
def enamel():
    global EN
    if EN: return EN
    EN = D.materials.new('enamel'); N, L = nodes(EN); p = N['Principled BSDF']; h = N.new('ShaderNodeAttribute'); h.attribute_name = 'h'; mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -9; mr.inputs[2].default_value = 0; r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].color = (.92, .58, .30, 1); e[1].color = (.99, .93, .86, 1); e[0].position = 0; a = e.new(.35); a.color = (.97, .74, .50, 1); a = e.new(.7); a.color = (.99, .85, .69, 1)
    g = N.new('ShaderNodeAttribute'); g.attribute_name = 'groove'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; pw = N.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = .62; L.new(h.outputs['Fac'], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); L.new(g.outputs['Fac'], pw.inputs[0]); L.new(pw.outputs[0], mx.inputs['Factor']); L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.50, .28, .12, 1); L.new(mx.outputs[2], p.inputs['Base Color'])
    for k, v in {'Roughness': .2, 'IOR': 1.62, 'Subsurface Weight': .85, 'Subsurface Scale': 1.0, 'Coat Weight': .7, 'Coat Roughness': .05}.items(): p.inputs[k].default_value = v
    p.inputs['Subsurface Radius'].default_value = (1.1, .75, .45); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 5; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .05; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal']); L.new(bp.outputs[0], p.inputs['Coat Normal']); return EN
GL = -7.6
CUT = VIEW == 'cut'
def flat(name, col, rough=.35, sss=.4, emis=0, bump=.1, sc_=2.):
    m = D.materials.new(name); N, L = nodes(m); p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (1, .5, .3); p.inputs['Subsurface Scale'].default_value = .5; p.inputs['Coat Weight'].default_value = .6; p.inputs['Coat Roughness'].default_value = .12
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = 6; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .3; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], n.inputs['Vector']); L.new(n.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); return m
def gum(ts):
    # a ridge whose rim scallops up between the teeth and hugs each neck
    nx, ny = (900, 420) if CUT else (460, 230); xs = np.linspace(-34, 34, nx); ss = np.linspace(-1, 1, ny); vs = []; T = [(o.location.x, o['size']/2) for o in ts]
    XX, SS = np.meshgrid(xs, ss, indexing='ij'); E = sorted(T); mids = [(a+w+b-v)/2 for (a, w), (b, v) in zip(E, E[1:])]; neck = GL+sum(2.9*np.exp(-(np.abs(XX-m)/2.1)**2.4) for m in mids); Yg = 8.6*np.sin(SS*math.pi/2)*(1+.12*np.abs(SS)**4); c = np.clip(1-np.abs(SS)**2.6, 0, 1)
    Zg = GL+(neck-GL)*c**.3-30*(1-c**.42)+np.exp(-((np.abs(Yg)-5.4)/1.3)**2)*.55; p = np.stack([XX, Yg, Zg], -1).reshape(-1, 3); Zg = Zg.ravel()+.05*vn(p*.28, 5)+.006*vn(p*1.7, 6); vs = np.stack([p[:, 0], p[:, 1]+.16*vn(p*.4, 7), Zg], 1).tolist()
    fs = [(i*ny+j, (i+1)*ny+j, (i+1)*ny+j+1, i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]; me = D.meshes.new('gum'); me.from_pydata(vs, [], fs); me.shade_smooth(); o = D.objects.new('gum', me); sc.collection.objects.link(o)
    m = D.materials.new('gum'); N, L = nodes(m); p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .35; n1.inputs['Detail'].default_value = 4; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.82, .185, .18, 1); r.color_ramp.elements[1].color = (.90, .27, .26, 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; L.new(tc.outputs['Object'], n1.inputs['Vector']); L.new(n1.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color'])
    for k, v in {'Roughness': .48, 'Subsurface Weight': .6, 'Subsurface Scale': 1.3, 'Coat Weight': .55, 'Coat Roughness': .2}.items(): p.inputs[k].default_value = v
    p.inputs['Subsurface Radius'].default_value = (1.4, .35, .25); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.5; n2.inputs['Detail'].default_value = 6; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .06; bp.inputs['Distance'].default_value = .35; L.new(tc.outputs['Object'], n2.inputs['Vector']); L.new(n2.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal']); L.new(bp.outputs[0], p.inputs['Coat Normal']); me.materials.append(m); return o
CUT = VIEW == 'cut'
ts = [tooth('FJ1257', -10.6, 0, 7.9, .6), tooth('FJ1254', 0, 0, 12.2), tooth('FJ1256', 12.0, 0, 11.6), tooth('FJ1255', -18.1, 0, 7.4, .4), tooth('FJ1256', 23.4, 0, 11.0)]; gum(ts)
CZ = -10.2
if CUT: # open the gum and bone below the neck: roots in section
    bone = flat('bone', (.93, .74, .52), .5, .3, 0, 1., 1.4); capm = flat('cap', (.97, .80, .55), .4, .3); go = D.objects['gum']; me = go.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); wob = lambda x: CZ+.35*math.sin(x*.9)+.2*math.sin(x*2.1+1)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < .0 and v.co.z < wob(v.co.x) or v.co.y < -9.2], context='VERTS'); bm.to_mesh(me); bm.free(); sm = go.modifiers.new('t', 'SOLIDIFY'); sm.thickness = 1.5; sm.offset = -1
    box = D.meshes.new('box'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(box); bm.free(); bo = D.objects.new('box', box); sc.collection.objects.link(bo); bo.scale = (90, 30, 30); bo.location = (0, -15, CZ+.3-15); bo.hide_render = True; box.materials.append(capm)
    for t in ts: t.data.materials.append(capm); b = t.modifiers.new('b', 'BOOLEAN'); b.object = bo; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.material_mode = 'TRANSFER'
    xs = np.linspace(-34, 34, 140); zs = np.linspace(CZ+1.5, -34, 90); pl = D.meshes.new('pl'); pl.from_pydata([(x, .06, z) for x in xs for z in zs], [], [(i*90+j, (i+1)*90+j, (i+1)*90+j+1, i*90+j+1) for i in range(139) for j in range(89)]); po = D.objects.new('bone', pl); sc.collection.objects.link(po); pl.materials.append(bone)
    N, L = nodes(bone); p = N['Principled BSDF']; vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.5; rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.42, .10, .07, 1); rp.color_ramp.elements[0].position = .04; rp.color_ramp.elements[1].color = (.95, .76, .55, 1); rp.color_ramp.elements[1].position = .36; tc = N.new('ShaderNodeTexCoord'); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .9; mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = (.9, .9, .9); L.new(tc.outputs['Object'], ns.inputs['Vector']); L.new(ns.outputs['Color'], mx.inputs[0]); L.new(tc.outputs['Object'], mx.inputs[2]); L.new(mx.outputs[0], vo.inputs['Vector']); L.new(vo.outputs['Distance'], rp.inputs[0]); L.new(rp.outputs[0], p.inputs['Base Color'])
def area(loc, tgt, size, e, col=(1, 1, 1)): l = D.objects.new('a', D.lights.new('a', 'AREA')); l.data.size = size; l.data.energy = e; l.data.color = col; l.location = loc; l.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
area((-22, -38, 42), (0, 0, -2), 16, 26000, (1, .97, .93)); area((34, -20, 26), (3, 0, -3), 10, 8000, (.9, .95, 1)); area((6, 40, 30), (0, 0, -2), 20, 14000, (.85, .92, 1)); area((0, -60, -14), (0, 0, -8), 26, 5000, (1, .85, .8))
if CUT: area((-8, -64, -22), (0, 0, -18), 22, 15000, (1, .95, .88))
w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .035, .08, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
VW = {'side': ((6, -96, 34), (6.1, 0, -6.6), 72), 'whole': ((0, -100, 20), (0, 0, -10.6), 90), 'cut': ((0, -100, 20), (0, 0, -10.6), 90), 'top': ((3, -66, 72), (.6, 0, -6.6), 92)}; loc, tgt, lens = VW[VIEW]
cam = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = loc; cam.rotation_euler = (Vector(loc)-Vector(tgt)).to_track_quat('Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_end = 999
print('built', time.time()-T0); sc.render.engine = 'CYCLES'; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.film_transparent = True; sc.render.resolution_x = 1152; sc.render.resolution_y = 2048; sc.render.resolution_percentage = PCT; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .5
sc.render.filepath = os.path.abspath(f'{VIEW}.png'); bpy.ops.render.render(write_still=True); pass
if CUT: # a flat map of the cut root faces
    for m in D.materials:
        if not m.node_tree: continue
        N, L = nodes(m); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1) if m.name == 'cap' else (0, 0, 0, 1); L.new(e.outputs[0], [n for n in N if n.type == 'OUTPUT_MATERIAL'][0].inputs[0])
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.render.filepath = os.path.abspath('cutmap.png'); bpy.ops.render.render(write_still=True)
