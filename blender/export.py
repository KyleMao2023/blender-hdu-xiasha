# Export the Blender meshes and animation for the offline raster pass.
groups=collections.defaultdict(list)
for obj in S.objects:
    if obj.type=='MESH':groups[obj.data].append(obj)
with open(path('work/campus.bin'),'wb') as out:
    out.write(struct.pack('<i',len(groups)))
    total=0
    for me,objs in groups.items():
        me.calc_loop_triangles()
        size=len(me.loop_triangles)
        vs=np.empty(len(me.vertices)*3,dtype='f')
        ix=np.empty(size*3,dtype='i')
        ids=np.empty(size,dtype='i')
        me.vertices.foreach_get('co',vs)
        me.loop_triangles.foreach_get('vertices',ix)
        me.loop_triangles.foreach_get('material_index',ids)
        palette=np.frombuffer(b''.join(colors[m] for m in me.materials),dtype=np.uint32)
        verts=np.empty((size*3,4),dtype='f')
        verts[:,:3]=vs.reshape(-1,3)[ix]
        verts[:,3]=np.repeat(palette[ids].view('f'),3)
        matrices=np.array([tuple(tuple(row) for row in o.matrix_world)[:3] for o in objs],dtype='f')
        out.write(struct.pack('<ii',size*3,len(objs)))
        out.write(verts.tobytes());out.write(matrices.tobytes())
        total+=size*len(objs)
    print('Triangles incl. instances:', total, 'models',len(groups))
def curves(o):
    a=o.animation_data.action
    return list(a.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves)
cs=curves(C)+curves(cam)
print([(f.data_path,f.array_index) for f in cs])
with open(path('work/flight.bin'),'wb') as out:
    for frame in range(1,S.frame_end+1):
        x,y,z,p,r,t,l=[f.evaluate(frame) for f in cs]
        out.write(struct.pack('<6f',x,y,z,-t,pi/2-p,l))
        if (frame-1)%fps==0:print('%ds'%(frame//fps),*[round(v,2) for v in (x,y,z,-math.degrees(t),90-math.degrees(p),l)])


# Export per-frame 3x4 transforms for the native Blender actions; no external animation dependency in the blend.
framecount=S.frame_end
sample=np.arange(1,framecount+1,dtype=np.float64)
localcache={}
def transform(o):
    action=o.animation_data.action if o.animation_data else None
    if action in localcache:return localcache[action]
    a=np.zeros((framecount,4,4),'f')
    a[:,3,3]=1
    a[:,:3,3]=np.array(o.location)
    angle=np.zeros(framecount,'f')
    axis=0
    if action:
        for fc in curves(o):
            data=np.asarray([tuple(k.co) for k in fc.keyframe_points])
            f=sample
            if fc.modifiers:
                period=data[-1,0]-data[0,0]
                f=(sample-data[0,0])%period+data[0,0]
            v=np.interp(f,data[:,0],data[:,1])
            if fc.data_path=='location':a[:,fc.array_index,3]=v
            if fc.data_path=='rotation_euler':axis=fc.array_index;angle=v
    u=(axis+1)%3;v=(axis+2)%3
    a[:,axis,axis]=1.;a[:,u,u]=np.cos(angle);a[:,v,v]=np.cos(angle)
    a[:,v,u]=np.sin(angle);a[:,u,v]=-np.sin(angle)
    a[:,:3,:3]*=np.array(o.scale)
    if action:localcache[action]=a
    return a
with open(path('work/motion.bin'),'wb') as out:
    out.write(struct.pack('<i',framecount))
    for idx,(me,objs) in enumerate(groups.items()):
        if not objs[0].parent:continue
        out.write(struct.pack('<ii',idx,len(objs)))
        for o in objs:
            assert o.parent
            mats=transform(o.parent)@transform(o)
            out.write(mats[:,:3].tobytes())
print('Generated animated object tracks',len(localcache))

