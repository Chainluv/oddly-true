"""3D sets for NO WAY. (Blender/Cycles, all procedural). Read README.md first; you should not need to read this file.
A set file imports this, places things, then calls shoot(). Units are meters, +Y is away from the camera."""
import bpy, math, random, sys, os, json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection; R=random.Random(1908)
HAZE=(1.0,.56,.26,1)
LEFT,RIGHT=math.pi/2,-math.pi/2   # rot for buildings on the left / right side, facing the road

def mat(name,col,rough=.8,kind=None,col2=None,emit=0,haze=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED'); o=next(x for x in n if x.type=='OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value=rough; b.inputs['Base Color'].default_value=(*col,1)
    if kind:
        tc=n.new('ShaderNodeTexCoord'); geo=n.new('ShaderNodeNewGeometry')
        noi=n.new('ShaderNodeTexNoise'); noi.inputs['Detail'].default_value=8
        mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],noi.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.32; ramp.color_ramp.elements[1].position=.68
        ramp.color_ramp.elements[0].color=(*(col2 or [c*.55 for c in col]),1); ramp.color_ramp.elements[1].color=(*col,1)
        l.new(noi.outputs[0],ramp.inputs['Fac']); l.new(ramp.outputs['Color'],b.inputs['Base Color'])
        bump=n.new('ShaderNodeBump'); l.new(bump.outputs['Normal'],b.inputs['Normal'])
        if kind in('siding','shingle'):
            w=n.new('ShaderNodeTexWave'); w.wave_type='BANDS'; w.bands_direction='Z'; w.wave_profile='SAW'
            w.inputs['Scale'].default_value=1.75 if kind=='siding' else 1.5; w.inputs['Distortion'].default_value=.0 if kind=='siding' else .7
            l.new(tc.outputs['Object'],w.inputs['Vector']); l.new(w.outputs['Fac'],bump.inputs['Height'])
            bump.inputs['Strength'].default_value=.9; bump.inputs['Distance'].default_value=.05
            mp.inputs['Scale'].default_value=(1.2,1.2,7) if kind=='siding' else (6,6,6); noi.inputs['Scale'].default_value=1.2
        else:
            mp.inputs['Scale'].default_value=(1,.35,1) if kind=='road' else (1,1,1)
            noi.inputs['Scale'].default_value=1.1 if kind=='road' else .5
            n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=6; n2.inputs['Detail'].default_value=10
            l.new(tc.outputs['Object'],n2.inputs['Vector']); l.new(n2.outputs[0],bump.inputs['Height'])
            bump.inputs['Strength'].default_value=.7; bump.inputs['Distance'].default_value=.3
    if emit: b.inputs['Emission Color'].default_value=(1,.42,.1,1); b.inputs['Emission Strength'].default_value=emit
    if haze:
        cd=n.new('ShaderNodeCameraData'); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=-1/300
        ex=n.new('ShaderNodeMath'); ex.operation='EXPONENT'; inv=n.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1
        lp=n.new('ShaderNodeLightPath'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'
        em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=HAZE; em.inputs[1].default_value=.8; mx=n.new('ShaderNodeMixShader')
        l.new(cd.outputs['View Distance'],ma.inputs[0]); l.new(ma.outputs[0],ex.inputs[0]); l.new(ex.outputs[0],inv.inputs[1])
        l.new(inv.outputs[0],mu.inputs[0]); l.new(lp.outputs['Is Camera Ray'],mu.inputs[1])
        l.new(mu.outputs[0],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface'])
    return m
WALLS=[mat('w%d'%i,c,.75,'siding') for i,c in enumerate([(.72,.62,.47),(.55,.36,.2),(.62,.55,.42),(.45,.42,.33),(.7,.5,.27)])]
ROOF=mat('roof',(.16,.1,.07),.9,'shingle'); TRIM=mat('trim',(.8,.74,.62),.6); DARK=mat('dark',(.07,.04,.025),.7)
GLASS=mat('glass',(.03,.03,.035),.08); LIT=mat('lit',(.5,.25,.08),.3,emit=1.1); WOOD=mat('wood',(.26,.16,.09),.85,'siding')
BRICK=mat('brick',(.3,.12,.07),.9); GROUND=mat('ground',(.36,.23,.1),1,'ground',(.2,.13,.055)); ROAD=mat('road',(.42,.27,.15),1,'road',(.2,.12,.065))
GRASS=mat('grass',(.55,.38,.14),.8); LEAF=mat('leaf',(.16,.17,.05),.7); METAL=mat('metal',(.3,.3,.3),.5)

def mesh(name,v,f,m,parent=None,loc=(0,0,0),rot=0):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(m); me.update()
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.location=loc; o.rotation_euler[2]=rot
    if parent:o.parent=parent
    return o
BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,x0,x1,y0,y1,z0,z1,p=None):
    return mesh('b',[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],BF,m,p)
def cyl(m,x,y,z0,z1,r0,r1,p=None,n=28):
    v=[(x+r0*math.cos(a*math.tau/n),y+r0*math.sin(a*math.tau/n),z0) for a in range(n)]+[(x+r1*math.cos(a*math.tau/n),y+r1*math.sin(a*math.tau/n),z1) for a in range(n)]
    return mesh('c',v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m,p)
def gable(w,d,h,rise,wall,p,o=.45):
    # ridge runs front to back, front is -Y
    mesh('g',[(-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+rise),(-w/2,d/2,h),(w/2,d/2,h),(0,d/2,h+rise)],[(0,1,2),(4,3,5)],wall,p)
    s=rise/(w/2); ex=w/2+o; ez=h-o*s; t=.14
    for k in(-1,1):
        v=[(k*ex,-d/2-o,ez),(0,-d/2-o,h+rise),(0,d/2+o,h+rise),(k*ex,d/2+o,ez)]
        v+= [(a,b,c+t) for a,b,c in v]; mesh('r',v,BF,ROOF,p)
        v=[(k*ex,-d/2-o-.04,ez-.12),(0,-d/2-o-.04,h+rise-.12),(0,-d/2-o,h+rise-.12),(k*ex,-d/2-o,ez-.12)]
        mesh('f',v+[(a,b,c+.27) for a,b,c in v],BF,TRIM,p)
def window(x,z,yf,p,lit=False,w=.9,h=1.5,side=None):
    if side is None:
        box(TRIM,x-w/2-.12,x+w/2+.12,yf-.07,yf,z-.12,z+h+.16,p); box(LIT if lit else GLASS,x-w/2,x+w/2,yf-.09,yf-.06,z,z+h,p)
        box(TRIM,x-w/2,x+w/2,yf-.12,yf-.08,z+h/2-.03,z+h/2+.03,p); box(TRIM,x-.025,x+.025,yf-.12,yf-.08,z,z+h,p)
    else:
        a,b=sorted((side,side+math.copysign(.07,side))); c,e=sorted((side+math.copysign(.06,side),side+math.copysign(.09,side)))
        box(TRIM,a,b,x-w/2-.12,x+w/2+.12,z-.12,z+h+.16,p); box(LIT if lit else GLASS,c,e,x-w/2,x+w/2,z,z+h,p)
        c,e=sorted((side+math.copysign(.08,side),side+math.copysign(.12,side))); box(TRIM,c,e,x-w/2,x+w/2,z+h/2-.03,z+h/2+.03,p)
def house(x,y,rot,w=6.5,d=8,h=3.3,rise=2.2,wall=0,two=False,front=False,porch=True,tower=False):
    p=bpy.data.objects.new('h',None); C.objects.link(p); p.location=(x,y,0); p.rotation_euler[2]=rot; m=WALLS[wall]
    if two:h*=1.8
    box(DARK,-w/2-.03,w/2+.03,-d/2-.03,d/2+.03,0,.45,p); box(m,-w/2,w/2,-d/2,d/2,.4,h,p)
    for sx in(-1,1):
        for sy in(-1,1): box(TRIM,sx*w/2-.1,sx*w/2+.1,sy*d/2-.1,sy*d/2+.1,.4,h,p)
    if front: # false-front store
        box(m,-w/2-.1,w/2+.1,-d/2-.18,-d/2,.4,h+1.7,p); box(TRIM,-w/2-.3,w/2+.3,-d/2-.42,-d/2+.05,h+1.6,h+1.85,p)
        gable(w,d-.5,h,1.2,m,p,.1); box(DARK,-w*.36,w*.36,-d/2-.24,-d/2-.17,h+.35,h+1.15,p)
    else: gable(w,d,h,rise,m,p)
    box(DARK,-.5,.5,-d/2-.24,-d/2,.45,2.6,p)
    for sx in(-1,1):
        window(sx*w*.31,1.15,-d/2-(.18 if front else 0),p,lit=R.random()<.6,w=1.25 if front else .9)
        if two: window(sx*w*.27,h*.6,-d/2-(.18 if front else 0),p,lit=R.random()<.35)
        for yy in(-d*.27,d*.02,d*.3):
            window(yy,1.15,0,p,lit=R.random()<.35,side=sx*w/2)
            if two: window(yy,h*.6,0,p,side=sx*w/2)
    if porch:
        pd=2; box(WOOD,-w/2,w/2,-d/2-pd,-d/2,.2,.42,p); box(WOOD,-.8,.8,-d/2-pd-.4,-d/2-pd,0,.22,p)
        for i in range(4):
            px=-w/2+.15+i*(w-.3)/3; box(TRIM,px-.07,px+.07,-d/2-pd+.08,-d/2-pd+.22,.4,2.85,p)
        v=[(-w/2-.25,-d/2-pd-.25,2.78),(w/2+.25,-d/2-pd-.25,2.78),(w/2+.25,-d/2,3.3),(-w/2-.25,-d/2,3.3)]
        mesh('pr',v+[(a,b,c+.12) for a,b,c in v],BF,ROOF,p)
        for a,b in((-w/2+.15,-w/2+.15+(w-.3)/3),(w/2-.15-(w-.3)/3,w/2-.15)):
            box(TRIM,a,b,-d/2-pd+.12,-d/2-pd+.18,1.2,1.28,p)
            for i in range(9): q=a+(b-a)*(i+.5)/9; box(TRIM,q-.02,q+.02,-d/2-pd+.13,-d/2-pd+.17,.42,1.2,p)
    if tower: # schoolhouse belfry
        z=h+rise-.7; yy=-d/2+1.3; box(m,-.95,.95,yy-.95,yy+.95,z-.6,z+1.1,p)
        for sx in(-1,1):
            for sy in(-1,1): box(TRIM,sx*.85-.1,sx*.85+.1,yy+sy*.85-.1,yy+sy*.85+.1,z+1.1,z+2.5,p)
        cyl(DARK,0,yy,z+1.45,z+2.0,.42,.2,p); q=1.3
        mesh('sp',[(-q,yy-q,z+2.5),(q,yy-q,z+2.5),(q,yy+q,z+2.5),(-q,yy+q,z+2.5),(0,yy,z+4.9)],[(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],ROOF,p)
        box(METAL,-.03,.03,yy-.03,yy+.03,z+4.8,z+5.8,p)
    elif not front: box(BRICK,w*.2,w*.2+.6,d*.1,d*.1+.6,h,h+rise+.9,p)
def tree(x,y,h):
    cyl(DARK,x,y,0,h*.55,.22,.1); v=[];f=[]
    cl=[(x+R.gauss(0,h*.16),y+R.gauss(0,h*.16),h*.68+R.gauss(0,h*.13)) for _ in range(22)]
    for i in range(5200):
        c=R.choice(cl); p=Vector(c)+Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*h*.12*R.random()**.4
        a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*.13; b=a.cross(Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized()*.08
        n=len(v); v+=[tuple(p-a),tuple(p+b),tuple(p+a),tuple(p-b)]; f.append((n,n+1,n+2,n+3))
    mesh('leaf',v,f,LEAF)

def sheet(m,x0,x1,y0,y1,nx,ny,fz):
    v=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*(j/ny)**1.6,0) for j in range(ny+1) for i in range(nx+1)]; v=[(x,y,fz(x,y)) for x,y,_ in v]
    o=mesh('s',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],m)
    for q in o.data.polygons:q.use_smooth=True

def water_tower(tx,ty):
    for a in(-1,1):
        for b in(-1,1):
            v=[(tx+a*2.4+i*.13,ty+b*2.4+j*.13,0) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]+[(tx+a*1.6+i*.13,ty+b*1.6+j*.13,11) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
            mesh('leg',v,BF,WOOD)
    for z in(3.6,7.2): 
        q=2.4-.8*z/11
        for b in(-1,1): box(WOOD,tx-q,tx+q,ty+b*q-.07,ty+b*q+.07,z,z+.18); box(WOOD,tx+b*q-.07,tx+b*q+.07,ty-q,ty+q,z,z+.18)
    box(WOOD,tx-2.5,tx+2.5,ty-2.5,ty+2.5,11,11.25); cyl(WOOD,tx,ty,11.25,15,2.25,2.1)
    for z in(11.7,12.9,14.2): cyl(METAL,tx,ty,z,z+.1,2.29,2.27)
    cyl(ROOF,tx,ty,15,16.5,2.5,.05)

def street(length=86):
    """Open ground plus a rutted dirt road down the middle."""
    box(ROAD,-4.6,4.6,-6,length,-.4,-.1)
    sheet(GROUND,-700,700,-10,1400,2,40,lambda x,y:-.25)
    sheet(ROAD,-3.7,3.7,-6,length,60,260,lambda x,y:.05-.09*sum(math.exp(-((x-c-.12*math.sin(y*.13))/.22)**2) for c in(-1.35,1.35))+.02*math.sin(x*3+y*.8)*math.cos(y*1.7)-.09*(abs(x)/3.7)**4)

def fences(spans=((3,13.5),(25.5,26.5),(37.5,38.5),(50,51))):
    for s in(-1,1):
        for y0,y1 in spans:
            x=s*5.2; box(TRIM,x-.03,x+.03,y0,y1,.35,.43); box(TRIM,x-.03,x+.03,y0,y1,.85,.93); k=y0
            while k<y1: box(TRIM,x-.05,x-.02,k,k+.09,.05,1.15+R.uniform(-.03,.03)); k+=.2

def poles(n=9):
    for i in range(n):
        y=9+i*13; box(WOOD,4.55,4.75,y-.1,y+.1,0,7.6); box(WOOD,3.8,5.5,y-.06,y+.06,6.9,7.05)
        for x in(3.95,5.35):
            cu=[(x,y+13*k/12,7.1-.55*(1-(2*k/12-1)**2)) for k in range(13)]
            v=[(a+q,b,c+w) for a,b,c in cu for q,w in((-.012,0),(.012,0),(0,.02))]
            mesh('wire',v,[(3*k+j,3*k+(j+1)%3,3*k+3+(j+1)%3,3*k+3+j) for k in range(12) for j in range(3)],DARK)

def grass(count=9000):
    tufts=[]
    for t in range(5):
        v=[];f=[]
        for b in range(26):
            a=R.uniform(0,math.tau); r=R.uniform(0,.16); x,y=r*math.cos(a),r*math.sin(a); h=R.uniform(.18,.5); q=R.uniform(0,math.pi); dx,dy=.009*math.cos(q),.009*math.sin(q); lx,ly=x+R.uniform(-.16,.16),y+R.uniform(-.16,.16)
            n=len(v); v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(lx,ly,h)]; f.append((n,n+1,n+2))
        me=bpy.data.meshes.new('t');me.from_pydata(v,[],f);me.materials.append(GRASS);tufts.append(me)
    for i in range(count):
        y=1+75*R.random()**1.7; s=R.choice((-1,1)); x=s*(3.6+R.random()**1.8*(3+y*.5))
        if 5.0<abs(x)<14 and y>14 and R.random()<.8: x=s*(3.6+R.random()*1.3)
        o=bpy.data.objects.new('t',R.choice(tufts)); C.objects.link(o); o.location=(x,y,-.12 if abs(x)>3.75 else -.03); o.rotation_euler[2]=R.uniform(0,6.3); k=R.uniform(.5,1.35); o.scale=(k,k,k*R.uniform(.7,1.2))

LIGHTS={
 'golden':  dict(sun=(.10,1,.17),disc=1,glow=(1,.5,.18),power=9,color=(1,.62,.32),soft=.02,sky=.7,exposure=.1,haze=(1,.56,.26),**{'from':(.27,1,.27)},ramp=((1,.5,.2),(1,.55,.25),(.62,.38,.24),(.27,.22,.22),(.12,.13,.17))),
 'overcast':dict(sun=(.10,1,.5),disc=.03,glow=(.8,.8,.8),power=1.6,color=(1,.95,.88),soft=.6,sky=.9,exposure=.1,haze=(.62,.6,.56),**{'from':(.3,-.5,1)},ramp=((.62,.6,.56),(.6,.58,.55),(.52,.51,.5),(.42,.42,.43),(.32,.33,.35))),
 'night':   dict(sun=(-.2,1,.42),disc=.12,glow=(.5,.65,1),power=1.3,color=(.5,.65,1),soft=.01,sky=.35,exposure=.7,haze=(.07,.1,.17),**{'from':(-.4,1,.6)},ramp=((.1,.14,.24),(.07,.1,.18),(.035,.05,.1),(.018,.025,.055),(.01,.014,.03))),
}
def light(name='golden'):
    p=LIGHTS[name]; S.view_settings.exposure=p['exposure']
    for m in bpy.data.materials:      # match the distance haze to the sky
        for q in m.node_tree.nodes:
            if q.type=='EMISSION': q.inputs[0].default_value=(*p['haze'],1)
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=next(x for x in n if x.type=='BACKGROUND')
    tc=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sep.inputs[0])
    ramp=n.new('ShaderNodeValToRGB'); e=ramp.color_ramp.elements; c0,c1,c2,c3,c4=p['ramp']; e[0].position=0; e[0].color=(*c0,1); e[1].position=.75; e[1].color=(*c4,1)
    for pp,c in((.1,c1),(.28,c2),(.48,c3)): q=e.new(pp); q.color=(*c,1)
    l.new(sep.outputs['Z'],ramp.inputs['Fac'])
    mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.5,1.5,9); l.new(tc.outputs['Generated'],mp.inputs[0]); cn=n.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=1.7; cn.inputs['Detail'].default_value=9; l.new(mp.outputs[0],cn.inputs[0])
    cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.5; cr.color_ramp.elements[1].position=.72; l.new(cn.outputs[0],cr.inputs[0])
    SUN=Vector(p['sun']).normalized()
    def glow(pw,col,st):
        d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=SUN; l.new(tc.outputs['Generated'],d.inputs[0])
        mx=n.new('ShaderNodeMath'); mx.operation='MAXIMUM'; mx.inputs[1].default_value=0; l.new(d.outputs['Value'],mx.inputs[0])
        po=n.new('ShaderNodeMath'); po.operation='POWER'; po.inputs[1].default_value=pw; l.new(mx.outputs[0],po.inputs[0])
        m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=st; l.new(po.outputs[0],m.inputs[0])
        v=n.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=col; l.new(m.outputs[0],v.inputs['Scale']); return v.outputs[0]
    def add(a,b): v=n.new('ShaderNodeVectorMath'); l.new(a,v.inputs[0]); l.new(b,v.inputs[1]); return v.outputs[0]
    cm=n.new('ShaderNodeVectorMath'); cm.operation='MULTIPLY'; cm.inputs[1].default_value=(.42,.24,.12); l.new(cr.outputs[0],cm.inputs[0])
    tot=add(add(add(add(ramp.outputs[0],cm.outputs[0]),glow(9,p['glow'],.5*p['disc'])),glow(90,p['glow'],1.1*p['disc'])),glow(4200,(1,.85,.6),14*p['disc']))
    l.new(tot,bg.inputs[0]); bg.inputs[1].default_value=p['sky']
    sd=bpy.data.lights.new('s','SUN'); sd.energy=p['power']; sd.color=p['color']; sd.angle=p['soft']; so=bpy.data.objects.new('s',sd); C.objects.link(so); so.rotation_euler=(-Vector(p['from']).normalized()).to_track_quat('-Z','Y').to_euler()

def shoot(cam0,cam1,yaw=(0,0),seconds=6.1,lens=35,shift=.12,size=(1080,1920)):
    """cam0 -> cam1 is a straight, constant-speed camera move. CLI: python3 set.py OUT_DIR [draft|final] ('still' renders frame 0 only)."""
    out,mode=sys.argv[1],(sys.argv+['draft'])[2]; os.makedirs(out,exist_ok=True)
    scale,samples,step={'still':(50,16,0),'draft':(35,8,30),'final':(75,28,16)}[mode]
    last=max(1,round(seconds*30)+8); keys=[0] if mode=='still' else sorted({*range(0,last-step//2,step),last})
    json.dump(dict(cam0=cam0,cam1=cam1,yaw=yaw,last=last,lens=lens,shift=shift,size=size,keys=keys),open(out+'/shot.json','w'))
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co
    cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=lens; cam.shift_y=shift
    S.render.resolution_x,S.render.resolution_y=size; S.render.resolution_percentage=scale
    S.render.engine='CYCLES'; cy=S.cycles; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05
    cy.sample_clamp_indirect=3; S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'
    try:                              # use the Mac's GPU when there is one
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); cy.device='GPU'
        for d in pr.devices: d.use=True
    except Exception: pass
    dm=bpy.data.materials.new('dm'); dm.use_nodes=True; n=dm.node_tree.nodes; n.clear(); a=n.new('ShaderNodeCameraData'); b=n.new('ShaderNodeEmission'); c=n.new('ShaderNodeOutputMaterial')
    dm.node_tree.links.new(a.outputs['View Z Depth'],b.inputs[1]); b.inputs[0].default_value=(1,1,1,1); dm.node_tree.links.new(b.outputs[0],c.inputs[0]); vl=S.view_layers[0]
    for f in keys:
        u=f/last; co.location=[p+(q-p)*u for p,q in zip(cam0,cam1)]; co.rotation_euler=(math.pi/2,0,math.radians(yaw[0]+(yaw[1]-yaw[0])*u))
        for depth in ((0,) if mode=='still' else (0,1)):
            vl.material_override=dm if depth else None; cy.samples=1 if depth else samples; cy.use_denoising=not depth
            cy.pixel_filter_type='BOX' if depth else 'BLACKMAN_HARRIS'; cy.filter_width=.01 if depth else 1.5
            im=S.render.image_settings; im.file_format='OPEN_EXR' if depth else 'PNG'; im.color_depth='32' if depth else '8'
            S.render.filepath=os.path.join(os.path.abspath(out),f'{f:04d}.'+('exr' if depth else 'png')); bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- anything that isn't a town
def paint(name,col,rough=.3,emit=0): return mat(name,col,rough,emit=emit,haze=False)
def bevel(o,w=.03,seg=3):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=True
    return o
def floor(col=(.25,.13,.05),rough=.18,size=60): return box(paint('floor',col,rough),-size,size,-size,size,-.1,0)
def lamp(loc,at=(0,0,1),power=800,color=(1,.75,.5),size=1.5,cone=None):
    """cone=None: soft panel. cone=degrees: spotlight."""
    d=bpy.data.lights.new('l','SPOT' if cone else 'AREA'); d.energy=power; d.color=color
    if cone: d.spot_size=math.radians(cone); d.spot_blend=.5; d.shadow_soft_size=.1
    else: d.size=size
    o=bpy.data.objects.new('l',d); C.objects.link(o); o.visible_camera=False; o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def glow_wall(x=0,y=23,z=4,r=9,col=(1,.5,.2),power=1.6):
    """Hazy light behind the subject: this is what makes silhouettes pop."""
    m=bpy.data.materials.new('gw'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    t=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexGradient'); g.gradient_type='QUADRATIC_SPHERE'; e=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial'); k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=power
    l.new(t.outputs['Object'],g.inputs[0]); l.new(g.outputs['Fac'],k.inputs[0]); l.new(k.outputs[0],e.inputs[1]); e.inputs[0].default_value=(*col,1); tr=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); l.new(e.outputs[0],ad.inputs[0]); l.new(tr.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],o.inputs[0])
    p=mesh('gw',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m,loc=(x,y,z)); p.scale=(r,1,r)
def dark_room(col=(.02,.016,.013)):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); b.inputs[0].default_value=(*col,1); S.view_settings.exposure=.3
def crowd(y=15,rows=11,wide=46,rise=.42,col=(.06,.045,.04)):
    """Rows of seated spectators, as silhouettes. Cheap: every person shares one mesh."""
    m=paint('crowd',col,.8); pts=[(.0,.0),(.27,.02),(.27,.5),(.24,.68),(.1,.76),(.07,.82),(.105,.9),(.115,.97),(.09,1.05),(.0,1.09)]; n=14; v=[(r*math.cos(a*math.tau/n),r*.7*math.sin(a*math.tau/n),z) for r,z in pts for a in range(n)]
    me=bpy.data.meshes.new('cr'); me.from_pydata(v,[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pts)-1) for i in range(n)]); me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    for r in range(rows):
        for i in range(wide):
            if R.random()<.07: continue
            o=bpy.data.objects.new('cr',me); C.objects.link(o); o.location=((i-wide/2)*.62+R.uniform(-.1,.1),y+r*.8,r*rise+R.uniform(-.08,.1)); o.scale=(R.uniform(.9,1.1),1,R.uniform(.92,1.1))
POSES={ # head, neck, hips, then L/R elbow, hand, knee, foot   (x right, y away, z up; 1.0 = body height)
 'stand':dict(head=(0,0,.93),neck=(0,0,.82),hips=(0,0,.52),le=(-.16,.02,.64),lh=(-.17,-.03,.48),re=(.16,.02,.64),rh=(.17,-.03,.48),lk=(-.06,-.01,.28),lf=(-.07,0,.03),rk=(.06,-.01,.28),rf=(.07,0,.03)),
 'walk':dict(head=(0,-.02,.93),neck=(0,0,.82),hips=(0,0,.52),le=(-.15,.09,.65),lh=(-.14,-.02,.52),re=(.15,-.06,.65),rh=(.13,-.17,.56),lk=(-.05,-.11,.3),lf=(-.05,-.15,.03),rk=(.05,.04,.28),rf=(.05,.2,.08)),
 'jump':dict(head=(.02,0,1.23),neck=(0,0,1.12),hips=(-.03,0,.82),le=(-.2,0,1.0),lh=(-.29,-.05,.9),re=(.14,0,1.26),rh=(.19,-.02,1.44),lk=(-.2,-.04,.68),lf=(-.31,.03,.48),rk=(.12,-.05,.66),rf=(.07,.05,.42)),
}
def figure(x,y,pose='stand',height=1.8,rot=0,col=(.05,.04,.035),hat=False):
    """A generic person (never a real likeness). Looks best backlit, as a silhouette."""
    q=dict(POSES[pose]) if isinstance(pose,str) else pose; mb=bpy.data.metaballs.new('m'); mb.resolution=mb.render_resolution=.03; mb.threshold=.25
    o=bpy.data.objects.new('person',mb); C.objects.link(o); o.location=(x,y,0); o.rotation_euler[2]=rot; mb.materials.append(paint('person',col,.6))
    V=lambda k:Vector(q[k])*height; k=height/1.8
    def limb(a,b,r0,r1):
        n=max(4,int((b-a).length/(.03*k)))
        for i in range(n+1): e=mb.elements.new(); e.co=a.lerp(b,i/n); e.radius=(r0+(r1-r0)*i/n)*1.45*k
    n,h=V('neck'),V('hips'); limb(V('head')+Vector((0,0,.03*k)),V('head')-Vector((0,0,.03*k)),.095,.085); limb(V('head'),n,.055,.06)
    for s,e,hd,kn,f in((-1,'le','lh','lk','lf'),(1,'re','rh','rk','rf')):
        sh=n+Vector((s*.17*k,0,-.05*k)); hp=h+Vector((s*.08*k,0,0)); limb(n,sh,.065,.075); limb(sh,hp,.095,.1); limb(sh,V(e),.06,.048); limb(V(e),V(hd),.045,.035); limb(V(hd),V(hd)+(V(hd)-V(e))*.25,.04,.03)
        limb(hp,V(kn),.085,.06); limb(V(kn),V(f)+Vector((0,0,.05*k)),.055,.04); limb(V(f)+Vector((0,.02,.02)),V(f)+Vector((0,-.14*k,0)),.042,.035)
    limb(n,h,.1,.1)
    if hat: H=V('head'); p=bpy.data.objects.new('hat',None); C.objects.link(p); p.location=(x,y,0); p.rotation_euler[2]=rot; m=paint('hat',col,.7); cyl(m,H.x,H.y,H.z+.055*k,H.z+.07*k,.19*k,.19*k,p); cyl(m,H.x,H.y,H.z+.06*k,H.z+.2*k,.11*k,.1*k,p)
    return o
def car(x,y,rot=0,col=(.35,.02,.02),style='modern'):
    """style: 'modern' sports coupe or 'vintage' 1920s sedan. Generic shapes, no real models or badges. Nose points at -Y."""
    p=bpy.data.objects.new('car',None); C.objects.link(p); p.location=(x,y,0); p.rotation_euler[2]=rot
    m,g,k,t,l,r=paint('body',col,.16),paint('cglass',(.01,.012,.015),.05),paint('chrome',(.6,.6,.6),.15),paint('tyre',(.012,.012,.012),.7),paint('head',(1,.9,.7),.2,12),paint('tail',(.6,.01,.01),.3,5)
    m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1
    def loft(pr,w0,w1,mt,b):  # (y,z) side profile, w0 half width at the bottom, w1 at the top
        z0,z1=min(z for _,z in pr),max(z for _,z in pr); n=len(pr); w=lambda z:w0+(w1-w0)*(z-z0)/(z1-z0)
        return bevel(mesh('loft',[(-w(z),y,z) for y,z in pr]+[(w(z),y,z) for y,z in pr],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mt,p),b,4)
    if style=='modern':
        loft([(-2.2,.3),(-2.28,.55),(-1.9,.72),(-.7,.9),(1.2,.98),(2.1,.95),(2.22,.6),(2.1,.3)],.95,.86,m,.07); loft([(-.75,.88),(.1,1.27),(.85,1.27),(1.85,.94)],.8,.58,g,.05); loft([(.05,1.262),(.2,1.3),(.8,1.3),(.95,1.25)],.6,.55,m,.02)
        wheels=((-1.38,.35),(1.4,.36)); tw=.26
        for s in(-1,1): box(l,s*.72-.17,s*.72+.17,-2.27,-2.1,.58,.66,p); box(r,s*.6-.25,s*.6+.25,2.1,2.21,.76,.82,p)
    else:
        loft([(-1.75,.5),(-1.75,1.12),(-.55,1.22),(-.55,.5)],.42,.4,m,.05); loft([(-.6,.45),(-.6,1.25),(-.5,1.9),(1.5,1.9),(1.65,1.2),(1.65,.45)],.74,.72,m,.06); box(k,-.4,.4,-1.8,-1.75,.52,1.14,p)
        for s in(-1,1):
            for a,b in((-.4,.4),(.55,1.35)): box(g,min(s*.7,s*.755),max(s*.7,s*.755),a,b,1.28,1.78,p)
            box(m,min(s*.7,s*1.0),max(s*.7,s*1.0),-1.0,1.1,.38,.43,p); q=cyl(l,0,0,0,.14,.13,.13,p); q.rotation_euler[0]=math.pi/2; q.location=(s*.42,-1.72,1.0)
            for yy in(-1.25,1.3):
                for i in range(9):
                    a=math.pi*(i/8); yc,zc=yy+.5*math.cos(a),.42+.5*math.sin(a)
                    if i: box(m,min(s*.62,s*.95),max(s*.62,s*.95),min(yc,py)-.02,max(yc,py)+.02,min(zc,pz),max(zc,pz)+.04,p)
                    py,pz=yc,zc
        box(g,-.62,.62,-.64,-.56,1.32,1.76,p); wheels=((-1.25,.42),(1.3,.42)); tw=.16
    for wy,wr in wheels:
        for s in(-1,1):
            for mt,rr,o0,o1 in((t,wr,0,tw),(k,wr*.66,tw,tw+.012)):
                q=cyl(mt,0,0,o0,o1,rr,rr,p,40); q.rotation_euler[1]=s*math.pi/2; q.location=(s*(.92-tw if style=='modern' else .68),wy,wr)
    return p
def load_model(path,x=0,y=0,rot=0,size=None):
    """Place a downloaded .glb/.gltf/.obj/.fbx. size = longest side in meters. Check the license first (CC0 is safest)."""
    old=set(bpy.data.objects); e=path.lower().rsplit('.',1)[1]
    {'glb':lambda:bpy.ops.import_scene.gltf(filepath=path),'gltf':lambda:bpy.ops.import_scene.gltf(filepath=path),'fbx':lambda:bpy.ops.import_scene.fbx(filepath=path),'obj':lambda:bpy.ops.wm.obj_import(filepath=path)}[e]()
    new=[o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update(); b=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' for c in o.bound_box]
    lo=Vector(map(min,zip(*b))); hi=Vector(map(max,zip(*b))); k=size/max(hi-lo) if size else 1; p=bpy.data.objects.new('model',None); C.objects.link(p); mid=(lo+hi)/2
    for o in new:
        if o.parent is None: o.parent=p
    p.scale=(k,)*3; p.rotation_euler[2]=rot; p.location=Vector((x,y,0))-Vector((math.cos(rot)*mid.x-math.sin(rot)*mid.y,math.sin(rot)*mid.x+math.cos(rot)*mid.y,lo.z))*k; return p
