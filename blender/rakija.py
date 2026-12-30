"""Shot 8 hero: a čokanjčić (traditional small Serbian brandy glass, ~60 ml: slightly tapered, 4.2 cm tall, 4.0 cm top,
3.2 cm bottom, 1.5 mm wall, 6 mm solid base) of amber rakija filled to two thirds, three bloom-covered plums beside it on a
light linen runner over a dark oak table, a warm grey-beige plaster wall behind. The far rim of the glass, seen from ~6 deg
above, is the film's arc: the camera is aimed so the rim's apex lands at 50.5 % of the frame height (RIM_TARGET_Y), then
orbits the glass ~8 deg over the shot at constant speed, look-at locked. lock.detect locks the lit inner lip of the rim,
~0.5 mm below the crest, so the crest itself is aimed LIP higher and the detector reads 0.505 on the final frames.
Run: blender -b --factory-startup --python blender/rakija.py -- <outdir> <count> [--samples N] [--scale S] [--start F]
Writes <outdir>/<NNNN>.png (1920x1080 RGBA, 24 fps, Cycles, AgX Medium High Contrast), numbered from F (default 0);
--samples default 256, --scale is the resolution percentage / 100 (0.5 = quick test). Self-contained: glass and rakija are
spun profiles (bmesh), nothing is loaded. The glass spans ~38 % of the width: a 4.2 cm glass cannot sit whole under the
50.5 % line if drawn wider (its screen height from the rim apex to the near foot is 1.2x its width, and the frame below
the line is only 0.495 H), so at 38 % the base is cropped but the amber body and the plums read. The camera is at 6 deg,
not 10-12: at 11.5 the rim is ~2.5x too curved for lock.detect's parabolas (sag <= 0.6), which then locked the liquid
line; the bright line along the rim comes from an overhead panel that Cycles light-links to the glass alone."""
import bpy,bmesh,sys,math,os,random
import numpy as np
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def opt(k,d):return type(d)(args[args.index(k)+1]) if k in args else d
if len(args)<2:sys.exit(__doc__)
OUT,COUNT=args[0],int(args[1]);SAMPLES=opt('--samples',256);SCALE=opt('--scale',1.0);START=opt('--start',0)
RIM_TARGET_Y=.505                        # apex of the far rim, fraction of frame height from the top (lock.LINE)
LIP=.003                                 # lock.detect reads the lit inner lip this far below the crest: aim the crest higher by LIP
H,RT,RB,WALL,BASE=.042,.020,.016,.0015,.006   # glass height, top / bottom radius, wall, solid base (metres)
LZ=BASE+(H-BASE)*2/3                     # rakija level: two thirds of the cavity
ELEV,LENS=math.radians(6),100             # camera: elevation above the look-at point, focal length (mm). 6 deg, not 11.5: at 11.5 the rim is
camd=.40                                 # 4x too curved for lock.detect's parabolas (sag <= 0.6), which then lock the liquid line
CAMD=camd                                 # horizontal distance from the glass axis: ~38 % of the frame width at 100 mm
TURN=math.radians(-8)                    # camera orbit over the shot, constant angular speed (toward camera-left)
PLUM=.016                                # plum radius (metres)

bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
    for d in pr.devices:d.use=True
    if any(d.type!='CPU' for d in pr.devices):S.cycles.device='GPU'
except Exception as e:print('cycles: CPU (no GPU)',e)
S.cycles.samples=SAMPLES;S.cycles.use_denoising=True
S.cycles.max_bounces=16;S.cycles.transmission_bounces=16;S.cycles.glossy_bounces=8;S.cycles.transparent_max_bounces=16
S.render.resolution_x,S.render.resolution_y=1920,1080;S.render.resolution_percentage=int(round(SCALE*100))
S.render.fps=24;S.frame_start,S.frame_end=START,START+COUNT-1
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='8'
print('device',S.cycles.device,'samples',SAMPLES,'scale',SCALE,flush=True)

# ---------- node helpers
def nodes(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    return m,nt,nt.nodes.new('ShaderNodeOutputMaterial')
def M(nt,op,a,b=None,c=None):
    x=nt.nodes.new('ShaderNodeMath');x.operation=op
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):x.inputs[i].default_value=v
        else:nt.links.new(v,x.inputs[i])
    return x.outputs[0]
def MIXC(nt,f,a,b):
    x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';nt.links.new(f,x.inputs[0])
    for i,v in ((6,a),(7,b)):
        if isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
        else:nt.links.new(v,x.inputs[i])
    return x.outputs[2]
def bump(nt,bsdf,height,strength,dist):
    bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=dist
    nt.links.new(height,bp.inputs['Height']);nt.links.new(bp.outputs[0],bsdf.inputs['Normal'])
def noise(nt,tc,scale,detail=5):
    nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=scale;nz.inputs['Detail'].default_value=detail
    nt.links.new(tc.outputs['Object'],nz.inputs['Vector']);return nz.outputs['Fac']
def obj_space(nt):
    tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Object'],sep.inputs[0])
    return tc,sep
def mesh_obj(name,bm,mat):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);o.data.materials.append(mat);return o
def spun(name,pts,mat,seg=128):
    """Solid of revolution round Z from a (r, z) profile; r == 0 becomes a pole. Returns the object."""
    bm=bmesh.new();vs=[bm.verts.new((r,0,z)) for r,z in pts];[bm.edges.new((vs[i],vs[i+1])) for i in range(len(vs)-1)]
    bmesh.ops.spin(bm,geom=bm.verts[:]+bm.edges[:],cent=(0,0,0),axis=(0,0,1),dvec=(0,0,0),angle=2*math.pi,steps=seg,use_merge=True)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);return mesh_obj(name,bm,mat)

# ---------- glass: outer wall up, half-torus rim, inner wall down, fillet into the floor; rakija a hair inside the cavity
def r_out(z):return RB+(RT-RB)*z/H
def glass_profile():
    pts=[(0,0),(RB-.0012,0)]
    for i in range(1,7):a=-math.pi/2+math.pi/2*i/6;pts.append((RB-.0012+.0012*math.cos(a),.0012+.0012*math.sin(a)))   # foot bevel
    rr=WALL/2
    for i in range(1,13):z=(H-rr)*i/12;pts.append((r_out(z),z))                                                        # outer wall
    for i in range(1,13):a=math.pi*i/12;pts.append((RT-rr+rr*math.cos(a),H-rr+rr*math.sin(a)))                       # rounded rim
    for i in range(11,0,-1):z=BASE+.0015+(H-rr-BASE-.0015)*i/12;pts.append((r_out(z)-WALL,z))                        # inner wall
    for i in range(1,7):a=math.pi/2*i/6;cx=r_out(BASE+.0015)-WALL-.0015;pts.append((cx+.0015*math.sin(a),BASE+.0015-.0015*math.cos(a)))
    pts.append((0,BASE));return pts
def liquid_profile():
    g=.00015;rl=r_out(LZ)-WALL-g
    def rz(z):return r_out(z)-WALL-g
    pts=[(0,BASE+g),(.012,BASE+g)]                                                    # floor, then the wall up to the level
    for i in range(0,7):a=math.pi/2*i/6;cx=rz(BASE+g+.0015);pts.append((cx+.0015*math.sin(a),BASE+g+.0015-.0015*math.cos(a)))
    for i in range(1,13):z=BASE+g+.0015+(LZ-BASE-g-.0015)*i/12;pts.append((rz(z),z))
    pts.append((0,LZ));return pts                                                # flat top
def glass_mat():
    m,nt,out=nodes('glass');b=nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value=(.90,.97,.93,1);b.inputs['Roughness'].default_value=.02
    b.inputs['IOR'].default_value=1.5;b.inputs['Transmission Weight'].default_value=1.0
    nt.links.new(b.outputs[0],out.inputs[0]);return m
def rakija_mat():
    m,nt,out=nodes('rakija');b=nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value=(1.0,.68,.26,1);b.inputs['Roughness'].default_value=.0
    b.inputs['IOR'].default_value=1.36;b.inputs['Transmission Weight'].default_value=1.0
    va=nt.nodes.new('ShaderNodeVolumeAbsorption');va.inputs['Color'].default_value=(.78,.40,.10,1);va.inputs['Density'].default_value=130
    nt.links.new(va.outputs[0],out.inputs['Volume']);nt.links.new(b.outputs[0],out.inputs[0]);return m
glass=spun('glass',glass_profile(),glass_mat());rakija=spun('rakija',liquid_profile(),rakija_mat())
TOP=[glass.matrix_world@v.co for v in glass.data.vertices if v.co.z>H-.0004]   # the rim ring: the arc
print('glass verts',len(glass.data.vertices),'rim verts',len(TOP),flush=True)

# ---------- plums: oblate spheres, dark skin under a pale wax bloom that thickens toward the silhouette
def plum_mat():
    m,nt,out=nodes('plum');b=nt.nodes.new('ShaderNodeBsdfPrincipled');tc,sep=obj_space(nt)
    lw=nt.nodes.new('ShaderNodeLayerWeight');lw.inputs['Blend'].default_value=.35
    nz=noise(nt,tc,70,4)
    bloom=M(nt,'MINIMUM',M(nt,'MULTIPLY',M(nt,'POWER',lw.outputs['Fresnel'],1.8),M(nt,'MULTIPLY_ADD',nz,1.1,.45)),1)
    nt.links.new(MIXC(nt,bloom,(.035,.012,.060),(.32,.36,.44)),b.inputs['Base Color'])
    nt.links.new(M(nt,'SUBTRACT',.55,M(nt,'MULTIPLY',bloom,.15)),b.inputs['Roughness'])
    bump(nt,b,noise(nt,tc,350,4),.12,.0002);nt.links.new(b.outputs[0],out.inputs[0]);return m
def stem_mat():
    m,nt,out=nodes('stem');b=nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value=(.12,.07,.03,1);b.inputs['Roughness'].default_value=.7
    nt.links.new(b.outputs[0],out.inputs[0]);return m
def plum(name,phi,rad,tilt,mat,st=None):
    """A plum resting on the runner at polar (phi, rad); tilt (radians) leans its stem end outward. st: stem material or None."""
    c=Vector((rad*math.cos(phi),rad*math.sin(phi),PLUM*.92));rot=Matrix.Rotation(tilt,3,Vector((-math.sin(phi),math.cos(phi),0)))
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=PLUM)
    bmesh.ops.scale(bm,vec=(1,1,.92),verts=bm.verts);bmesh.ops.rotate(bm,cent=(0,0,0),matrix=rot,verts=bm.verts)
    bmesh.ops.translate(bm,vec=c,verts=bm.verts);mesh_obj(name,bm,mat)
    if st is None:return
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=.0009,radius2=.0005,depth=.012)
    bmesh.ops.translate(bm,vec=(0,0,.014),verts=bm.verts);bmesh.ops.rotate(bm,cent=(0,0,0),matrix=rot,verts=bm.verts)
    bmesh.ops.translate(bm,vec=c,verts=bm.verts);mesh_obj(name+'_stem',bm,st)
PM,SM=plum_mat(),stem_mat()
plum('plum_left',math.radians(128),.047,math.radians(12),PM)     # beside the glass, a little behind its axis
plum('plum_right',math.radians(52),.047,math.radians(-12),PM,SM)  # beside the glass, the one with a stem
plum('plum_back',math.radians(62),.060,math.radians(-8),PM)          # behind it to the right, toward the wall

# ---------- linen runner (warm off-white, ~1 mm weave) on a dark oak table, plaster wall behind
def linen():
    m,nt,out=nodes('linen');b=nt.nodes.new('ShaderNodeBsdfPrincipled');tc,sep=obj_space(nt)
    def weave(d):
        w=nt.nodes.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction=d
        for k,v in (('Scale',900),('Distortion',.8),('Detail',2)):w.inputs[k].default_value=v
        nt.links.new(tc.outputs['Object'],w.inputs['Vector']);return w.outputs['Fac']
    h=M(nt,'ADD',M(nt,'MULTIPLY',weave('X'),.5),M(nt,'MULTIPLY',weave('Y'),.5))
    f=M(nt,'ADD',M(nt,'MULTIPLY',noise(nt,tc,9),.75),M(nt,'MULTIPLY',h,.25))
    nt.links.new(MIXC(nt,f,(.56,.51,.42),(.74,.69,.59)),b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.9;bump(nt,b,h,.5,.0006)
    nt.links.new(b.outputs[0],out.inputs[0]);return m
def oak():
    m,nt,out=nodes('oak');b=nt.nodes.new('ShaderNodeBsdfPrincipled');tc,sep=obj_space(nt)
    w=nt.nodes.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='Y';w.inputs['Scale'].default_value=40;w.inputs['Distortion'].default_value=6;w.inputs['Detail'].default_value=4
    nt.links.new(tc.outputs['Object'],w.inputs['Vector'])
    nt.links.new(MIXC(nt,M(nt,'ADD',M(nt,'MULTIPLY',w.outputs['Fac'],.6),M(nt,'MULTIPLY',noise(nt,tc,30),.4)),(.055,.032,.018),(.13,.085,.045)),b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.45;bump(nt,b,noise(nt,tc,200),.15,.0003)
    nt.links.new(b.outputs[0],out.inputs[0]);return m
def plaster():
    m,nt,out=nodes('plaster');b=nt.nodes.new('ShaderNodeBsdfPrincipled');tc,sep=obj_space(nt)
    # warm grey-beige, darkening to a soft pool (world x = 0, z = rim height, ~11 cm radius) behind the glass so the rim reads as a line
    geo=nt.nodes.new('ShaderNodeNewGeometry');w=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(geo.outputs['Position'],w.inputs[0]);x,z=w.outputs['X'],w.outputs['Z']
    d=M(nt,'SQRT',M(nt,'ADD',M(nt,'MULTIPLY',x,x),M(nt,'MULTIPLY',M(nt,'SUBTRACT',z,.045),M(nt,'SUBTRACT',z,.045))))
    dark=M(nt,'MINIMUM',M(nt,'MULTIPLY',d,8),1)                       # 1 at the pool's centre, 0 beyond ~12 cm
    base=MIXC(nt,noise(nt,tc,6),(.40,.35,.29),(.52,.47,.40))
    fac=M(nt,'SUBTRACT',1,M(nt,'POWER',M(nt,'SUBTRACT',1,dark),2))        # 1 at the centre -> the darker tone
    nt.links.new(MIXC(nt,fac,(.19,.165,.135),base),b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=0;bump(nt,b,noise(nt,tc,60),.2,.0006)
    nt.links.new(b.outputs[0],out.inputs[0]);return m
def plane(name,size,loc,rot,mat):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.data.materials.append(mat);return o
plane('table',4,(0,0,-.0005),(0,0,0),oak())
plane('runner',1,(0,0,0),(0,0,0),linen());bpy.context.object.scale=(.07,.9,1)   # 7 cm wide strip running back to the wall (unit plane: scale = width)
plane('wall',4,(0,.09,1.9),(math.pi/2,0,0),plaster())   # 9 cm behind the glass: its base sits at the very bottom of the frame, mostly hidden by the plums

# ---------- camera: solve the look-at height so the far rim's crest sits on the line, then orbit at constant speed
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam
cam.data.lens=LENS;cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL'
def place(theta,tz):
    cam.location=(CAMD*math.sin(theta),-CAMD*math.cos(theta),tz+CAMD*math.tan(ELEV))
    cam.rotation_euler=(Vector((0,0,tz))-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
def crest(theta=0):
    bpy.context.view_layer.update();return 1-max(world_to_camera_view(S,cam,v).y for v in TOP)
lo,hi=0.,.3
for _ in range(40):
    mid=(lo+hi)/2;place(0,mid)
    if crest()>RIM_TARGET_Y-LIP:hi=mid
    else:lo=mid
TZ=(lo+hi)/2;place(0,TZ)
xs=[world_to_camera_view(S,cam,v).x for v in TOP]
print(f'look-at z {TZ:.4f} m; rim apex at frame 0: {crest():.4f} of frame height (crest aimed at {RIM_TARGET_Y-LIP:.3f}; lock.detect reads the lit lip {LIP} lower -> {RIM_TARGET_Y}); glass spans {max(xs)-min(xs):.3f} of the width',flush=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
for i in range(COUNT):
    f=START+i;place(TURN*i/max(1,COUNT-1),TZ);cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
apex=[]
for i in range(COUNT):
    S.frame_set(START+i);apex.append(crest())
print(f'rim apex over the shot: min {min(apex):.4f}  max {max(apex):.4f}  (target {RIM_TARGET_Y})',flush=True)

# ---------- light: warm key at camera-left (4500 K) laying a highlight line along the rim, weak cool fill right, dim world
def area(name,az,dist,z,size,power,k,sy=None,spec=False):
    L=bpy.data.lights.new(name,'AREA');L.shape='RECTANGLE' if sy else 'SQUARE';L.size=size;L.energy=power
    if sy:L.size_y=sy
    if spec:L.diffuse_factor=0;L.transmission_factor=0;L.volume_factor=0   # reflection only: lights nothing diffusely
    try:L.use_temperature=True;L.temperature=k
    except Exception:L.color=(1,.92,.84)
    o=bpy.data.objects.new(name,L);S.collection.objects.link(o);o.location=(dist*math.sin(az),-dist*math.cos(az),z)
    o.rotation_euler=(Vector((0,0,.03))-o.location).to_track_quat('-Z','Y').to_euler();return o
area('key',math.radians(-55),.55,.55,.35,8,4500,sy=.9)
area('fill',math.radians(75),.9,.5,1.0,1.5,6500)
rim=area('rim',0,.0,.40,.30,40,5000,sy=.30,spec=True)   # panel overhead: the broad bright line along the far rim's inner lip.
rimlc=bpy.data.collections.new('rimlit');rimlc.objects.link(glass);rim.light_linking.receiver_collection=rimlc   # reaches the glass only
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True
bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.95,.97,1,1);bg.inputs[1].default_value=.06

os.makedirs(OUT,exist_ok=True)
for i in range(COUNT):
    f=START+i;S.frame_set(f);S.render.filepath=os.path.join(OUT,f'{f:04d}.png');bpy.ops.render.render(write_still=True);print('frame',f,flush=True)
