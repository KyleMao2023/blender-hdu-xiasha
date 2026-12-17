import bpy,os,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path=lambda f:os.path.join(root,f)
assert S.frame_end==5280 and S.render.fps==60
assert not [x for x in bpy.utils.blend_paths() if not os.path.exists(x)]
assert sum(o.name.startswith('行人 ·') for o in S.objects)==180
assert sum(o.name.startswith('行车 ·') for o in S.objects)==181
labels=[]
for l in open(path('flight/landmarks.txt'),encoding='utf8'):
    if not l.strip() or l.startswith('#'):continue
    fields=l.split(maxsplit=9)
    labels.append((fields[-1].strip().split('|')[0],*map(float,fields[:5])))
assert len(set(l[0] for l in labels))==len(labels)==29
assert all(labels[j][1]<labels[j+1][1] for j in range(28))
assert all(0<a<b<=88 for _,a,b,*_ in labels)
assert not any('五教' in l[0] for l in labels)
positions=[]
for filename,c,aspect in [('flight',S.camera,16/9),('portrait',bpy.data.objects['竖屏 · 9×16'],9/16)]:
    a=np.fromfile(path('work/'+filename+'.bin'),dtype='<f4').reshape(-1,6)
    assert a.shape==(5280,6)
    positions.append(a)
    # Detect cuts from consecutive camera samples. Even the final climb is under 8m/frame.
    step=np.linalg.norm(np.diff(a[:,:3],axis=0),axis=1)
    assert list(np.flatnonzero(step>8)) == [269]
    turn=np.abs(np.rad2deg(np.diff(a[270:,3:5],axis=0)))
    lens=np.abs(np.diff(a[270:,5]))
    assert turn.max()<1.0 and lens.max()<.5
    print('Single cut at 4.5s. Subsequent max step, angle and lens:',step[270:].max(),turn.max(),lens.max())
    for frame in [1,271,387,582,665,1379,2065,2394,4502,5279]:
        S.frame_set(frame)
        x,y,z,yaw,dn,mm=a[frame-1]
        assert abs(c.data.lens-mm)<.001 and (c.matrix_world.translation-Vector((x,y,z))).length<.005
        actual=c.matrix_world.to_quaternion()@Vector((0,0,-1))
        expected=Vector((math.cos(dn)*math.sin(yaw),math.cos(dn)*math.cos(yaw),-math.sin(dn)))
        assert (actual-expected).length<.0001
    S.frame_set(422)
    print('Cameras checked:',filename)
    graph=bpy.context.evaluated_depsgraph_get()
    for name,t1,t2,X,Y,Z in labels:
        sub=a[math.ceil(60*t1):math.ceil(60*t2)]
        x,y,z,r,t,lens=sub.T
        dx=X-x;dy=Y-y;dz=Z-z
        side=dx*np.cos(r)-dy*np.sin(r)
        fore=dx*np.sin(r)+dy*np.cos(r)
        up=fore*np.sin(t)+dz*np.cos(t)
        d=fore*np.cos(t)-dz*np.sin(t)
        u=.5+lens*side/(36*d)
        v=.5-lens*up/(36*d)*aspect
        blocks=set()
        for sample in sub[::10]:
            eye=Vector(sample[:3]);direction=Vector((X,Y,Z))-eye
            ok,pt,normal,faceidx,ob,mat=S.ray_cast(graph,eye,direction.normalized(),distance=max(0,direction.length-3))
            if ok:blocks.add(ob.name)
        msg='OFFSCREEN' if min(d)<=0 or min(u)<.02 or max(u)>.98 or min(v)<.02 or max(v)>.98 else 'seen'
        print(msg,name,'%.2f-%.2f, %.2f-%.2f'%(min(u),max(u),min(v),max(v)),','.join(blocks))
p=np.concatenate(positions)[:,:3]
least=999
for ob in S.objects:
    if ob.type!='MESH' or ob.parent:continue
    A=ob.matrix_world
    bounds=np.asarray([tuple(A@Vector(pt)) for pt in ob.bound_box])
    inds=np.flatnonzero(((p>bounds.min(0)-8) & (p<bounds.max(0)+8)).all(axis=1))
    if inds.size==0:continue
    bv=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
    inv=A.inverted()
    for i in inds:
        hit=bv.find_nearest(inv@Vector(p[i]))
        if not hit[0]:continue
        gap=(A@hit[0]-Vector(p[i])).length
        if gap<least:least=gap;which=ob.name;when=i
print('Camera clearance',least,'m',which,when%5280/60,'portrait' if when>=5280 else 'landscape')
assert least>.4
if os.environ.get('HDU_VERIFY_PUBLIC'):
    assert S.get('custom_sign') is False or S.get('custom_sign')==0
    assert not any(i.source=='FILE' and i.filepath for i in bpy.data.images)
    assert not [f for f in bpy.data.fonts if f.filepath and f.filepath!='<builtin>']
    print('Public model: built-in HDU sign, no image files or external fonts')
print('Verified two tracks, 29 labels, native animation, assets and framerate')


