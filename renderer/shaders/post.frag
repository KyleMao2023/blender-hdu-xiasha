uniform sampler2D pic,dep;
uniform int factor;
uniform vec2 res;
out vec4 result;
float depth(vec2 uv){return .35/max(.00001,textureLod(dep,uv,0.).x);}
vec3 pos(vec2 uv){return depth(uv)*vec3((uv*2.-1.)*vec2(1.,1./aspect)*pose.z,1.);}
float ao(vec2 uv,vec3 p,vec2 px){
    vec3 a=pos(uv+vec2(px.x,0))-p,b=p-pos(uv-vec2(px.x,0));
    vec3 c=pos(uv+vec2(0,px.y))-p,d=p-pos(uv-vec2(0,px.y));
    vec3 n=normalize(cross(abs(c.z)<abs(d.z)?c:d,abs(a.z)<abs(b.z)?a:b));
    float range=clamp(2.+p.z*.034,2.,16.);
    float scale=min(.119,range/(pose.z*2.*p.z));
    float v=0.;
    for(int i=0;i<18;i++){
        float t=(float(i)+.8)/18.;
        vec2 st=vec2(cos(i*2.4),sin(i*2.4)*aspect);
        vec3 dv=pos(uv+st*scale*t*t)-p;
        float len=length(dv)+.0001;
        v+=max(dot(n,dv/len)-.074,0.)*(1.-smoothstep(.0,range,len));
    }
    return 1.-min(.39,v*.076);
}
float gridline(vec2 p,float space){
    vec2 g=abs(fract(p/space-.5)-.5)*space/max(vec2(.001),fwidth(p));
    return max(0.,1.-min(g.x,g.y));
}
vec3 develop(vec2 uv,vec3 c){
    vec3 world=eye+basis()*pos(uv);
    vec2 p=world.xy;
    float edge=0.;
    for(int i=0;i<4;i++){
        vec2 v=uv+vec2(cos(1.5707963*i),sin(1.5707963*i))*1.25/res;
        edge=max(edge,length(textureLod(pic,uv,0).rgb-textureLod(pic,v,0).rgb)*.96+abs(depth(uv)-depth(v))*.033);
    }
    vec3 paper=vec3(.025,.083,.158)+vec3(.018,.085,.165)*exp(-length(p-vec2(0,435))*.00145);
    float site=1.-smoothstep(445.,535.,max(abs(p.x),abs(p.y-464.)*.91));
    float ink=gridline(p,20.)*.097+gridline(p,100.)*.19+gridline(p,5.)*.013;
    float dist=length((p-vec2(0.,26.))*vec2(1.3,1.));
    float wave=dist-(seconds-.41)*378.;
    vec3 tech=paper+vec3(.31,.72,.93)*ink;
    tech+=vec3(.40,.85,1.0)*clamp(edge*1.45,0.,1.)*(site*.78+.12);
    tech+=vec3(.07,.3,.43)*min(.56,world.z*.03)*site;
    float reveal=max(1.-smoothstep(-410.,-105.,wave),smoothstep(3.4,4.39,seconds));
    tech+=vec3(.29,.77,.95)*(.23*exp(-abs(wave)*.023)+.81*exp(-abs(wave)*.38));
    tech+=vec3(.19,.62,.92)*(.06*gridline(vec2(length(p),length(p)),80.));
    return mix(tech,c,reveal)+vec3(.09,.46,.59)*exp(-abs(wave+144.)*.05)*(1.-smoothstep(4.,5.,seconds));
}
uniform vec3 priorEye,priorPose;
// Reproject each surface point into the last camera. Short shutter on quick passes;
// never sample another shot, accumulate trails or blur type and tracking graphics.
vec2 exposureStep(vec2 uv) {
    if(seconds<8.4 || factor!=3) return vec2(0.);
    vec3 rel=(eye-priorEye)+basis()*pos(uv);
    float a=priorPose.x,b=priorPose.y;
    float f=dot(rel.xy,vec2(sin(a),cos(a)));
    vec3 q=vec3(dot(rel.xy,vec2(cos(a),-sin(a))),
        f*sin(b)+rel.z*cos(b),f*cos(b)-rel.z*sin(b));
    vec2 prev=.5+.5*vec2(1.,aspect)*q.xy/(priorPose.z*max(.1,q.z));
    vec2 dp=(uv-prev)*res;
    float speed=length(dp);
    float span=min(7.0,.26*speed)*smoothstep(3.5,10.,speed);
    return span*dp/(max(.01,speed)*8.*res);
}
void main(){
    vec2 center=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)/res;
    vec2 shutter=exposureStep(center);
    const int phase[9]=int[9](0,-3,3,4,1,-2,-4,2,-1);
    vec3 col=vec3(0.);vec2 px=1./res/float(factor);
    for(int x=0;x<factor;x++)for(int y=0;y<factor;y++){
        vec2 uv=center+(vec2(x,y)-float(factor-1)*.5)*px;
        if(factor==3) uv=clamp(uv+float(phase[3*x+y])*shutter,px*.5,1.-px*.5);
        vec4 c=textureLod(pic,uv,0.);
        if(c.a<.5)col+=sky(normalize(basis()*vec3((2.*uv-1.)*vec2(1.,1./aspect)*pose.z,1.)));
        else{
            vec3 p=pos(uv);
            float a=mix(ao(uv,p,px),1.,smoothstep(370.,1650.,p.z));
            col+=c.rgb*a;
        }
    }
    col/=float(factor*factor);
    vec2 v=center*2.-1.;
    col=clamp((col-.47)*1.064+.47,0.,1.);
    col=col*vec3(1.016,1.005,.98)+vec3(.004,.007,.019);
    col*=1.-.046*dot(v,v);
    if(seconds<4.5)col=develop(center,col);
    if(seconds>=4.5 && seconds<6.55){
        vec3 world=eye+basis()*pos(center);
        float k=1.-smoothstep(4.5,6.55,seconds);
        col=mix(col,develop(center,col)*vec3(.35,.63,.84),k*.86);
        if(depth(center)<500.)col+=vec3(.21,.62,.7)*k*gridline(world.xy,4.)*.19;
    }
    if(seconds>4.25 && seconds<4.76)col+=vec3(.18,.25,.29)*exp(-abs(seconds-4.5)*19.);
    result=vec4(col,1.);
}





