import sys
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'lib_fine.py')).read())
W,H,SPP,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];SUN=float(sys.argv[5]) if len(sys.argv)>5 else 1
def vessel(out,inn,loc,liq=None,lv=0):
    lathe('gl',[(e,0)]+out+inn[::-1]+[(e,inn[0][1])],glass,loc)
    if liq:
        p=[]
        for i,(x,z) in enumerate(inn):
            if z<=lv:p.append((x+.004,z-(.004 if i==0 else 0)))
            else:
                x0,z0=inn[i-1];t=(lv-z0)/(z-z0);R=x0+(x-x0)*t;k=min(1,R/.35);p.append((R+.004,lv+.045*k));p+=[(R-.012*k,lv+.02*k),(R-.035*k,lv+.006*k),(R*.8,lv)];break
        lathe('lq',[(e,p[0][1])]+p+[(e,lv)],liq,loc,r=.008)
steel=mat('st2',Base_Color=(.78,.79,.82,1),Metallic=1,Roughness=.14)
FONT=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf')
nv=mat('nv',Base_Color=lin('#f8480c'),Roughness=.38);whp=mat('whp',Base_Color=(.86,.86,.85,1),Roughness=.4);inkm=mat('inkm',Base_Color=lin('#141d40'),Roughness=.6)
def wrap(s,size,r,z,ang,m,loc=(0,0,0),ext=0):
    c=bpy.data.curves.new('tx','FONT');c.body=s;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.font=FONT;c.resolution_u=6
    o=bpy.data.objects.new('tx',c);C.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o);bpy.data.objects.remove(o)
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);x0=min(v.co.x for v in bm.verts);x1=max(v.co.x for v in bm.verts);k=x0
    while k<x1:
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(k,0,0),plane_no=(1,0,0));k+=r*.06
    bm.to_mesh(me);bm.free()
    for v in me.vertices:
        a=-math.pi/2+ang+v.co.x/r;v.co=(r*math.cos(a),r*math.sin(a),z+v.co.y)
    me.materials.clear();me.materials.append(m);q=bpy.data.objects.new('tx',me);q.location=loc;C.objects.link(q);return q
FONT=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf')
def bottle(x,y,s,code,liq):
    vessel([(.52*s,0),(.56*s,.07*s),(.56*s,1.62*s),(.27*s,2.02*s),(.27*s,2.28*s)],[(.49*s,.07*s),(.52*s,.12*s),(.52*s,1.62*s),(.23*s,2.02*s),(.23*s,2.28*s)],(x,y,0),liq,1.42*s)
    lathe('cp',[(e,2.16*s),(.33*s,2.16*s),(.33*s,2.52*s),(e,2.52*s)],nv,(x,y,0),96,.03)
    v=[];f=[];n=40;rr=.565*s
    for i in range(n+1):
        a_=-math.pi/2-1.05+2.1*i/n
        for z in(.42*s,1.22*s):v.append((rr*math.cos(a_),rr*math.sin(a_),z))
        if i:b_=2*i;f.append((b_-2,b_,b_+1,b_-1))
    obj('lb',v,f,whp,True,(x,y,0));wrap(code,.46*s,rr*1.006,.83*s,0,inkm,(x,y,0))

def cube(sz,loc,rz,m,bw):
    x,y,z=[q/2 for q in sz];v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    o=obj('cube',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False,loc);o.rotation_euler=(0,0,rz);md=o.modifiers.new('b','BEVEL');md.width=bw;md.segments=4;return o
kraft=mat('kr',Base_Color=(.42,.25,.12,1),Roughness=.85);bump(kraft,60,.12);orm=mat('orm',Base_Color=lin('#f8480c'),Roughness=.5);lbl=mat('lbl',Base_Color=lin('#7f8cc0'),Roughness=.6)
B0=set(C.objects)
W2,D2,H2,t2=2.1,1.5,.80,.05
cube((W2,t2,H2),(0,-D2/2,H2/2),0,kraft,.008);cube((W2,t2,H2),(0,D2/2,H2/2),0,kraft,.008);cube((t2,D2,H2),(-W2/2,0,H2/2),0,kraft,.008);cube((t2,D2,H2),(W2/2,0,H2/2),0,kraft,.008);cube((W2,D2,t2),(0,0,.03),0,kraft,.008)
for sx in(-1,1):
    o=cube((.70,D2,.035),(sx*(W2/2+.30),0,H2+.17),0,kraft,.006);o.rotation_euler=(0,-sx*.52,0)
obj('lab',[(-.5,-D2/2-.03,.18),(.5,-D2/2-.03,.18),(.5,-D2/2-.03,.62),(-.5,-D2/2-.03,.62)],[(0,1,2,3)],whp,False);obj('lab2',[(-.42,-D2/2-.032,.45),(.16,-D2/2-.032,.45),(.16,-D2/2-.032,.54),(-.42,-D2/2-.032,.54)],[(0,1,2,3)],orm,False);obj('lab3',[(-.42,-D2/2-.032,.27),(.38,-D2/2-.032,.27),(.38,-D2/2-.032,.33),(-.42,-D2/2-.032,.33)],[(0,1,2,3)],lbl,False)
b4=set(C.objects);bottle(-.42,.1,.92,'17',oil);bottle(.52,.15,.78,'17',jet)
for o in C.objects:
    if o not in b4:o.location.z+=.52

P=bpy.data.objects.new('BX',None);C.objects.link(P)
for o in C.objects:
    if o not in B0 and o is not P and o.parent is None:o.parent=P
P.scale=(1.3,1.3,1.3);P.rotation_euler=(0,0,.30);P.location=(-.3,.1,0)
bottle(2.55,.35,1.02,'23',jet);bottle(-3.2,.9,.92,'08',water)
fl=mat('fl',Base_Color=(.008,.013,.045,1),Roughness=.13)
obj('floor',[(-60,-30,0),(60,-30,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],fl,False)
sun=emis('sun',lin('#f8480c'),1.0);t=sun.node_tree;lp=t.nodes.new('ShaderNodeLightPath');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=2.6*SUN;mr.inputs['To Max'].default_value=1.0*SUN
t.links.new(lp.outputs['Is Camera Ray'],mr.inputs['Value']);t.links.new(mr.outputs[0],[q for q in t.nodes if q.type=='EMISSION'][0].inputs[1])
n=160;r=2.7;SUN and obj('disc',[(r*math.cos(2*math.pi*i/n),0,r*math.sin(2*math.pi*i/n)) for i in range(n)],[tuple(range(n))],sun,False,(0,5.2,2.5))
def area(loc,tgt,sx,sy,p,c):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=p;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;C.objects.link(o)
area((-7,-1.5,4),(-1,0,1),1.2,6,520,(.62,.74,1));area((8.5,1.5,5.5),(0,0,1),1.0,6,560,(.70,.80,1));area((0,-5,7.5),(-.5,0,.5),6,2,330,(1,.93,.88));area((-.5,3.5,7),(-.5,0,1),5,1,260*max(SUN,.15),(1,.55,.3))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.010,.018,.075,1);bg.inputs[1].default_value=1
cam=bpy.data.cameras.new('c');cam.lens=56;co=bpy.data.objects.new('c',cam);co.location=(0,-16.6,2.9);co.rotation_euler=(Vector((0,0,1.75))-co.location).to_track_quat('-Z','Y').to_euler();cam.shift_x=.2;C.objects.link(co);S.camera=co
cam.dof.use_dof=True;cam.dof.focus_distance=16.3;cam.dof.aperture_fstop=1.4
R=S.render;R.engine='CYCLES';R.resolution_x=W;R.resolution_y=H;R.filepath=OUT;cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=18;cy.transmission_bounces=18;cy.glossy_bounces=6;cy.diffuse_bounces=3;cy.sample_clamp_indirect=6;cy.use_adaptive_sampling=True
S.view_settings.view_transform='Standard'
bpy.ops.render.render(write_still=True)
