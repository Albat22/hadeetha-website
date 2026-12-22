import sys
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'lib.py')).read())
W,H,SPP,OUT,MODE=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
R=S.render;MB=20
def absorb(n,c,d,ior=1.46):
    m=glassy(n,(1,1,1,1),ior);t=m.node_tree;a=t.nodes.new('ShaderNodeVolumeAbsorption');a.inputs[0].default_value=c;a.inputs[1].default_value=d
    o=[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0];t.links.new(a.outputs[0],o.inputs['Volume']);return m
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
def cube(sz,loc,rz,m,bw):
    x,y,z=[q/2 for q in sz];v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    o=obj('cube',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False,loc);o.rotation_euler=(0,0,rz);md=o.modifiers.new('b','BEVEL');md.width=bw;md.segments=4;return o
def area(loc,tgt,sx,sy,p,c=(1,1,1),gl=True):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=p;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=gl;C.objects.link(o)
def world(c,s=1):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(*c,1);bg.inputs[1].default_value=s
def camera(loc,tgt,lens,sy=0):
    cam=bpy.data.cameras.new('c');cam.lens=lens;cam.sensor_fit='HORIZONTAL';cam.shift_y=sy;cam.clip_end=500;co=bpy.data.objects.new('c',cam);co.location=loc;co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();C.objects.link(co);S.camera=co;return cam
steel=mat('st2',Base_Color=(.78,.79,.82,1),Metallic=1,Roughness=.14)
OR='#f8480c'
if MODE=='hero':
    oil=absorb('oil',(1,.47,.02,1),4);ink=mat('ink',Base_Color=(.02,.035,.16,1),Roughness=.5)
    Z=[.4,-.7,.9,-5.6,.2,-1.2,.7,-.3,1.3,.35,-.9,.6,-.2]
    for i,q in enumerate(Z):
        x=(i-6)*1.12;lv=2.35+q*.15;L=(x,0,0)
        vessel([(.53,0),(.53,.06),(.43,.13),(.40,.20),(.40,3.86),(.45,3.93)],[(.35,.27),(.35,3.86),(.41,3.93)],L)
        lathe('lq',[(e,.266),(.354,.266),(.354,lv+.05),(.343,lv+.024),(.322,lv+.008),(.28,lv),(e,lv)],oil,L,r=.008)
        v=[];f=[]
        for k in range(33):
            z=.55+k*.095;big=k%5==0;a0,a1=(-.62,-.02) if big else (-.62,-.26);m=10
            for j in range(m+1):
                a=-math.pi/2+a0+(a1-a0)*j/m
                for d in(-.005,.005):v.append((.4035*math.cos(a),.4035*math.sin(a),z+d))
                if j:n=len(v);f.append((n-4,n-2,n-1,n-3))
            if big and k:wrap(str(k//5*10),.115,.404,z,.26,ink,L)
        obj('tk',v,f,ink,False,L)
    m=bpy.data.materials.new('bg');m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    co=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['From Max'].default_value=12
    cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='EASE';cr.color_ramp.elements.new(.4)
    for e_,(p,c) in zip(cr.color_ramp.elements,[(0,'#ffffff'),(.36,'#f6f7fc'),(1,'#dbe1f3')]):e_.position=p;e_.color=lin(c)
    em=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial')
    for a,b in((co.outputs['Object'],sp.inputs[0]),(sp.outputs['Z'],mr.inputs['Value']),(mr.outputs[0],cr.inputs[0]),(cr.outputs[0],em.inputs[0]),(em.outputs[0],o.inputs[0])):t.links.new(a,b)
    obj('bg',[(-17,9,0),(17,9,0),(17,9,14),(-17,9,14)],[(0,1,2,3)],m,False)
    obj('floor',[(-60,-30,0),(60,-30,0),(60,9,0),(-60,9,0)],[(0,1,2,3)],mat('fl',Base_Color=(.012,.019,.075,1),Roughness=.09),False)
    area((-13,-9,5),(0,0,2),1,9,500,(.85,.9,1));area((13,-9,5),(0,0,2),1,9,500,(.85,.9,1))
    world((.012,.02,.08));camera((0,-26.2,2.35),(0,0,2.35),70,.083)
if MODE=='kg':
    om=mat('or',Base_Color=lin(OR),Roughness=.55);p=[]
    v=[];f=[];prof=[(-30,0),(4,0)]+[(4+4*math.sin(a*math.pi/40),4-4*math.cos(a*math.pi/40)) for a in range(1,21)]+[(8,40)]
    for y,z in prof:v+=[(-60,y,z),(60,y,z)]
    for i in range(len(prof)-1):f.append((2*i,2*i+1,2*i+3,2*i+2))
    obj('cyc',v,f,om,True)
    lathe('w',[(e,0),(1.0,0),(1.0,2.1),(.98,2.16),(.42,2.36),(.34,2.62),(.60,2.82),(.60,3.12),(.42,3.24),(e,3.26)],steel,(0,0,0),220,.09)
    dk=mat('dk',Base_Color=(.05,.05,.06,1),Metallic=.6,Roughness=.5);wrap('20 kg',.50,1.003,1.16,.0,dk)
    lathe('ring',[(1.0,.28),(1.004,.28),(1.004,.30),(1.0,.30)],dk,(0,0,0),220,.0005)
    area((-6,-5,7),(0,0,1.3),3,5,560,(1,.98,.96));area((6,-3,3),(0,0,1.4),1,6,260);area((0,2,9),(0,0,1),5,3,260)
    world((1,1,1),.62);S.world.cycles_visibility.glossy=False;camera((2.75,-17,2.7),(2.75,0,1.52),64)
if MODE=='shelf':
    oil=absorb('oil',(1,.47,.02,1),4);jet=absorb('jet',(1,.80,.25,1),2.2,1.44);water=absorb('wat',(.55,.82,1,1),.35,1.333);blood=absorb('bl',(.6,.01,.008,1),14,1.36)
    con=mat('co',Base_Color=(.42,.43,.45,1),Roughness=.9);bump(con,22,.45,12,.03)
    bit=mat('bit',Base_Color=(.006,.006,.008,1),Roughness=.07,Coat_Weight=1);cap=mat('cap',Base_Color=lin(OR),Roughness=.38);nv=mat('nv',Base_Color=lin('#263674'),Roughness=.4)
    whp=mat('whp',Base_Color=(.9,.9,.88,1),Roughness=.35);reb=mat('rb',Base_Color=(.36,.33,.32,1),Metallic=1,Roughness=.42);bump(reb,30,.25)
    def grp(fn,x,y,z,s):
        b4=set(C.objects);fn();p=bpy.data.objects.new('E',None);C.objects.link(p)
        for o in C.objects:
            if o not in b4 and o is not p and o.parent is None:o.parent=p
        p.location=(x,y,z);p.scale=(s,s,s)
    flask=lambda q,liq,lv:vessel([(.95,0),(.98,.08),(.30,1.75),(.30,2.25),(.37,2.32)],[(.91,.07),(.93,.12),(.25,1.75),(.25,2.25),(.33,2.32)],q,liq,lv)
    beaker=lambda q,liq,lv,r=.62,h=1.5:vessel([(r,0),(r,h),(r+.06,h+.06)],[(r-.05,.06),(r-.05,h),(r+.02,h+.06)],q,liq,lv)
    def rebar(loc,h,r,rz):
        lathe('r',[(e,0),(r,0),(r,h),(e,h)],reb,loc,64,.012).rotation_euler=(0,0,rz);v=[];f=[];n=0;m=12
        for side in(0,1):
            z=.08
            while z<h-.1:
                for i in range(m+1):
                    a=side*math.pi+.18+(math.pi-.36)*i/m;zz=z+.10*i/m;am=math.sin(math.pi*i/m)**.5*r*.13
                    for(dr,dz)in((-.01,-.022),(am,-.008),(am,.008),(-.01,.022)):v.append(((r+dr)*math.cos(a),(r+dr)*math.sin(a),zz+dz))
                    if i:
                        b=n+i*4
                        for q in range(3):f.append((b-4+q,b+q,b+q+1,b-3+q))
                n+=(m+1)*4;z+=.115
        obj('ribs',v,f,reb,True,loc).rotation_euler=(0,0,rz)
    def scatter(m,scl,N,cx,cy,rad,z0,hh,jit=0,flat=False):
        g=lathe('gr',[(e,-1)]+[(math.cos(a*math.pi/20),math.sin(a*math.pi/20)) for a in range(-9,10)]+[(e,1)],m,(0,0,-90),20,.001)
        for i in range(N):
            a=random.random()*6.283;q=math.sqrt(random.random());r=q*rad;top=hh if flat else z0+hh*(1-q**1.7)+.04
            o=bpy.data.objects.new('g',g.data);o.location=(cx+r*math.cos(a),cy+r*math.sin(a),z0+(top-z0)*random.random()**.35);k=1+jit*(random.random()-.5);o.scale=[s*k for s in scl];o.rotation_euler=(1.2+random.random()*.8,random.random()*.6,random.random()*6.28);C.objects.link(o)
    def petrol():
        vessel([(.62,0),(.62,.09),(.44,.16),(.42,.22),(.42,3.4),(.49,3.48)],[(.37,.29),(.37,3.4),(.45,3.48)],(-.95,.1,0),oil,2.5);flask((.55,0,0),jet,.95)
    def constr():
        cube((1.5,1.5,1.5),(-.7,.1,.75),.35,con,.035);cube((1.05,1.05,1.05),(-.62,.12,2.03),-.2,con,.03)
        asp=mat('asp',Base_Color=(.035,.035,.038,1),Roughness=.7);bump(asp,16,1,8,.06);lathe('core',[(e,0),(.52,0),(.52,1.25),(e,1.25)],asp,(.85,-.1,0),200,.03);0
        t=asp.node_tree;N_=t.nodes.new;co=N_('ShaderNodeTexCoord');vo=N_('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=9.5
        th=N_('ShaderNodeValToRGB');th.color_ramp.elements[0].position=.40;th.color_ramp.elements[1].position=.46;th.color_ramp.elements[0].color=(1,1,1,1);th.color_ramp.elements[1].color=(0,0,0,1)
        bw=N_('ShaderNodeRGBToBW');gr_=N_('ShaderNodeValToRGB');gr_.color_ramp.elements[0].color=(.05,.05,.055,1);gr_.color_ramp.elements[1].color=(.42,.39,.34,1)
        mx=N_('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(.018,.018,.02,1)
        for a,b in((co.outputs['Object'],vo.inputs['Vector']),(vo.outputs['Distance'],th.inputs[0]),(vo.outputs['Color'],bw.inputs[0]),(bw.outputs[0],gr_.inputs[0]),(th.outputs[0],mx.inputs[0]),(gr_.outputs[0],mx.inputs[7]),(mx.outputs[2],t.nodes['Principled BSDF'].inputs['Base Color'])):t.links.new(a,b)
    def metal():
        for x,y,h,r in((-1.1,.1,3.1,.19),(-.6,.3,2.65,.19),(-.12,.05,2.2,.19)):rebar((x,y,0),h,r,random.random()*3)
        lathe('sp',[(e,0),(.27,0),(.27,.62),(.15,.86),(.15,1.75),(.27,1.99),(.27,2.6),(e,2.6)],steel,(.8,-.1,0),128,.03)
    def water_():
        vessel([(.62,0),(.66,.08),(.66,2.1),(.30,2.6),(.30,2.95)],[(.58,.08),(.61,.13),(.61,2.1),(.25,2.6),(.25,2.95)],(-.65,.1,0),water,1.95);lathe('cp',[(e,2.86),(.36,2.86),(.36,3.2),(e,3.2)],nv,(-.65,.1,0),96,.03);beaker((.85,-.05,0),water,1.0)
    def food():
        wh=mat('wh',Base_Color=(.62,.33,.10,1),Roughness=.5);milk=mat('mk',Base_Color=(.93,.91,.85,1),Roughness=.3,Subsurface_Weight=.2)
        vessel([(1.0,0),(1.03,.34)],[(.95,.05),(.97,.34)],(-.6,-.25,0));scatter(wh,(.034,.030,.072),1700,-.6,-.25,.84,.12,.62)
        vessel([(.42,0),(.46,.06),(.46,1.5),(.25,2.1),(.25,2.45),(.29,2.5)],[(.39,.06),(.42,.11),(.42,1.5),(.21,2.1),(.21,2.45),(.25,2.5)],(1.0,.15,0),milk,1.62)
    def agri():
        pr=mat('pr',Base_Color=(.90,.90,.86,1),Roughness=.55);soil=mat('so',Base_Color=(.045,.024,.014,1),Roughness=.95);gr=mat('gn',Base_Color=(.10,.33,.03,1),Roughness=.45,Subsurface_Weight=.1);bump(soil,14,1,10,.09)
        beaker((-.75,0,0),None,0,.80,1.7);lathe('soil',[(e,.07),(.74,.07),(.74,1.02),(.4,1.10),(e,1.12)],soil,(-.75,0,0),160,.03);scatter(soil,(.05,.05,.045),500,-.75,0,.70,1.0,1.14,1,True)
        for x,y,h,rz in((-1.05,-.1,1.25,.2),(-.62,.12,1.65,1.2),(-.38,-.18,1.05,-.4)):
            lathe('stem',[(e,1.05),(.028,1.05),(.022,1.05+h),(e,1.06+h)],gr,(x,y,0),24,.003)
            for sd in(-1,1):
                v=[];f=[];n=14
                for i in range(n+1):
                    t_=i/n;w_=.17*math.sin(math.pi*t_**.8)*(1-.25*t_);
                    for c_ in(-1,0,1):v.append((sd*(.02+.62*t_),c_*w_,.42*t_-.42*t_*t_+(.05*abs(c_))))
                    if i:
                        b=i*3;f+=[(b-3,b-2,b+1,b),(b-2,b-1,b+2,b+1)]
                l=obj('leaf',v,f,gr,True,(x,y,1.04+h));l.rotation_euler=(0,0,rz);l.modifiers.new('s','SUBSURF').render_levels=2;l.modifiers.new('t','SOLIDIFY').thickness=.012
        vessel([(.72,0),(.74,.26)],[(.68,.05),(.70,.26)],(1.0,-.3,0));scatter(pr,(.055,.055,.055),700,1.0,-.3,.60,.10,.5,.35)
    def chem():
        am=absorb('amb',(.75,.18,.012,1),9,1.47);blk=mat('blk',Base_Color=(.012,.014,.02,1),Roughness=.35)
        for x,y,s,hh in((-.7,.1,1,2.0),(.75,-.1,.78,1.45)):
            r=.66*s;lathe('bo',[(e,0),(r,0),(r,hh),(.27*s,hh+.42*s),(.27*s,hh+.62*s),(e,hh+.62*s)],am,(x,y,0),128,.12*s)
            lathe('cp',[(e,hh+.52*s),(.34*s,hh+.52*s),(.34*s,hh+.95*s),(e,hh+.95*s)],blk,(x,y,0),96,.03)
            v=[];f=[];n=40
            for i in range(n+1):
                a=-math.pi/2-1.0+2.0*i/n
                for z in(hh*.22,hh*.74):v.append((r*1.004*math.cos(a),r*1.004*math.sin(a),z))
                if i:b=2*i;f.append((b-2,b,b+1,b-1))
            obj('lb',v,f,whp,True,(x,y,0));wrap('Al Hadeetha' if 0 else ('H₂SO₄' if s==1 else 'NaOH'),.30*s,r*1.008,hh*.50,0,nv,(x,y,0))
    def calib():
        for x,y,s,t_ in((-1.05,.1,1.05,'5 kg'),(.28,0,.76,'2 kg'),(1.27,-.1,.54,'1 kg')):
            lathe('w',[(e,0),(.62*s,0),(.62*s,1.35*s),(.60*s,1.40*s),(.27*s,1.55*s),(.22*s,1.72*s),(.38*s,1.86*s),(.38*s,2.06*s),(.27*s,2.14*s),(e,2.15*s)],steel,(x,y,0),160,.06*s);wrap(t_,.30*s,.6215*s,.72*s,0,mat('dk',Base_Color=(.05,.05,.06,1),Roughness=.5),(x,y,0))
    def med():
        cube((2.9,.8,.55),(0,0,.275),0,nv,.05)
        for i in range(5):
            p=(-1.12+i*.56,0,.5);vessel([(.19,0),(.19,1.7)],[(.165,.03),(.165,1.7)],p,blood,.95+.13*((i*7)%4));lathe('c',[(e,1.55),(.23,1.55),(.23,2.05),(.19,2.1),(e,2.1)],cap,p,64,.02)
    pl=mat('pl',Base_Color=lin('#1b2860'),Roughness=.45)
    X=(4.6,0,-4.6);F=((petrol,constr,metal),(water_,food,agri),(chem,calib,med))
    for r_,fs in enumerate(F):
        z=9.45-r_*4.6;cube((40,2.6,.95),(0,1.3-1.9,z-.475),0,pl,.02)
        for x,fn in zip(X,fs):grp(fn,x,-.55,z,1.0)
    obj('wall',[(-40,.7,-20),(40,.7,-20),(40,.7,40),(-40,.7,40)],[(0,1,2,3)],mat('wl',Base_Color=(.90,.90,.93,1),Roughness=.9),False)
    area((-11,-17,20),(0,0,7),9,9,2700,(1,.95,.90));area((14,-15,8),(0,0,6),2,16,1100,(.86,.92,1));area((0,-24,6),(0,0,6),20,16,2600,(1,.985,.96),False)
    world((.74,.76,.82),.62);camera((0,-62,7.9),(0,0,7.9),152)
R.engine='CYCLES';R.resolution_x=W;R.resolution_y=H;R.filepath=OUT;cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=MB;cy.transmission_bounces=MB;cy.glossy_bounces=6;cy.diffuse_bounces=3;cy.sample_clamp_indirect=6;cy.use_adaptive_sampling=True
if len(sys.argv)>6:
    R.use_border=R.use_crop_to_border=True;a=[float(q) for q in sys.argv[6].split(',')];R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=a[0]/1440,a[1]/1440,1-a[3]/1820,1-a[2]/1820
S.view_settings.view_transform='Standard'
bpy.ops.render.render(write_still=True)
