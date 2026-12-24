import bpy,math,sys,random
from mathutils import Vector
random.seed(4)
# Run: python3 build_model.py   (needs: pip install bpy numpy)
# Sizes are in metres. x = east, y = north from the dining opening, z = up.
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(n,col,r=.5,m=0,emit=0,coat=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    return M
def nd(M,t,**k):
    n=M.node_tree.nodes.new(t)
    for x,y in k.items():
        if x.startswith('_'): setattr(n,x[1:],y)
        else: n.inputs[x.replace('__',' ')].default_value=y
    return n
def ln(M,a,ao,b,bi): M.node_tree.links.new(a.outputs[ao],b.inputs[bi])
def coord(M,sw=None,sc=(1,1,1)):
    g=nd(M,'ShaderNodeNewGeometry')
    s=nd(M,'ShaderNodeSeparateXYZ'); c=nd(M,'ShaderNodeCombineXYZ'); ln(M,g,'Position',s,0)
    for i,ax in enumerate(sw or 'XYZ'):
        mm=nd(M,'ShaderNodeMath',_operation='MULTIPLY'); mm.inputs[1].default_value=sc[i]; ln(M,s,ax,mm,0); M.node_tree.links.new(mm.outputs[0],c.inputs[i])
    return c
def bump(M,src,out,st,dist=.002):
    b=nd(M,'ShaderNodeBump',Strength=st,Distance=dist); ln(M,src,out,b,'Height'); ln(M,b,'Normal',M.node_tree.nodes['Principled BSDF'],'Normal')
def wood(n,c1,c2,along='Y',r=.45):
    M=mat(n,c1,r); o={'X':('XYZ'),'Y':('YXZ'),'Z':('ZXY')}[along]
    c=coord(M,o,(1.5,22,22)); no=nd(M,'ShaderNodeTexNoise',Scale=1.6,Detail=8.,Roughness=.6,Distortion=.6); ln(M,c,0,no,'Vector')
    R=nd(M,'ShaderNodeValToRGB'); R.color_ramp.elements[0].color=lin(c2);R.color_ramp.elements[1].color=lin(c1);R.color_ramp.elements[0].position=.3;R.color_ramp.elements[1].position=.62
    ln(M,no,0,R,0); ln(M,R,0,M.node_tree.nodes['Principled BSDF'],'Base Color'); bump(M,no,0,.15); return M
def tiles(n,sw,c1,c2,g,w,h,mort,r,offset,bs=.4,dist=.0015,grain=False):
    M=mat(n,c1,r); c=coord(M,sw); b=nd(M,'ShaderNodeTexBrick',Scale=1.,_offset=offset); b.inputs['Brick Width'].default_value=w;b.inputs['Row Height'].default_value=h;b.inputs['Mortar Size'].default_value=mort;b.inputs['Mortar Smooth'].default_value=.2
    b.inputs['Color1'].default_value=lin(c1);b.inputs['Color2'].default_value=lin(c2);b.inputs['Mortar'].default_value=lin(g); ln(M,c,0,b,'Vector')
    P=M.node_tree.nodes['Principled BSDF']; col=(b,0)
    c2_=coord(M,sw,(1.4,24,1) if grain else (6,6,6)); no=nd(M,'ShaderNodeTexNoise',Scale=1.4,Detail=7.,Distortion=.5); ln(M,c2_,0,no,'Vector')
    mx=nd(M,'ShaderNodeMix',_data_type='RGBA',_blend_type='MULTIPLY'); mx.inputs[0].default_value=.55 if grain else .18
    R=nd(M,'ShaderNodeValToRGB');R.color_ramp.elements[0].position=.3;R.color_ramp.elements[1].position=.65;R.color_ramp.elements[0].color=(.45,.4,.35,1) if grain else (.6,.6,.6,1)
    ln(M,no,0,R,0);M.node_tree.links.new(b.outputs[0],mx.inputs[6]);M.node_tree.links.new(R.outputs[0],mx.inputs[7]);M.node_tree.links.new(mx.outputs[2],P.inputs['Base Color'])
    iv=nd(M,'ShaderNodeMath',_operation='SUBTRACT');iv.inputs[0].default_value=1;ln(M,b,'Fac',iv,1);bump(M,iv,0,bs,dist);return M
GREEN=mat('green','6F7F6C',.42); CREAM=mat('cream','E9E4D8',.42); WALL=mat('wall','EFEBE2',.9); CEIL=mat('ceil','F7F5F0',.95)
WALLU=mat('wallu','E9E4D8',.42); UTIL=mat('util','E9E4D8',.42); CARC=mat('carc','D8D2C4',.6); BRASS=mat('brass','B08D55',.28,1); STEEL=mat('steel','B9BBBD',.25,1); CER=mat('cer','F6F4EF',.12,coat=.5)
BLACK=mat('blk','0B0C0E',.08,coat=.6); GREY=mat('upvc','4A4F54',.4); WHITE=mat('white','F2F2F0',.3); RING=mat('ring','55585C',.3)
SKIRT=mat('sk','F3F0E9',.4); CONC=mat('conc','A8A6A0',.9); GLOW=mat('glow','FFE6C4',.5,emit=5); SUNP=mat('sunp','F4F8FF',.5,emit=9)
OAK=wood('oak','C99F6C','9C7143','Y'); OAKX=wood('oakx','C99F6C','9C7143','X'); UTOP=wood('utop','C99F6C','9C7143','X'); OPAL=mat('opal','F7F3EA',.2,emit=.4); PAN=mat('pan','8FA58F',.25); OAKZ=wood('oakz','C08F5A','8A6038','Z')
FLOOR=tiles('floor','YXZ','C7A276','AE8456','6B4E32',1.8,.18,.0016,.42,.37,.3,.001,True)
SLATE=tiles('slate','XYZ','B9B3A6','A69F92','8E887C',.6,.4,.004,.5,.5,.5)
TILE=tiles('tile','YZX','F2EEE4','E2DCCD','D2CCBF',.2,.0655,.0022,.12,.5,.6)
TILEU=tiles('tileu','XZY','F2EEE4','E2DCCD','D2CCBF',.2,.0655,.0022,.12,.5,.6)
Q=mat('quartz','F0EDE6',.18); c=coord(Q); n=nd(Q,'ShaderNodeTexNoise',Scale=1.7,Detail=9.,Distortion=2.2); ln(Q,c,0,n,'Vector'); R=nd(Q,'ShaderNodeValToRGB'); e=R.color_ramp.elements; e[0].position=.485;e[1].position=.53;e[0].color=lin('F0EDE6');e[1].color=lin('F0EDE6'); m=e.new(.505); m.color=lin('CFC9BD'); ln(Q,n,0,R,0); ln(Q,R,0,Q.node_tree.nodes['Principled BSDF'],'Base Color')
GL=bpy.data.materials.new('gl'); GL.use_nodes=True; t=GL.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.07; tr=t.nodes.new('ShaderNodeBsdfTransparent'); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02
t.links.new(tr.outputs[0],x.inputs[1]);t.links.new(g.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
LEAF=mat('leaf','4F6B3C',.5); GRASS=mat('grass','66744A',1); PINE=mat('pine','34462F',1); LINEN=mat('linen','CFC5B2',.95); POT=mat('pot','B9A58A',.8)
groups={}; cur=['base']; TG={}
class tag:
    '''with tag(sink='belfast'): ... marks everything built inside as belonging to that option. Use 'a|b' for either, '!a' for anything but a.'''
    def __init__(s,**k): s.k=k
    def __enter__(s): s.old=dict(TG); TG.update(s.k)
    def __exit__(s,*a): TG.clear(); TG.update(s.old)
DEFAULT=dict(tall='american',units='fit',fronts='2',door='classic',wall='cupboards',hood='none',sink='fluted',side='clear',handle='cup',light='globe',laundry='open',splash='upstand',lamps='none',upst='low')
def add(ob,m,name=None):
    if m: ob.data.materials.append(m)
    if TG: ob['tg']='&'.join(f'{k}={v}' for k,v in sorted(TG.items()))
    groups.setdefault(cur[0],[]).append(ob); return ob
def box(x0,x1,y0,y1,z0,z1,m,bv=.0015):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
    if m not in (WALL,CEIL,FLOOR,SLATE,GRASS):
        J=lambda:random.uniform(.0001,.0008)
        x0+=J();x1-=J();y0+=J();y1-=J();z0+=J();z1-=J()
        if x1<=x0 or y1<=y0 or z1<=z0: return
    me=bpy.data.meshes.new('b'); me.from_pydata([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    ob=bpy.data.objects.new('b',me); C.objects.link(ob)
    if bv:
        b=ob.modifiers.new('b','BEVEL'); b.width=min(bv,.3*min(x1-x0,y1-y0,z1-z0)); b.segments=1
    return add(ob,m)
def lathe(x,y,z,prof,m,seg=40):
    v=[];f=[]
    for r,h in prof:
        for i in range(seg): t=2*math.pi*i/seg; v.append((x+r*math.cos(t),y+r*math.sin(t),z+h))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    f.append(tuple(range(seg))[::-1]); 
    me=bpy.data.meshes.new('l'); me.from_pydata(v,[],f); me.shade_smooth(); ob=bpy.data.objects.new('l',me); C.objects.link(ob); return add(ob,m)
def cyl(p,q,r,m,seg=32):
    p,q=Vector(p),Vector(q); w=(q-p).normalized(); u=w.orthogonal().normalized(); v=w.cross(u)
    ring=[u*(r*math.cos(2*math.pi*i/seg))+v*(r*math.sin(2*math.pi*i/seg)) for i in range(seg)]
    vs=[p+o for o in ring]+[q+o for o in ring]; vs+=vs   # caps get their own points so edges stay crisp
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(3*seg-1,2*seg-1,-1)),tuple(range(3*seg,4*seg))]
    me=bpy.data.meshes.new('c'); me.from_pydata(vs,[],f); me.shade_smooth(); ob=bpy.data.objects.new('c',me); C.objects.link(ob); return add(ob,m)
def ball(x,y,z,r,m,seg=24,rot=None,scale=None):
    n=seg//2; prof=[(r*math.sin(math.pi*i/n),-r*math.cos(math.pi*i/n)) for i in range(n+1)]
    prof[0]=(r*.002,-r);prof[-1]=(r*.002,r)
    ob=lathe(0,0,0,prof,m,seg); ob.location=(x,y,z)
    if rot: ob.rotation_euler=rot
    if scale: ob.scale=scale
    return ob
def tube(pts,r,m,cyc=False):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyc
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    ob=bpy.data.objects.new('c',cu); C.objects.link(ob); return add(ob,m)
class Run:
    def __init__(s,o,u,n): s.o,s.u,s.n=o,u,n
    def p(s,u,d,z): return (s.o[0]+s.u[0]*u+s.n[0]*d, s.o[1]+s.u[1]*u+s.n[1]*d, z)
    def b(s,u0,u1,d0,d1,z0,z1,m,bv=.0015):
        a,b=s.p(u0,d0,z0),s.p(u1,d1,z1); return box(a[0],b[0],a[1],b[1],z0,z1,m,bv)
    def front(s,u0,u1,z0,z1,d,m,h=None,rail=.075):
        g=.0015;u0+=g;u1-=g;z0+=g;z1-=g;t=.02
        rail=min(rail,(u1-u0)*.3)
        def panel(rail):
            r=min(rail,(z1-z0)*.27)
            s.b(u0,u0+rail,d,d+t,z0,z1,m);s.b(u1-rail,u1,d,d+t,z0,z1,m);s.b(u0+rail,u1-rail,d,d+t,z0,z0+r,m);s.b(u0+rail,u1-rail,d,d+t,z1-r,z1,m)
            s.b(u0+rail,u1-rail,d,d+t-.009,z0+r,z1-r,m,0)
        if rail>=.1: panel(rail)
        else:
            with tag(door='classic'): panel(rail)
            with tag(door='slim'): panel(min(.05,rail))
        if h: s.handle(h,u0,u1,z0,z1,d+t)
    def handle(s,h,u0,u1,z0,z1,f):
        def knob(u,z): cyl(s.p(u,f,z),s.p(u,f+.018,z),.006,BRASS,12); cyl(s.p(u,f+.016,z),s.p(u,f+.028,z),.0155,BRASS,20)
        def vbar(u,z,L):
            cyl(s.p(u,f+.032,z-L),s.p(u,f+.032,z+L),.006,BRASS,12)
            for q in(-L*.8,L*.8): cyl(s.p(u,f,z+q),s.p(u,f+.032,z+q),.005,BRASS,10)
        def hbar(u,z,L):
            cyl(s.p(u-L,f+.032,z),s.p(u+L,f+.032,z),.006,BRASS,12)
            for q in(-L*.8,L*.8): cyl(s.p(u+q,f,z),s.p(u+q,f+.032,z),.005,BRASS,10)
        def cup(k,mz):
            s.b(k-.048,k+.048,f,f+.026,mz+.012,mz+.017,BRASS,.002); s.b(k-.048,k+.048,f+.021,f+.026,mz-.014,mz+.017,BRASS,.002); s.b(k-.048,k-.044,f,f+.026,mz-.010,mz+.017,BRASS); s.b(k+.044,k+.048,f,f+.026,mz-.010,mz+.017,BRASS)
        if h=='cup':
            mz=z1-min(.0375,(z1-z0)*.135); mu=(u0+u1)/2; two=[mu] if u1-u0<.75 else [u0+(u1-u0)*.25,u0+(u1-u0)*.75]
            with tag(handle='cup'): [cup(k,mz) for k in two]
            with tag(handle='knob'): [knob(k,mz) for k in two]
            with tag(handle='bar'): hbar(mu,mz,.16 if u1-u0>=.75 else .09)
        elif h[0]=='k':
            ku=u0+.03 if h[1]=='l' else u1-.03; top=h[2]=='t'
            with tag(handle='cup|knob'): knob(ku,z1-.05 if top else z0+.05)
            with tag(handle='bar'): vbar(ku,z1-.12 if top else z0+.12,.08)
        else:
            ku=u0+.03 if h[1]=='l' else u1-.03; kz=float(h[2:])
            with tag(handle='cup|bar'): vbar(ku,kz,.16)
            with tag(handle='knob'): knob(ku,kz)
    def base(s,u0,u1,kind,m):
        s.b(u0,u1,.0,.58,.15,.88,CARC,0); D=.58
        if kind=='d3':
            
            with tag(fronts='2'): s.front(u0,u1,.515,.88,D,m,'cup');s.front(u0,u1,.15,.515,D,m,'cup')
            with tag(fronts='3'): s.front(u0,u1,.72,.88,D,m,'cup',.06);s.front(u0,u1,.435,.72,D,m,'cup');s.front(u0,u1,.15,.435,D,m,'cup')
        elif kind=='1l': s.front(u0,u1,.15,.88,D,m,'krt')
        elif kind=='1r': s.front(u0,u1,.15,.88,D,m,'klt')
        elif kind=='2': k=(u0+u1)/2; s.front(u0,k,.15,.88,D,m,'krt');s.front(k,u1,.15,.88,D,m,'klt')
    def cornice(s,u0,u1,d,z,zt,m):
        s.b(u0,u1,0,d+.02,z,zt,m); s.b(u0-.012,u1+.012,0,d+.035,zt-.06,zt-.001,m,.006); s.b(u0-.006,u1+.006,0,d+.026,zt-.08,zt-.06,m,.004)
H=2.45;HU=2.40
# ---- shell
cur[0]='wallE'; box(2.975,3.35,-.365,4.74,0,H,WALL,0)
cur[0]='wallN'; box(-.213,.72,4.365,4.74,0,H,WALL,0);box(2.25,2.975,4.365,4.74,0,H,WALL,0);box(.72,2.25,4.365,4.74,2.1,H,WALL,0)
cur[0]='wallW'; box(-.213,0,1.8,2.33,0,H,WALL,0);box(-.213,0,4.10,4.365,0,H,WALL,0);box(-.213,0,2.33,4.10,0,1.2,WALL,0);box(-.213,0,2.33,4.10,2.1,H,WALL,0)
cur[0]='wallM'; box(-3.69,.64,1.437,1.8,0,H,WALL,0); 
cur[0]='wallM2'; box(.277,.64,-.365,1.437,0,H,WALL,0)
cur[0]='wallS'; box(2.35,2.975,-.365,0,0,H,WALL,0);box(.64,2.35,-.365,0,2.04,H,WALL,0)
cur[0]='wallUS'; box(-3.69,-.587,-.363,-.233,0,H,WALL,0);box(-.587,.243,-.363,-.233,2.0,H,WALL,0);box(.243,.277,-.363,-.233,0,H,WALL,0)
cur[0]='wallUW'; box(-3.69,-3.40,.802,1.437,0,H,WALL,0);box(-3.69,-3.40,-.233,-.067,0,H,WALL,0);box(-3.69,-3.40,-.067,.802,2.05,H,WALL,0)
cur[0]='floor'; box(.277,3.1,-.365,4.40,-.05,0,FLOOR,0);box(-.65,3.1,-3.38,-.365,-.05,0,FLOOR,0);box(-3.66,.277,-.365,1.437,-.05,0.001,SLATE,0);box(-.1,.277,1.8,4.4,-.05,0,FLOOR,0)
cur[0]='ceil'; box(-.213,3.35,-.365,4.74,H,H+.1,CEIL,0);box(-3.69,.277,-.363,1.437,HU,HU+.15,CEIL,0)
cur[0]='dining'; box(-.65,3.1,-3.5,-.365,H,H+.1,CEIL,0);box(-.78,-.65,-3.5,-.365,0,H,WALL,0);box(-.65,3.4,-3.5,-3.38,0,H,WALL,0)
box(3.1,3.4,-3.38,-2.7,0,H,WALL,0);box(3.1,3.4,-.9,-.365,0,H,WALL,0);box(3.1,3.4,-2.7,-.9,0,.95,WALL,0);box(3.1,3.4,-2.7,-.9,2.1,H,WALL,0)
for y in(-2.68,-1.83,-.96): box(3.3,3.36,y,y+.06,.95,2.1,GREY)
for z in(.95,2.04): box(3.3,3.36,-2.7,-.9,z,z+.06,GREY)
box(.65,2.15,-2.35,-1.5,.72,.755,OAKX,.004)
for x in(.72,2.02):
    for y in(-2.28,-1.63): box(x,x+.06,y,y+.06,0,.72,CREAM)
def chair(x,y,s):
    box(x-.21,x+.21,y-.2,y+.2,.44,.47,OAKX,.01)
    for i in(-.18,.15):
        box(x+i,x+i+.03,y+s*.17,y+s*.2,0,.9,OAKX); box(x+i,x+i+.03,y-s*.2,y-s*.17,0,.44,OAKX)
    for z in(.6,.72,.84): box(x-.18,x+.18,y+s*.175,y+s*.195,z,z+.05,OAKX)
for x in(1.05,1.75): chair(x,-1.32,1); chair(x,-2.55,-1)
lathe(1.4,-1.92,.755,[(.05,0),(.08,.05),(.075,.13),(.04,.18),(.045,.2)],CER)
# skirtings
cur[0]='trim'
box(.64,.655,0,1.8,0,.12,SKIRT); box(-3.4,-.6,-.233,-.218,0,.12,SKIRT)
# opening 3 architrave
for x in(.57,2.35): 
    pass
# french doors
cur[0]='doorN'
y0,y1=4.60,4.67
for x in(.72,2.19): box(x,x+.06,y0,y1,0,2.1,GREY)
box(.72,2.25,y0,y1,2.04,2.1,GREY); box(.72,2.25,4.36,4.74,-.02,.015,GREY)
for q,h in((.78,1),(1.485,0)):
    e=q+.705
    box(q,q+.09,y0-.01,y1-.01,.015,2.04,GREY,.004);box(e-.09,e,y0-.01,y1-.01,.015,2.04,GREY,.004);box(q+.09,e-.09,y0-.01,y1-.01,.015,.14,GREY,.004);box(q+.09,e-.09,y0-.01,y1-.01,1.95,2.04,GREY,.004)
    box(q+.09,e-.09,4.63,4.636,.14,1.95,GL,0)
    hx=e-.045 if h else q+.045
    cyl((hx,4.59,1.02),(hx,4.545,1.02),.009,STEEL);cyl((hx,4.548,1.02),(hx-(.11 if h else -.11),4.548,1.02),.008,STEEL)
# window
cur[0]='winW'
xa,xb=-.205,-.14
for z in(1.2,2.04): box(xa,xb,2.33,4.10,z,z+.06,GREY,.004)
for y in(2.33,3.185,4.04): box(xa,xb,y,y+.06,1.2,2.1,GREY,.004)
for y,e in((2.39,3.185),(3.245,4.04)):
    box(xa+.01,xb+.012,y,y+.05,1.26,2.04,GREY,.004);box(xa+.01,xb+.012,e-.05,e,1.26,2.04,GREY,.004);box(xa+.01,xb+.012,y,e,1.26,1.31,GREY,.004);box(xa+.01,xb+.012,y,e,1.99,2.04,GREY,.004);box(-.17,-.165,y+.05,e-.05,1.31,1.99,GL,0)
    cyl((-.12,(y+e)/2-.05,1.285),(-.12,(y+e)/2+.05,1.285),.007,STEEL)
box(-.14,.03,2.30,4.13,1.175,1.2,Q,.004)
# utility ext door (closed, half glazed)
cur[0]='doorU'
xa,xb=-3.60,-3.55
box(-3.64,-3.53,-.067,-.017,0,2.05,WHITE);box(-3.64,-3.53,.752,.802,0,2.05,WHITE);box(-3.64,-3.53,-.017,.752,2.0,2.05,WHITE)
box(xa,xb,-.017,.752,.01,.95,WHITE);box(xa,xb,-.017,.09,.95,2.0,WHITE);box(xa,xb,.645,.752,.95,2.0,WHITE);box(xa,xb,.09,.645,1.88,2.0,WHITE);box(-3.58,-3.575,.09,.645,.95,1.88,GL,0)
for z in(.2,.35,.5,.65,.8): box(xb,xb+.006,.1,.635,z,z+.13,WHITE,.004)
cyl((xb,.03,1.0),(xb+.05,.03,1.0),.009,STEEL);cyl((xb+.05,.03,1.0),(xb+.05,.14,1.0),.008,STEEL)
# sliding door on utility face
cur[0]='slide'
US=Run((-3.40,-.233),(1,0),(0,1))
x0=1.95
US.b(x0,x0+.88,.018,.045,.012,2.04,CREAM); US.front(x0,x0+.88,.012,1.0,.045,CREAM,None,.1);US.front(x0,x0+.88,1.0,2.04,.045,CREAM,None,.1)
US.b(1.9,3.65,.02,.03,2.10,2.14,BLACK); 
for q in(x0+.15,x0+.73): US.b(q-.018,q+.018,.066,.074,1.96,2.13,BLACK); cyl(US.p(q,.03,2.15),US.p(q,.066,2.15),.035,BLACK)
cyl(US.p(x0+.83,.10,.9),US.p(x0+.83,.10,1.2),.009,BLACK)
for q in(.93,1.17): cyl(US.p(x0+.83,.065,q),US.p(x0+.83,.10,q),.007,BLACK)
# ---- EAST RUN
FR=mat('frsteel','A3A7AA',.36,.65); FRD=mat('frdark','2A2D30',.5)
E=Run((2.975,0),(0,1),(-1,0))
# Unit codes and sizes are from the DIY Kitchens catalogue (diy-kitchens.com). Tall units are 2150 + 150 legs.
def american(o,inside):
    # 910 fridge in a 1000 bay starting at o, top box TB1036-1 brought forward.
    # inside: 20 mm end panels both sides under the top box, 25 mm air each side; otherwise one panel after the bay
    if inside: E.b(o,o+.02,0,.625,0,1.94,GREEN);E.b(o+.98,o+1.0,0,.625,0,1.94,GREEN)
    else: E.b(o+1.0,o+1.02,0,.625,0,2.30,GREEN)
    E.b(o,o+1.0,.28,.58,1.94,2.30,GREEN,0);E.front(o,o+1.0,1.94,2.30,.58,GREEN,None);E.handle('cup',o,o+1.0,1.94,1.96,.60)
    E.b(o+.045,o+.955,.03,.65,.03,1.78,FRD,.004);E.b(o+.055,o+.945,.06,.62,0,.05,FRD)
    E.b(o+.047,o+.528,.655,.73,.07,1.775,FR,.008);E.b(o+.534,o+.953,.655,.73,.07,1.775,FR,.008)
    for q in(o+.493,o+.569):
        cyl(E.p(q,.77,.62),E.p(q,.77,1.52),.011,STEEL,16)
        for z in(.66,1.48): cyl(E.p(q,.73,z),E.p(q,.77,z),.008,STEEL,12)
    E.b(o+.645,o+.865,.728,.733,1.02,1.40,BLACK,.004);E.b(o+.670,o+.840,.7325,.7345,1.05,1.24,FRD,.003);E.b(o+.660,o+.850,.733,.745,1.035,1.05,STEEL,.002)
OAKD=mat('oakd','C99F6C',.45);OAKR=mat('oakr','C99F6C',.45);REED=mat('reed','E8EFEC',.15)
HOB=mat('hob','17181A',.62)
FRUIT=[mat('ap%d'%i,c,.35) for i,c in enumerate(('A5452F','8C9A45','B0562F'))]
def larder(u0,u1):
    E.front(u0,u1,.15,.87,.58,GREEN,'krt');E.front(u0,u1,.87,2.30,.58,GREEN,'br1.15')
def ovens(o):
    E.front(o,o+.6,.15,.45,.58,GREEN,'cup');E.front(o,o+.6,.45,.75,.58,GREEN,'cup')
    E.front(o,o+.3,1.755,2.30,.58,GREEN,'krb');E.front(o+.3,o+.6,1.755,2.30,.58,GREEN,'klb')
    E.b(o+.002,o+.598,.575,.60,.752,1.753,GREEN,0)
    for z0,z1,ctl in((.76,1.355,.10),(1.365,1.745,.085)):
        E.b(o+.004,o+.596,.58,.612,z0,z1,BLACK,.003);E.b(o+.004,o+.596,.58,.616,z1-ctl,z1,STEEL,.003);zc=z1-ctl/2
        E.b(o+.22,o+.38,.616,.618,zc-.022,zc+.022,BLACK,0)
        for q in(.10,.50): cyl(E.p(o+q,.614,zc),E.p(o+q,.638,zc),.018,STEEL,20)
        zh=z1-ctl-.045
        cyl(E.p(o+.05,.655,zh),E.p(o+.55,.655,zh),.009,STEEL,14)
        for q in(.08,.52): cyl(E.p(o+q,.61,zh),E.p(o+q,.655,zh),.007,STEEL,12)
def hobrun(st,L,M,R,doors):
    # st = where the tall units end; L, M, R = unit widths, M is the hob unit
    a=st+L;b=a+M;e=b+R;HB=(a+b)/2
    E.b(st,4.365,0,.53,0,.15,GREEN);E.b(st,4.365,0,.625,.88,.91,Q,.003)
    with tag(splash='!upstand'): E.b(st,4.365,0,.012,.91,1.62,TILE,0)
    E.b(a,b,0,.021,.911,1.50,Q,.002)
    with tag(upst='low'): E.b(st,4.365,0,.02,.91,1.01,Q,.002)
    with tag(upst='hob|both'):   # full height quartz stops at whatever is above it
        for w_,z in(('single|oak',1.50),('open|openr',1.45),('cupboards|shelf|oakc|cupr',1.40)):
            with tag(wall=w_): E.b(st,a,0,.0205,.911,z,Q,0)
        for w_,z in(('single|cupr|openr',1.50),('open|shelf',1.45),('cupboards|oak|oakc',1.40)):
            with tag(wall=w_): E.b(b,4.365,0,.0205,.911,z,Q,0)
    E.base(a,b,'2',GREEN)   # doors, not drawers: the venting hob needs the space
    E.b(e,4.365,0,.6,.15,.88,GREEN)
    if doors:
        with tag(units='fit'): E.base(st,a,'d3',GREEN);E.base(b,e,'d3',GREEN)
        with tag(units='cupboards'): E.base(st,a,'2',GREEN);E.base(b,e,'2',GREEN)
    else: E.base(st,a,'d3',GREEN);E.base(b,e,'d3',GREEN)
    # AEG 6000 SaphirMatt extractor hob TCH74B01FZ: 710 x 520, matt black. Left zones 210 mm, right 180 rear and 145 front
    E.b(HB-.355,HB+.355,.06,.58,.91,.916,HOB,.002)
    E.b(HB-.05,HB+.05,.18,.44,.916,.918,HOB,.002)
    for i in range(8): E.b(HB-.042,HB+.042,.197+i*.029,.207+i*.029,.918,.9195,BLACK,0)
    for u,d,r in((HB+.205,.19,.105),(HB+.205,.42,.105),(HB-.205,.19,.09),(HB-.205,.42,.0725)):
        p=E.p(u,d,.9165); tube([(p[0]+r,p[1],p[2]),(p[0],p[1]+r,p[2]),(p[0]-r,p[1],p[2]),(p[0],p[1]-r,p[2])],.0009,RING,True)
    for i in range(7): E.b(HB-.15+i*.05-.006,HB-.15+i*.05+.006,.555,.561,.9155,.9168,RING,0)
    # pan, boards, jars, fruit, sockets
    p=E.p(HB-.205,.19,.918); lathe(p[0],p[1],p[2],[(.085,0),(.09,.01),(.09,.10),(.095,.103)],PAN,28); lathe(p[0],p[1],p[2]+.103,[(.095,0),(.08,.02),(.02,.03),(.02,.05)],PAN,28)
    cyl(E.p(st+.19,.05,1.065),E.p(st+.19,.067,1.067),.155,OAKZ,48);E.b(st+.31,st+.50,.055,.071,.91,1.24,OAKZ,.006)
    for u in(a-.158,e-.158):
        with tag(upst='low'): E.b(u,u+.146,0,.018,1.10,1.186,WHITE)
        with tag(upst='hob|both'): E.b(u,u+.146,0,.029,1.10,1.186,WHITE)
    if R>.7:
        for q,h in((.12,.17),(.25,.14),(.37,.11)):
            p=E.p(b+q,.13,.91); lathe(p[0],p[1],p[2],[(.045,0),(.048,.01),(.048,h),(.044,h+.005)],CER,28); cyl((p[0],p[1],p[2]+h),(p[0],p[1],p[2]+h+.018),.047,OAKZ,28)
    p=E.p(e-.2,.32,.91); lathe(p[0],p[1],p[2],[(.05,0),(.06,.01),(.13,.075),(.135,.08),(.125,.075),(.05,.015)],POT,32)
    for i,(dx,dy) in enumerate(((0,.04),(.05,-.03),(-.05,-.03))): ball(p[0]+dx,p[1]+dy,.98,.036,FRUIT[i])
def crockery(R,u0,u1,d,z):
    k=0;u=u0+.12
    while u<u1-.1:
        p=R.p(u,d,z)
        if k%4==0:
            for i in range(4): lathe(p[0],p[1],p[2]+i*.016,[(.05,0),(.085,.014),(.088,.016),(.08,.014)],CER,24)
        elif k%4==1: lathe(p[0],p[1],p[2],[(.035,0),(.04,.02),(.04,.13),(.03,.16),(.03,.18)],POT,20)
        elif k%4==2:
            for i in range(2): lathe(p[0],p[1],p[2]+i*.05,[(.035,0),(.07,.055),(.073,.06),(.066,.056)],CER,24)
        else: lathe(p[0],p[1],p[2],[(.04,0),(.055,.05),(.05,.10),(.03,.14)],GREEN,20)
        k+=1;u+=.2
def wall_lamp(R,u,z):
    # swan neck: brass plate and arm, white glass shade
    p=R.p; cyl(p(u,0,z),p(u,.018,z),.045,BRASS,28)
    tube([p(u,.015,z),p(u,.08,z+.035),p(u,.15,z+.05),p(u,.19,z+.02),p(u,.19,z-.02)],.007,BRASS)
    q=p(u,.19,z-.09); cyl((q[0],q[1],q[2]+.045),(q[0],q[1],q[2]+.08),.02,BRASS,20)
    lathe(q[0],q[1],q[2],[(.115,0),(.095,.02),(.05,.042),(.022,.052)],OPAL,36); ball(q[0],q[1],q[2]+.012,.026,GLOW,16)
def oak_cabinet(u0,u1):
    # open wall unit, 900 high and 300 deep, with solid oak and reeded glass doors (Etsy listing 4490661205: 300 to 600 wide, frame 40+)
    z0,z1=1.40,2.30;t=.018
    E.b(u0,u0+t,0,.30,z0,z1,OAKD);E.b(u1-t,u1,0,.30,z0,z1,OAKD);E.b(u0+t,u1-t,0,.30,z0,z0+t,OAKR);E.b(u0+t,u1-t,0,.30,z1-t,z1,OAKR);E.b(u0+t,u1-t,0,.008,z0+t,z1-t,CARC,0)
    for z in(1.69,1.98): E.b(u0+t,u1-t,.008,.27,z,z+t,OAKR)
    for z in(z0+t,1.69+t,1.98+t): crockery(E,u0-.02,u1-.02,.15,z)
    n=2 if u1-u0>=.6 else 1; w=(u1-u0)/n; f=.05
    for i in range(n):
        a,b=u0+i*w+.0015,u0+(i+1)*w-.0015; lo,hi=z0+.002,z1-.002
        E.b(a,a+f,.30,.322,lo,hi,OAKD,.002);E.b(b-f,b,.30,.322,lo,hi,OAKD,.002)
        E.b(a+f,b-f,.30,.322,lo,lo+f,OAKR,.002);E.b(a+f,b-f,.30,.322,hi-f,hi,OAKR,.002)
        E.b(a+f,b-f,.308,.313,lo+f,hi-f,REED,0)
        E.handle('krb' if n==2 and i==0 else 'klb',a,b,lo,hi,.322)
def wallrun(st,L,M,R):
    # wall units are 900 high, 300 deep, tops level with the tall units; nothing above the hob
    A=st+L;B=A+M;e=B+R
    with tag(splash='!upstand'): E.b(st,4.365,0,.010,1.62,2.449,TILE,0)
    def cups(u0,u1):
        E.b(u0,u1,.012,.32,1.40,2.30,WALLU,0);m=(u0+u1)/2;E.front(u0,m,1.40,2.30,.32,WALLU,'krb');E.front(m,u1,1.40,2.30,.32,WALLU,'klb');E.cornice(u0,u1,.34,2.30,H,WALLU);E.b(u0+.05,u1-.05,.2,.215,1.393,1.399,GLOW,0)
    def shelves(u0,u1):
        for z in(1.45,1.86):
            E.b(u0,u1,.012,.25,z,z+.035,OAK,.003); crockery(E,u0,u1,.13,z+.035)
            for q in(u0+.1,u1-.1): E.b(q-.008,q+.008,.012,.20,z-.012,z,BRASS)
    # cupr and openr: the unit to the left of the hob is left out
    with tag(wall='cupboards|shelf|oakc|cupr'): cups(st,A)
    with tag(wall='open|openr'): shelves(st+.02,A-.02)
    with tag(wall='cupboards'): cups(B,e);E.b(e,4.365,0,.34,1.40,H-.001,WALLU)
    with tag(wall='shelf|open'): shelves(B+.02,4.36)
    with tag(wall='oak|oakc'): oak_cabinet(B,e)
    with tag(wall='oak'):
        E.b(st+.005,B-.001,0,.21,1.50,1.55,WALL,.003); crockery(E,st+.24,B-.05,.11,1.55)
        E.b(st+.05,st+.22,.03,.045,1.55,1.79,OAKZ,.002);E.b(st+.065,st+.205,.045,.047,1.565,1.775,ART[0],0)
        with tag(lamps='wall'): wall_lamp(E,st+(B-st)*.28,2.02);wall_lamp(E,st+(B-st)*.72,2.02)
    with tag(wall='single'):
        E.b(st+.005,4.364,0,.21,1.50,1.55,WALL,.003); crockery(E,st+.24,A+.1,.11,1.55); crockery(E,B-.1,4.10,.11,1.55)
        for k,(a_,c) in enumerate(((st+.05,'2F6E73'),(4.15,'E9DCC6'))):
            E.b(a_,a_+.17,.03,.045,1.55,1.79,OAKZ,.002);E.b(a_+.015,a_+.155,.045,.047,1.565,1.775,ART[k],0)
        with tag(lamps='wall'): wall_lamp(E,A-.05,2.02);wall_lamp(E,B+.05,2.02)
ART=[mat('art0','2F6E73',.8),mat('art1','E9DCC6',.8)]
for kind,st,o,sets_ in(('american',1.94,1.32,((.8,.8,.8),(1.0,.8,.6))),('both',2.24,1.62,((.6,.9,.6),(.8,.8,.5))),('integrated',1.82,1.2,((.8,.9,.8),(1.0,.9,.6)))):
    with tag(tall=kind):
        cur[0]='east'
        if kind=='integrated':
            E.b(0,1.8,0,.53,0,.15,GREEN);E.b(0,1.8,0,.575,.15,2.30,GREEN,0)
            E.front(0,.6,.15,.87,.58,GREEN,'krt');E.front(0,.6,.87,2.30,.58,GREEN,'br1.15');larder(.6,1.2)
        else:
            american(.32 if kind=='american' else 0,kind=='american')
            if kind=='american':   # 20 filler at the wall, 300 pull-out larder, fridge bay, ovens
                E.b(0,.02,0,.60,0,2.30,GREEN);E.b(.02,.32,0,.53,0,.15,GREEN);E.b(.02,.32,0,.575,.15,2.30,GREEN,0)
                E.front(.02,.32,.15,1.05,.58,GREEN,'krt',.065);E.front(.02,.32,1.05,2.30,.58,GREEN,'br1.25',.065)
                E.b(1.32,st,0,.53,0,.15,GREEN);E.b(1.32,st-.02,0,.575,.15,2.30,GREEN,0)
            else: E.b(1.02,st,0,.53,0,.15,GREEN);E.b(1.02,st-.02,0,.575,.15,2.30,GREEN,0);larder(1.02,1.62)
        ovens(o);E.b(st-.02,st,0,.60,0,2.30,GREEN);E.cornice(0,st,.60,2.30,H,GREEN)
        for i,(L_,M_,R_) in enumerate(sets_):
            with tag(units='equal' if i else 'fit|cupboards'):
                cur[0]='east';hobrun(st,L_,M_,R_,not i)
                cur[0]='wallunitsE';wallrun(st,L_,M_,R_)
# ---- WEST RUN
cur[0]='west'
Wr=Run((0,1.8),(0,1),(1,0))
Wr.b(0,2.565,0,.53,0,.15,GREEN);Wr.b(0,.015,0,.6,.15,.88,GREEN)
Wr.base(.015,.415,'1l',GREEN);Wr.base(.415,1.015,'x',GREEN);Wr.front(.415,1.015,.15,.88,.58,GREEN,None);
cyl(Wr.p(.56,.632,.845),Wr.p(.87,.632,.845),.006,BRASS)
for q in(.59,.84): cyl(Wr.p(q,.60,.845),Wr.p(q,.632,.845),.005,BRASS)
with tag(sink='belfast|fluted'): Wr.b(1.015,1.815,0,.58,.15,.65,CARC,0);Wr.front(1.015,1.415,.15,.655,.58,GREEN,'krt');Wr.front(1.415,1.815,.15,.655,.58,GREEN,'klt')
with tag(sink='steel|white'): Wr.b(1.015,1.815,.57,.58,.15,.88,CARC,0);Wr.front(1.015,1.415,.15,.88,.58,GREEN,'krt');Wr.front(1.415,1.815,.15,.88,.58,GREEN,'klt')
Wr.base(1.815,1.965,'1r',GREEN);Wr.base(1.965,2.565,'d3',GREEN)
Wr.b(0,1.02,0,.625,.88,.91,Q,.003);Wr.b(1.81,2.565,0,.625,.88,.91,Q,.003);Wr.b(1.02,1.81,0,.14,.88,.91,Q,.003)
# belfast
sk=[(1.02,1.81,.14,.17),(1.02,1.81,.615,.645),(1.02,1.05,.14,.645),(1.78,1.81,.14,.645)]
with tag(sink='fluted'):
    for i in range(15): cyl(Wr.p(1.065+i*.05,.642,.69),Wr.p(1.065+i*.05,.642,.862),.0165,CER,16)
with tag(sink='belfast|fluted'):
    for u0,u1,d0,d1 in sk: Wr.b(u0,u1,d0,d1,.66,.895,CER,.008)
    Wr.b(1.02,1.81,.14,.645,.66,.69,CER,.004)
for k,M_ in(('steel',STEEL),('white',CER)):
    with tag(sink=k):
        Wr.b(1.02,1.81,.52,.625,.88,.91,Q,.003);Wr.b(1.02,1.10,.14,.52,.88,.91,Q,.003);Wr.b(1.73,1.81,.14,.52,.88,.91,Q,.003)
        for u0,u1,d0,d1 in((1.09,1.74,.13,.142),(1.09,1.74,.518,.53),(1.09,1.102,.13,.53),(1.728,1.74,.13,.53)): Wr.b(u0,u1,d0,d1,.69,.88,M_,.002)
        Wr.b(1.09,1.74,.13,.53,.685,.695,M_,.002);cyl(Wr.p(1.415,.33,.694),Wr.p(1.415,.33,.698),.045,RING,24)
def tap(R,u,d,z,m):
    p=R.p
    cyl(p(u,d,z),p(u,d,z+.05),.02,m);cyl(p(u,d,z),p(u,d,z+.2),.012,m)
    tube([p(u,d,z+.18),p(u,d+.02,z+.31),p(u,d+.10,z+.36),p(u,d+.18,z+.31),p(u,d+.2,z+.22)],.011,m)
    for s_ in(-1,1): cyl(p(u,d,z+.09),p(u+s_*.06,d,z+.09),.009,m); cyl(p(u+s_*.055,d,z+.09),p(u+s_*.055,d+.045,z+.115),.0055,m)
tap(Wr,1.415,.08,.91,BRASS)
with tag(splash='!upstand'): Wr.b(0,2.565,0,.012,.91,1.175,TILE,0)
with tag(upst='low|hob'): Wr.b(0,2.565,0,.02,.91,1.01,Q,.002)
with tag(upst='both'): Wr.b(.50,2.33,0,.0205,.91,1.175,Q,0);Wr.b(0,.50,0,.0205,.91,1.50,Q,0);Wr.b(2.33,2.565,0,.0205,.91,1.50,Q,0)
with tag(lamps='wall'): wall_lamp(Wr,.20,1.86)
# slim larder on step wall
cur[0]='slim'
L=Run((.64,0),(0,1),(1,0))
with tag(side='larder'):
    L.b(1.13,1.73,0,.25,0,.15,GREEN);L.b(1.13,1.73,0,.30,.15,2.30,GREEN,0);L.front(1.13,1.73,.15,1.40,.30,GREEN,'br1.15');L.front(1.13,1.73,1.40,2.30,.30,GREEN,'krb');L.cornice(1.13,1.73,.32,2.30,H,GREEN)
with tag(side='shelves'):
    for z in(1.30,1.68):
        L.b(.30,1.74,0,.17,z,z+.032,OAK,.003)
        for q in(.45,1.59): L.b(q-.008,q+.008,0,.14,z-.012,z,BRASS)
        if z<2: crockery(L,.95 if z<1.5 else .30,1.74,.09,z+.032)
    bx=[mat('bk%d'%i,c,.7) for i,c in enumerate(('7A3B2E','2F4A56','C6B48A','56664F','8A6F8C'))];u=.36
    for i in range(14): w_=random.uniform(.018,.038);L.b(u,u+w_,.02,random.uniform(.12,.15),1.332,1.332+random.uniform(.19,.26),bx[i%5],.001);u+=w_+.001
# column radiator
for i in range(12):
    yy=.30+i*.05; 
    for d in(.05,.10): cyl(L.p(yy,d,.17),L.p(yy,d,.77),.0125,WHITE,16)
    for z in(.17,.77): cyl(L.p(yy,.05,z),L.p(yy,.10,z),.0125,WHITE,16)
for z in(.18,.76): cyl(L.p(.29,.075,z),L.p(.86,.075,z),.014,WHITE,16)
# ---- UTILITY
cur[0]='util'
U=Run((-3.40,1.437),(1,0),(0,-1)); X=3.677
U.b(0,X,0,.53,0,.15,UTIL)
U.b(0,.6,0,.58,.15,2.30,UTIL,0);U.front(0,.6,.15,2.30,.58,UTIL,'br1.1');U.cornice(0,.6,.60,2.30,HU,UTIL)
U.base(.6,1.2,'d3',UTIL);U.base(1.2,1.8,'1l',UTIL);U.base(1.8,2.4,'1r',UTIL);U.base(2.4,3.0,'1l',UTIL)
U.b(.6,3.02,0,.625,.88,.91,UTOP,.003)
with tag(splash='!upstand'): U.b(.6,3.02,0,.012,.91,1.40,TILEU,0)
U.b(.6,3.02,0,.02,.91,1.01,UTOP,.002)
# laundry tower
with tag(laundry='doors'):
    for u0,u1,h in((3.02,3.3485,'br1.15'),(3.3485,3.677,'bl1.15')): U.front(u0,u1,.15,1.93,.60,UTIL,h,.06)
t0,t1=3.02,X
U.b(t0,t0+.02,0,.60,.0,2.30,UTIL);U.b(t1-.02,t1,0,.60,0,2.30,UTIL);U.b(t0,t1,0,.02,0,2.30,UTIL);U.b(t0,t1,0,.60,1.92,1.94,UTIL);U.b(t0+.021,t1-.021,0,.58,1.941,2.249,UTIL,0)
U.front(t0,(t0+t1)/2,1.94,2.30,.58,UTIL,'krb',.06);U.front((t0+t1)/2,t1,1.94,2.30,.58,UTIL,'klb',.06);U.cornice(t0,t1,.60,2.30,HU,UTIL)
for z in(.15,1.005):
    c=(t0+t1)/2;U.b(c-.298,c+.298,.03,.575,z,z+.845,WHITE,.006)
    p=U.p(c,.578,z+.37)
    cyl(U.p(c,.57,z+.37),U.p(c,.595,z+.37),.19,STEEL,64);cyl(U.p(c,.58,z+.37),U.p(c,.603,z+.37),.155,BLACK,64)
    U.b(c-.06,c+.10,.575,.578,z+.74,z+.80,BLACK,0);cyl(U.p(c+.19,.575,z+.77),U.p(c+.19,.595,z+.77),.025,STEEL);U.b(c-.28,c-.12,.575,.578,z+.73,z+.81,WHITE)
# sink inset + tap
U.b(1.27,1.73,.12,.52,.91,.918,CER,.004);U.b(1.30,1.70,.15,.49,.914,.9195,mat('sinkin','C9C7C1',.3),0)
tap(U,1.5,.07,.91,BRASS)
cur[0]='wallunitsU'
for u0,u1 in((.6,1.2),(1.8,2.4),(2.4,3.02)):
    U.b(u0,u1,.0,.33,1.40,2.30,UTIL,0);m=(u0+u1)/2;U.front(u0,m,1.40,2.30,.33,UTIL,'krb',.065);U.front(m,u1,1.40,2.30,.33,UTIL,'klb',.065);U.cornice(u0,u1,.35,2.30,HU,UTIL);U.b(u0+.04,u1-.04,.2,.215,1.393,1.399,GLOW,0)
U.b(1.2,1.8,0,.26,1.90,1.93,OAKX);cyl(U.p(1.2,.2,1.72),U.p(1.8,.2,1.72),.008,BRASS)
for q,col in((1.29,LEAF),(1.44,CER),(1.62,POT)): 
    p=U.p(q,.13,1.93); lathe(p[0],p[1],p[2],[(.045,0),(.055,.03),(.055,.14),(.04,.17),(.038,.2)],col)
# boot side: shallow shoe cabinet, peg rail, shelf
cur[0]='boot'
for z in(.12,.42):
    for i in range(4): US.b(.82,1.84,.012+i*.05,.052+i*.05,z,z+.02,OAKX,.002)
for q in(.80,1.82): US.b(q,q+.04,0,.205,0,.45,OAKX,.003)
US.b(.80,1.86,0,.022,1.60,1.70,OAKX,.003)
for i in range(6):
    q=.9+i*.172;cyl(US.p(q,.02,1.65),US.p(q,.085,1.662),.009,OAKX);cyl(US.p(q,.082,1.661),US.p(q,.094,1.663),.014,OAKX)
US.b(.80,1.86,0,.19,1.86,1.885,OAKX,.003)
for q in(.95,1.71): US.b(q-.012,q+.012,0,.15,1.74,1.86,OAKX)
for q in(1.05,1.33,1.61): US.b(q-.12,q+.12,.02,.18,1.885,2.05,LINEN,.006);US.b(q-.03,q+.03,.18,.183,1.95,1.99,BRASS)
p=US.p(1.0,.1,.44); lathe(p[0],p[1],p[2],[(.05,0),(.06,.06),(.05,.12)],CER)
# ---- decor kitchen
cur[0]='decor'
def plant(x,y,z,r,h,n,pot):
    lathe(x,y,z,[(r*.7,0),(r,h),(r*.9,h),(r*.85,h*.85)],pot)
    for i in range(n):
        t=random.random()*6.28; e=random.uniform(.3,1); L_=random.uniform(.09,.2); d=Vector((math.cos(t)*e*.6,math.sin(t)*e*.6,1)).normalized()
        q=Vector((x,y,z+h*.85)); tip=q+d*L_
        cyl(q,tip,.0015,LEAF,8); ball(tip.x,tip.y,tip.z,.022,LEAF,12,(random.random()*2,random.random()*2,t),(1,.55,.15))
plant(.07,2.55,1.2,.055,.10,26,POT);plant(.07,3.9,1.2,.05,.09,22,CER)
Wr.b(1.98,2.36,.06,.075,.91,1.16,OAKZ,.006)
p=Wr.p(1.90,.12,.91); lathe(p[0],p[1],p[2],[(.03,0),(.032,.13),(.012,.15),(.012,.19)],mat('soap','6A4A2C',.2))
p=Wr.p(.30,.2,.91); lathe(p[0],p[1],p[2],[(.07,0),(.075,.12),(.05,.17),(.045,.2)],STEEL)
box(2.45-.0,2.45-.0+.001,0,.001,0,.001,CEIL,0)
# tea towel on dishwasher rail
Wr.b(.64,.80,.625,.641,.52,.853,LINEN,.004)
# lights fittings (4 per plan)
cur[0]='fit'
LY=[.50,1.545,2.59,3.62]
with tag(light='spots'):
    for y in(.35,1.15,1.95,2.75,3.55,4.05):
        for x in(1.08,1.86): cyl((x,y,H-.004),(x,y,H),.045,WHITE,28);cyl((x,y,H-.006),(x,y,H-.002),.034,GLOW,28)
with tag(light='pendant'):
    for y in LY:
        cyl((1.45,y,H-.02),(1.45,y,H),.05,BRASS,24);cyl((1.45,y,H-.2),(1.45,y,H-.02),.003,BLACK,8)
        lathe(1.45,y,H-.33,[(.135,0),(.125,.045),(.08,.10),(.03,.125),(.025,.15)],GREEN,36);lathe(1.45,y,H-.328,[(.05,0),(.05,.03),(.02,.05)],GLOW,20)
with tag(light='opal'):
    for y in (LY[1]-.35,LY[2]+.35):
        cyl((1.45,y,H-.02),(1.45,y,H),.05,BRASS,24);cyl((1.45,y,H-.17),(1.45,y,H-.02),.007,BRASS,12)
        tube([(1.45,y-.24,H-.21),(1.45,y-.22,H-.165),(1.45,y,H-.17),(1.45,y+.22,H-.165),(1.45,y+.24,H-.21)],.007,BRASS)
        for q in(-.24,.24): cyl((1.45,y+q,H-.25),(1.45,y+q,H-.21),.02,BRASS,20);lathe(1.45,y+q,H-.32,[(.13,0),(.11,.02),(.055,.05),(.022,.07)],OPAL,36);ball(1.45,y+q,H-.305,.028,GLOW,16)
TG['light']='globe'
for y in LY:
    cyl((1.45,y,H-.02),(1.45,y,H),.06,BRASS); cyl((1.45,y,H-.07),(1.45,y,H-.02),.012,BRASS)
    ball(1.45,y,H-.135,.075,GLOW,32)
TG.clear()
cyl((1.0,2.35,H-.03),(1.0,2.35,H),.05,WHITE)
sx,sy=-3.40+1.83,1.437-.835
cyl((sx,sy,HU-.012),(sx,sy,HU+.001),.20,WHITE,64);cyl((sx,sy,HU-.014),(sx,sy,HU),.175,SUNP,64)
# sockets/switches
for y in(.14,.24): L.b(y-.043,y+.043,0,.008,1.05,1.136,WHITE)
for u in(.22,): Wr.b(u-.073,u+.073,.0,.028,1.05,1.136,WHITE)
# exterior
cur[0]='ext'
box(-60,60,-60,80,-.7,-.6,GRASS,0);box(.6,2.35,4.74,5.64,-.6,-.03,CONC);box(.6,2.35,5.64,5.9,-.6,-.2,CONC);box(.6,2.35,5.9,6.15,-.6,-.37,CONC)
# The garden, placed by eye from the owner's photo. The trees behind are woodland.jpg, drawn by index.html
def beam(a,b,z0,z1,d0,d1,m,off=0):
    # a board from a to b on plan, between two offsets to the left of that line
    a,b=Vector((a[0],a[1],0)),Vector((b[0],b[1],0)); n=Vector((-(b-a).y,(b-a).x,0)).normalized()
    v=[p+n*d+Vector((0,0,z)) for p in(a,b) for d in(d0,d1) for z in(z0,z1)]
    me=bpy.data.meshes.new('g'); me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); ob=bpy.data.objects.new('g',me); C.objects.link(ob); return add(ob,m)
def along(a,b,s): return (a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s)
G0=-.6
LARCH=[mat('larch%d'%i,c,.9) for i,c in enumerate(('A08C74','8E7B66','B09A80','96826F'))]; REDM=mat('redroof','8C2F31',.6); WEATH=[mat('weath%d'%i,c,.95) for i,c in enumerate(('8F8D83','7F7D73','9C998E'))]
PICK=mat('picket','B4B0A8',.95); SHED=mat('shedred','8A4A41',.85); FELT=mat('felt','6F777B',.9); POLE=mat('pole','A98F74',.9); PANE=mat('pane','1C2226',.15)
# long larch-clad shed on the left: overlapping vertical boards, red metal roof edge, two windows and a door
P,Q_=(-5.1,10.2),(-4.22,23.4); L_=math.dist(P,Q_); nb=int(L_/.145)
beam(P,Q_,G0,G0+2.42,.05,4.0,LARCH[1])
for i in range(nb):
    beam(along(P,Q_,i/nb),along(P,Q_,(i+.93)/nb),G0+.05,G0+2.42,-.025*(i%2),.05,LARCH[random.randrange(4)])
n_=Vector((-(Q_[1]-P[1]),Q_[0]-P[0])).normalized(); E_=(P[0]+n_.x*4,P[1]+n_.y*4)
for i in range(27): beam(along(E_,P,i/27),along(E_,P,(i+.93)/27),G0+.05,G0+2.42,-.025*(i%2),.05,LARCH[random.randrange(4)])
beam(along(P,Q_,-.02),along(P,Q_,1.02),G0+2.42,G0+2.60,-.12,4.2,REDM)
for a_,b_,z0,z1 in((.36,.43,1.2,1.95),(.80,.87,1.1,1.8)):
    beam(along(P,Q_,a_),along(P,Q_,b_),G0+z0,G0+z1,-.05,.0,LARCH[0]);m_=(a_+b_)/2
    for u,v in((a_+.006,m_-.002),(m_+.002,b_-.006)): beam(along(P,Q_,u),along(P,Q_,v),G0+z0+.07,G0+z1-.06,-.055,.0,PANE)
for u in(.625,.698): beam(along(P,Q_,u),along(P,Q_,u+.002),G0+.05,G0+2.05,-.032,.0,LARCH[1])
beam(along(P,Q_,.622),along(P,Q_,.703),G0+2.03,G0+2.11,-.06,.0,LARCH[0])
# white picket fence at the end
a_,b_=(-4.3,22.9),(6.7,22.9)
for z in(.25,.80): beam(a_,b_,G0+z,G0+z+.08,.0,.03,PICK)
for i in range(82):
    x0=a_[0]+i*.134;v=[(x0,y_,G0+z) if k!=2 else (x0+.045,y_,G0+1.16) for y_ in(22.875,22.9) for k,z in((0,.06),(1,1.08),(2,0))]
    v=[(x,y_,z) for y_ in(22.875,22.9) for x,z in((x0,G0+.06),(x0+.09,G0+.06),(x0+.09,G0+1.08),(x0+.045,G0+1.16),(x0,G0+1.08))]
    me=bpy.data.meshes.new('p');me.from_pydata(v,[],[(0,1,2,3,4),(9,8,7,6,5)]+[(k,k+5,(k+1)%5+5,(k+1)%5) for k in range(5)]);ob=bpy.data.objects.new('p',me);C.objects.link(ob);add(ob,PICK)
# weathered hit-and-miss fence on the right
a_,b_=(4.75,4.9),(6.75,22.9);n=11
for i in range(n):
    u,v=along(a_,b_,i/n),along(a_,b_,(i+1)/n); beam(u,along(u,v,.05),G0,G0+1.68,-.05,.05,WEATH[1])
    for k in range(9): beam(u,v,G0+.10+k*.175,G0+.24+k*.175,*((.05,.075) if k%2 else (-.075,-.05)),WEATH[random.randrange(3)])
# small red shed and the pole
x0,x1,y0,y1=3.55,5.9,19.2,21.0
for k in range(14): box(x0,x1,y0-.012*(k%2),y1,G0+.05+k*.133,G0+.05+k*.133+.13,SHED,0)
v=[(x,y,z) for x in(x0-.08,x1+.08) for y,z in((y0-.1,G0+1.86),((y0+y1)/2,G0+2.3),(y1+.1,G0+1.86))]
me=bpy.data.meshes.new('r');me.from_pydata(v,[],[(0,1,4,3),(1,2,5,4),(0,2,1),(3,4,5),(0,3,5,2)]);ob=bpy.data.objects.new('r',me);C.objects.link(ob);add(ob,FELT)
cyl((6.05,16.8,G0),(6.12,16.8,G0+6.0),.13,POLE,16)
# ---- lighting
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.80,.90,1,1);bg.inputs[1].default_value=2.0
def area(loc,rot,sx,sy,p,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=p;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=rot;C.objects.link(o);o.visible_camera=False;o.visible_glossy=False;return o
sun=bpy.data.lights.new('s','SUN');sun.energy=2.6;sun.angle=.03;sun.color=(1,.9,.76);o=bpy.data.objects.new('s',sun);C.objects.link(o);o.rotation_euler=Vector((1,-.28,-.62)).to_track_quat('-Z','Y').to_euler()
area((-.35,3.215,1.7),(0,-math.pi/2,0),.9,1.75,45,(.93,.97,1))
area((1.485,4.85,1.1),(-math.pi/2,0,0),1.5,2,55,(.93,.97,1))
area((3.6,-1.8,1.55),(0,math.pi/2,0),1.1,1.7,60,(.95,.97,1))
area((1.45,2.0,H-.25),(0,0,0),.6,3.4,16,(1,.93,.84))
area((-3.85,.37,1.45),(0,-math.pi/2,0),.9,.55,18,(.94,.97,1))
area((sx,sy,HU-.03),(0,0,0),.3,.3,24,(.97,.98,1)); area((-1.6,.45,HU-.05),(0,0,0),2.6,.5,14,(1,.95,.88))
for ob in groups['ext']: pass

import json,base64,os
import numpy as np
for obs in groups.values():
    for ob in obs:
        t=ob.get('tg','')
        off=lambda k,v:DEFAULT[k]==v[1:] if v[0]=='!' else DEFAULT[k] not in v.split('|')
        if t and any(off(*c.split('=')) for c in t.split('&')): ob.hide_viewport=ob.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('kitchen.blend'),compress=True)
for obs in groups.values():
    for ob in obs: ob.hide_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
out={}
for g,obs in groups.items():
    for ob in obs:
        if not ob.data.materials or ob.data.materials[0] is None: continue
        ev=ob.evaluated_get(dg); me=ev.to_mesh(); mw=ev.matrix_world; nm=mw.to_3x3()
        if not len(me.vertices): continue
        lo=min((mw@v.co).z for v in me.vertices)
        top= g=='ceil' or g=='fit' or g.startswith('wallunits') or (g=='dining' and lo>2.3) or (g.startswith('wall') and lo>1.9)
        A=out.setdefault((ob.data.materials[0].name,'top' if top else 'ext' if g=='ext' else 'main',ob.get('tg','')),([],[]))
        me.calc_loop_triangles(); cn=me.corner_normals; vs=[mw@v.co for v in me.vertices]
        for t in me.loop_triangles:
            for l in t.loops:
                p=vs[me.loops[l].vertex_index]; n=(nm@cn[l].vector).normalized()
                A[0].extend((p.x,p.z,-p.y)); A[1].extend((n.x,n.z,-n.y))
rows=[];tri=0
for (m,l,t),(P,N) in out.items():
    P=np.array(P,'f8').reshape(-1,3);N=np.array(N,'f8').reshape(-1,3)
    k=.00025 if np.abs(P).max()<8.1 else float(np.abs(P).max())/32000
    q=np.concatenate([np.round(P/k),np.round(N*120)],1).astype('i4')
    u,inv=np.unique(q,axis=0,return_inverse=True); z=np.zeros((len(u),1),'i4'); wide=len(u)>65535; tri+=len(inv)//3
    raw=np.concatenate([u[:,:3],z],1).astype('<i2').tobytes()+np.concatenate([u[:,3:],z],1).astype('i1').tobytes()+inv.reshape(-1).astype('<u4' if wide else '<u2').tobytes()
    M=bpy.data.materials[m].node_tree.nodes.get('Principled BSDF')
    d=dict(m=m,l=l,t=t,k=k,v=len(u),w=int(wide),c=[round(x,4) for x in M.inputs['Base Color'].default_value[:3]] if M else [1,1,1],r=round(M.inputs['Roughness'].default_value,2) if M else 0,me=round(M.inputs['Metallic'].default_value,2) if M else 0,b=base64.b64encode(raw).decode())
    rows.append(json.dumps(d,separators=(',',':')))
open('kitchen-model.json','w').write('[\n'+',\n'.join(rows)+'\n]')
print('written kitchen-model.json and kitchen.blend',len(rows),'meshes',tri,'triangles')
