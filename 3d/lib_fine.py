import bpy,math,random,sys
from mathutils import Vector
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
def mat(n,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def bump(m,scale,st,detail=6,dist=.02):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=dist
    co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
def emis(n,c,s):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=c;e.inputs[1].default_value=s;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);return m
def glassy(n,c,ior):return mat(n,Base_Color=c,Transmission_Weight=1,Roughness=0,IOR=ior)
glass=glassy('g',(.97,.985,1,1),1.47)
def obj(n,v,f,m,smooth=True,loc=(0,0,0)):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(m)
    if smooth:me.shade_smooth()
    o=bpy.data.objects.new(n,me);o.location=loc;C.objects.link(o);return o
def rnd(p,r=.03,k=5):
    out=[]
    for i,q in enumerate(p):
        if i in(0,len(p)-1):out.append(q);continue
        a,b,c=Vector(p[i-1]),Vector(q),Vector(p[i+1]);d1=a-b;d2=c-b
        if d1.length<1e-6 or d2.length<1e-6:continue
        s=b+d1.normalized()*min(r,d1.length*.45);e=b+d2.normalized()*min(r,d2.length*.45)
        for j in range(k+1):
            t=j/k;w=s*(1-t)**2+b*2*t*(1-t)+e*t*t;out.append((w.x,w.y))
    return out
def lathe(n,p,m,loc,seg=128,r=.03):
    p=rnd(p,r);q=[p[0]]
    for a,b in zip(p,p[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1])
        if d>.09:
            for t in(.012/d,.03/d,1-.03/d,1-.012/d):q.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        q.append(b)
    p=q;q=[p[0]]
    for a,b in zip(p,p[1:]):
        ns=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/.05)) if m.name.split('.')[0] in ('g','oil','jet','wat','bl') else 1
        q+=[(a[0]+(b[0]-a[0])*kk/ns,a[1]+(b[1]-a[1])*kk/ns) for kk in range(1,ns+1)]
    if len(q)>len(p):seg=max(seg,512)
    p=q;v=[];f=[]
    for(x,z)in p:
        for i in range(seg):
            a=2*math.pi*i/seg;v.append((x*math.cos(a),x*math.sin(a),z))
    for j in range(len(p)-1):
        for i in range(seg):
            k=(i+1)%seg;f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return obj(n,v,f,m,True,loc)
e=1e-4
def vessel(out,inn,loc,liq=None,lv=0):
    lathe('gl',[(e,0)]+out+inn[::-1]+[(e,inn[0][1])],glass,loc)
    if liq:
        p=[]
        for i,(x,z) in enumerate(inn):
            if z<=lv:p.append((x+.004,z-(.004 if i==0 else 0)))
            else:
                x0,z0=inn[i-1];t=(lv-z0)/(z-z0);p.append((x0+(x-x0)*t+.004,lv));break
        lathe('lq',[(e,p[0][1])]+p+[(e,lv-.012)],liq,loc,r=.02)
oil=glassy('oil',(1,.30,.025,1),1.46);jet=glassy('jet',(1,.80,.42,1),1.44);water=glassy('wat',(.80,.92,1,1),1.333);blood=glassy('bl',(.55,.012,.01,1),1.36)
steel=mat('st',Base_Color=(.72,.74,.78,1),Metallic=1,Roughness=.16)
