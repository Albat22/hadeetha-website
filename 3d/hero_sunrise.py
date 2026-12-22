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
L=(0,0,0)
vessel([(.72,0),(.72,.10),(.46,.17),(.46,3.75),(.54,3.84)],[(.40,.26),(.40,3.75),(.50,3.84)],L,oil,3.0)
lathe('hy',[(e,.95),(.13,1.05),(.20,1.35),(.20,2.05),(.055,2.45),(.05,4.45),(e,4.5)],glassy('hg',(1,1,1,1),1.12),L)
lathe('hs',[(e,1.0),(.15,1.12),(.17,1.36),(.17,1.45),(e,1.45)],steel,L)
lathe('hp',[(e,2.5),(.036,2.5),(.036,4.36),(e,4.36)],mat('pp',Base_Color=(.95,.95,.92,1),Roughness=.6),L)
tk=mat('tk',Base_Color=(.03,.05,.16,1),Roughness=.5)
for i in range(30):
    z=3.02+i*.043;h=.014 if i%5==0 else .006;lathe('t',[(.0365,z),(.0378,z),(.0378,z+h),(.0365,z+h)],tk,L,48,.0005)
vessel([(.95,0),(.98,.08),(.30,1.75),(.30,2.25),(.37,2.32)],[(.91,.07),(.93,.12),(.25,1.75),(.25,2.25),(.33,2.32)],(-1.75,.55,0),jet,.85)
vessel([(.62,0),(.62,1.5),(.68,1.56)],[(.57,.06),(.57,1.5),(.64,1.56)],(1.5,.75,0),water,1.05)
lathe('w',[(e,0),(.50,0),(.50,.86),(.20,.98),(.17,1.10),(.30,1.20),(.30,1.36),(.2,1.42),(e,1.42)],steel,(1.28,-.95,0),160,.05)
def cube(sz,loc,rz,m,bw):
    x,y,z=[q/2 for q in sz];v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    o=obj('cube',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False,loc);o.rotation_euler=(0,0,rz);md=o.modifiers.new('b','BEVEL');md.width=bw;md.segments=4;return o
con=mat('co',Base_Color=(.34,.345,.35,1),Roughness=.92)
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
cube((1.05,1.05,1.05),(-3.05,-.15,.525),.5,con,.03)
reb=mat('rb',Base_Color=(.21,.20,.205,1),Metallic=1,Roughness=.48);bump(reb,45,.35,8,.01)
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
for x,y,h,r in((-3.35,1.05,3.0,.17),(-2.92,1.25,2.55,.17),(-3.72,1.35,2.1,.17)):rebar((x,y,0),h,r,random.random()*3)
vessel([(.72,0),(.74,.30)],[(.68,.05),(.70,.30)],(-1.55,-1.25,0))
wh=mat('wh',Base_Color=(.62,.33,.10,1),Roughness=.5)
g=lathe('grain',[(e,-1)]+[(math.cos(a*math.pi/20),math.sin(a*math.pi/20)) for a in range(-9,10)]+[(e,1)],wh,(0,0,-50),20,.001)
for v in g.data.vertices:
    if v.co.y<0 and abs(v.co.x)<.45:v.co.y*=.35+abs(v.co.x)*1.2
for i in range(2300):
    a=random.random()*6.283;q=math.sqrt(random.random());r=q*.60;top=.12+.42*(1-q**1.6);o=bpy.data.objects.new('w',g.data);o.location=(-1.55+r*math.cos(a),-1.25+r*math.sin(a),.09+(top-.09)*random.random()**.35);o.scale=(.021,.020,.046);o.rotation_euler=(1.2+random.random()*.8,random.random()*.6,random.random()*6.28);C.objects.link(o)
bl=(2.75,-.35)
cube((1.05,.36,.34),(bl[0],bl[1],.17),0,mat('blk',Base_Color=(.02,.035,.11,1),Metallic=.6,Roughness=.28),.03)
cap=mat('cap',Base_Color=lin('#f8480c'),Roughness=.38)
for i in(-1,0,1):
    p=(bl[0]+i*.32,bl[1],.345)
    vessel([(.10,0),(.10,.95)],[(.085,.02),(.085,.95)],p,blood,.55+.06*i);lathe('c',[(e,.86),(.122,.86),(.122,1.12),(.10,1.15),(e,1.15)],cap,p,64,.015)
bit=mat('bit',Base_Color=(.006,.006,.008,1),Roughness=.07,Coat_Weight=1)
lathe('tin',[(e,0),(.46,0),(.46,.30),(.43,.30),(.43,.20),(e,.20)],steel,(.02,-1.75,0),128,.012);lathe('bt',[(e,.1),(.43,.1),(.43,.285),(.3,.31),(e,.32)],bit,(.02,-1.75,0),128,.02)
fl=mat('fl',Base_Color=(.008,.013,.045,1),Roughness=.13)
obj('floor',[(-60,-30,0),(60,-30,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],fl,False)
sun=emis('sun',lin('#f8480c'),1.0);t=sun.node_tree;lp=t.nodes.new('ShaderNodeLightPath');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=2.6*SUN;mr.inputs['To Max'].default_value=1.0*SUN
t.links.new(lp.outputs['Is Camera Ray'],mr.inputs['Value']);t.links.new(mr.outputs[0],[q for q in t.nodes if q.type=='EMISSION'][0].inputs[1])
n=160;r=2.7;SUN and (DISC:=obj('disc',[(r*math.cos(2*math.pi*i/n),0,r*math.sin(2*math.pi*i/n)) for i in range(n)],[tuple(range(n))],sun,False,(-.35,5.2,2.75)))
def area(loc,tgt,sx,sy,p,c):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=p;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;C.objects.link(o)
area((-7,-1.5,4),(-1,0,1),1.2,6,520,(.62,.74,1));area((8.5,1.5,5.5),(0,0,1),1.0,6,560,(.70,.80,1));area((0,-5,7.5),(-.5,0,.5),6,2,330,(1,.93,.88));area((-.5,3.5,7),(-.5,0,1),5,1,260*max(SUN,.15),(1,.55,.3))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.010,.018,.075,1);bg.inputs[1].default_value=1
cam=bpy.data.cameras.new('c');cam.lens=51;co=bpy.data.objects.new('c',cam);co.location=(-.3,-16.6,3.6);co.rotation_euler=(Vector((-.3,0,2.0))-co.location).to_track_quat('-Z','Y').to_euler();cam.shift_x=.172;C.objects.link(co);S.camera=co
cam.dof.use_dof=True;cam.dof.focus_distance=16.3;cam.dof.aperture_fstop=1.4
R=S.render;R.engine='CYCLES';R.resolution_x=W;R.resolution_y=H;R.filepath=OUT;cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=18;cy.transmission_bounces=18;cy.glossy_bounces=6;cy.diffuse_bounces=3;cy.sample_clamp_indirect=6;cy.use_adaptive_sampling=True
S.view_settings.view_transform='Standard'
import os
os.makedirs(OUT,exist_ok=True);R.use_persistent_data=True;N=44;LI=[o for o in C.objects if o.type=='LIGHT'][-1];E0=LI.data.energy
for k in range(N):
    t_=k/(N-1);q=1-(1-t_)**3;DISC.location.z=-2.95+(2.75+2.95)*q;LI.data.energy=E0*(.15+.85*q)
    R.filepath=f'{OUT}/f{k:03d}.png';bpy.ops.render.render(write_still=True)
