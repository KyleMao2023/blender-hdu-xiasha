# The overview and the tour are separate takes. Chapter times do not reset the camera.
# A duplicated time denotes a cut. All other controls share one running clock.
def trajectory(portrait=False):
    keys=np.loadtxt(path('flight/rail.txt'))
    split=np.flatnonzero(np.diff(keys[:,0])==0)+1
    assert len(split)==1 and keys[split[0],0]==4.5
    out=[]
    for j,part in enumerate(np.split(keys,split)):
        t=part[:,0]
        v=part[:,7:13] if portrait else part[:,1:7]
        # Non-uniform monotone cubic interpolation, with a short symmetric smoothing
        # window for angular acceleration and speed changes. Never filter across cuts.
        speeds=np.diff(v,axis=0)/np.diff(t)[:,None]
        m=np.zeros_like(v)
        a,b=speeds[:-1],speeds[1:]
        np.divide(2*a*b,a+b,out=m[1:-1],where=(a*b>0))
        m[0]=speeds[0]*.25
        f=np.arange(round(t[0]*fps),round(4.5*fps) if j==0 else last)/fps
        i=np.clip(np.searchsorted(t,f)-1,0,len(t)-2)
        d=(t[i+1]-t[i])[:,None]
        u=(f-t[i])[:,None]/d
        w=u**2*(3-2*u)
        raw=v[i]+(v[i+1]-v[i])*w+d*u*(1-u)*((1-u)*m[i]-u*m[i+1])
        g=np.exp(-.5*(np.arange(-54,55)/15)**2)
        g/=g.sum()
        out.append(np.column_stack([np.convolve(np.pad(c,54,'edge'),g,'valid') for c in raw.T]))
    return np.vstack(out)

def planCam(obj,portrait):
    obj.data.sensor_fit='HORIZONTAL'
    obj.data.sensor_width=36
    rail=trajectory(portrait)
    assert rail.shape==(last,6)
    # Key every other frame, plus both ends of the single edit.
    for f in sorted(set(range(0,last,2))|{269,last-1}):
        x,y,z,yaw,pitch,mm=rail[f]
        obj.location=(x,y,z)
        obj.rotation_euler=(radians(90-pitch),0,-radians(yaw))
        obj.data.lens=mm
        obj.keyframe_insert('location',frame=f+1)
        obj.keyframe_insert('rotation_euler',frame=f+1)
        obj.data.keyframe_insert('lens',frame=f+1)
    linearize(obj)
    linearize(obj.data)

S.frame_start=1
S.frame_end=last
with open(path('flight/flight.ffmeta'),encoding='utf8') as meta:
    for block in meta.read().split('[CHAPTER]')[1:]:
        fields=dict(s.split('=',1) for s in block.strip().splitlines())
        S.timeline_markers.new(fields['title'],frame=round(int(fields['START'])*fps/1000)+1)
planCam(C,False)
CP=bpy.data.objects.new('竖屏 · 9×16',bpy.data.cameras.new('手机 / 变焦'))
col.objects.link(CP)
CP.data.clip_start=.35
CP.data.clip_end=5300
planCam(CP,True)

