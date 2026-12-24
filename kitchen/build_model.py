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
CARC=mat('carc','D8D2C4',.6); BRASS=mat('brass','B08D55',.28,1); STEEL=mat('steel','B9BBBD',.25,1); CER=mat('cer','F6F4EF',.12,coat=.5)
BLACK=mat('blk','0B0C0E',.08,coat=.6); GREY=mat('upvc','4A4F54',.4); WHITE=mat('white','F2F2F0',.3); RING=mat('ring','55585C',.3)
SKIRT=mat('sk','F3F0E9',.4); CONC=mat('conc','A8A6A0',.9); GLOW=mat('glow','FFE6C4',.5,emit=5); SUNP=mat('sunp','F4F8FF',.5,emit=9)
OAK=wood('oak','C99F6C','9C7143','Y'); OAKX=wood('oakx','C99F6C','9C7143','X'); OAKZ=wood('oakz','C08F5A','8A6038','Z')
FLOOR=tiles('floor','YXZ','C7A276','AE8456','6B4E32',1.8,.18,.0016,.42,.37,.3,.001,True)
SLATE=tiles('slate','XYZ','B9B3A6','A69F92','8E887C',.6,.4,.004,.5,.5,.5)
TILE=tiles('tile','YZX','F2EEE4','E2DCCD','D2CCBF',.2,.0655,.0022,.12,.5,.6)
TILEU=tiles('tileu','XZY','F2EEE4','E2DCCD','D2CCBF',.2,.0655,.0022,.12,.5,.6)
Q=mat('quartz','F0EDE6',.18); c=coord(Q); n=nd(Q,'ShaderNodeTexNoise',Scale=1.7,Detail=9.,Distortion=2.2); ln(Q,c,0,n,'Vector'); R=nd(Q,'ShaderNodeValToRGB'); e=R.color_ramp.elements; e[0].position=.485;e[1].position=.53;e[0].color=lin('F0EDE6');e[1].color=lin('F0EDE6'); m=e.new(.505); m.color=lin('CFC9BD'); ln(Q,n,0,R,0); ln(Q,R,0,Q.node_tree.nodes['Principled BSDF'],'Base Color')
GL=bpy.data.materials.new('gl'); GL.use_nodes=True; t=GL.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.07; tr=t.nodes.new('ShaderNodeBsdfTransparent'); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02
t.links.new(tr.outputs[0],x.inputs[1]);t.links.new(g.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
LEAF=mat('leaf','4F6B3C',.5); GRASS=mat('grass','66744A',1); PINE=mat('pine','34462F',1); LINEN=mat('linen','CFC5B2',.95); POT=mat('pot','B9A58A',.8)
groups={}; cur=['base']
def add(ob,m,name=None):
    if m: ob.data.materials.append(m)
    groups.setdefault(cur[0],[]).append(ob); return ob
def box(x0,x1,y0,y1,z0,z1,m,bv=.0015):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
    if m not in (WALL,CEIL,FLOOR,SLATE,GRASS):
        J=lambda:random.uniform(.00004,.0004)
        x0+=J();x1-=J();y0+=J();y1-=J();z0+=J();z1-=J()
        if x1<=x0 or y1<=y0 or z1<=z0: return
    me=bpy.data.meshes.new('b'); me.from_pydata([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    ob=bpy.data.objects.new('b',me); C.objects.link(ob)
    if bv:
        b=ob.modifiers.new('b','BEVEL'); b.width=min(bv,.3*min(x1-x0,y1-y0,z1-z0)); b.segments=2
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
    p,q=Vector(p),Vector(q); d=q-p; bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=seg,location=(p+q)/2); ob=bpy.context.object; ob.rotation_euler=d.to_track_quat('Z','Y').to_euler(); ob.data.shade_smooth()
    e=ob.modifiers.new('e','EDGE_SPLIT'); return add(ob,m)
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
        r=min(rail,(z1-z0)*.27)
        s.b(u0,u0+rail,d,d+t,z0,z1,m);s.b(u1-rail,u1,d,d+t,z0,z1,m);s.b(u0+rail,u1-rail,d,d+t,z0,z0+r,m);s.b(u0+rail,u1-rail,d,d+t,z1-r,z1,m)
        s.b(u0+rail,u1-rail,d,d+t-.009,z0+r,z1-r,m,0)
        f=d+t; mu=(u0+u1)/2; mz=(z0+z1)/2
        if h=='cupt': mz=z1-.0375
        if h in('cup','cupt'): 
            for k in ([mu] if u1-u0<.75 else [u0+(u1-u0)*.25,u0+(u1-u0)*.75]):
                s.b(k-.048,k+.048,f,f+.026,mz+.012,mz+.017,BRASS,.002); s.b(k-.048,k+.048,f+.021,f+.026,mz-.014,mz+.017,BRASS,.002); s.b(k-.048,k-.044,f,f+.026,mz-.010,mz+.017,BRASS); s.b(k+.044,k+.048,f,f+.026,mz-.010,mz+.017,BRASS)
        elif h and h[0]=='k':
            ku=u0+rail/2 if h[1]=='l' else u1-rail/2; kz=z1-.06 if h[2]=='t' else z0+.06
            cyl(s.p(ku,f,kz),s.p(ku,f+.018,kz),.006,BRASS); cyl(s.p(ku,f+.016,kz),s.p(ku,f+.028,kz),.0155,BRASS)
        elif h and h[0]=='b':
            ku=u0+rail/2 if h[1]=='l' else u1-rail/2; kz=float(h[2:])
            cyl(s.p(ku,f+.032,kz-.16),s.p(ku,f+.032,kz+.16),.006,BRASS)
            for q in(-.13,.13): cyl(s.p(ku,f,kz+q),s.p(ku,f+.032,kz+q),.005,BRASS)
    def base(s,u0,u1,kind,m):
        s.b(u0,u1,.0,.58,.15,.88,CARC,0); D=.58
        if kind=='d3':
            s.front(u0,u1,.515,.88,D,m,'cupt');s.front(u0,u1,.15,.515,D,m,'cupt')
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
        box(x+i,x+i+.03,y+s*.17,y+s*.2,0,.9,GREEN); box(x+i,x+i+.03,y-s*.2,y-s*.17,0,.44,GREEN)
    for z in(.6,.72,.84): box(x-.18,x+.18,y+s*.175,y+s*.195,z,z+.05,GREEN)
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
cur[0]='east'
E=Run((2.975,0),(0,1),(-1,0))
E.b(.99,4.365,0,.53,0,.15,GREEN)
FR=mat('frsteel','A3A7AA',.36,.65); FRD=mat('frdark','2A2D30',.5)
# american fridge freezer: 910 wide, 1780 high, 730 deep, 20 mm air each side and 50 mm above
E.b(0,.02,0,.625,0,2.30,GREEN);E.b(.97,.99,0,.625,0,2.30,GREEN)
E.b(.02,.97,0,.58,1.83,2.30,GREEN,0);E.front(.02,.495,1.83,2.30,.58,GREEN,'krb');E.front(.495,.97,1.83,2.30,.58,GREEN,'klb')
E.b(.04,.95,.03,.65,.03,1.78,FRD,.004);E.b(.05,.94,.06,.62,0,.05,FRD)
E.b(.042,.523,.655,.73,.07,1.775,FR,.008);E.b(.529,.948,.655,.73,.07,1.775,FR,.008)
for q in(.488,.564):
    cyl(E.p(q,.77,.62),E.p(q,.77,1.52),.011,STEEL)
    for z in(.66,1.48): cyl(E.p(q,.73,z),E.p(q,.77,z),.008,STEEL)
E.b(.640,.860,.728,.733,1.02,1.40,BLACK,.004);E.b(.665,.835,.7325,.7345,1.05,1.24,FRD,.003);E.b(.655,.845,.733,.745,1.035,1.05,STEEL,.002)
# pull-out larder and oven tower
E.b(.99,1.89,0,.575,.15,2.30,GREEN,0)
E.front(.99,1.29,.15,2.30,.58,GREEN,'br1.15',.065)
E.front(1.29,1.89,.15,.45,.58,GREEN,'cup');E.front(1.29,1.89,.45,.75,.58,GREEN,'cup')
E.front(1.29,1.59,1.755,2.30,.58,GREEN,'krb');E.front(1.59,1.89,1.755,2.30,.58,GREEN,'klb')
E.b(1.292,1.888,.575,.60,.752,1.753,GREEN,0)
def appl(z0,z1,ctl,handle):
    E.b(1.294,1.886,.58,.612,z0,z1,BLACK,.003);E.b(1.294,1.886,.58,.616,z1-ctl,z1,STEEL,.003);zc=z1-ctl/2
    E.b(1.51,1.67,.616,.618,zc-.022,zc+.022,BLACK,0)
    for q in(1.39,1.79): cyl(E.p(q,.614,zc),E.p(q,.638,zc),.018,STEEL)
    zh=z1-ctl-.045
    cyl(E.p(1.34,.655,zh),E.p(1.84,.655,zh),.009,STEEL)
    for q in(1.37,1.81): cyl(E.p(q,.61,zh),E.p(q,.655,zh),.007,STEEL)
appl(.76,1.355,.10,1);appl(1.365,1.745,.085,1)
E.cornice(0,1.89,.60,2.30,H,GREEN)
E.base(1.89,2.645,'d3',GREEN);E.base(2.645,3.545,'d3',GREEN);E.base(3.545,4.30,'d3',GREEN);E.b(4.30,4.365,0,.6,.15,.88,GREEN)
E.b(1.89,4.365,0,.625,.88,.91,Q,.003)
HB=3.095
E.b(HB-.29,HB+.29,.055,.565,.91,.916,BLACK,.002)
for u,d,r in((HB-.15,.18,.075),(HB-.15,.43,.095),(HB+.14,.18,.095),(HB+.14,.43,.075)):
    p=E.p(u,d,.9165); tube([(p[0]+r,p[1],p[2]),(p[0],p[1]+r,p[2]),(p[0]-r,p[1],p[2]),(p[0],p[1]-r,p[2])],.0009,RING,True)
E.b(1.89,4.365,0,.012,.91,1.62,TILE,0)
cur[0]='wallunitsE'
for u0,u1 in((1.89,2.645),(3.545,4.3)):
    E.b(u0,u1,.012,.33,1.45,2.30,CREAM,0);m=(u0+u1)/2;E.front(u0,m,1.45,2.30,.33,CREAM,'krb');E.front(m,u1,1.45,2.30,.33,CREAM,'klb');E.cornice(u0,u1,.35,2.30,H,CREAM)
    E.b(u0+.05,u1-.05,.2,.215,1.443,1.449,GLOW,0)
E.b(4.30,4.365,0,.35,1.45,H-.001,CREAM)
# mantle hood
E.b(2.645,3.545,.012,.44,1.72,2.30,CREAM);E.b(2.615,3.575,.012,.50,1.66,1.72,CREAM,.004);E.b(2.63,3.56,.012,.47,1.60,1.66,CREAM,.004);E.cornice(2.645,3.545,.42,2.30,H,CREAM);E.b(2.765,3.425,.08,.38,1.595,1.601,STEEL);E.front(2.705,3.485,1.76,2.30,.425,CREAM,None,.08)
# ---- WEST RUN
cur[0]='west'
Wr=Run((0,1.8),(0,1),(1,0))
Wr.b(0,2.565,0,.53,0,.15,GREEN);Wr.b(0,.015,0,.6,.15,.88,GREEN)
Wr.base(.015,.415,'1l',GREEN);Wr.base(.415,1.015,'x',GREEN);Wr.front(.415,1.015,.15,.88,.58,GREEN,None);
cyl(Wr.p(.56,.632,.845),Wr.p(.87,.632,.845),.006,BRASS)
for q in(.59,.84): cyl(Wr.p(q,.60,.845),Wr.p(q,.632,.845),.005,BRASS)
Wr.b(1.015,1.815,0,.58,.15,.65,CARC,0);Wr.front(1.015,1.415,.15,.655,.58,GREEN,'krt');Wr.front(1.415,1.815,.15,.655,.58,GREEN,'klt')
Wr.base(1.815,2.515,'d3',GREEN);Wr.b(2.515,2.565,0,.6,.15,.88,GREEN)
Wr.b(0,1.02,0,.625,.88,.91,Q,.003);Wr.b(1.81,2.565,0,.625,.88,.91,Q,.003);Wr.b(1.02,1.81,0,.14,.88,.91,Q,.003)
# belfast
sk=[(1.02,1.81,.14,.17),(1.02,1.81,.615,.645),(1.02,1.05,.14,.645),(1.78,1.81,.14,.645)]
for u0,u1,d0,d1 in sk: Wr.b(u0,u1,d0,d1,.66,.895,CER,.008)
Wr.b(1.02,1.81,.14,.645,.66,.69,CER,.004)
def tap(R,u,d,z,m):
    p=R.p
    cyl(p(u,d,z),p(u,d,z+.05),.02,m);cyl(p(u,d,z),p(u,d,z+.2),.012,m)
    tube([p(u,d,z+.18),p(u,d+.02,z+.31),p(u,d+.10,z+.36),p(u,d+.18,z+.31),p(u,d+.2,z+.22)],.011,m)
    for s_ in(-1,1): cyl(p(u,d,z+.09),p(u+s_*.06,d,z+.09),.009,m); cyl(p(u+s_*.055,d,z+.09),p(u+s_*.055,d+.045,z+.115),.0055,m)
tap(Wr,1.415,.08,.91,BRASS)
Wr.b(0,2.565,0,.012,.91,1.175,TILE,0)
# slim larder on step wall
cur[0]='slim'
L=Run((.64,0),(0,1),(1,0))
# column radiator
for i in range(12):
    yy=.30+i*.05; 
    for d in(.05,.10): cyl(L.p(yy,d,.17),L.p(yy,d,.77),.0125,WHITE,16)
    for z in(.17,.77): cyl(L.p(yy,.05,z),L.p(yy,.10,z),.0125,WHITE,16)
for z in(.18,.76): cyl(L.p(.29,.075,z),L.p(.86,.075,z),.014,WHITE,16)
# ---- UTILITY
cur[0]='util'
U=Run((-3.40,1.437),(1,0),(0,-1)); X=3.677
U.b(0,X,0,.53,0,.15,CREAM)
U.b(0,.6,0,.58,.15,2.25,CREAM,0);U.front(0,.6,.15,2.25,.58,CREAM,'br1.1');U.cornice(0,.6,.60,2.25,HU,CREAM)
U.base(.6,1.2,'d3',CREAM);U.base(1.2,1.8,'1l',CREAM);U.base(1.8,2.4,'1r',CREAM);U.base(2.4,3.0,'1l',CREAM)
U.b(.6,3.02,0,.625,.88,.91,OAKX,.003)
U.b(.6,3.02,0,.012,.91,1.45,TILEU,0)
# laundry tower
t0,t1=3.02,X
U.b(t0,t0+.02,0,.60,.0,2.25,CREAM);U.b(t1-.02,t1,0,.60,0,2.25,CREAM);U.b(t0,t1,0,.02,0,2.25,CREAM);U.b(t0,t1,0,.60,1.86,1.88,CREAM);U.b(t0+.021,t1-.021,0,.58,1.881,2.249,CREAM,0)
U.front(t0,(t0+t1)/2,1.88,2.25,.58,CREAM,'krb',.06);U.front((t0+t1)/2,t1,1.88,2.25,.58,CREAM,'klb',.06);U.cornice(t0,t1,.60,2.25,HU,CREAM)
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
    U.b(u0,u1,.0,.33,1.45,2.25,CREAM,0);m=(u0+u1)/2;U.front(u0,m,1.45,2.25,.33,CREAM,'krb',.065);U.front(m,u1,1.45,2.25,.33,CREAM,'klb',.065);U.cornice(u0,u1,.35,2.25,HU,CREAM);U.b(u0+.04,u1-.04,.2,.215,1.443,1.449,GLOW,0)
U.b(1.2,1.8,0,.26,1.90,1.93,OAKX);cyl(U.p(1.2,.2,1.72),U.p(1.8,.2,1.72),.008,BRASS)
for q,col in((1.29,LEAF),(1.44,CER),(1.62,POT)): 
    p=U.p(q,.13,1.93); lathe(p[0],p[1],p[2],[(.045,0),(.055,.03),(.055,.14),(.04,.17),(.038,.2)],col)
# boot side: shallow shoe cabinet, peg rail, shelf
cur[0]='boot'
US.b(.80,1.86,0,.17,.08,.62,GREEN,0);US.b(.80,1.86,0,.14,0,.08,GREEN);US.front(.80,1.33,.08,.62,.17,GREEN,'cup',.065);US.front(1.33,1.86,.08,.62,.17,GREEN,'cup',.065);US.b(.79,1.87,0,.205,.62,.645,OAKX,.003)
US.b(.80,1.86,0,.022,1.60,1.70,OAKX,.003)
for i in range(6):
    q=.9+i*.172;cyl(US.p(q,.02,1.65),US.p(q,.085,1.662),.009,OAKX);cyl(US.p(q,.082,1.661),US.p(q,.094,1.663),.014,OAKX)
US.b(.80,1.86,0,.19,1.86,1.885,OAKX,.003)
for q in(.95,1.71): US.b(q-.012,q+.012,0,.15,1.74,1.86,OAKX)
for q in(1.05,1.33,1.61): US.b(q-.12,q+.12,.02,.18,1.885,2.05,LINEN,.006);US.b(q-.03,q+.03,.18,.183,1.95,1.99,BRASS)
p=US.p(1.0,.1,.645); lathe(p[0],p[1],p[2],[(.05,0),(.06,.06),(.05,.12)],CER)
# ---- decor kitchen
cur[0]='decor'
def plant(x,y,z,r,h,n,pot):
    lathe(x,y,z,[(r*.7,0),(r,h),(r*.9,h),(r*.85,h*.85)],pot)
    for i in range(n):
        t=random.random()*6.28; e=random.uniform(.3,1); L_=random.uniform(.09,.2); d=Vector((math.cos(t)*e*.6,math.sin(t)*e*.6,1)).normalized()
        q=Vector((x,y,z+h*.85)); tip=q+d*L_
        cyl(q,tip,.0015,LEAF,8); bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=tip,radius=.022); o=bpy.context.object; o.scale=(1,.55,.15); o.rotation_euler=(random.random()*2,random.random()*2,t); o.data.shade_smooth(); add(o,LEAF)
plant(.07,2.55,1.2,.055,.10,26,POT);plant(.07,3.9,1.2,.05,.09,22,CER)
cyl(E.p(2.08,.045,1.065),E.p(2.08,.062,1.067),.155,OAKZ,64);E.b(2.20,2.43,.05,.066,.91,1.24,OAKZ,.006)
for q,h in((3.66,.17),(3.79,.14),(3.91,.11)): 
    p=E.p(q,.13,.91); lathe(p[0],p[1],p[2],[(.045,0),(.048,.01),(.048,h),(.044,h+.005)],CER); cyl((p[0],p[1],p[2]+h),(p[0],p[1],p[2]+h+.018),.047,OAKZ)
p=E.p(4.12,.32,.91); lathe(p[0],p[1],p[2],[(.05,0),(.06,.01),(.13,.075),(.135,.08),(.125,.075),(.05,.015)],POT)
for i,(dx,dy) in enumerate(((0,.04),(.05,-.03),(-.05,-.03))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.036,location=(p[0]+dx,p[1]+dy,.98)); o=bpy.context.object;o.data.shade_smooth();add(o,mat('ap%d'%i,['A5452F','8C9A45','B0562F'][i],.35))
p=E.p(HB-.15,.18,.918); lathe(p[0],p[1],p[2],[(.085,0),(.09,.01),(.09,.10),(.095,.103)],GREEN); lathe(p[0],p[1],p[2]+.103,[(.095,0),(.08,.02),(.02,.03),(.02,.05)],GREEN)
Wr.b(1.98,2.36,.06,.075,.91,1.16,OAKZ,.006)
p=Wr.p(1.90,.12,.91); lathe(p[0],p[1],p[2],[(.03,0),(.032,.13),(.012,.15),(.012,.19)],mat('soap','6A4A2C',.2))
p=Wr.p(.30,.2,.91); lathe(p[0],p[1],p[2],[(.07,0),(.075,.12),(.05,.17),(.045,.2)],STEEL)
box(2.45-.0,2.45-.0+.001,0,.001,0,.001,CEIL,0)
# tea towel on dishwasher rail
Wr.b(.64,.80,.625,.641,.52,.853,LINEN,.004)
# lights fittings (4 per plan)
cur[0]='fit'
LY=[.50,1.545,2.59,3.62]
for y in LY:
    cyl((1.45,y,H-.02),(1.45,y,H),.06,BRASS); cyl((1.45,y,H-.07),(1.45,y,H-.02),.012,BRASS)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.075,segments=40,ring_count=20,location=(1.45,y,H-.135)); o=bpy.context.object;o.data.shade_smooth();add(o,GLOW)
cyl((1.0,2.35,H-.03),(1.0,2.35,H),.05,WHITE)
sx,sy=-3.40+1.83,1.437-.835
cyl((sx,sy,HU-.012),(sx,sy,HU+.001),.20,WHITE,64);cyl((sx,sy,HU-.014),(sx,sy,HU),.175,SUNP,64)
# sockets/switches
for y in(.14,.24): L.b(y-.043,y+.043,0,.008,1.05,1.136,WHITE)
for u in(2.54,3.59,4.24): E.b(u-.073,u+.073,.012,.02,1.10,1.186,WHITE)
for u in(.22,): Wr.b(u-.073,u+.073,.012,.02,1.0,1.086,WHITE)
# exterior
cur[0]='ext'
box(-60,60,-60,80,-.7,-.6,GRASS,0);box(.6,2.35,4.74,5.64,-.6,-.03,CONC);box(.6,2.35,5.64,5.9,-.6,-.2,CONC);box(.6,2.35,5.9,6.15,-.6,-.37,CONC)
def pine(x,y,h):
    v=[];f=[];T=15;N=22
    for i in range(T):
        t=i/T; z=-.6+h*(.10+.86*t); R=h*.17*(1-t)**.85+.05; a0=len(v); v.append((x,y,z+h*.13)); 
        for k in range(N):
            q=6.283*k/N+random.uniform(-.1,.1); rr=R*(random.uniform(.85,1.15) if k%2 else random.uniform(.4,.65)); v.append((x+rr*math.cos(q),y+rr*math.sin(q),z-(.05*h*(1-t)*random.uniform(.5,1.2) if k%2 else 0)))
        for k in range(N): f.append((a0,a0+1+k,a0+1+(k+1)%N))
    me=bpy.data.meshes.new('p');me.from_pydata(v,[],f);ob=bpy.data.objects.new('p',me);C.objects.link(ob);add(ob,random.choice(PM))
PM=[mat('p%d'%i,c,1) for i,c in enumerate(('4C5C45','56664F','62705C','6D7A6A'))]
for i in range(60): pine(random.uniform(-26,30),random.uniform(24,48),random.uniform(7,13))
for i in range(50): pine(random.uniform(-52,-26),random.uniform(-16,24),random.uniform(7,13))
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
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('kitchen.blend'))
dg=bpy.context.evaluated_depsgraph_get()
out={}
for g,obs in groups.items():
    for ob in obs:
        ev=ob.evaluated_get(dg); me=ev.to_mesh(); mw=ev.matrix_world
        if not me.materials or me.materials[0] is None: continue
        mn=me.materials[0].name; lo=min((mw@v.co).z for v in me.vertices) if len(me.vertices) else 0
        top= g=='ceil' or g=='fit' or g.startswith('wallunits') or (g=='dining' and lo>2.3) or (g.startswith('wall') and lo>1.9)
        key=(mn,('top' if top else 'ext' if g=='ext' else 'main'))
        A=out.setdefault(key,([],[]))
        me.calc_loop_triangles(); nm=mw.to_3x3()
        cn=me.corner_normals
        for t in me.loop_triangles:
            for l in t.loops:
                p=mw@me.vertices[me.loops[l].vertex_index].co; n=(nm@cn[l].vector).normalized()
                A[0].extend((p.x,p.z,-p.y)); A[1].extend((n.x,n.z,-n.y))
import numpy as np
rows=[]

for (m,l),(P,N) in out.items():
    P=np.array(P,'f4').reshape(-1,3);N=np.array(N,'f4').reshape(-1,3)
    q=np.concatenate([np.round(P*2000).astype('i4').clip(-2**31,2**31-1),np.round(N*100).astype('i4')],1)
    u,inv=np.unique(q,axis=0,return_inverse=True)
    pos=(u[:,:3]/2000).astype('<f4').tobytes();nr=np.concatenate([u[:,3:],np.zeros((len(u),1),'i4')],1).astype('i1').tobytes();ix=inv.reshape(-1).astype('<u4').tobytes()
    M=bpy.data.materials[m].node_tree.nodes.get('Principled BSDF')
    rows.append(json.dumps(dict(m=m,l=l,v=len(u),i=len(inv),c=[round(x,4) for x in M.inputs['Base Color'].default_value[:3]] if M else [1,1,1],r=round(M.inputs['Roughness'].default_value,2) if M else 0,me=M.inputs['Metallic'].default_value if M else 0,b=base64.b64encode(pos+nr+ix).decode()),separators=(',',':')))
open('model.json','w').write('[\n'+',\n'.join(rows)+'\n]')
print('written model.json and kitchen.blend')
