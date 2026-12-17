# Hangzhou Dianzi University, Xiasha. Local metric model, x east, y north.
import bpy, math, random, os, sys, struct, collections
import numpy as np
from math import pi,sin,cos,sqrt,atan2,radians
from mathutils import Vector
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path=lambda f:os.path.join(root,f)
for folder in ('work','output'):
    os.makedirs(path(folder),exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name='杭州电子科技大学  |  下沙校区'
S.unit_settings.system='METRIC'
rng=random.Random(1956)
R=rng.uniform
pick=rng.choice
def area(name):
    global col
    col=bpy.data.collections.new(name)
    S.collection.children.link(col)
def lin(x):
    c=x/255
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
colors={}
def material(name,hexcol,kind=0):
    rgb=bytes.fromhex(hexcol)
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple(lin(c) for c in rgb)+(1,)
    m.roughness=.23 if kind in [2,3,6] else .77
    m.metallic=.32 if kind in [2,3,6] else 0
    colors[m]=rgb+bytes([kind])
    m['shader_id']=kind
    return m
M=material
brick=M('陶土砖','b9654e',1); russet=M('深陶板','994b39',1); lib=M('馆藏 · 蔷薇石','d4937a',1)
pink=M('石灰石','e2b69e',4); cream=M('象牙','fff1d6'); white=M('瓷白','f4f3ea')
steel=M('铝合金','b4c2c3'); concrete=M('混凝土','a7a69f',4); roof=M('屋面','656872',4); dark=M('玄武岩','41434b'); iron=M('铁灰','303542')
glass=M('深窗','2f4859',2); blue=M('蓝玻璃','567e91',2); azure=M('天光','87a8b4',2)
glazes=[glass,blue,blue,glass,azure]
solar=M('光伏','2d5076',2); red=M('朱红','dc3329',6); gold=M('铜金','fabc53',6); ink=M('铭文','673022')
water=M('水面','4197a1',3); lake=M('月雅湖','498e90',3)
lawn=M('草坪','92b651',5); park=M('林下','6f984c',5); verge=M('边坡','83aa54',5); moss=M('绿化','577c40',5)
tile=M('浅花岗石','dbd4bf',4); paving=M('广场','d1bbab',4); walk=M('石板','bac1bd',4); road=M('车道','60676b',4)
leaves=[[M('香樟 %d-%d'%(j,i),c,7) for i,c in enumerate(line.split())] for j,line in enumerate(['366339 528040 709542','4f773a 76983f 92ad46','235f49 3c7a50 559258','608033 8eaa4b abbe55','8c532f c68032 e1a141','3c7135 579044 72a54f'])]
bark=M('树干','644939'); hedge=M('小叶黄杨','618630',7); bright=M('金边黄杨','b2c735',7); plum=M('红叶石楠','9e4232',7); blossom=M('花带','ed8742',7)
yellow=M('宿舍杏黄','efbc71'); umber=M('瓦','66554c',8); grass2=M('草皮','408655',5);track=M('跑道','c05039'); cyan=M('慢行道','39aacc'); navy=M('校徽蓝','164895');black=M('橡胶','23262b'); sea=M('青蓝','0fb2a7'); skyb=M('球场','5498a2')
V=[];F=[];I=[]
def add(verts,faces,m):
    b=len(V);V.extend(verts)
    F.extend(tuple(b+i for i in f) for f in faces)
    I.extend([m]*len(faces))
def quad(m,*p):
    add(p,[tuple(range(len(p)))],m)
boxfaces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,x,y,z,w,d,h,a=0):
    X=w*.5;Y=d*.5
    if a:
        c=cos(a);s=sin(a);q=[(x+u*c-v*s,y+u*s+v*c) for u,v in ((-X,-Y),(X,-Y),(X,Y),(-X,Y))]
    else:q=[(x-X,y-Y),(x+X,y-Y),(x+X,y+Y),(x-X,y+Y)]
    add([(u,v,k) for k in (z,z+h) for u,v in q],boxfaces,m)
def deck(m,x,y,w,d,z=.055,a=0):
    X=w*.5;Y=d*.5;c=cos(a);s=sin(a)
    quad(m,*[(x+u*c-v*s,y+u*s+v*c,z) for u,v in ((-X,-Y),(X,-Y),(X,Y),(-X,Y))])
def strip(m,x1,y1,x2,y2,w,z=.08,h=0):
    l=math.hypot(x2-x1,y2-y1);a=atan2(y2-y1,x2-x1)
    if h:box(m,(x1+x2)/2,(y1+y2)/2,z,l,w,h,a)
    else:deck(m,(x1+x2)/2,(y1+y2)/2,l,w,z,a)
def pipe(m,p,q,r,top=None,n=8):
    if top is None:top=r
    A=Vector(p);B=Vector(q);d=(B-A).normalized()
    if d.length<.01:return
    u=d.cross(Vector((0,0,1) if abs(d.z)<.95 else (0,1,0))).normalized();v=d.cross(u)
    ring=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
    add([tuple(t+k*s) for t,k in ((A,r),(B,top)) for s in ring],[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def cyl(m,x,y,z,r,h,n=24,top=None):
    pipe(m,(x,y,z),(x,y,z+h),r,top,n)
def disk(m,x,y,rx,ry,z=.1,n=56):
    quad(m,*[(x+rx*cos(i*2*pi/n),y+ry*sin(i*2*pi/n),z) for i in range(n)])
def ring(m,x,y,r,w,z,h=0,n=72,start=0,end=2*pi,ry=None):
    ry=ry or r
    for i in range(n):
        a,b=[start+(end-start)*t/n for t in [i,i+1]]
        pts=[(x+(r+t)*cos(k),y+(ry+t)*sin(k)) for t,k in [(0,a),(w,a),(w,b),(0,b)]]
        if h:add([(X,Y,Z) for Z in (z,z+h) for X,Y in pts],boxfaces,m)
        else:quad(m,*[(X,Y,z) for X,Y in pts])
def blob(m,x,y,z,rx,ry,rz,n=9,k=6,j=.06):
    p=[];f=[];offset=R(0,2*pi)
    for t in range(1,k):
        a=t*pi/k
        for i in range(n):
            b=i*2*pi/n+t*.27+offset;q=R(1-j,1+j)
            p.append((x+rx*q*cos(b)*sin(a),y+ry*q*sin(b)*sin(a),z-rz*q*cos(a)))
            l=(t-1)*n+i;u=(t-1)*n+(i+1)%n
            if t<k-1:f.extend([(l,u,l+n),(l+n,u,u+n)])
    b=len(p);p.extend([(x,y,z-rz),(x,y,z+rz)])
    for i in range(n):
        f.extend([(b,(i+1)%n,i),(b+1,b-n+i,b-n+(i+1)%n)])
    add(p,f,m)
def flush(name,origin=None):
    if not V:return
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(V,[],F)
    ms=list(dict.fromkeys(I));idx={m:i for i,m in enumerate(ms)}
    for m in ms:mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index",np.array([idx[m] for m in I],dtype=np.int32))
    ob=bpy.data.objects.new(name,mesh);col.objects.link(ob)
    if origin is None:
        a=np.asarray(V);origin=tuple((a.min(0)+a.max(0))*.5)
    if origin!=(0,0,0):
        from mathutils import Matrix
        mesh.transform(Matrix.Translation(-Vector(origin)))
        ob.location=origin
    mesh.update()
    V.clear();F.clear();I.clear()
    return ob
fonts={}
def sign_font(preferred):
    # A local CJK font overrides the optional Windows display fonts.
    folder = os.path.join(os.environ.get('WINDIR','C:/Windows'), 'Fonts')
    candidates = [path('assets/local/font.otf'),path('assets/local/font.ttf')]
    candidates += [os.path.join(folder,k) for k in (preferred,'msyhbd.ttc','msyh.ttc','simhei.ttf','simsun.ttc')]
    for fn in candidates:
        if os.path.isfile(fn):
            if fn not in fonts:
                fonts[fn] = bpy.data.fonts.load(fn)
            return fonts[fn]
    raise RuntimeError('Install a CJK font or supply assets/local/font.otf or font.ttf')

def label(txt,m,x,y,z,size,ang=0,font='msyhbd.ttc',extr=.045,inlay=False):
    curve=bpy.data.curves.new('字 · '+txt,'FONT');curve.body=txt;curve.font=sign_font(font)
    curve.align_x='CENTER';curve.align_y='CENTER';curve.size=size;curve.extrude=extr;curve.resolution_u=5
    curve.materials.append(m)
    o=bpy.data.objects.new(txt,curve);col.objects.link(o);o.location=(x,y,z);o.rotation_euler=(pi/2,0,ang)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(curve)
    if inlay:
        # Keep the lettering in the animated tower or stone mesh.
        coords=[(x+v.co.x,y-v.co.z,z+v.co.y) for v in me.vertices]
        add(coords,[tuple(p.vertices) for p in me.polygons],m)
        bpy.data.meshes.remove(me)
        return
    obj=bpy.data.objects.new(txt,me);col.objects.link(obj);obj.location=(x,y,z);obj.rotation_euler=(pi/2,0,ang)
def row(cnt,span,center=0):
    return [center+span*((i+.5)/cnt-.5) for i in range(cnt)]
def stairs(x,y,w,d,h,n,m=tile):
    for i in range(n):
        box(m,x,y+d*(i+.5)/n,.02,w,d/n,(i+1)*h/n)
def pond(x,y,w,d):
    box(concrete,x,y,.06,w+.8,d+.8,.24)
    deck(water,x,y,w,d,.315)
def lamppost(x,y,h=4.8):
    cyl(iron,x,y,0,.13,.55,8);cyl(steel,x,y,.5,.072,h-.5,8,.05)
    cyl(cream,x,y,h,.13,.32,8,.32);cyl(iron,x,y,h+.32,.36,.12,8,.06)
area('01   /   南门  ·  红色桁架与校名塔')
def truss(x):return 10.5+.00180*(x+14)**2
for x in (-20,20):
    box(concrete,x,0,0,6.8,6,.32)
    box(blue,x,0,.32,4.4,3.7,truss(x)-.42)
    for z in range(1,int(truss(x))+1):box(white,x,0,z,4.6,3.9,.17)
    for j in row(5,5,x):box(white,j,-1.94,.24,.12,.12,truss(x)-.24)
    for j in row(5,7,x):
        for y in (-2.6,2.6):
            cyl(cream,j,y,0,.31,truss(j)+.4,12)
            cyl(cream,j,y,truss(j)-.48,.32,.45,12,.65)
        box(cream,j,0,truss(j)-.13,.48,6.3,.32)
for i in range(52):
    x=-48+i*1.9;t=x+1.9
    for y in [-3,-1,1,3]:
        def pt(X,Z,Y=y):return (X,Y,truss(X)+Z)
        for h in (0,2.05):
            pipe(red,pt(x,h),pt(t,h),.091,n=6)
            if y<3:
                pipe(red,pt(x,h),pt(x,h,y+2),.069,n=6)
                pipe(red,pt(x,h),pt(t,h,y+2),.049,n=5)
        for X in [x,t]:pipe(red,pt(X,0),pt(x+.95,2.05),.062,n=6)
        if y<3:pipe(red,pt(x,0),pt(x,2.05,y+2),.055,n=6)
for x in (-13,13):
    box(tile,x,-3,0,2,9,.21);box(blue,x,-4,0,1.55,2.8,2.75);box(white,x,-4,2.75,2,3.2,.25)
    for i in [-1,1]:box(steel,x+.75*i,-5.4,0,.1,.1,2.75)
    box(red,x,-1,.21,.4,.4,1.05)
    for j in range(2):
        box(cream,x,-5.42,.12+j*2.25,1.6,.1,.16)
        box(steel,x,-4,1.05+j*1.51,1.59,2.87,.084)
    box(navy,x,-5.47,.23,1.42,.12,.78)
    box(white,x,-5.5,.87,1.52,.13,.12)
    box(white,x,-5.52,2.57,1.51,.11,.115)
    for j in [-1,0,1]:box(white,x+j*.48,-5.5,1,.055,.11,1.58)
for x in [-16,-9,9,16]:
    deck(white,x,-19,.14,25,.1)
for x in (-8,8):
    for i in range(8):cyl(steel,x,i*1.2-4,.08,.11,.8,8)
flush('南大门   /   抛物线空间桁架')
# The public model uses ordinary type. Optionally load a local sign sheet.
# Remove the temporary Blender image after sampling, even on a failed import.
def local_artwork():
    filename=path('assets/local/sign.png')
    if not os.path.isfile(filename):
        return None
    ref=bpy.data.images.load(filename)
    try:
        iw,ih=ref.size
        if (iw,ih)!=(1050,758):
            raise ValueError('assets/local/sign.png must match the 1050 x 758 sign template.')
        rgb=np.empty(iw*ih*4,dtype=np.float32)
        ref.pixels.foreach_get(rgb)
        src=rgb.reshape(ih,iw,4)[::-1,:,:3]
        mask=(src[:,:,2]>src[:,:,0]+.05)&(src[:,:,0]<.39)
        for left,right in glyphs:
            if not mask[292:413,left:right].any():
                raise ValueError('No blue lettering found in the local sign sheet.')
        return mask
    finally:
        bpy.data.images.remove(ref)
def enamel(mat,cx,cy,cz,crop,width):
    l,t,r,b=crop
    stencil=blueprint[t:b,l:r]
    unit=width/(r-l)
    for j,line in enumerate(stencil):
        edges=np.flatnonzero(np.diff(np.pad(line.astype(np.int8),1)))
        for p,q in edges.reshape(-1,2):
            a=cx-width*.5+p*unit;f=cx-width*.5+q*unit
            z=cz+unit*((b-t)*.5-j)
            quad(mat,(a,cy,z-unit*1.02),(f,cy,z-unit*1.02),(f,cy,z),(a,cy,z))
glyphs=list(zip([314,410,510,601,655,747,817,901],[410,510,601,655,747,817,901,989]))
blueprint=local_artwork()
S['custom_sign']=blueprint is not None
def hduname(m,x,y,z,step,width,vertical=False):
    if blueprint is None:
        for i,ch in enumerate("杭州电子科技大学"):
            label(ch,m,x+(0 if vertical else (i-3.5)*step),y,
                  z-(i*step if vertical else 0),width*1.18,font='STKAITI.TTF',extr=.016,inlay=True)
        return
    for i,(left,right) in enumerate(glyphs):
        yy,xx=np.where(blueprint[292:413,left:right])
        l=left+xx.min();r=left+xx.max()+1
        t=292+yy.min();b=292+yy.max()+1
        enamel(m,x+(0 if vertical else (i-3.5)*step),y,z-(i*step if vertical else 0),(l,t,r,b),width*(r-l)/95.)
# South elevation. Set the bottom of the inscription above even the uppermost chord.
towerTop=43.34
panelTop=36.86
nameStep=1.88
nameBottom=21.4
nameX=41.63
# Individual masonry courses for the transition from drawing to physical entrance
blockpaints=[[M('砌块 %d.%d'%(p,i),color,16+8*p+i) for i in range(8)] for p,color in enumerate(['b9654e','994b39'])]
def blocks(mat,x,y,z,w,d,h):
    n=max(2,round(h/1.13));m=round(w/1.25);step=w/m
    for k in range(n):
        cuts=[0.]+[step*(i-.5*(k%2)) for i in range(1,m+k%2)]+[w]
        for j,(left,right) in enumerate(zip(cuts,cuts[1:])):
            box(blockpaints[int(mat==russet)][(k*3+j*5)%8],x-w*.5+(left+right)*.5,y,z+k*h/n,right-left,d,h/n)
        flush('校名塔砖层 / %02d'%k)
blocks(russet,35.12,2.34,0,3.76,2.94,towerTop)
blocks(russet,39.87,2.34,0,2.23,2.94,towerTop)
blocks(brick,37.11,2.3,36.88,7.76,3.18,towerTop-36.88)
box(steel,37.11,2.3,towerTop,7.79,3.21,.11)
flush("南大门塔冠")
blocks(brick,41.65,-.36,0,5.48,4.87,panelTop)
box(russet,41.65,-.36,panelTop,5.52,4.9,.13)
for x in [38.92,44.38]:box(cream,x,-.36,panelTop+.13,.085,4.91,.26)
box(cream,41.65,-2.76,panelTop+.13,5.48,.094,.26)
box(cream,41.65,2.06,panelTop+.13,5.48,.094,.26)
for x in (39.52,40.34,42.22,43.06):
    box(iron,x,.87,panelTop+.13,.61,1.14,.66)
    box(steel,x,.87,panelTop+.79,.68,1.18,.08)
box(blue,37.52,-1.17,0,2.72,5.92,33.62)
box(iron,37.52,-1.17,33.62,2.81,6,.19)
for i in range(36):box(white,37.52,-1.17,i*.96,2.95,6.14,.105)
for i in row(5,3.42,37.52):box(white,i,-4.24,0,.094,.14,33.71)
for y in row(7,6,-1.17):box(white,36.09,y,0,.12,.097,33.69)
for i in range(1,12):
    z=i*2.88
    box(white,37.52,-1.17,z-.14,3.2,6.57,.21)
    for y in [-4.44,-2.55,-.52]:
        box(white,35.99,y,z,.102,.102,2.78)
for j in range(11):
    z=nameBottom+(6-j)*nameStep
    box(cream,43.8,-2.808,z,.43,.09,.43)
    box(iron,43.8,-2.867,z,.301,.08,.312)
for r,m,y in [(1.97,steel,.68),(1.90,white,.5)]:
    pipe(m,(37.11,y,40.35),(37.11,y-.2,40.35),r,n=96)
if blueprint is None:
    label('HDU',navy,37.11,.27,40.35,1.40,extr=.022,inlay=True)
else:
    enamel(navy,37.11,.278,40.35,(75,277,275,477),3.73)
flush('南大门校名塔 / 错层砖墙、标牌与白色格栅')
hduname(gold,nameX,-2.92,nameBottom+7*nameStep,nameStep,1.73,True)
assert min(v[2] for v in V)>truss(50.8)+2.15
flush('校名塔  /  竖排校名')
area('02   /   迎宾广场  ·  月雅湖')
# Scale of Amap diagram is approximated at 0.54 scene metres per pixel.
# North of Xuelin St, the campus ends at the shopping centre's west boundary.
deck(park,11,303,898,650,0)
deck(park,-70,788,668,320,0)
deck(verge,-422,791,40,314,-.015)
deck(paving,0,55,87,113)
deck(road,0,-22,37,44,.069)
deck(paving,0,-14,16,28,.085)
for k in [-1,1]:
    for t in range(-9,10):deck(white,k*11.6,t*.54-22,6,.24,.106)
    for t in range(12):
        cyl(iron,k*7.98,-25+t*1.57,.08,.11,.81,10)
        cyl(steel,k*7.98,-25+t*1.57,.83,.115,.12,10)
    box(tile,k*19.63,-16,0,2.85,24,.3)
    box(hedge,k*19.63,-16,.29,2.67,23.8,.68)
    for j in [-24,-13]:lamppost(k*21.5,j,6)
    for x in range(25,53,4):box(white,x*k,-4.3,0,.32,.32,1.7)
    box(steel,k*39,-4.3,.89,28,.1,.11)
    box(steel,k*39,-4.3,.23,28,.1,.11)
    for i in range(112):box(iron,k*(25+i*.25),-4.3,0,.067,.067,1.44)
for j in range(-6,7):deck(cream,1.2*j,-14,.066,28,.094)
for j in range(7):deck(cream,0,-j*4,15,.061,.097)
for i in range(-13,14):
    deck(tile,3*i,45,.093,90,.073)
for i in range(1,28):
    deck(tile,0,3*i,84,.075,.079)
disk(cream,0,37,18.6,13.5,.1)
disk(lawn,0,37,18.28,13.17,.13)
disk(hedge,0,37,8,3.7,.14)
stone=M('校训石','825747',4)
blob(stone,0,37,1.32,5.5,1.29,1.95,15,8,.134)
hduname(gold,0,35.37,1.69,1.065,1.013)
flush('迎宾石  /  杭州电子科技大学')
for i in range(31):
    a=R(0,pi*2);r=R(.44,.94);s=R(.45,1.5)
    blob(pick([hedge,moss,bright]),16*r*cos(a),37+10*r*sin(a),s*.57,s,s,s*.94)
for i in range(-27,28):
    deck(tile,i*.54,32+.95*cos(i*.142),.32,1,.19)
for k in [-1,1]:
    for i in range(6):
        f=i/6;g=(i+1)/6
        quad([hedge,bright,plum,hedge,plum,bright][i],(k*9,66+29*f,.24),(k*(40-31*f),66+29*f,.24),(k*(40-31*g),66+29*g,.24),(k*9,66+29*g,.24))
    box(hedge,k*6.9,83,.08,2.5,33,.58)
    for j in row(8,32,83):blob(pick([plum,hedge]),k*6.9,j,1,1.19,1.22,.98)
    for y in range(12,106,19):lamppost(k*32,y,7)
    for x in range(7,38,4):
        cyl(tile,k*x,64,.1,.32,.75,12,.78)
        blob(blossom,k*x,64,1,.77,.77,.39)
    for i in range(18):
        a=i*pi/36;b=a+pi/36
        A=(k*(5+142*sin(a)),84+96*(1-cos(a)))
        B=(k*(5+142*sin(b)),84+96*(1-cos(b)))
        # Keep the ornamental parterre separate from the drives.
        if i>=5:strip(walk,*A,*B,10,.116)
        if i==5:strip(walk,k*39,68,*A,10,.117)
    strip(walk,k*147,180,k*(173 if k>0 else 198),292,10,.059)
    deck(tile,k*39,45,9,75,.089)
disk(tile,82,35,37,27,.04)
disk(lake,82,35,36.3,26.4,.074)
for i in (2,3.8,5.4):
    ring(azure,88,31,i,.12,.1,n=48)
for x in [106,114]:
    for y in (35,47):box(white,x,y,0,.51,.51,4.5)
box(cream,110,41,.13,10,15,.5);box(white,110,41,4.6,11,16,.42)
flush('门前 · 校训石与花带 / 月雅湖')

area('03   /   中央草坪  ·  三省问天')
deck(walk,0,175,76,128,.066)
deck(lawn,0,173,37,96,.106)
for s in [-1,1]:
    pond(s*22.5,173,5.5,96)
    box(hedge,18*s,173,.11,.98,96,.67)
    for y in (135,173,211):
        box(tile,s*22.5,y,.28,7,2.5,.24)
    for yy in range(131,221,12):
        disk(tile,s*26,yy,2.52,4.58,.34)
        disk(plum,s*26.6,yy,2.19,4.06,.36)
        lamppost(s*30,yy)
        for j in range(6):blob(plum,s*26.55,yy-3+j*1.13,.49,.83,.89,.37,8,4)
    for i,y in enumerate(range(130,222,5)):
        blob([plum,hedge,hedge,blossom][i%4],s*(14.3+.7*cos(i)),y,1.08,1.98,2.05,1.8)
    for j in range(4):
        for i in range(16):
            def edge(t):return (s*(14-8.5*sin(pi*t/2)**2),127+j*23+(t if j%2==0 else 1-t)*22)
            strip([plum,hedge][j%2],*edge(i/16),*edge((i+1)/16),2.35,.15,.91)
            blob([hedge,plum][j%2],*edge(i/16),1.06,1.26,1.29,.49,7,4)
    for y in (158,195):
        disk(blossom,5*s,y,1.99,2.65,.2)
    for y in range(129,222,6):box(white,s*19.1,y,.16,.36,.36,.71)
for y in [148,175,201]:
    for x in range(-18,18):
        strip(tile,x,y+4*cos(x*.079),x+1,y+4*cos((x+1)*.079),1.1,.17)
for i,t in enumerate('HELLO HDU'):
    x=(i-4)*1.33
    if t!=' ':label(t,[white,sea,navy,blossom,red,gold,cyan,white,gold][i],x,138-.05*x*x,1.18,2.27,.1*x,extr=.19)
flush('草坪 · HELLO HDU / 两侧水渠')
# Extend only the planted parterre, leaving lettering, shrub heights and the sculpture undistorted.
for item in list(col.objects):
    item.location.y=123+(item.location.y-123)*1.51
    if item.name.startswith('草坪'):item.scale.y=1.51
deck(walk,0,295,76,91,.064)
def monument():
    y=308
    deck(tile,0,y,77,55,.097)
    for s in [-1,1]:
        for k in [-1,1]:
            pond(22*s,y+17*k,22,8)
            pond(29*s,y+7*k,8,11)
            box(hedge,21*s,y+22*k,.14,24,1.1,.82)
            box(hedge,34*s,y+10*k,.14,1.1,23,.82)
            for x in [7,11,15]:
                cyl(tile,s*x,y+k*15,0,.53,1.09,10,.94)
                blob(hedge,s*x,y+k*15,1.16,.9,.91,.65)
    bronze=M('三省问天 · 铸铜','674634',6)
    granite=M('三省问天 · 砂岩','d09a77',1)
    lightstone=M('三省问天 · 阳刻','dfb28b')
    graphite=M('三省问天 · 环冠','403936',6)
    gun=M('三省问天 · 光泽','776356',6)
    for i in range(9):cyl(concrete if i<7 else tile,0,y,.1+i*.182,13-i*.57,.182,72)
    cyl(granite,0,y,1.74,4.6,.43,60)
    cyl(bronze,0,y,2.17,4.36,.22,60)
    # Three pillars. Relief paths are laid out in each pillar face's tangent plane.
    for j,a in enumerate([-pi/6,pi/2,pi*7/6]):
        x=5.05*cos(a);Y=y+5.05*sin(a)
        box(granite,x,Y,1.73,2.8,2.81,3.8,a)
        for h in (2.5,3.52,4.55,5.48):box(lib,x,Y,h,2.842,2.84,.048,a)
        box(granite,x,Y,5.49,2.3,2.25,15.33,a)
        box(lightstone,x,Y,20.82,2.43,2.43,.32,a)
        for h in (21.2,21.58,21.97):box(granite,x,Y,h,2.31,2.29,.29,a+(h-21.4)*.25)
        blob(granite,x,Y,22.16,1.05,1.05,.61,18,8,.02)
        for side in [0,pi/2,-pi/2,pi]:
            b=a+side
            def relief(u,z,e=.032):
                return (x+(1.15+e)*cos(b)-u*sin(b),Y+(1.15+e)*sin(b)+u*cos(b),z)
            def line(pts,mat=bronze,r=.038):
                for p,q in zip(pts,pts[1:]):pipe(mat,relief(*p),relief(*q),r,n=6)
            def oval(u,z,w,h,angle=0,mat=bronze,r=.031):
                line([(u+w*cos(t*.2618)*cos(angle)-h*sin(t*.2618)*sin(angle),z+w*cos(t*.2618)*sin(angle)+h*sin(t*.2618)*cos(angle)) for t in range(25)],mat,r)
            def glyph(u,z,d=.082):
                pipe(bronze,relief(u,z,-.015),relief(u,z,.074),d,n=10)
            for h in [15.6,16.12,17.38]:
                line([(-1.12,h+.76),(-.38,h+.76),(.47,h), (1.12,h)],lightstone,.089)
            for m in [0,.31]:
                line([(-1.06+m,13.31),(-.67+m,12.89),(-.67+m,11.07),(.32+m,10.08), (1.04,10.08)],lightstone,.072)
            line([(.94,15.45),(.46,15.45),(.46,13.71),(.16,13.4),(.16,10.9)],lightstone,.061)
            line([(-.98,6),(-.73,6.25),(-.73,7.41),(0,8.14),(0,9.28)],lightstone,.058)
            for b0 in [-.86,.18,.99]:oval(0,19.13,.81,.222,b0,bronze,.034)
            glyph(0,19.13,.113)
            for u in [-.62,-.27,.52]:oval(u,20.08,.22,.14,.48)
            if (j+round(side*2/pi))%3==0:
                for dz in [0,.72,1.44]:
                    line([(-.6,6.65+dz),(-.3,7.06+dz),(-.19,6.55+dz),(.15,6.94+dz),(-.46,6.9+dz)])
                for i in range(6):oval(-.58,13.34+i*.32,.084,.113,.12)
            else:
                for i in range(6):
                    u=.68*cos(i*pi/3);z=7.66+.71*sin(i*pi/3)
                    line([(0,7.66),(u,z)],bronze,.042);glyph(u,z,.096)
                glyph(0,7.66,.14)
                for v in (12.1,12.6,13.1):line([(-.3,v),(-.12,v),(-.12,v+.16),(.19,v+.16)])
        pipe(gun,(x,Y,18.72),(0,y,18.72),.11,n=12)
        pipe(bronze,(x,Y,18.72),(x-1.49*cos(a),Y-1.49*sin(a),18.72),.25,n=12)
    ring(graphite,0,y,4.68,1.12,17.91,1.63,96)
    for z in [17.89,18.16,19.34,19.56]:ring(gun,0,y,4.66,1.18,z,.086,96)
    for i in range(54):
        a=2*pi*i/54
        def coin(t):return (t*cos(a),y+t*sin(a),18.72)
        pipe(steel,coin(5.77),coin(5.83),.159,n=14)
        pipe(gun,coin(5.84),coin(5.86),.087,n=10)
    cyl(steel,0,y,2.29,.235,20.92,20,.113)
    cyl(gun,0,y,23.21,.182,.36,18,.148)
    cyl(steel,0,y,23.57,.147,1.94,18,.012)
monument()
flush('三省问天 / 石刻、天环与尖杆')

area('04   /   图书馆与北广场')
deck(walk,0,356,76,146,.068)
for s in [-1,1]:
    deck(verge,21*s,312,27,51,.093)
    for j in range(5):
        deck(hedge,21*s,291+10*j,26,1.15,.114)
    deck(paving,s*53,364,69,39,.085)
    for y in [293,312,331,354]:lamppost(8*s,y,6)
deck(tile,0,355,86,29,.111)
for i in range(-4,5):deck(paving,i*6,355,.46,29,.124)
stairs(0,358,38,13,2.6,16)
for s in [-1,1]:
    for i in range(5):
        box(pink,s*19.5,359+i*2.4,.09,1.65,2.5,(i+1)*.5)
    box(lib,s*20.3,376,.08,8.97,19,13)
    box(lib,s*7.69,371,.08,1.33,6,13)
    box(russet,s*24,388,0,2.61,40,59)
    for j in range(2):
        box(lib,s*51,397,0,52,25,16)
        for x in row(12,49,51*s):
            box(glass,x,384.37,2.5+j*6,2.2,.34,4.35)
            box(pink,x,384.16,2.5+j*6,.15,.1,4.43)
    box(moss,s*51,397,16.1,50.5,24,.43)
    box(tile,s*51,397,16,52.5,25.5,.25)
box(lib,0,395,0,48,31,60)
box(tile,0,374,0,32,13,2.62)
box(glass,0,378,2.62,32,4,10)
for i in range(-7,8):box(steel,i*2.1,375.9,2.6,.13,.21,10.2)
box(lib,0,373,11.82,48.6,14.6,3.64)
label('图 书 馆',ink,0,365.61,13.46,3.4,0,'STXINGKA.TTF',.14)
for s in [-1,1]:
    for j in range(4):
        box(cream,s*16.53,370,3.2+j*2.2,.15,6.1,.09)
        box(pink,s*20.52,366.46,3.2+j*2.2,8.52,.11,.072)
    for j in range(5):
        box(iron,s*24.42,370.7+j*8,1,.52,2.22,9.4)
    for j in row(6,25,0):box(steel,j,375.67,2.6,.13,.21,4.2)
    box(steel,0,375.67,6.89,32,.19,.19)
for i in range(9):
    z=15.42+i*4.49
    for x in row(28,46):
        box(pick(glazes[:4]),x,373,z,1.65,10,2.14)
        box(iron,x-.79,367.88,z,.12,.39,2.25)
    for x in row(20,45):
        box(glass,x,410.54,z,1.61,.14,2.34)
    for s in [-1,1]:
        box(glass,s*25.35,387,z, .32,31,2.14)
        for Y in row(10,31,387):box(lib,25.59*s,Y,z,.36,.45,2.2)
        if i<7:box(lib,s*2.81,371,z,.94,13,2.35)
    if i<7:box(lib,0,371,z,.76,13,2.35)
    for j in range(-12,12):
        x=(j+.5)*2
        Y=365.2+.0038*x*x
        a=math.atan(.0076*x)
        box(lib,x-.046*x,Y+6,z+2.1,2.12,13,2.39,a)
        box(pink,x,Y-.52,z+2.09,2.09,.18,.14,a)
box(lib,0,373,55.77,48,17.04,4.34)
box(pink,0,389,60,50.97,44,.43)
box(roof,0,389,60.44,49,42,.13)
box(lib,0,399,60.54,12,7,2.3)
pipe(glass,(0,364.54,51.4),(0,363.96,51.4),4.44,n=64)
for i in range(64):
    a=i*pi/32;b=(i+1)*pi/32
    def circ(t,r,y):return (r*cos(t),y,51.4+r*sin(t))
    pipe(pink,circ(a,4.55,363.94),circ(b,4.55,363.94),.46,n=10)
    if i%4==0:pipe(steel,circ(a,3.69,363.74),circ(a,4.08,363.74),.064,n=6)
for i in range(-3,4):
    h=sqrt(16-i*i)
    box(iron,i,363.84,51.4-h,.099,.13,2*h)
for i in [-2,0,2]:box(steel,0,363.8,51.4+i,7.5,.16,.093)
flush('图书馆  /  圆窗 · 弧形书库 · 屋顶花园')

for item in col.objects:item.location.y+=179
deck(walk,0,396,77,132,.059)
for s in [-1,1]:
    deck(verge,s*21,396,29,125,.097)
    strip(tile,0,342,s*33,390,2.42,.123)
    strip(tile,s*33,390,0,430,2.42,.125)
    deck(tile,0,401,7,132,.137)
    for y in range(354,455,21):lamppost(7.4*s,y,5)
flush('图书馆南 · 绿荫步道')
area('05   /   教学楼群  ·  信仁至信远')
def rooftop(x,y,z,w,d):
    box(steel,x,y,z,w+.74,d+.74,.35)
    box(roof,x,y,z+.35,w-.48,d-.48,.085)
    for k in [-1,1]:
        box(white,x,y+k*d*.5,z+.32,w,.27,.66)
        box(white,x+w*.5*k,y,z+.32,.27,d,.66)
    box(brick,x+w*.26,y,z+.37,7,5,2.28)
    box(white,x+w*.26,y,z+2.65,7.46,5.52,.22)
    for i in range(6):
        X=x-w*.38+i*2.13
        box(steel,X,y+1,z+.4,1.86,2.1,1.35);cyl(dark,X,y+1,z+1.75,.77,.09,10)
def academic(x,y,w=83,d=19,f=6,mat=brick,style=0):
    h=4.08*f+.65
    box(mat,x,y,.04,w,d,h)
    box(concrete,x,y,0,w+.26,d+.3,.96)
    for k in [-1,1]:
        Y=y+d*.5*k
        for j in range(f):
            z=j*4.08+1.08
            box(cream if j!=f-1 else white,x,Y,z-.46,w+.2,.6,.43)
            if j==f-1:box(white,x,Y,z-.46,w,.45,3.9)
            for X in row(round(w/5.6),w-1,x):
                box(cream,X,Y+k*.29,z,3.67,.34,2.58)
                box(pick(glazes),X,Y+k*.48,z+.13,3.31,.1,2.28)
                box(steel,X,Y+k*.57,z+1.74,3.44,.1,.09)
                box(white,X,Y+k*.57,z+.14,.11,.09,2.34)
                if j%2==0 and not style:box(steel,X+1.24,Y+k*.77,z-.23,1.09,.58,.65)
            for t in row(4,d-1,y):
                box(blue,x+k*(w/2+.06),t,z,.3,2.5,2.04)
        for X in row(round(w/5.6)+1,(w-1)*(1+1/round(w/5.6)),x):
            box(white if not style else mat,X,Y+k*.42,.2,.39,.68,h-.13)
        X=x+k*w*.392
        box(mat,X,y,.02,6.35,d+4,h+3.5)
        box(white,X,y,h+3.5,6.57,d+4.2,.42)
        for v in [-1,1]:
            box(blue,X,y+v*(d*.5+2),.48,4.28,.53,h+1.92)
            for l in range(f*2+2):
                box(white,X,y+v*(d*.5+2.31),.84+l*2,4.56,.26,.14)
            for i in [-1,0,1]:box(white,X+i*1.76,y+v*(d*.5+2.34),.54,.13,.15,h+1.94)
            for l in range(1,f+1):box(cream,X+v*3.18,y,l*4,.19,d+4.27,.22)
    box(glass,x,y-d*.5-.58,.12,9,1,4.1)
    box(cream,x,y-d*.5-2,4.14,12,4.81,.37)
    rooftop(x,y,h,w,d)
def connector(x,y,l,f):
    box(glass,x,y,3.74,6.2,l,f*4-3)
    for j in range(1,f+1):box(cream,x,y,j*4,6.96,l,.62)
    for t in row(10,l,y):box(white,x,t,0,6.77,.29,f*4+.7)

def bridge(a,b,z,w=5.3,h=3.8,mat=brick):
    x,y=a;u,v=b
    dx=u-x;dy=v-y;length=math.hypot(dx,dy);nx=-dy/length;ny=dx/length
    strip(mat,x,y,u,v,w+.52,z,.64)
    strip(blue,x,y,u,v,w,z+.64,h-.74)
    strip(cream,x,y,u,v,w+.38,z+h-.18,.28)
    strip(azure,x,y,u,v,w,z+h+.1,.17)
    for k in range(round(length/2)+1):
        p=k/round(length/2)
        for side in (-1,1):
            box(white,x+p*dx+nx*w*.5*side,y+p*dy+ny*w*.5*side,z+.5,.15,.15,h-.55)
def tower(x,y,d,f,mat=brick):
    h=4.08*f+1.5
    box(mat,x,y,0,7,d,h)
    for k in [-1,1]:
        box(blue,x+3.53*k,y,1,.27,d-1,h-2)
        for j in range(1,f+1):box(white,x+3.66*k,y,j*4.08,.22,d-.42,.24)
    box(cream,x,y,h,7.42,d+.36,.32)
def thinwing(x,y,w,d,f,mat=brick,style=0):
    h=f*4.08
    box(mat,x,y,0,w,d,h)
    for side in [-1,1]:
        Y=y+side*d/2
        for j in range(f):
            z=j*4.08
            box(cream,x,Y,z+.2,w+.35,.59,.31)
            if style==0:
                box(white,x,Y,z+.78,w-.43,.32,2.84)
                box(pick([blue,glass]),x,Y+.2*side,z+1.04,w-.81,.36,2.29)
                box(steel,x,Y+.44*side,z+2.75,w-.83,.13,.1)
            else:
                for X in row(round(w/5.5),w-1,x):
                    box(cream,X,Y,z+.86,4.13,.52,2.79)
                    box(pick(glazes[:4]),X,Y+side*.3,z+1.03,3.81,.41,2.43)
                    box(white,X,Y+side*.58,z+1.04,.11,.15,2.43)
        for i,X in enumerate(row(round(w/2.04),w,x)):
            if style==0:box(white if i%5 else mat,X,Y+side*.49,.21,.12 if i%5 else .55,.35,h-.25)
        X=x+side*w*.5
        for j in range(f):
            for t in row(max(1,int(d/4)),d-1,y):
                box(blue,X,t,j*4.08+.94,.26,2.55,2.39)
        box(white,x,Y,h+.35,w+.41,.31,.65)
    box(cream,x,y,h,w+.75,d+.65,.42)
    box(roof,x,y,h+.42,w-.49,d-.36,.13)
for s,n,title,y in [(1,1,'信仁楼',148),(-1,2,'信义楼',148),(1,3,'信礼楼',250)]:
    x=102*s
    academic(x,y,100,20,6)
    academic(x,y+39,99,17,5,brick,1)
    for j in [-1,1]:connector(x+j*31,y+20,21,4)
    label(title,cream,x,y-10.29,4.82,1.48)
    flush(str(n)+' 教   /   '+title)
# Three distinct bars and their short links along the east end
for j,(X,Y,w) in enumerate([(-110,405,105),(-117,450,118),(-119,499,125)]):
    academic(X,Y,w,19,5,brick,1)
    if j==0:label('信诚楼',cream,X,Y-10.45,4.83,1.6)
    flush('06  信诚楼 / '+['南楼','中楼','北楼'][j])
for j in [0,1]:
    bridge((-70,[413,458][j]),(-70,[442,491][j]),5,7.3)
    bridge((-70,[413,458][j]),(-70,[442,491][j]),9.2,7.3)
flush('06  信诚楼 / 连廊')
academic(-138,587,105,19,5)
flush('08  信远楼')
# 7 north: five-storey west range, 4 + 4 towards east with an open central court
thinwing(73,491,46,37,5)
for y in [478.5,503.5]:
    thinwing(126,y,60,12,4)
tower(96,491,40,5)
tower(155,491,37,4)
deck(verge,127,491,53,12,.25)
for j in range(5):box(steel,71,492+2.31*j,21,11,1.25,.66)
flush('07  信博楼北 / 西五层 · 东四层双翼与内天井')
# 7 south: five floors plus a two-storey lecture theatre on the east side
thinwing(94,451,88,19,5)
tower(54,451,22,5)
box(brick,132.5,451,0,11,21,20.4)
for i in range(5):box(white,132.5,440.5,4.08*i+.6,10,.36,.24)
label('信博楼',cream,132.5,440.32,13.88,1.75)
flush('07  信博楼南 / 五层主楼')
def halfhall(x,y,r):
    for j in range(36):
        a=-pi/2+pi*j/36;b=a+pi/36
        def p(u,z,R=r):return (x+R*cos(u),y+R*sin(u),z)
        for z,h,m in [(0,.65,concrete),(.65,2.69,brick),(3.34,.75,glass),(4.09,.36,cream),(4.45,2.64,brick),(7.09,.91,blue),(8,.76,white)]:
            quad(m,p(a,z),p(b,z),p(b,z+h),p(a,z+h))
        quad(tile,(x,y,8.76),p(a,8.76),p(b,8.76))
        if j%2==0:pipe(brick,p(a,0),p(a,8),.18,n=6)
    ring(white,x,y,r,.35,8.2,.63,48,-pi/2,pi/2)
    ring(concrete,x,y,r-2,.34,8.7,.12,48,-pi/2,pi/2)
halfhall(138,451,20.5)
box(brick,135,451,0,6,41,8.75)
flush('07  信博楼南 / 一至二层半圆阶梯教室')
deck(lawn,103,382,117,89,.123)
for p,q in [((45,337),(161,425)),((45,336),(161,336)),((44,429),(161,429)),((44,338),(44,431))]:
    strip(tile,*p,*q,3,.155)
for x,y in [(161,418),(163,234)]:
    disk(tile,x,y,12,12,.16);disk(hedge,x,y,8,8,.19)
flush('七教南草坪 / 斜穿步道')
thinwing(120,587,57,24,5)
thinwing(91,605,39,10,3)
flush('信达楼和校医院')
# Classroom ring around a real open courtyard at Xin Zhi
x=-111;y=328
for s in [-1,1]:
    X=x+36*s
    box(concrete,X,y,0,16,78,5.68)
    box(blue,X,y,5.68,16,78,27)
    box(concrete,x,y+31.5*s,0,56,15,5.68)
    box(blue,x,y+31.5*s,5.68,56,15,27)
    for j in range(6):
        z=6+j*5.2
        box(tile,x+28*s,y,z,.72,49,.46)
        box(tile,x,y+24*s,z,56,.72,.46)
    for j in row(17,48,y):box(russet,x+28*s,j,5.68,.68,.43,27.1)
    for j in row(18,56,x):box(russet,j,y+24*s,5.68,.43,.68,27.1)
    for z in [7.6,13,18.6,22.1,27.4,32.71]:
        box(russet,x+44*s,y,z,3,80,.91)
        box(russet,x,y+39*s,z,90,2.4,.91)
    for z in [7.6,22.1]:
        for Y in row(49,79,y):
            if z<8 and abs(Y-y)<13:box(brick,x+44*s,Y,13.3,3,.66,5.99)
            else:box(brick,x+44*s,Y,z,3,.66,11.4)
            box(iron,x+44*s,Y,18.62,.35,.14,3.6)
        for X in row(54,90,x):box(brick,X,y+39*s,z,.69,2.38,11.4)
    box(roof,x+36*s,y,32.65,16.4,79,.28)
    box(roof,x,y+31.5*s,32.65,56,15.1,.28)
    for j in range(13):box(solar,x-23+3.8*j,y+s*32,32.99,3.48,6,.47)
    box(tile,-61,y+25*s,0,12,23,7.2)
    for j in range(8):box(steel,-54.96,y+25*s,.29+j*.83,.16,23,.058)
for i in range(26):
    box(tile,-51-i*.62,y,.05,.64,26,(i+1)*.214)
    if i%4==2:box(plum,-51-i*.62,y,(i+1)*.214,.67,11,.32)
deck(tile,x,y,56,48,.13)
deck(lawn,x,y,39,31,.17)
strip(walk,x-28,y,x+28,y,4,.22)
label('前沿科学技术研究中心',ink,-54.8,303,4.66,1.54,pi/2,'STKAITI.TTF')
label('信智楼',ink,-54.8,309,2.78,1.22,pi/2)
flush('04  信智楼 / 四周教室 · 露天天井')
academic(-130,44,55,25,10)
for k in [-1,1]:
    box(brick,-130+k*36,44,0,19,45,6)
    box(roof,-130+k*36,44,6,21,47,.5)
flush('行政楼')

area('05B   /   东教学区与东南门')
# Four buildings only. The projecting ends are part of the classroom floors.
def east_class(x,y,w,title,north):
    thinwing(x,y,w,20,5 if north else 4,russet,1)
    for s in [-1,1]:
        X=x+s*(w*.5-10.5)
        box(russet,X,y-12,0,21,18,17 if north else 16.5)
        for i in range(4):
            box(glass,X,y-21,i*4.05+1,16.6,.67,2.96)
            box(cream,X,y-21.33,i*4.05+.65,16.8,.53,.3)
            for j in row(4,17,X):box(brick,j,y-21.3,i*4.05+.92,.7,.69,3.21)
        box(tile,X,y-15,16.9,21.5,13,.57)
        box(brick,X-s*10,y-9,0,6,10,24.2 if north else 19.4)
        box(cream,X-s*10,y-9,24.2 if north else 19.4,6.4,10.4,.34)
        for i in range(4):box(ink,X-s*10,y-14.11,2.8+i*4,.58,.37,1.02)
    box(blue,x,y-10.8,0,16,1.9,7.5)
    box(tile,x,y-12.4,4.3,18,5,.42)
    label(title.split(' ')[-1],gold,x,y-11.04,9.38,1.92)
    flush(title)
east_class(240,374,103,'12 守正楼',True)
east_class(362,374,103,'11 求新楼',True)
east_class(240,298,103,'10 笃学楼',False)
east_class(362,298,103,'09 力行楼',False)
bridge((289,375),(313,375),8.1,6.1,4.3,brick)
flush('守正楼－求新楼 / 三层空中连廊')
deck(water,301,328,215,6,.109)
for X in (199,243,301,366,403):box(tile,X,328,.1,5,10,.63)
for Y in [321,335,410,239]:deck(walk,307,Y,275,7,.082)
deck(walk,301,326,7,168,.085)
deck(walk,439,325,8,175,.087)
deck(walk,170,399,10,433,.091)
for s in [-1,1]:
    for j in range(16):
        a=j*pi/32;b=(j+1)*pi/32
        strip(walk,s*(42+126*sin(a)),72+106*(1-cos(a)),s*(42+126*sin(b)),72+106*(1-cos(b)),10,.12)
strip(walk,-168,177,-198,292,11,.096)
strip(walk,-198,292,-219,618,11,.087)
for A,B in [((165,240),(232,207)),((232,207),(248,121)),((248,121),(187,65)),((187,65),(117,103)),((117,103),(166,184)),((169,151),(242,114)),((248,121),(335,203)),((335,203),(439,213)),((262,241),(335,203)),((398,188),(434,241)),((198,67),(301,117)),((439,188),(439,239))]:
    strip(tile,*A,*B,3.83,.098)
disk(tile,170,237,12,12,.152);disk(hedge,170,237,7,7,.21)
flush('金沙北路 · 逸风坡与内河')
def angled_block(title,x,y,a,w,d,f,show=True):
    # Build in a local facade coordinate system, then turn the complete wing as one object.
    h=4.1*f
    box(brick,0,0,0,w,d,h)
    for v in [-1,1]:
        for j in range(f):
            z=j*4.1
            box(glass,0,v*d/2,z+.84,w-5,.49,2.88)
            box(steel,0,v*(d/2+.1),z+.3,w-4,.56,.87)
            for t in row(round(w/3),w-6):box(steel,t,v*(d/2+.29),z+1.15,.095,.16,2.57)
        box(russet,(w*.5-1.5)*v,0,0,4,d+3,h+2)
        box(cream,(w*.5-1.5)*v,0,h+2,4.2,d+3.1,.35)
        for t in row(5,d-1):
            for j in range(f):box(blue,v*(w*.5+.47),t,j*4.1+1,.44,2,1.87)
    box(azure,0,-d*.5-1.83,4.4,17,4,.47)
    rooftop(0,0,h,w,d)
    ob=flush(title,(0,0,0));ob.location=(x,y,0);ob.rotation_euler[2]=a
    if show:label(title,cream,x+(d/2+.86)*sin(a),y-(d/2+.86)*cos(a),h-.18,1.95,a)
angled_block('科技馆',273,62,radians(17),68,28,9)
angled_block('科技馆裙房',311,91,radians(49),58,26,3,False)
# East wing. Use curved strips for both the deep brick frame and recessed window bands.
def shellband(curve,t0,t1,d0,d1,z,h,m,n=36):
    for i in range(n):
        a=t0+(t1-t0)*i/n;b=t0+(t1-t0)*(i+1)/n
        pts=[curve(t,d) for t,d in ((a,d0),(b,d0),(b,d1),(a,d1))]
        add([(p[0],p[1],Z) for Z in (z,z+h) for p in pts],boxfaces,m)
def curvedHotel():
    # Interior side of arc faces southeast. Local Y is perpendicular to the frontage.
    a=radians(41)
    def hotel(u,d):
        q=u/205
        X=sin(q)*(205+d)
        Y=(205+d)*cos(q)-205
        return (374+X*cos(a)-Y*sin(a),168+X*sin(a)+Y*cos(a))
    def band(m,l,r,d,e,z,h,n=36):shellband(hotel,l,r,d,e,z,h,m,n)
    # Two floors at street level, five floors of guest rooms, metal spandrels
    band(brick,-45,45,-13,14,.18,29.76)
    band(glass,-39,39,-13.87,-12.89,.26,4.05)
    band(brick,-42,42,-14.61,-12,4.24,4.47)
    band(white,-43,43,-14.86,-13.2,8.71,.22)
    for u in row(9,77):
        band(brick,u-.32,u+.32,-14.57,-12,.1,4.31,2)
        band(ink,u-2.62,u+2.62,-14.88,-14.48,5.27,1.87,3)
        band(blue,u-2.39,u+2.39,-14.94,-14.77,5.48,1.43,3)
        for k in [-1,0,1]:band(steel,u+k*1.15-.05,u+k*1.15+.05,-15,-14.7,5.31,1.63,1)
    for k in [-1,1]:
        band(brick,k*41.67-3.2,k*41.67+3.2,-14.57,14.6,0,30.71,4)
        for i in range(6):
            for d in range(-9,13,4):
                band(glass,k*44.99-.22,k*44.99+.22,d,d+2,1.42+4.31*i,1.82,1)
    for j in range(5):
        z=8.95+j*3.98
        band(glass,-38.65,38.65,-13.52,-12.77,z,2.11)
        band(steel,-38.71,38.71,-14.16,-12.81,z+2.07,1.93)
        band(cream,-38.66,38.66,-14.32,-13.61,z+2.02,.15)
        for u in row(46,76.83):
            band(iron,u-.058,u+.058,-13.68,-13.42,z,.0+2.1,1)
        for u in row(12,76.65):
            band(brick if j%2==0 else white,u-.24,u+.24,-13.7,-13.42,z,2.06,1)
        band(blue,-42,42,13.94,14.43,z,2.18)
    band(brick,-44,44,-14.57,14.21,28.93,1.79)
    band(white,-45,45,-14.81,14.81,30.68,.36)
    band(roof,-44,44,-14.02,14.06,31.04,.24)
    for u,d,w,h in [(-42,5,6,4.18),(-12,7,12,2.52),(36,9,8,2.26)]:
        X,Y=hotel(u,d);box(brick,X,Y,31.2,w,6,h,a-u/205)
        box(cream,X,Y,31.2+h,w+.38,6.48,.23,a-u/205)
    for u in row(12,20,-25):
        for d in (1,5,9):
            X,Y=hotel(u,d)
            box(steel,X,Y,31.22,1.37,2.12,.98,a-u/205);cyl(iron,X,Y,32.21,.57,.11,8)
    for u in row(11,64):
        X,Y=hotel(u,-9);box(steel,X,Y,31.21,1.42,.98,.55,a-u/205)
    for u in [-16,23]:
        band(azure,u-8,u+8,-19.46,-13.47,4.74,.28,12)
        for r in row(7,15,u):
            band(white,r-.075,r+.075,-19.48,-13.5,5.02,.12,1)
        for v in [-6,6]:
            pipe(steel,(*hotel(u+v,-19.2),5.03),(*hotel(u+v,-14.7),7.2),.06)
    for i,t in enumerate('国际交流中心'):
        u=(i-2.5)*2.52
        label(t,white,*hotel(u,-14.98),29.77,2.58,a-u/205,'STXINGKA.TTF',.11)
    band(tile,-46,46,-27.9,-13.8,.039,.074)
    for i in range(3):band(cream,-24,-8,-21+i*.76,-14,.12+i*.147,.15)
    for t in [-24,-9,17,29]:
        X,Y=hotel(t,-16.63)
        cyl(concrete,X,Y,.12,.97,.54)
        blob(hedge,X,Y,1,1.06,1.06,.81)
    for t in [-2,1,4]:
        X,Y=hotel(t,-23.71);cyl(steel,X,Y,.12,.084,7.86,10)
    label('国际交流中心',cream,*hotel(-16,-15.1),6.4,1.45,a+16/205)
curvedHotel()
flush('国际交流中心 / 内弧客房与双入口')
# Lower volume extends east from the main block, leaving the footway and river clear.
box(brick,419,191,.01,33,20,16.96)
box(cream,419,191,16.97,33.6,20.59,.43)
box(roof,418,191,17.4,31,19,.17)
for i in range(4):
    for x in row(7,30,419):
        for y in (181,201):
            box(iron,x,y,1.36+4*i,2.65,.31,1.66)
            box(blue,x,y,1.48+4*i,2.44,.36,1.42)
            box(cream,x,y,1.36+4*i,.085,.43,1.65)
    for yy in row(5,19,191):box(glass,435.5,yy,1.36+4*i,.34,2.33,1.66)
box(brick,433,198,17.49,5,5,2.24)
box(cream,433,198,19.73,5.3,5.3,.36)
for x in [414,419,424]:box(steel,x,185,17.57,3.1,2.36,.96)
flush('国际交流中心 / 东附楼')
bridge((322,106),(351,133),4.42,11.3,4.37,brick)
for k in range(1,10):
    u=k/10
    strip(white,317+u*29,111+u*27,327+u*29,101+u*27,.17,9.34,.15)
strip(azure,322,106,351,133,14,9,.27)
for x,y in [(330,113.6),(342,124.6)]:
    for k in [-1,1]:
        box(brick,x+3*k,y-3*k,.09,1,1.07,4.4,.75)
flush('科技馆－国际交流中心 / 玻璃顶架空连廊')
deck(tile,358,100,45,27,.052,.72)
strip(tile,350,110,422,167,17,.077)
strip(tile,350,108,369,87,9,.1)
strip(walk,250,32,345,84,9,.1)
strip(walk,353,103,441,166,8,.1)
strip(tile,347,111,421,168,13,.079)
strip(walk,440,165,442,238,7,.096)
for i in range(2):
    strip(white,253,29+i*6,345,81+i*6,.17,.13)
    strip(white,353,100+i*6,441,163+i*6,.15,.13)

for i in range(7):
    a=i/6;X=268+a*61;Y=42+a*36
    lamppost(X,Y,6)
disk(tile,410,47,30,26,.1)
ring(paving,410,47,22,1.37,.132,n=64)
ring(white,410,47,18,1.22,.13,n=64)
ring(hedge,410,47,15,1.82,.11,.32,64,0,2.9)
disk(water,410,47,10,10,.139)
for j in range(3):ring(tile,399,54,18+j*1.46,1.46,.18,.18*(j+1),36,1.95,4.1)
strip(tile,431,46,470,46,8,.1)
for k in [-1,1]:
    strip(walk,393+8*k,30,357+8*k,-11,3,.13)
    disk(verge,445,46+19*k,11,10,.17)
for v in range(9):
    X=376+v*9
    box(hedge,X,9,.13,8.55,2.55,.71)
    box(hedge,458,14+v*10,.13,2.55,8.61,.71)
strip(tile,408,18,410,44,9,.12)
strip(walk,410,21,410,-41,6,.089)
for A,B in [((-425,-22),(0,-16)),((0,-16),(335,2)),((335,2),(392,84)),((392,84),(455,144)),((455,144),(455,603))]:
    strip(lake,*A,*B,9,.076)
box(tile,0,-16,.077,37,11,.027)
strip(tile,363,92,395,62,9,.13,.6)
for s in [-1,1]:
    strip(steel,363+s*3,92+s*3,395+s*3,62+s*3,.17,1.69,.13)
    for t in row(22,1,.5):
        cyl(steel,363+32*t+s*3,92-30*t+s*3,.66,.075,1.15,6)
for j in range(6):pipe(steel,(369+j*3.2,92-j*3,4.32),(363+j*3.2,85-j*3,4.32),.09)
strip(azure,366,89,382,74,9.3,4.28,.31)
for s in [-1,1]:
    for t in [0,.5,1]:
        cyl(steel,366+16*t+s*3,89-15*t+s*3,.51,.115,3.84)
for (a,b),(c,d) in [((335,2),(392,84)),((392,84),(455,144))]:
    disk(lake,a,b,4.5,4.5,.08)
    strip(tile,a-6,b+3,c-6,d+3,2.08,.097)
    strip(tile,a+6,b-3,c+6,d-3,2.08,.097)
for (a,b),(c,d) in [((197,413),(200,395)),((395,411),(395,387)),((300,260),(300,411)),((302,407),(300,428))]:
    strip(walk,a,b,c,d,5.8,.088)
flush('东南门 · 沿河步道')
area('06   /   生活区  ·  宿舍与食堂')
deck(road,9,449,900,24,.061)
for s in [-1,1]:
    deck(cyan,9,449+s*10,900,3.7,.083)
    deck(white,9,449+s*8,900,.15,.105)
    for i in range(-43,46):deck(white,i*10,449+4*s,5,.18,.089)
deck(gold,9,449,896,.17,.09)
for x in [0,164,-217,300,435]:
    for i in row(12,18,449):deck(white,x,i,6,.7,.11)
deck(walk,0,618,33,313,.061)
deck(walk,-21,471,372,19,.058)
for y in (517,582,646,710,769):
    deck(walk,-19,y,441,8,.054)
for x in [-109,105,-202,201]:
    deck(walk,x,617,8,311,.054)
for y in range(487,762,34):
    box(cream,0,y,.082,5.65,26,.24)
    box(hedge,0,y,.31,5.12,25,.28)
    for j in (-8,0,8):
        blob(park,0,y+j,.78,2.1,1.92,.97)
        cyl(bark,0,y+j,1,.17,1.63,8)
        blob(moss,0,y+j,2.68,1.67,1.48,.84)
    for s in [-1,1]:lamppost(10*s,y)
flush('北区中轴 · 林荫道与蓝色慢行道')
def gable(x,y,z,w,d,side=False):
    for k in [-1,1]:
        if side:
            quad(umber,(x,y-d/2,z+2),(x,y+d/2,z+2),(x+w/2*k,y+d/2,z),(x+w/2*k,y-d/2,z))
        else:
            quad(umber,(x-w/2,y,z+2),(x+w/2,y,z+2),(x+w/2,y+d/2*k,z),(x-w/2,y+d/2*k,z))
        quad(white,(x-w/2,y+d/2*k,z),(x+w/2,y+d/2*k,z),(x,y+d/2*k,z+1.8)) if side else quad(white,(x+w/2*k,y-d/2,z),(x+w/2*k,y+d/2,z),(x+w/2*k,y,z+1.83))
def dorm(x,y,w,n,shops=False):
    z=20.4;d=12
    for k in (-1,1):
        Y=y+k*11
        box(yellow,x,Y,0,w,d,z)
        for j in range(6):
            Z=3.4*j
            box(white,x,Y,Z+.06,w+.65,d+.53,.42)
            for a,X in enumerate(row(round(w/4.33),w-2,x)):
                box(white,X,Y-6.15,Z+.53,3.28,.48,2.89)
                box(pick(glazes),X,Y-6.44,Z+.82,2.66,.14,2.28)
                box(white,X,Y-6.6,Z+.7,.13,.2,2.4)
                box(white,X,Y-6.6,Z+2.53,2.7,.19,.12)
                box(azure,X,Y+6,Z+.88,2.2,.16,1.94)
                if a%2==0:
                    box(white,X,Y-6.65,Z+.28,3.37,1.62,.2)
                    box(iron,X,Y-7.42,Z+1.19,3.32,.097,.12)
                    for i in [-1,0,1]:box(steel,X+i*1.52,Y-7.4,Z+.43,.1,.1,.86)
                elif j>0:box(steel,X+1.83,Y-6.4,Z+.41,.85,.7,.66)
        box(white,x,Y,z-.3,w+1,d+.96,.69)
        gable(x,Y,z+.33,w+1,13.71)
    for s in [-1,1]:
        X=x+(w/2-5.1)*s
        box(cream,X,y,0,10,13,z)
        gable(X,y,z+.32,11.3,22,True)
        box(white,X,y-13.3,0,4.91,9.16,22.98)
        gable(X,y-13.3,22.98,6.55,10.5,True)
        for i in [-1,0,1]:box(blue,X+1.03*i,y-17.97,1,.59,.32,19.7)
        for j in range(1,7):box(white,X,y-18,j*3.36,4.55,.61,.29)
        for j in range(6):
            box(cream,x+s*w/2,y,.28+j*3.4,.64,34,.29)
            box(blue,x+s*(w/2+.03),y,.94+j*3.4,.29,3.26,2.24)
        box(white,x+s*(w/2+.05),y,0,.45,1.42,20.49)
    for X in row(13,w-18,x):box(concrete,X,y,z,.59,11,1.05)
    if shops:
        for i,X in enumerate(row(9,w-1,x)):
            box(glass,X,y-17.5,.09,w/9-.59,2.23,3.2)
            box([red,navy,plum,sea,gold,iron,red,sea,blue][i],X,y-18.41,2.69,w/9-.25,.89,1.23)
            box(white,X,y-18.73,0,.14,.14,2.76)
            if n==2:
                label(['书店','咖啡','眼镜','文印中心','面包房','生活超市','水果','药房','便利店'][i],white,X,y-18.92,3.27,.98)
    flush('学生公寓  /  %02d 号楼'%n)
for i,y in enumerate([498,550,614,678,738]):
    for k in [-1,1]:
        dorm((64 if i==0 else 57)*k,y,70 if i==0 else 78,[(3,2),(6,5),(11,10),(15,14),(16,13)][i][k==1],i==0)
for k,n in enumerate([4,8,12,18,19]):dorm(-154,498+k*60,70,n)
def highDorm(x,y):
    # 18 storeys, repeated recessed loggias, projecting end stair cores
    w=63.5;d=17;fh=3.25;h=18*fh
    box(cream,x,y,0,w,d,h)
    for side in [-1,1]:
        Y=y+side*d/2
        for floor in range(18):
            z=floor*fh
            box(yellow if floor<15 else white,x,Y,z+.13,w-.6,.4,3.12)
            box(white,x,Y+side*.54,z,w,1.83,.26)
            for k,X in enumerate(row(14,w-1,x)):
                box(pick(glazes),X-.22,Y+side*.29,z+.51,2.84,.36,2.27)
                box(white,X-.48,Y+side*.53,z+.47,.13,.15,2.28)
                box(white,X,Y+side*1.32,z+.21,3.39,.26,.66)
                box(iron,X,Y+side*1.38,z+1.14,3.48,.1,.09)
                box(steel,X+.98,Y+side*.71,z+1.6,.79,.71,.65)
                if k%2==0:box(cream,X+1.92,Y+side*.68,z+.23,.29,1.55,3.03)
        X=x+side*(w/2+1.76)
        box(white,X,y,0,5,d+2.4,h+2.9)
        box(yellow,X+side*2.55,y,.1,.3,d-1.7,h-8)
        box(blue,X,y-9.8,.46,2.77,.39,h+1.02)
        for level in range(1,19):
            box(white,X,y,level*fh,5.77,d+3,.22)
        for u in [-.58,.58]:box(white,X+u,y-10.1,0,.15,.14,h+1.5)
    rooftop(x,y,h,w,d)
    for j in row(10,51,x):box(white,j,y+5,h+.44,3.5,4,1.51)
    box(blue,x,y-9.84,.02,12,2.31,4.18)
    box(white,x,y-11.42,4.1,14,5.1,.51)
    label('30',navy,x-33.43,y-10.23,h-1.6,2.26)
    flush('30 号楼 / 十八层学生公寓')
highDorm(219,646)
for k,n in enumerate([27,28,29,31,32]):dorm(230,[505,552,599,693,740][k],48,n)

for k,n in enumerate([22,21,20]):dorm(-226,625+54*k,48,n)
for k,n in enumerate([7,9,17]):dorm(152,[550,645,715][k],67,n)
def canteen(x,y,title):
    box(brick,x,y,0,71,40,14.7)
    for s in [-1,1]:
        for j in (0,1,2):
            z=j*4.81+.53
            box(white,x,y+s*20,z,67,.73,4.79)
            for i in row(33,65,x):
                box(pick(glazes),i,y+s*20.42,z+.25,1.82,.25,3.39)
                box(white,i,y+s*20.61,z+2.69,1.99,.14,.14)
        X=x+s*21
        box(brick,X,y-19,0,8.76,5.62,16.11)
        box(white,X,y-19,16.1,9,6,.45)
        box(blue,X,y-23.5,2,7.77,5,11)
        for j in range(8):box(white,X,y-23.53,2+j*1.56,8,5.26,.19)
        for j in range(-2,3):box(white,X+j*1.71,y-26,2,.16,.22,11)
    rooftop(x,y,15.24,71,40)
    for i in range(3):
        for j in range(11):
            X=x+j*2.9-15;Y=y-12+6*i
            quad(solar,(X,Y,15.9),(X+2.71,Y,15.9),(X+2.71,Y+3.7,17.78),(X,Y+3.7,17.78))
    box(white,x,y-20.42,13.42,32,1.05,2.08)
    label(title,russet,x,y-21.08,14.39,1.85)
    flush(title)
canteen(148,502,'三餐厅 · 梅花美食广场 · 教工餐厅')
prior=set(col.objects)
canteen(-226,506,'第一餐厅 · 清真餐厅')
for ob in set(col.objects)-prior:
    dx=ob.location.x+226;dy=ob.location.y-506
    ob.location.x=-226-dy;ob.location.y=506+dx
    ob.rotation_euler.z+=pi/2
deck(tile,-195,506,11,68,.15)
box(tile,-202,506,.12,9,29,.22)
box(glass,-205,506,.34,1.2,17,3.85)
for t in row(10,16,506):
    box(white,-204.4,t,.38,.22,.12,3.74)
    box(steel,-204.21,t+.24,1.27,.12,.08,.68)
box(white,-202,506,4.17,8,22,.48)
for t in [496,516]:cyl(brick,-199,t,.32,.33,3.87)
flush('一餐东入口 / 步道')
canteen(151,595,'五餐厅 · 六餐厅')

for ob in set(col.objects)-prior:
    if '五餐厅 · 六餐厅' not in ob.name:ob.location.x-=6
deck(tile,-197,506,14.2,70,.13)
for ob in col.objects:ob.location.y+=179
area('07   /   体育馆  ·  东西运动场')
def field(x,y):
    deck(grass2,x,y,64,80,.081)
    for k in [-1,1]:
        disk(grass2,x,y+k*40,32,32,.084)
        deck(track,x+k*36.7,y,9.4,80,.123)
        ring(track,x,y+40*k,32,9.4,.122,start=(0 if k==1 else pi),end=pi if k==1 else 2*pi)
        for j in range(9):
            deck(white,x+k*(32+1.16*j),y,.086,80,.146)
            ring(white,x,y+40*k,32+1.16*j,.086,.144,start=0 if k==1 else pi,end=pi if k==1 else 2*pi)
        deck(white,x+k*26,y,.17,89,.104)
        deck(white,x,y+k*44.5,52,.17,.106)
        deck(white,x,y+k*32,28,.17,.104)
        for s in [-1,1]:
            deck(white,x+s*14,y+k*38.25,.17,12.5,.104)
            box(white,x+s*4,y+k*44.5,0,.16,.16,2.5)
            lamppost(x+s*42,y+k*48,17)
        box(white,x,y+k*44.5,2.41,8,.16,.16)
    ring(white,x,y,8,.18,.139)
    deck(white,x,y,52,.16,.14)
field(401,521)
flush('东操场 / 学林街南')
field(-314,790)
flush('西北操场 / 塑胶跑道与草坪')
seatRed=M('观众席 · 红','b73439')
seatBlue=M('观众席 · 蓝','36849b')
seatCoral=M('观众席 · 橘','e38b55')
for side in [-1,1]:
    for i in range(10):
        r=43+i*.88;h=.39+i*.44
        for j in range(4):
            X=-314+side*r
            Y=760+20*j
            box(concrete,X,Y,0,1.01,20,h)
            box(seatRed if side<0 else (seatBlue if j in (1,2) else seatCoral),X,Y,h,.81,18.42,.24)
            box(tile,X,Y+9.52,h,.84,1.1,.13)
    start=0 if side>0 else pi
    # Continuous curved return stands with alternating blocks and radial aisles
    for i in range(10):
        r=43+i*.88;h=.39+i*.44
        for j in range(8):
            a=start+j*pi/8;b=a+pi/8
            ring(concrete,-314,790+side*40,r-.43,.92,.12,h,10,a,b)
            ring(seatCoral if j%4 in [0,3] else seatBlue,-314,790+side*40,r-.35,.74,.12+h,.22,10,a+.014,b-.014)
    ring(white,-314,790+side*40,51.48,.61,4.47,.62,72,start,start+pi)
    ring(steel,-314,790+side*40,51.76,.11,5.61,.099,72,start,start+pi)
    for j in range(41):
        a=start+j*pi/40
        cyl(steel,-314+51.8*cos(a),790+side*40+51.8*sin(a),4.91,.052,.73,6)
    box(white,-314+52*side,790,4.46,.61,80,.63)
    box(steel,-314+52*side,790,5.61,.14,80,.1)
    for Y in range(750,831,4):cyl(steel,-314+52*side,Y,4.94,.052,.74,6)
for side in [-1,1]:
    for sy in [-1,1]:
        x=-314+side*51;y=790+sy*57
        cyl(steel,x,y,.08,.32,22,10,.19)
        box(iron,x,y,21.9,5.25,.36,2.22)
        for X in row(6,5,x):
            for z in [22.46,23.52]:box(cream,X,y-.18,z-.39,.71,.19,.74)
for x in [-320,-308]:box(steel,x,697,0,.49,.5,9)
box(iron,-314,697,6,16.8,.67,6.7)
box(blue,-314,696.62,6.29,16.19,.12,6.02)
label('H D U',white,-314,696.39,9.6,2.72)
flush('西北操场 / 环形看台、灯架和计分屏')
# Arched natatorium on the outer face of the western grandstand
sx=-383;sy=790
def archPt(t,y,off=0):
    return (sx+16*t,y,15.8-3.6*t*t+off)
box(brick,sx,sy,.12,29.6,109,11.48)
for k in [-1,1]:
    Y=sy+54.7*k
    box(blue,sx,Y,1.1,27,.42,10.34)
    for j in range(36):
        a=j/18-1;b=a+1/18
        A=archPt(a,Y);B=archPt(b,Y)
        quad(glass,(A[0],Y,11.43),(B[0],Y,11.43),B,A)
        pipe(cream,A,B,.32,n=7)
    for X in row(5,30,sx):
        box(brick,X,Y,.15,.85,1.26,15-3.6*((X-sx)/16)**2)
    for z in [3.9,7.4,11.3]:box(steel,sx,Y,z,29,.65,.16)
    for j in range(2):box(azure,sx,Y,4.1+j*3.5,27,.55,.32)
    box(white,sx+k*15.03,sy,11.45,1.75,110,1.3)
    for j in row(14,105,sy):box(steel,sx+15.44*k,j,0,.38,.34,12.12)
for j in range(42):
    a=j/21-1;b=a+1/21
    quad(white if j%8 else steel,archPt(a,734),archPt(b,734),archPt(b,846),archPt(a,846))
    pipe(steel,archPt(a,734,.05),archPt(a,846,.05),.048,n=5)
    for k in [735,775,805,845]:pipe(steel,archPt(a,k,.13),archPt(b,k,.13),.17,n=6)
box(steel,sx,790,15.72,7,85,.71)
box(azure,sx,790,16.43,6.89,84.79,.11)
for Y in [754,812]:
    for j in range(8):
        box(seatRed,-365+j*1.05,Y,7.4-j*.38,1.26,31,.39)
    for k in [-1,1]:box(cream,-358,Y+16*k,4.56,11,.34,1.27)
box(brick,-363,790,4.31,8.4,35,4.29)
box(blue,-358.69,790,5.1,.44,34.72,2.9)
box(russet,-360,790,8.65,14,38,.83)
label('游泳健身中心',cream,sx,733.65,12.49,1.82)
flush('游泳健身中心 / 拱形金属屋面与西看台')

def courts(Xs,Ys):
    for x in Xs:
        for y in Ys:
            deck(pick([skyb,grass2,track]),x,y,20,35,.07)
            deck(white,x,y,16,.19,.104)
            ring(white,x,y,3.14,.15,.105,n=32)
            for k in [-1,1]:
                deck(white,x+8*k,y,.13,31,.099)
                deck(white,x,y+15.5*k,16,.13,.101)
                deck(track,x,y+12.42*k,5.6,6,.105)
                ring(white,x,y+10*k,2.76,.16,.112,n=32)
                box(iron,x,y+16*k,0,.14,.14,3.47);box(white,x,y+15*k,3,1.8,.15,1.12)
    
courts(range(-353,-219,22),[153,191,229,267,305])
courts([321,342],[468,506,544,582])
for x in [-365,-208]:
    for y in range(138,321,9):box(steel,x,y,0,.135,.135,6.2)
    box(steel,x,229,6.17,.14,181,.13)
deck(grass2,-331,390,66,103,.091)
for k in [-1,1]:
    deck(white,-331+k*29,390,.26,98,.113)
    deck(white,-331,390+k*49,58,.26,.113)
    deck(white,-331,390+37*k,32,.26,.113)
    for i in [-1,1]:deck(white,-331+i*16,390+43*k,.26,12,.113)
deck(white,-331,390,58,.29,.113)
ring(white,-331,390,9,.26,.114)
flush('东西网篮排球场 · 西足球场')
for i in range(36):
    def arc(i):return (-257+37*cos(pi*i/36),9+13*sin(pi*i/36))
    a,h=arc(i);b,g=arc(i+1)
    quad(white,(a,339,h),(b,339,g),(b,447,g),(a,447,h))
    for k in range(9):pipe(steel,(a,339+k*13.5,h+.2),(b,339+k*13.5,g+.2),.138,n=5)
    for y in [339,447]:quad(glass,(a,y,h),(b,y,g),(b,y,0),(a,y,0))
box(blue,-257,393,0,73,105,10)
flush('风雨球场与网排篮球场')
def gym(x,y):
    cyl(blue,x,y,.09,39.9,13.9,96,44.67)
    cyl(tile,x,y,4.77,43.8,.62,96)
    cyl(iron,x,y,13.94,46,1.62,96,49)
    cyl(steel,x,y,15.56,49.07,.68,96,49.1)
    cyl(white,x,y,16.24,49.37,1.23,96,47.92)
    cyl(white,x,y,17.47,47.92,4.2,96,30.7)
    cyl(steel,x,y,21.67,30.74,.27,96,30.37)
    cyl(white,x,y,21.94,30.37,2.29,96,12.91)
    cyl(steel,x,y,24.23,12.92,.35,96,12.7)
    cyl(white,x,y,24.58,12.7,1.06,80,5.11)
    cyl(white,x,y,25.64,5.11,.62,64,4.92)
    for j in range(96):
        a=j*pi/48
        def v(r,h,offset=0):return(x+r*cos(a+offset),y+r*sin(a+offset),h)
        pipe(steel,v(47.88,17.58),v(30.68,21.77),.044,n=5)
        pipe(steel,v(30.3,22.05),v(13,24.28),.045,n=5)
        pipe(steel,v(40,.6),v(44.8,13.98),.101,n=6)
        if j%4==0:pipe(cream,v(40.6,.35),v(45.11,14.44),.57,.45,n=6)
        if j%12 in [1,11]:
            aa=[v(43.17,18.23,k) for k in [-.042,.042]]+[v(46.28,18.02,k) for k in [.038,-.038]]+[v(50.14,26.8)]
            add(aa,[(0,1,4),(2,3,4),(1,2,4),(3,0,4)],white)
        if j%12==6:
            p=[v(38,19.86,-.081),v(38,19.86,.081),v(44.19,18.43,.076),v(44.19,18.43,-.076)]
            for k in range(4):
                quad(azure if k==2 else white,p[k],p[(k+1)%4],v(40.27,23.79))
                pipe(steel,p[k],v(40.27,23.79),.086,n=5)
    ring(tile,x,y,42.7,15.1,.15,n=100)
    for a in [0,pi]:
        ring(concrete,x,y,42,14,.13,4.9,36,a-.41,a+.41)
        ring(park,x,y,43,12,5.08,.22,36,a-.41,a+.41)
        for j in range(13):
            b=a-.38+.76*j/12
            box(glass,x+56*cos(b),y+56*sin(b),.38,.46,2.82,4.23,b)
    stairs(x-40,y-42,13,23,5.1,30)
gym(-322,534)
flush('体育馆 / 环形平台、辐射屋面与成对挑翼')
X=-322;Y=463
box(brick,X,Y,0,108,24,10.16)
box(white,X,Y,8.9,109,25,1.63)
box(steel,X,Y,10.53,109,25,.23)
box(glass,X,Y-12.17,.58,105,.46,7.65)
for x in row(6,79,X):
    box(white,x-6.46,Y-12.65,.08,.78,1.26,9.32)
    box(russet,x,Y-12.63,1.84,12.02,.4,6.55)
    # Relief pictograms of athletes on the south wall
    poseid=round((x-X)/13.167+2.5)
    pipe(cream,(x,Y-12.94,6.48),(x,Y-13.09,6.48),.53,n=10)
    for a,b in [((.16,5.9),(-.45,4.44)),((.18,5.72),(1.71,5.46)),((1.71,5.46),(2.45,6.32)),((.06,5.42),(-1.72,5.8)),((-.45,4.45),(-1.37,3.2)),((-1.37,3.2),(-2.42,3.82)),((-.45,4.45),(.92,3.42)),((.92,3.42),(1.5,2.41))]:
        def joint(u,z):
            if z>4.85 and abs(u)>1:
                z+=[.7,-1.05,.3,-.44,.93,-.18][poseid]*(1 if u>0 else -.7)
            if z<4:
                z+=[.49,-.39,.23,.72,.02,-.28][poseid]*(1 if u>0 else -.49)
                u*=[1.16,.73,.92,1.19,.71,1.21][poseid]
            if poseid in [0,4]:u=-u
            return (x+u,Y-12.98,z)
        pipe(cream,joint(*a),joint(*b),.18,n=6)
    if poseid in [1,4]:pipe(cream,(x+2.76,Y-12.99,2.82),(x+2.76,Y-13.06,2.82),.42,n=9)
for i in range(80):
    x=X-39.5+i
    for k in [-1,1]:
        m=russet if i//10 in [1,3,4,6] else dark
        quad(m,(x-.5,Y,13.91),(x+.5,Y,13.91),(x+.5,Y+11.76*k,10.92),(x-.5,Y+11.76*k,10.92))
        pipe(roof,(x,Y,13.96),(x,Y+11.76*k,10.98),.078,n=5)
for s in [-1,1]:
    for i in range(4):
        box(white,X+s*45,Y-9+5*i,10.78,5,2.22,1)
        box(steel,X+s*46,Y-9+5*i,11.98,13,.28,.31)
    for i in [-1,1]:
        box(steel,X+s*46+i*5.31,Y-2,11.97,.24,19,.37)
        box(brick,X+s*46+i*5.31,Y-12.48,.17,1.24,1.19,9.34)
    for i in range(3):box(brick,X+s*46,Y-12.66,2.79*i+.19,11.8,.78,1.31)
deck(tile,X,Y-17.4,124,8,.13)
flush('体育馆副馆 / 运动剪影与分色坡屋面')
# Student centre: southeast concave front, convex east auditorium, open western colonnade
def civic(t,d):
    a=t/78.
    return 238+(78+d)*sin(a),467+(78+d)*cos(a)
def civicband(m,t0,t1,d0,d1,z,h,n=42):
    shellband(civic,t0,t1,d0,d1,z,h,m,n)
civicband(brick,-49,28,0,24.38,.12,13.95)
civicband(white,-49,28,-.42,24.69,13.96,.48)
civicband(roof,-48.6,27.8,.42,24,14.46,.22)
# Flat north block, barrel skylight
thinwing(240,582,85,28,3)
box(brick,210,561,0,28,19,13.36)
for i in range(34):
    a=-pi/2+i*pi/34;b=a+pi/34
    quad(azure,(201,577+12*sin(a),14+2.98*cos(a)),(244,577+12*sin(a),14+2.98*cos(a)),(244,577+12*sin(b),14+2.98*cos(b)),(201,577+12*sin(b),14+2.98*cos(b)))
    for x in row(10,43,222.5):pipe(white,(x,577+12*sin(a),14+3*cos(a)),(x,577+12*sin(b),14+3*cos(b)),.066)
# Wraparound windows and steps beneath the rotunda
cyl(brick,267,569,.21,29.2,13.61,96)
cyl(white,267,569,13.82,29.57,.66,96)
cyl(roof,267,569,14.48,29.22,.31,96)
cyl(white,267,569,14.81,23.8,3.59,96)
cyl(azure,267,569,18.41,22.83,.19,96)
ring(white,267,569,22.24,1.58,18.6,.39,96)
box(brick,267,577,18.6,31,8,2.41)
box(white,267,577,21.01,31.42,8.26,.31)
for j in range(3):
    z=4.03*j+.51
    ring(blue,267,569,29.02,.43,z,3.13,54,-1.55,.96)
    ring(white,267,569,29.39,.47,z+3.17,.72,54,-1.55,.96)
    ring(white,267,569,29.38,.14,z+2.24,.14,54,-1.55,.96)
for i in range(39):
    t=-1.55+i*.066
    box(cream,267+29.55*cos(t),569+29.55*sin(t),.55,.56,.21,12.43,t)
for x in row(6,20,269):
    box(steel,x,543,14.67,2.7,2.1,1.53)
    box(iron,x,541.93,15,.97,.08,.84)
# Make the front trace the same smooth arc from the plaza to the western entrance
civicband(brick,-49,28,-1.39,.81,.2,13.27)
for j in range(3):
    z=.49+j*4.14
    civicband(blue if j else glass,-37,1,-1.72,-1.32,z,3.43,30)
    civicband(white,-37,1.5,-1.95,-1.16,z+3.29,.78)
    civicband(steel,-37,1.5,-1.87,-1.49,z+2.44,.12)
    for u in row(24,38,-18):civicband(white,u-.098,u+.098,-2.02,-1.55,z,3.39,1)
for u in row(7,40,-18):civicband(white,u-.5,u+.5,-2.54,-1.29,0,12.61,2)
civicband(white,-49,28,-1.82,.72,13.55,.43)
civicband(brick,-42,-38,-3,5,0,16.61,5)
# Covered walkway curves out to the west across the entrance drive
for d,z,h,m in [(-1.72,4.98,.74,cream),(-1.62,5.72,.63,brick)]:
    civicband(m,-79,-46,d,d+5,z,h,32)
for t in range(-76,-45,6):
    x,y=civic(t,.29);cyl(cream,x,y,.1,.47,4.9,10)
for t in [-30,-23,-16,-9]:
    x,y=civic(t,-2.02)
    box(iron,x,y,.15,4.87,.38,3.17,-t/78)
    box(blue,x,y,.44,4.67,.6,2.61,-t/78)
for t,ch in zip([4,6.7,9.4,12.1,14.8,17.5],'学生活动中心'):
    label(ch,cream,*civic(t,-1.69),8.37,2.63,-t/78,'STKAITI.TTF',.08)
for k in range(6):civicband(tile,-38,2,-7.16+k*.8,-5.87+k*.8,.07,.092*k+.07)
disk(tile,234,508,52,27,.114)
for r in [26,32,38]:ring(paving,234,508,r,.55,.139,0,96,0,2*pi,r*.48)
for i in range(3):civicband(tile,-44,35,-26+i*7,-19+i*7,.06,.063)
for i in range(6):box(roof,256+3.11*i,594,13,2.68,2,1.14)
flush('学生活动中心 / 内弧广场、东圆厅与西侧入口')

area('08A   /   弗雷德广场 · 校外街区')
deck(walk,363,795,195,306,.006)
deck(road,264,794,8,300,.048)
deck(tile,362,709,181,137,.05)
# Three trading levels, open circular plaza, entrance cut towards the southeast.
X=360;Y=734
for i in range(104):
    a=radians(-33+i*3.10);b=a+radians(3.10)
    def shell(r,z,h,m,w):
        def at(u,d,Z):return(X+d*cos(u),Y+d*sin(u),Z)
        add([at(u,d,H) for H in [z,z+h] for d,u in [(r,a),(r+w,a),(r+w,b),(r,b)]],boxfaces,m)
    for j in range(3):
        shell(27,j*5.3+.15,4.9,pick([glass,blue,glass]),36)
        shell(26.2,j*5.3+4.36,1.13,white,38)
        if i%2==0:shell(61.9,j*5.3+3.14,1.04,pick([navy,ink,steel,plum,cyan,skyb]),1.38)
        pipe(steel,(X+63*cos(a),Y+63*sin(a),5.3*j),(X+63*cos(a),Y+63*sin(a),5.3*j+4.8),.14,n=5)
    shell(27,16.15,.28,lawn,35.88)
    if i%18<10:shell(53,16.45,.2,azure,8.3)
    shell(26.55,16.31,.71,white,.42);shell(62.4,16.33,.76,white,.6)
disk(paving,X,Y,25,25,.18)
ring(white,X,Y,14,.94,.22)
for i in range(4):
    t=i*pi*.5
    for j in range(4):
        a=t+.22+j*.29
        box(white,X+42*cos(a),Y+42*sin(a),16.31,3.4,1.84,.3,a)
        box(azure,X+42*cos(a),Y+42*sin(a),16.61,3.14,1.64,.1,a)
for i in range(15):
    a=2*pi*i/15
    cyl(cream,X+19*cos(a),Y+19*sin(a),.15,.89,1.01)
    blob(hedge,X+19*cos(a),Y+19*sin(a),1.6,1.61,1.61,1.41)
for i in range(4):
    ring(verge,X,Y,68+i*5,3,.11,n=64,start=pi*1.01,end=1.68*pi)
label('弗 雷 德 广 场',white,353,669.7,13.17,3.53)
flush('弗雷德广场 / 环形商业裙房与露天中庭')
def highrise(x,y,w,d,f,glassTower=False):
    h=f*3.4
    box(blue if glassTower else steel,x,y,0,w,d,h)
    for j in range(f):
        z=j*3.4
        box(azure if glassTower else glass,x,y,z+.65,w+.17,d+.13,2.28)
        box(steel if glassTower else white,x,y,z+.22,w+1,d+.95,.34)
        if not glassTower:
            for X in row(4,w,x):box(white,X,y-d/2,z+.32,4.3,1.84,.74)
    for t in row(9,w,x):box(steel if glassTower else white,t,y,0,.3 if glassTower else .92,d+1.37,h+.47)
    box(white,x,y,h,w+.67,d+.67,.68)
    box(roof,x,y,h+.69,w-1.71,d-1.71,.21)
    for t in row(3,w-6,x):box(white,t,y,h+.82,6,d-3,R(2.3,5.2))
highrise(304,716,31,26,25,True)
flush('弗雷德广场 / 西侧玻璃塔楼')
for x,y,f in [(321,826,14),(406,813,15),(318,887,20),(407,891,19)]:
    highrise(x,y,62,22,f)
    for i in [-1,1]:
        box(white,x+i*20,y-11,0,4,4,f*3.4+3)
    flush('弗雷德广场 / 北侧住宅楼')
area('08B   /   道路与城市天际线')
Mcity=[M('背景建筑 '+str(i),c,9) for i,c in enumerate(['9aa9ac','b8bab5','8999a3','c3b8af','708c9f','9da7ac','ddc9b2'])]
deck(moss,0,280,11000,11000,-.36)
for x in (-451,476):
    deck(road,x,459,22,1011,.025)
    for i in range(-3,96):deck(white,x,i*10,.16,5,.042)
for y in (-40,959):
    deck(road,13,y,951,22,.018)
    for i in range(-44,48):deck(white,i*10,y,5,.14,.044)
deck(walk,-17,527,408,8,.101)
strip(walk,180,527,206,512,6,.1)
deck(walk,-210,609,411,8,.07)
deck(walk,-333,686,153,8,.066)
deck(walk,-404,779,6,264,.07)
deck(walk,-257,788,6,290,.064)
deck(tile,-382,725,36,18,.081)
deck(walk,-323,890,154,6,.064)
deck(tile,-314,699,39,19,.069)
deck(tile,-382,856,36,18,.082)
deck(walk,-322,640,7,105,.063)
deck(walk,-259,554,7,111,.065)
deck(walk,-399,553,6,123,.064)
deck(walk,-321,495,160,38,.057)
for k in [1,-1]:
    ring(walk,-314,790+40*k,52.4,4.9,.061,0,72,0 if k==1 else pi,pi if k==1 else 2*pi)
for y in [674,694,876,898]:
    for x in range(-386,-269,18):lamppost(x,y)
strip(walk,-257,730,-190,730,5,.061)
strip(walk,-258,648,-191,648,6,.063)
strip(walk,-379,721,-324,684,5,.062)
strip(walk,-263,477,-214,477,6,.052)
deck(walk,-258,118,279,8,.05)
deck(walk,-127,384,181,8,.084)
deck(walk,106,224,124,7,.087)
strip(walk,-198,331,-362,331,6,.108)
strip(walk,-198,295,-198,331,6,.109)
strip(walk,192,418,440,418,6,.072)
for k in [1]:
    for i in range(25):box(steel,264,651+i*12,.11,.33,.33,2.24)
    box(white,260,788,.19,.28,284,.64)
flush('外环街道与校园支路')
for ix in range(-11,12):
    for iy in range(-10,13):
        x=13+ix*126;y=460+iy*147
        if abs(ix)<=3 and abs(iy)<=3:continue
        if abs(iy)<=3 and abs(ix)>=4:x+=math.copysign(53,ix)
        deck(walk,x,y,111,126,-.19)
        deck(road,x,y-69,126,11,-.25)
        deck(road,x-60,y,11,130,-.24)
        for i in [-1,1]:
            for j in [-1,1]:
                X=x+i*28+R(-6,6);Y=y+j*29+R(-6,6)
                w=R(23,44);d=R(16,35);h=R(16,87) if iy>=4 or abs(ix)>4 else R(12,39)
                if abs(ix)<=3 and iy==-4:h*=.37
                if abs(ix)<=3 and iy==4:h*=.51
                box(pick(Mcity),X,Y,-1,w,d,h)
                box(roof,X,Y,h-1,w+.6,d+.6,.57)
                box(pick(Mcity),X,Y,h-.54,w*.53,d*.45,2.07)
                for z in range(2,int(h-2),6):
                    box(pick([blue,glass,azure]),X,Y,z,w+.13,d+.14,2.16)
                for t in row(5,w,X):box(steel,t,Y,0,.73,d+.32,h-.6)
    flush('远景  /  %02d'%(ix+11))
area('09   /   林荫大道  ·  常绿乔木')
trees=[]
for i in range(12):
    palette=leaves[i%6];u=R(.77,1.09)
    cyl(bark,0,0,0,.028,.47,7,.018)
    for j in range(10):
        a=j*2.4;z=.55+.031*j;r=.266-.011*j
        x=u*r*cos(a);y=u*r*sin(a)
        pipe(bark,(0,0,.28+j*.022),(x,y,z),.014,.005,5)
        blob(pick(palette[:2] if j<3 else palette),x,y,z,r*.49+.115,r*.46+.132,.247,8,5,.18)
        for v in range(5):
            blob(pick(palette),x+R(-.189,.189),y+R(-.189,.189),z+R(-.08,.19),.128,.133,.146,6,4,.23)
    blob(palette[2],.02,.02,.912,.19,.18,.173,7,5,.17)
    ob=flush('樟 · %02d'%i,(0,0,0));trees.append(ob.data);bpy.data.objects.remove(ob,do_unlink=True)
def tree(x,y,h=None):
    if -404<x<-255 and 689<y<887:return
    if -364<x<-297 and 341<y<442:return
    if -379<x<-265 and 443<y<597:return
    if -256<x<-189 and 644<y<725:return
    if 645<=y<=649 and abs(x)<163:return
    if 174<x<261 and 805<y<841:return
    if 185<x<300 and 488<y<603:return
    if 310<x<440 and 116<y<205:return
    if 439<x<446 and 161<y<238:return
    if 326<x<435 and 91<y<174 and abs(y-(103+.756*(x-353)))<7:return
    if -32<=y<=0 and 21<x<44:x+=24
    if h is None:h=R(7.5,12.8)
    t=pick([0,1,2,3,5,6,7,8,11,4,1,2,6,0,3,11,1,5,5,7,10 if rng.random()<.4 else 9])
    obj=bpy.data.objects.new('乔木',trees[t]);col.objects.link(obj)
    s=h*R(.79,1.06)
    obj.location=(x,y,.05);obj.scale=(s,s,h);obj.rotation_euler[2]=R(-pi,pi)
def grove(x,y,w,d,n,low=7,high=14):
    for _ in range(n):tree(x+R(-w,w)*.5,y+R(-d,d)*.5,R(low,high))
def alley(x1,y1,x2,y2,gap=8,lo=7,hi=11):
    for u in row(max(1,int(math.hypot(x1-x2,y1-y2)/gap)),1,.5):
        tree(x1+(x2-x1)*u,y1+(y2-y1)*u,R(lo,hi))
for k in [-1,1]:
    alley(35*k,110,35*k,280,8.5,8,12)
    alley(43*k,116,43*k,332,9,8,14)
    alley(44*k,350,44*k,515,8,9,14)
    alley(163*k,137,163*k,402,8.3)
    alley(180*k,155,180*k,402,7.5)
    alley(43*k,62,152*k,146,6)
    alley(28*k,-25,44*k,-9,5)
    alley(17*k,340,17*k,518,8,9,14)
    alley(33*k,340,33*k,529,7,11,15)
    alley(10*k,652,10*k,945,9,7,10)
    alley(105*k,649,105*k,937,11)
    alley(198*k,646,198*k,942,9)
    alley(15*k,110,79*k,117,7,9,13)
    grove(96*k,111,79,19,33)
    grove(65*k,107,34,17,21,8,14)
    grove(33*k,394,14,93,23,7,13)
    grove(62*k,536,41,10,18,6,11)
    grove(35*k,114,24,15,14,7,11)
    for y in [703,757,826,889,941]:
        alley(12*k,y,185*k,y,8.8)
    for y in (610,643):
        alley(8*k,y,435*k,y,8,6,11)
    grove(53*k,25,9,36,14,6,11)
    alley(23*k,655,97*k,655,10,5,8)
    alley(14*k,711,14*k,918,10)
alley(-220,145,-223,605,9)
alley(45,339,162,339,6)
alley(48,432,128,432,7,6,9)
alley(165,435,165,612,7)
alley(-207,540,-74,536,7)
alley(178,411,443,411,7)
alley(180,263,443,263,7)
alley(184,342,434,342,7)
alley(184,311,434,311,7)
alley(295,410,295,606,8)
alley(447,165,447,609,7)
alley(231,22,334,7,5.4)
alley(268,28,343,71,5,6,10)
alley(338,18,376,72,5,6,11)
alley(350,12,383,66,5,5,9)
alley(387,91,443,146,5,7,12)
alley(404,84,457,137,5.2,6,10)
alley(425,4,461,33,5,6,11)
alley(447,70,451,118,6,7,13)
alley(428,75,441,95,5,4,9)
alley(226,11,226,58,6,7,13)
alley(271,663,294,682,6,5,9)
alley(397,661,452,660,7,4,9)
alley(441,691,440,770,8,5,11)
alley(-427,612,-428,936,8)
alley(-370,476,-246,476,9)
alley(-379,457,-363,315,7)
alley(-226,455,-279,455,8)
alley(-360,124,-230,124,8)
alley(-50,255,-163,249,8)
alley(-211,587,-219,327,10)
alley(-173,428,-72,428,8,6,10)
alley(-184,474,-73,474,8,6,10)
alley(85,555,162,555,7,7,11)
alley(187,483,187,609,6,7,12)
alley(197,483,284,476,9,6,11)
alley(302,436,302,604,8.7)
alley(-251,650,-252,928,8,6,9)
alley(-407,654,-409,888,7,8,13)
alley(-391,662,-262,661,8,6,10)
alley(-389,607,-232,607,8,7,12)
alley(-258,479,-258,603,7)
alley(-389,488,-389,583,7)
for x in [-374,-359,-345,-318,-305]:
    tree(x,442.5,R(5.2,7.15))
alley(362,96,428,149,6,5,9)
alley(447,169,447,212,6,6,11)
alley(-322,597,-390,597,7)
grove(-386,54,56,98,74)
grove(-389,863,33,118,69)
grove(-326,907,106,52,74)
grove(338,28,31,21,24,5,8)
grove(302,23,31,11,20,6,9)
grove(287,766,27,50,24,5,8)
grove(354,808,11,30,9,4,6)
alley(-425,0,-425,943,8,10,15)
alley(-420,941,255,941,7)
alley(-422,-7,-26,-7,7)
alley(49,-8,329,10,7)
alley(262,648,262,940,7)
for x,y,w,d,n in [(-276,48,167,119,281),(-144,78,94,23,43),(-67,40,21,48,28),(124,36,13,48,27),(84,2,72,11,25),(52,39,8,39,18),(-105,268,93,27,41),(-110,382,102,21,32),(102,316,92,19,41),(-388,356,42,480,182),(-407,762,49,267,80),(-291,690,47,30,19),(-245,511,28,59,21),(240,450,100,49,53),(207,544,39,32,21),(279,790,16,244,32),(365,857,157,15,31),(359,929,169,16,38),(-51,31,13,55,31)]:
    grove(x,y,w,d,n)
# Dense woodland on Yifeng Slope. Keep its winding paths, river and built footprints open.
paths=[((165,240),(232,207)),((232,207),(248,121)),((248,121),(187,65)),((187,65),(117,103)),((117,103),(166,184)),((169,151),(242,114)),((248,121),(335,203)),((335,203),(439,213)),((262,241),(335,203))]
def away(x,y):
    for (a,b),(c,d) in paths:
        u=max(0,min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
        if (x-a-u*(c-a))**2+(y-b-u*(d-b))**2<10:return False
    return True
for i in range(1630):
    X=R(128,438);Y=R(19,261)
    if X<180 and Y>=109:continue
    if X>230 and Y<.94*(X-230)+39:continue
    if X>398 and Y<205:continue
    if 231<X<315 and Y<96:continue
    if away(X,Y):tree(X,Y,R(7,15))
for x in range(-7,8):
    for y in range(-5,7):
        if max(abs(x),abs(y))<=3:continue
        X=x*126+13;Y=y*147+460
        if abs(y)<=3 and abs(x)>=4:X+=math.copysign(53,x)
        grove(X,Y-53,108,10,7,8,17)

area('10   /   路人 · 车辆与单车')
paints=[cream,navy,white,steel,dark,white,black,white,blue,red,steel]
def car(x,y,a=0):
    mat=pick(paints)
    box(mat,x,y,.34,1.85,4.41,.86,a)
    box(glass,x,y,1.12,1.75,2.73,.57,a)
    box(mat,x,y,1.69,1.68,2.42,.12,a)
    for u in [-1,1]:
        for v in [-1,1]:
            X=x+u*.91*cos(a)-v*1.42*sin(a);Y=y+u*.91*sin(a)+v*1.42*cos(a)
            pipe(black,(X-.12*cos(a),Y-.12*sin(a),.47),(X+.12*cos(a),Y+.12*sin(a),.47),.36,n=9)
            X=x+u*.64*cos(a)-v*2.21*sin(a);Y=y+u*.64*sin(a)+v*2.21*cos(a)
            box(red if v>0 else cream,X,Y,.83,.49,.12,.18,a)
for k in [-1,1]:
    for i in row(13,39,34):
        if rng.random()<.78:car(36.7*k,i,k*1.41)
for t in [8,15,23,32,39]:
    q=t/205;a=radians(41)
    X=180*sin(q);Y=180*cos(q)-205
    car(374+X*cos(a)-Y*sin(a),168+X*sin(a)+Y*cos(a),a-q-pi/2)
flush('南门与国际交流中心停车区')
for x,y in [(-47,308),(-47,340),(37,164),(37,202),(70,651),(-74,651),(124,649)]:
    for j in range(21):
        m=pick([sea,cyan,sea,sea,steel,gold])
        X=x;Y=y+.61*j
        if y>450:X=x+.69*j;Y=y
        for k in (-1,1):
            pipe(iron,(X+.53*k,Y,.41),(X+.53*k,Y+.056,.41),.33,n=10)
            pipe(steel,(X+.53*k,Y-.01,.41),(X+.53*k,Y+.07,.41),.271,n=10)
            pipe(m,(X+.51*k,Y,.41),(X+.29*k,Y,1.16),.048,n=5)
        box(m,X,Y,.67,.99,.11,.14)
        box(iron,X+.29,Y,1.18,.066,.45,.049)
flush('课间 · 行人与共享单车')

# Continuous animation, one root trajectory per agent. Body parts share looping actions.
area('10B   /   校园生活 · 步行')
duration=88
fps=60
last=duration*fps
poses={}
def linearize(o,cycle=False):
    act=o.animation_data.action
    for fc in act.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        if cycle:fc.modifiers.new('CYCLES')
def template(name):
    ob=flush(name,(0,0,0));data=ob.data
    bpy.data.objects.remove(ob,do_unlink=True)
    return data
def part(name,data,parent):
    ob=bpy.data.objects.new(name,data);col.objects.link(ob)
    if parent:ob.parent=parent
    if not data:ob.empty_display_size=.31
    return ob
# Coordinates and yaw are interpolated at constant distance along straight runs.
def route(name,points,speed,offset,scale,height,turn):
    o=part(name,None,None);o['speed']=speed
    o.empty_display_type='PLAIN_AXES'
    o.scale=(scale,scale,scale)
    cycle=points[-1][0];starts=-offset
    t=0
    while starts<=speed*duration:
        for d,x,y,a in points[:-1]:
            time=(starts+d)/speed
            f=1+time*fps
            o.location=(x,y,height);o.rotation_euler=(0,0,a+turn*t)
            o.keyframe_insert('location',frame=f)
            o.keyframe_insert('rotation_euler',index=2,frame=f)
        starts+=cycle;t+=1
    d,x,y,a=points[0]
    f=1+starts*fps/speed
    o.location=(x,y,height);o.rotation_euler=(0,0,a+turn*t)
    o.keyframe_insert('location',frame=f)
    o.keyframe_insert('rotation_euler',index=2,frame=f)
    linearize(o)
    return o
def circuit(x1,y1,x2,y2,r,flip=False):
    # A path with rounded corners, starting on the right side, looking north
    ps=[];length=0
    for j,(x,y,gap) in enumerate([(x2-r,y2-r,y2-y1-2*r),(x1+r,y2-r,x2-x1-2*r),(x1+r,y1+r,y2-y1-2*r),(x2-r,y1+r,x2-x1-2*r)]):
        a=j*pi*.5
        if gap>1.e-5:
            ps.append((length,x+r*cos(a)+gap*sin(a),y+r*sin(a)-gap*cos(a),a))
            length+=gap
        for i in range(12):
            b=a+i*pi/24
            ps.append((length,x+r*cos(b),y+r*sin(b),b))
            length+=r*pi/24
    ps.append((length,ps[0][1],ps[0][2],2*pi))
    if flip:ps=[(length-d,x,y,a-pi) for d,x,y,a in reversed(ps)]
    return ps
def anchormesh():
    pipe(dark,(0,0,.01),(0,0,-.445),.096,.069,7)
    thigh=template('裤装 · 大腿')
    pipe(dark,(0,0,.018),(0,0,-.457),.074,.055,7)
    shin=template('裤装 · 小腿')
    box(white,0,.057,-.051,.124,.262,.078)
    box(iron,0,.035,-.005,.119,.21,.067)
    shoe=template('运动鞋')
    pipe(pink,(0,0,-.16),(0,.012,-.328),.052,.047,7)
    pipe(pink,(0,.012,-.328),(0,.113,-.565),.051,.037,7)
    blob(pink,0,.117,-.578,.049,.055,.077,6,4)
    arm=template('前臂')
    return [thigh,shin,shoe,arm]
pieces=anchormesh()
bodies=[]
for i,m in enumerate([cream,navy,white,sea,blue,red,iron,plum,cyan,yellow,white,cream]):
    pipe(m,(0,0,-.013),(0,.025,.489),.162,.216,9)
    for s in [-1,1]:pipe(m,(s*.193,.02,.45),(s*.218,.02,.258),.085,.074,7)
    cyl(pink,0,.033,.473,.075,.104,7)
    blob(pink,0,.048,.663,.116,.116,.149,8,5,.015)
    blob(pick([ink,iron,black,black]),0,.021,.74,.129,.129,.1,9,5)
    if i%3:
        box(pick([russet,blue,iron,black]),0,-.201,.094,.298,.153,.365)
        for s in [-1,1]:pipe(iron,(.096*s,-.176,.412),(.112*s,.135,.467),.028,n=6)
    bodies.append(template('学生 · %02d'%i))
def gait(parent,skin,phase,period):
    for seg in range(9):
        side=1 if seg%2 else -1;kind=(seg-1)//2
        ob=part('身体' if seg==0 else ['大腿','小腿','鞋','摆臂'][kind],bodies[skin] if not seg else pieces[kind],parent)
        key=(phase,period,seg)
        if key in poses:
            ob.animation_data_create()
            ob.animation_data.action=poses[key]
            ob.animation_data.action_slot=poses[key].slots[0]
            continue
        for i in range(33):
            a=2*pi*(i/32+phase/8)
            t=(a+(0 if side==1 else pi))%(2*pi)
            hip=.886-.027*cos(2*a)
            if t<pi:dy=.34-.68*t/pi;lift=0.
            else:
                u=t/pi-1;dy=.34*(2*u*u*(3-2*u)-1);lift=.146*sin(pi*u)**2
            ankle=.098+lift;dz=hip-ankle
            q=atan2(dy,dz);knee=math.acos(min(1,math.hypot(dz,dy)/.89))
            upper=q+knee;lower=q-knee
            if not seg:ob.location=(0,0,hip);tilt=-.034
            elif kind==0:ob.location=(side*.095,0,hip);tilt=upper
            elif kind==1:ob.location=(side*.095,.445*sin(upper),hip-.445*cos(upper));tilt=lower
            elif kind==2:ob.location=(side*.095,dy,ankle);tilt=-lift*1.6
            else:ob.location=(side*.215,.032,hip+.441);tilt=-.46*cos(t)-.12
            ob.rotation_euler.x=tilt
            f=1+period*i/32
            ob.keyframe_insert('location',frame=f)
            ob.keyframe_insert('rotation_euler',index=0,frame=f)
        linearize(ob,True)
        poses[key]=ob.animation_data.action
people=0
def promenade(x1,y1,x2,y2,n,h=.15):
    global people
    r=min(x2-x1,y2-y1)*.5
    routepoints=circuit(x1,y1,x2,y2,r)
    # Equal speeds within each lane avoid overtaking. Stagger step phase and clothing.
    p=pick([58,62,65]);scale=R(.965,1.094)
    for i in range(n):
        u=(i+R(.16,.84))/n
        o=route('行人 · %03d'%people,routepoints,1.36*scale*60/p,u*routepoints[-1][0],scale,h,2*pi)
        gait(o,pick(range(12)),people%5,p)
        people+=1
for s in [-1,1]:
    x=30.5*s
    promenade(x-1.34,132,x+1.34,265,17,.14)
    x=3.47*s
    promenade(x-1.34,350,x+1.34,523,17,.165)
    x=6.07*s
    promenade(x-1.47,657,x+1.47,782,15,.116)
    x=87*s
    promenade(x-76,645.4,x+76,647.7,19,.103)
    x=17*s
    promenade(x-12,54,x+12,59,7,.091)
    x=18*s
    promenade(x-3.16,299,x+3.16,317,5,.131)
promenade(211,504,259,510,8,.15)
promenade(-198,655,-194,704,6,.156)
promenade(-341,444,-297,448,6,.152)
area('10C   /   流动车辆')
cars=[]
pipe(black,(-1.01,0,0),(-.82,0,0),.366,n=16)
pipe(black,(.82,0,0),(1.01,0,0),.366,n=16)
for s in [-1,1]:
    pipe(steel,(s*1.01,0,0),(s*1.021,0,0),.231,n=16)
    for i in range(6):
        t=i*pi/3
        pipe(iron,(s*1.029,0,0),(s*1.029,.193*sin(t),.193*cos(t)),.025,n=5)
wheel=template('旋转轮组')
for m in [white,cream,blue,navy,dark,steel,red,black]:
    box(m,0,0,.29,1.85,4.52,.72)
    box(m,0,.03,.95,1.79,4.26,.137)
    pts=[(-.88,-1.52),(.88,-1.52),(.88,1.43),(-.88,1.43)]
    add([(x,y,1.08) for x,y in pts]+[(x*.89,y*.67-.18,1.65) for x,y in pts],boxfaces,glass)
    box(m,0,-.22,1.65,1.62,2.12,.092)
    for s in [-1,1]:
        pipe(m,(s*.885,0,1.08),(s*.78,-.08,1.66),.049,n=5)
        box(white,s*.589,2.272,.72,.55,.058,.147)
        box(red,s*.648,-2.28,.69,.45,.056,.194)
        box(m,s*.964,.86,1.15,.23,.23,.12)
    box(iron,0,2.27,.397,.91,.038,.199)
    cars.append(template('小汽车 · '+m.name))
def traffic(x1,y1,x2,y2,n,v,reverse):
    ps=circuit(x1,y1,x2,y2,14 if reverse else 20,reverse)
    for i in range(n):
        phase=(i+R(.11,.83))/n
        o=route('行车 · %02d'%i,ps,v,phase*ps[-1][0],1,.089,(-1 if reverse else 1)*2*pi)
        part('车身',pick(cars),o)
        for y in [-1.43,1.43]:
            ob=part('车轮',wheel,o);ob.location=(0,y,.366)
            for time in [0,duration]:
                ob.rotation_euler.x=-v*time/.366
                ob.keyframe_insert('rotation_euler',index=0,frame=time*fps+1)
            linearize(ob)
# Perimeter traffic and both directions on Xuelin Street
# Opposing directions on an outer ring and two inner blocks. The interior routes only turn right.
traffic(-454,-43,479,963,74,8.2,False)
traffic(-448,-37,473,625.4,60,8.65,True)
traffic(-448,630.6,473,956,47,7.95,True)
print('Walkers:',people,'vehicles:',181)

area('11   /   航拍机位  ·  日光')
S.render.engine='BLENDER_EEVEE'
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
fps=60;S.render.fps=fps
S.render.fps_base=1.0
S.eevee.taa_render_samples=16
S.eevee.use_fast_gi=True
S.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
S.eevee.fast_gi_distance=5
S.render.image_settings.file_format='PNG';S.render.filepath='//frames/HDU_'
S.view_settings.view_transform='Khronos PBR Neutral'
S.world=bpy.data.worlds.new('晨光');S.world.use_nodes=True
N=S.world.node_tree;bg=N.nodes.get('Background')
def node(k,x,y):
    n=N.nodes.new(k);n.location=(x,y);return n
geo=node('ShaderNodeTexCoord',-960,250);sep=node('ShaderNodeSeparateXYZ',-750,250)
ramp=node('ShaderNodeValToRGB',-465,260)
N.links.new(geo.outputs['Normal'],sep.inputs[0])
mult=node('ShaderNodeMath',-622,0);mult.operation='MULTIPLY';mult.inputs[1].default_value=-2.4
N.links.new(sep.outputs[2],mult.inputs[0]);N.links.new(mult.outputs[0],ramp.inputs[0])
ramp.color_ramp.elements[0].color=(.84,.9,1,1);ramp.color_ramp.elements[1].color=(.22,.55,.94,1)
N.links.new(ramp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.86
sun=bpy.data.lights.new('日光','SUN');sun.energy=3.65;sun.angle=.045;sun.color=(1,.86,.68)
ob=bpy.data.objects.new('晨光 · 东南',sun);col.objects.link(ob);ob.location=(300,-300,500)
ob.rotation_euler=Vector((.68,-.73,.9)).to_track_quat('Z','Y').to_euler()
cam=bpy.data.cameras.new('航拍 / 变焦');cam.clip_start=.35;cam.clip_end=5200
C=bpy.data.objects.new('横屏 · 16×9',cam);col.objects.link(C);S.camera=C
# seconds, east, north, height, clockwise yaw, downward pitch, focal length
exec(compile(open(path('blender/route.py'),encoding='utf8').read(),'route.py','exec'))
# Additional inspection cameras stored separately from the moving shot
views=[('正北俯视',12,461,1550,0,90,28.6),('东区西北望',594,-121,276,-33,28,28),('七教南立面',221,309,87,-37,26,31),('弗雷德广场与东操场',632,321,263,-36,31,27),('东南门',490,-69,93,-38,20,29),('四教天井',-39,194,157,-28,43,29),('六教与七教',32,220,235,-5,41,26)]
views += [('三省问天',7,267,12,-10,0,28),('游泳健身中心',-218,633,87,-34,24,29),('体育馆副馆',-322,345,63,0,20,29),('第一餐厅',-178,647,50,-42,40,22),('三十号公寓',141,695,54,29,10,30),('学生活动中心',305,425,49,-29,15,29),('国际交流中心',485,27,60,-38,14,32)]
views += [('南门校名塔',13,-82,24,12,1,36),('南门校名塔正面',41,-66,23,0,0,28)]
for name,x,y,z,a,d,l in views:
    data=bpy.data.cameras.new(name);data.clip_end=6000;data.lens=l
    o=bpy.data.objects.new(name,data);col.objects.link(o)
    o.location=(x,y,z);o.rotation_euler=(radians(90-d),0,-radians(a))
area('12   /   地标定位 · 29 处')
# Empty controls mirror the final projected overlay; the type is composited after 3D rendering.
spec=bpy.data.texts.new('地标与时间 · landmarks.txt')
spec.write(open(path('flight/landmarks.txt'),encoding='utf8').read())
for line in spec.as_string().splitlines():
    if not line or line.startswith('#'):continue
    columns=line.split(maxsplit=9)
    begin,finish,x,y,z,wx,wy,px,py=map(float,columns[:9])
    title,sub,tag=columns[-1].split('|')
    ob=bpy.data.objects.new('定位 · '+title,None)
    col.objects.link(ob)
    ob.empty_display_type='CIRCLE';ob.empty_display_size=1.91
    ob.location=(x,y,z)
    ob['开始秒']=begin;ob['结束秒']=finish
    ob['主标']=title;ob['副标']=sub;ob['英文']=tag
    ob['横屏位置']=[wx,wy];ob['竖屏位置']=[px,py]
for item in bpy.data.screens:
    for a in item.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active;sp.clip_end=5500;sp.clip_start=.4
            sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
            sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
# Static architecture and planting in the Blender preview rise by zone.
# For the film, the mesh shader further quantizes the advancing edge by masonry course.
treeactions={}
for ob in list(S.objects):
    if ob.type!='MESH' or ob.parent:continue
    x,y,z=ob.location
    if ob.name.startswith('科技馆') and not ob.name.startswith('科技馆－'): x,y=292,85
    if ob.name.startswith('远景'):x,y=0,810
    start=.45+1.86*max(.0,min(1,(y+60)/1010))+min(.59,abs(x)*.0012)
    if ob.name.startswith('乔木'):
        binid=round((start+.62)*8)
        if binid in treeactions:
            ob.animation_data_create();ob.animation_data.action=treeactions[binid]
            ob.animation_data.action_slot=treeactions[binid].slots[0]
            continue
        for t,Z in [(binid/8,-18),(binid/8+1.53,.05)]:
            ob.location.z=Z;ob.keyframe_insert('location',index=2,frame=1+int(fps*t))
        treeactions[binid]=ob.animation_data.action
    else:
        h=ob.scale.z
        for t,m in [(start,.006),(start+2.1,1.)]:
            ob.location.z=z*m
            ob.scale.z=h*m
            ob.keyframe_insert('location',index=2,frame=1+int(t*fps))
            ob.keyframe_insert('scale',index=2,frame=1+int(t*fps))
    if ob.name.startswith(('校名塔砖层','南大门塔冠','南大门校名塔','校名塔  /','南大门   /')):
        mst=4.5+(max(z-.6,0.)/25. if ob.name.startswith(('校名塔砖层','南大门塔冠')) else .02)
        span=.19 if ob.name.startswith(('校名塔砖层','南大门塔冠')) else (1.91 if '塔' in ob.name else 1.18)
        for f,v in [(269,1.),(271,.002),(int(mst*60)+1,.002),(round((mst+span)*60)+1,1.)]:
            ob.location.z=z*v;ob.scale.z=h*v
            ob.keyframe_insert('location',index=2,frame=f);ob.keyframe_insert('scale',index=2,frame=f)
# Open on the completed campus rather than on the first construction frame.
S.frame_set(1701)
for font in fonts.values():bpy.data.fonts.remove(font)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=path('output/HDU_Xiasha.blend'),compress=True)
S.frame_set(421)
exec(compile(open(path('blender/export.py'),encoding='utf8').read(),'export.py','exec'))





cs=curves(CP)+curves(CP.data)
with open(path('work/portrait.bin'),'wb') as out:
    for frame in range(1,S.frame_end+1):
        x,y,z,p,r,t,l=[f.evaluate(frame) for f in cs]
        out.write(struct.pack('<6f',x,y,z,-t,pi/2-p,l))



