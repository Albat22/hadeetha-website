import sys
exec(open('lib_fine.py').read())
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
steel=mat('st2',Base_Color=(.66,.68,.72,1),Metallic=1,Roughness=.17)
OR='#f8480c'
if MODE=='hero':
    oil=absorb('oil',(1,.47,.02,1),4);ink=mat('ink',Base_Color=(.02,.035,.16,1),Roughness=.5)
    Z=[.4,-.7,.9,-5.6,.2,-1.2,.7,-.3,1.3,.35,-.9,.6,-.2]
    for i,q in enumerate(Z):
        x=(i-6)*1.12;lv=2.35+q*.15;L=(x,0,0)
        vessel([(.53,0),(.53,.06),(.43,.13),(.40,.20),(.40,3.86),(.45,3.93)],[(.35,.27),(.35,3.86),(.41,3.93)],L,oil,lv)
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
    oil=absorb('oil',(1,.36,.01,1),5.2);jet=absorb('jet',(1,.66,.08,1),3.4,1.44);water=absorb('wat',(.55,.82,1,1),.35,1.333);blood=absorb('bl',(.6,.01,.008,1),14,1.36)
    con=mat('co',Base_Color=(.42,.43,.45,1),Roughness=.9);
    def concrete(m):
        t=m.node_tree;N=t.nodes.new;L_=t.links.new;b=t.nodes['Principled BSDF'];co=N('ShaderNodeTexCoord')
        big=N('ShaderNodeTexNoise');big.inputs['Scale'].default_value=3.2;big.inputs['Detail'].default_value=9
        fine=N('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=70;fine.inputs['Detail'].default_value=5
        vo=N('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=8;vo.inputs['Randomness'].default_value=1
        pick=N('ShaderNodeRGBToBW');sz=N('ShaderNodeMapRange');sz.inputs['From Min'].default_value=.38;sz.inputs['From Max'].default_value=1;sz.inputs['To Min'].default_value=0;sz.inputs['To Max'].default_value=.3
        pore=N('ShaderNodeMath');pore.operation='LESS_THAN';ra=N('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(.27,.275,.28,1);ra.color_ramp.elements[1].color=(.47,.47,.465,1);ra.color_ramp.elements[0].position=.3;ra.color_ramp.elements[1].position=.72
        mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[7].default_value=(.09,.09,.095,1)
        h=N('ShaderNodeMath');h.operation='MULTIPLY_ADD';h.inputs[1].default_value=-1;bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=.55;bu.inputs['Distance'].default_value=.018
        for q in(big,fine,vo):L_(co.outputs['Object'],q.inputs['Vector'])
        L_(vo.outputs['Color'],pick.inputs[0]);L_(pick.outputs[0],sz.inputs['Value']);L_(vo.outputs['Distance'],pore.inputs[0]);L_(sz.outputs[0],pore.inputs[1]);L_(big.outputs[0],ra.inputs[0]);L_(ra.outputs[0],mx.inputs[6]);L_(pore.outputs[0],mx.inputs[0]);L_(mx.outputs[2],b.inputs['Base Color'])
        L_(pore.outputs[0],h.inputs[0]);L_(fine.outputs[0],h.inputs[2]);L_(h.outputs[0],bu.inputs['Height']);L_(bu.outputs[0],b.inputs['Normal'])
    concrete(con)
    bit=mat('bit',Base_Color=(.006,.006,.008,1),Roughness=.07,Coat_Weight=1);cap=mat('cap',Base_Color=lin(OR),Roughness=.38);nv=mat('nv',Base_Color=lin('#263674'),Roughness=.4)
    whp=mat('whp',Base_Color=(.9,.9,.88,1),Roughness=.35);reb=mat('rb',Base_Color=(.27,.265,.275,1),Metallic=1,Roughness=.46);bump(reb,45,.35,8,.01)
    def grp(fn,x,y,z,s):
        b4=set(C.objects);fn();p=bpy.data.objects.new('E',None);C.objects.link(p)
        for o in C.objects:
            if o not in b4 and o is not p and o.parent is None:o.parent=p
        p.location=(x,y,z);p.scale=(s,s,s)
    flask=lambda q,liq,lv:vessel([(.95,0),(.98,.08),(.30,1.75),(.30,2.25),(.37,2.32)],[(.91,.07),(.93,.12),(.25,1.75),(.25,2.25),(.33,2.32)],q,liq,lv)
    beaker=lambda q,liq,lv,r=.62,h=1.5:vessel([(r,0),(r,h),(r+.06,h+.06)],[(r-.05,.06),(r-.05,h),(r+.02,h+.06)],q,liq,lv)
    def rebar(loc,h,r,rz):
        lathe('r',[(e,0),(r,0),(r,h),(e,h)],reb,loc,64,.012).rotation_euler=(0,0,rz)
        v=[];f=[];n=0;m=12
        for side in(0,1):
            z=.08
            while z<h-.25:
                for i in range(m+1):
                    a=side*math.pi+.18+(math.pi-.36)*i/m;zz=z+.21*i/m;am=math.sin(math.pi*i/m)**.7*r*.12
                    for(dr,dz)in((-.01,-.022),(am,-.008),(am,.008),(-.01,.022)):v.append(((r+dr)*math.cos(a),(r+dr)*math.sin(a),zz+dz))
                    if i:
                        b=n+i*4
                        for q in range(3):f.append((b-4+q,b+q,b+q+1,b-3+q))
                n+=(m+1)*4;z+=.135
        for sd in(0,math.pi):
            c,q=math.cos(sd),math.sin(sd)
            for dy in(-.018,.018):
                for zz in(.01,h-.01):v.append(((r+.016)*c-dy*q,(r+.016)*q+dy*c,zz))
            for dy in(-.03,.03):
                for zz in(.01,h-.01):v.append(((r-.01)*c-dy*q,(r-.01)*q+dy*c,zz))
            f+=[(n,n+2,n+3,n+1),(n+4,n,n+1,n+5),(n+2,n+6,n+7,n+3)];n+=8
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
        pr=mat('pr',Base_Color=(.90,.90,.86,1),Roughness=.55);soil=mat('so',Base_Color=(.045,.024,.014,1),Roughness=.95);gr=mat('gn',Base_Color=(.075,.27,.03,1),Roughness=.38,Subsurface_Weight=.12);bump(soil,14,1,10,.09)
        beaker((-.75,0,0),None,0,.80,1.7);lathe('soil',[(e,.07),(.74,.07),(.74,1.02),(.4,1.10),(e,1.12)],soil,(-.75,0,0),160,.03);scatter(soil,(.05,.05,.045),500,-.75,0,.70,1.0,1.14,1,True)
        def leaf(x,y,z,ln,wd,yaw,up,drop):
            v=[];f=[];n=18;m=8
            for i in range(n+1):
                t_=i/n;w_=wd*(math.sin(math.pi*t_**.72)**.9)*(1-.18*t_)+.004;cx=.03+ln*t_;cz=up*t_-drop*t_*t_
                for q in range(-m,m+1):
                    c_=q/m;v.append((cx,c_*w_,cz+.16*wd*abs(c_)**1.3*2-.05*wd*math.cos(9*t_*math.pi)*abs(c_)))
                if i:
                    b=i*(2*m+1)
                    for q in range(2*m):f.append((b-2*m-1+q,b-2*m+q,b+q+1,b+q))
            l=obj('leaf',v,f,gr,True,(x,y,z));l.rotation_euler=(0,0,yaw);l.modifiers.new('t','SOLIDIFY').thickness=.022;l.modifiers.new('s','SUBSURF').render_levels=1
        for x,y,h,rz,sc in((-1.08,-.12,1.05,.25,.95),(-.60,.10,1.5,-.35,1.15),(-.40,-.24,.82,.6,.8)):
            pts=[(e,1.05),(.045*sc,1.05),(.036*sc,1.05+h*.6),(.030*sc,1.05+h),(e,1.07+h)];lathe('stem',pts,gr,(x,y,0),24,.004)
            for k in range(2):leaf(x,y,1.02+h,.62*sc,.21*sc,rz+k*math.pi,.42*sc,.34*sc)
            for k in range(2):leaf(x,y,1.04+h,.34*sc,.12*sc,rz+math.pi/2+k*math.pi,.52*sc,.10*sc)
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
    paper=mat('ppr',Base_Color=(.80,.83,.92,1),Roughness=.7);inkm=mat('inkm',Base_Color=lin('#263674'),Roughness=.6);orm=mat('orm',Base_Color=lin(OR),Roughness=.5);lbl=mat('lbl',Base_Color=lin('#aab4d8'),Roughness=.6);kraft=mat('kr',Base_Color=(.50,.31,.155,1),Roughness=.85);bump(kraft,60,.12)
    def sheet(kind):
        w_,h_=2.05,2.75;b4=set(C.objects);nm=40
        def bar(x0,x1,z0,z1,m,y=-.012):obj('q',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],m,False)
        cube((w_,.02,h_),(0,0,h_/2),0,paper,.004)
        bar(-.82,.05,2.42,2.52,inkm);bar(-.82,-.3,2.26,2.31,lbl);bar(.58,.82,2.28,2.52,orm)
        if kind=='form':
            for k in range(5):
                z=1.86-k*.34;bar(-.82,.82,z,z+.018,inkm);bar(-.82,-.82+(.9,.62,1.15,.75,.5)[k],z+.07,z+.12,lbl)
        else:
            v=[-.62,-.44,-.34,-.24,-.15,-.07,.05,.13,.22,.34,.46,.7]
            bar(-.82,.82,1.02,1.9,mat('bd',Base_Color=lin('#e4e8f5'),Roughness=.7),-.0115)
            for k,q in enumerate(v):
                x=-.78+k*.134;m=orm if k==7 else inkm if abs(q)>.6 else lbl;bar(x,x+.085,1.46+min(q,0)*.72,1.46+max(q,0)*.72,m,-.014)
            bar(-.82,.82,1.455,1.468,inkm,-.015)
            for k in range(3):bar(-.82,(.6,.35,-.05)[k],.62-k*.17,.67-k*.17,lbl)
        p=bpy.data.objects.new('S',None);C.objects.link(p)
        for o in C.objects:
            if o not in b4 and o is not p and o.parent is None:o.parent=p
        p.rotation_euler=(-.10,0,.22);p.location=(0,.1,0)
    def bottle(x,y,s,code,liq):
        vessel([(.52*s,0),(.56*s,.07*s),(.56*s,1.62*s),(.27*s,2.02*s),(.27*s,2.28*s)],[(.49*s,.07*s),(.52*s,.12*s),(.52*s,1.62*s),(.23*s,2.02*s),(.23*s,2.28*s)],(x,y,0),liq,1.42*s)
        lathe('cp',[(e,2.16*s),(.33*s,2.16*s),(.33*s,2.52*s),(e,2.52*s)],nv,(x,y,0),96,.03)
        v=[];f=[];n=40;rr=.565*s
        for i in range(n+1):
            a_=-math.pi/2-1.05+2.1*i/n
            for z in(.42*s,1.22*s):v.append((rr*math.cos(a_),rr*math.sin(a_),z))
            if i:b_=2*i;f.append((b_-2,b_,b_+1,b_-1))
        obj('lb',v,f,whp,True,(x,y,0));wrap(code,.46*s,rr*1.006,.83*s,0,inkm,(x,y,0))
    def tilt(b4,rx,rz,dy=0):
        p=bpy.data.objects.new('S',None);C.objects.link(p)
        for o in C.objects:
            if o not in b4 and o is not p and o.parent is None:o.parent=p
        p.rotation_euler=(rx,0,rz);p.location=(0,dy,0)
    def bars(y,L_):
        for x0,x1,z0,z1,m in L_:obj('q',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],m,False)
    def st1():
        b4=set(C.objects);cube((2.12,.10,2.95),(0,0,1.475),0,nv,.05)
        for k in range(5):cube((1.86,.012,2.52),(.006*(k%3-1),-.06-.013*k,1.33+.004*(k%2)),0,paper,.003)
        cube((.86,.14,.24),(0,-.12,2.76),0,steel,.05);lathe('rg',[(e,0),(.15,0),(.15,.07),(e,.07)],steel,(0,-.05,2.90),64,.02).rotation_euler=(H90,0,0)
        L_=[(-.74,.10,2.24,2.34,inkm),(-.74,-.28,2.09,2.14,lbl),(.52,.76,2.10,2.34,orm)]
        for k in range(5):
            z=1.74-k*.32;L_+=[(-.74,.74,z,z+.018,inkm),(-.74,-.74+(.86,.58,1.05,.7,.46)[k],z+.06,z+.115,lbl)]
        bars(-.125,L_);tilt(b4,-.16,.42)
        q=lathe('pen',[(e,0),(.03,.10),(.06,.24),(.06,1.75),(.05,1.84),(e,1.84)],orm,(0,0,0),64,.01);q.rotation_euler=(0,1.5708,-.28);q.location=(.05,-1.05,.065)
    def st4():
        b4=set(C.objects);cube((2.1,.05,2.85),(0,-.17,1.425),0,nv,.012);cube((2.1,.05,2.85),(0,.17,1.425),0,nv,.012);cube((2.02,.29,2.73),(.02,0,1.425),0,paper,.006);cube((.09,.39,2.85),(-1.04,0,1.425),0,orm,.02)
        bars(-.1965,[(-.80,.86,.62,2.05,paper)]);v=[-.62,-.44,-.34,-.24,-.15,-.07,.05,.13,.22,.34,.46,.7];L_=[(-.80,.16,2.34,2.47,whp),(-.80,-.22,2.20,2.26,lbl),(-.72,.78,1.325,1.34,inkm)]
        for k,q in enumerate(v):
            x=-.70+k*.122;m=orm if k==7 else inkm if abs(q)>.6 else lbl;L_.append((x,x+.08,1.33+min(q,0)*.80,1.33+max(q,0)*.80,m))
        bars(-.199,L_);tilt(b4,-.03,.50)
    def ask():
        vessel([(1.0,0),(1.03,.30)],[(.95,.05),(.97,.30)],(.15,.2,0));scatter(mat('wh',Base_Color=(.62,.33,.10,1),Roughness=.5),(.034,.030,.072),1700,.15,.2,.84,.10,.52)
        b4=set(C.objects);n=96;v=[];f=[];Ro,ri=.98,.075
        for i in range(n):
            a_=2*math.pi*i/n
            for k in range(20):b_=2*math.pi*k/20;v.append(((Ro+ri*math.cos(b_))*math.cos(a_),ri*1.7*math.sin(b_),(Ro+ri*math.cos(b_))*math.sin(a_)))
        for i in range(n):
            for k in range(20):f.append((i*20+k,((i+1)%n)*20+k,((i+1)%n)*20+(k+1)%20,i*20+(k+1)%20))
        obj('rim',v,f,steel,True);pr=[(e,-.13)]+[(.94*q/24,-.13*math.sqrt(max(0,1-(q/24)**2))) for q in range(1,25)];pr=pr+[(x,-z) for x,z in pr[-2::-1]]
        lathe('lens',pr,glass,(0,0,0),128,.001).rotation_euler=(H90,0,0)
        lathe('neck',[(e,-1.32),(.085,-1.32),(.085,-1.0),(e,-1.0)],steel,(0,0,0),64,.01);lathe('hd',[(e,-2.75),(.13,-2.72),(.155,-2.5),(.125,-1.9),(.14,-1.36),(.11,-1.28),(e,-1.28)],nv,(0,0,0),96,.05);lathe('bd',[(e,-1.42),(.146,-1.42),(.146,-1.36),(e,-1.36)],orm,(0,0,0),96,.01)
        p=bpy.data.objects.new('S',None);C.objects.link(p)
        for o in C.objects:
            if o not in b4 and o is not p and o.parent is None:o.parent=p
        p.rotation_euler=(-.10,-.62,.10);p.location=(.10,-.95,2.32)
    H90=math.pi/2
    def st2():
        W2,D2,H2,t2=2.1,1.5,.80,.05
        cube((W2,t2,H2),(0,-D2/2,H2/2),0,kraft,.008);cube((W2,t2,H2),(0,D2/2,H2/2),0,kraft,.008);cube((t2,D2,H2),(-W2/2,0,H2/2),0,kraft,.008);cube((t2,D2,H2),(W2/2,0,H2/2),0,kraft,.008);cube((W2,D2,t2),(0,0,.03),0,kraft,.008)
        for sx in(-1,1):
            o=cube((.70,D2,.035),(sx*(W2/2+.30),0,H2+.17),0,kraft,.006);o.rotation_euler=(0,-sx*.52,0)
        obj('lab',[(-.5,-D2/2-.03,.18),(.5,-D2/2-.03,.18),(.5,-D2/2-.03,.62),(-.5,-D2/2-.03,.62)],[(0,1,2,3)],whp,False);obj('lab2',[(-.42,-D2/2-.032,.45),(.16,-D2/2-.032,.45),(.16,-D2/2-.032,.54),(-.42,-D2/2-.032,.54)],[(0,1,2,3)],orm,False);obj('lab3',[(-.42,-D2/2-.032,.27),(.38,-D2/2-.032,.27),(.38,-D2/2-.032,.33),(-.42,-D2/2-.032,.33)],[(0,1,2,3)],lbl,False)
        b4=set(C.objects);bottle(-.42,.1,.92,'17',oil);bottle(.52,.15,.78,'17',jet)
        for o in C.objects:
            if o not in b4:o.location.z+=.52
    def st3():
        vessel([(.72,0),(.72,.10),(.46,.17),(.46,2.95),(.54,3.04)],[(.40,.26),(.40,2.95),(.50,3.04)],(-.35,0,0),oil,2.25)
        for a_ in(lathe('hy',[(e,.65),(.13,.75),(.20,1.0),(.20,1.55),(.055,1.9),(.05,3.35),(e,3.4)],glassy('hg',(1,1,1,1),1.12),(-.35,0,0)),lathe('hs',[(e,.70),(.15,.80),(.17,.98),(.17,1.05),(e,1.05)],steel,(-.35,0,0)),lathe('hp',[(e,2.0),(.036,2.0),(.036,3.28),(e,3.28)],whp,(-.35,0,0))):pass
        beaker((.95,-.1,0),jet,.62,.50,1.15)
    def codes():
        bottle(-1.42,.25,.98,'08',oil);bottle(0,-.25,1.12,'17',oil);bottle(1.42,.25,.98,'23',oil)
    fn=(petrol,constr,metal,water_,food,agri,chem,calib,med,st1,st2,st3,st4,codes,ask)[int(sys.argv[6])]
    grp(fn,0,0,0,1.0)
    obj('ground',[(-30,-30,-.002),(30,-30,-.002),(30,30,-.002),(-30,30,-.002)],[(0,1,2,3)],mat('gd',Base_Color=(.8,.82,.9,1),Roughness=.6),False);GR=[o for o in C.objects if o.name.startswith('ground')][0];GR.visible_camera=False;GR.visible_transmission=False
    def panel(loc,rot,sx,sy,c,st):
        o=obj('pn',[(-sx,-sy,0),(sx,-sy,0),(sx,sy,0),(-sx,sy,0)],[(0,1,2,3)],emis('pn',(*c,1),st),False,loc);o.rotation_euler=rot;o.visible_camera=False;return o
    H9=math.pi/2
    panel((-6,-1.5,3),(H9,0,-1.15),1.5,3.6,(1,.98,.95),9.5);panel((6.2,-1,3),(H9,0,1.2),.5,3.6,(.72,.84,1),8.5);panel((-1,-2,7.5),(0,0,0),3.0,1.3,(1,.98,.95),6.0)
    panel((3.4,5,1.7),(H9,0,-.35),1.5,2.2,(.94,.10,.01),3.0)
    world((.20,.24,.42),.62);camera((0,-26,3.4),(0,0,1.55),150)
    
    t=S.world.node_tree;bgn=t.nodes['Background'];lp=t.nodes.new('ShaderNodeLightPath');b2=t.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b3=t.nodes.new('ShaderNodeBackground');b3.inputs[0].default_value=(.88,.91,.98,1);m1=t.nodes.new('ShaderNodeMixShader');m2=t.nodes.new('ShaderNodeMixShader');ow=[q for q in t.nodes if q.type=='OUTPUT_WORLD'][0]
    t.links.new(lp.outputs['Is Transmission Ray'],m1.inputs[0]);t.links.new(bgn.outputs[0],m1.inputs[1]);t.links.new(b3.outputs[0],m1.inputs[2]);t.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]);t.links.new(m1.outputs[0],m2.inputs[1]);t.links.new(b2.outputs[0],m2.inputs[2]);t.links.new(m2.outputs[0],ow.inputs[0])
    if len(sys.argv)>7:S.camera.data.lens=float(sys.argv[7])
R.engine='CYCLES';R.resolution_x=W;R.resolution_y=H;R.filepath=OUT;cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=MB;cy.transmission_bounces=MB;cy.glossy_bounces=6;cy.diffuse_bounces=3;cy.sample_clamp_indirect=6;cy.use_adaptive_sampling=True
S.view_settings.view_transform='Standard'
bpy.ops.render.render(write_still=True)
