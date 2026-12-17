in vec3 P;
in float construction;
in float actualZ;
flat in vec4 paint;
out vec4 result;
uniform sampler2DShadow nearMap,farMap,movingMap;
float vis(sampler2DShadow map,vec3 p,float r){
    p=p*.5+.5;
    if(max(abs(p.x-.5),abs(p.y-.5))>.4995)return .9;
    float z=0.;
    for(int i=0;i<8;i++){
        vec2 v=vec2(cos(i*2.4),sin(i*2.4))*sqrt(float(i)+.5);
        z+=texture(map,p+vec3(v*r/8192.,0.));
    }
    return z*.125;
}
float backdrop(vec3 pos,float nd){
    vec3 a=sunView(pos,2);
    float edge=max(abs(a.x),abs(a.y));
    if(edge<.984)return vis(nearMap,a,.67);
    float q=vis(farMap,sunView(pos+sunDir*.085,1),.59);
    if(edge<.997)return mix(vis(nearMap,a,.67),q,smoothstep(.984,.997,edge));
    return q;
}
float shadow(vec3 pos,float nd){
    vec3 a=sunView(pos,3);
    float s=backdrop(pos,nd);
    float edge=max(abs(a.x),abs(a.y));
    if(edge>.99)return s;
    float m=vis(movingMap,a,1.0);
    return min(s,mix(m,1.,smoothstep(.93,.99,edge)));
}
float seam(float s,float scale){
    float df=fwidth(s);
    return (1.-smoothstep(scale*.5,scale+df*.51,abs(fract(s)-.5)))*(1.-smoothstep(.16,.61,df));
}
void main(){
    vec3 d=P-eye;
    float dist=length(d);
    d/=dist;
    vec3 n=normalize(cross(dFdx(P),dFdy(P)));
    if(dot(n,d)>0.)n=-n;
    vec3 orig=n;
    vec3 base=paint.rgb;
    int tag=int(paint.a*255.+.5);
    bool block=tag>=16 && tag<32;
    if(block)tag=1;
    if(seconds>=4.5 && seconds<6.87 && actualZ>construction)discard;
    vec2 plane=abs(n.z)>.65?P.xy:vec2(abs(n.x)>.71?P.y:P.x,P.z);
    float dd=dist*pose.z;
    float coarse=texture(randoms,(plane*.84+.5)/1024.).r-.5;
    float fine=texture(randoms,(plane*13.42+.5)/1024.).g-.5;
    if(tag==1){
        vec2 br=plane*vec2(2.67,6.);
        br.x+=mod(floor(br.y+.5),2.)*.5;
        float v=textureLod(randoms,(floor(br+.5)+.5)/1024.,0.).b-.5;
        base*=1.+v*.13*(1.-smoothstep(7.,31.,dd))+.061*coarse+.052*fine;
        base+=.066*max(seam(br.x,.025),seam(br.y,.048));
    }
    if(tag==4){
        vec2 b=plane*vec2(.69,.87);
        base*=1.+coarse*.045+.12*fine;
        base-=.076*max(seam(b.x,.008),seam(b.y,.009));
    }
    if(tag==5){
        base*=1.+.10*coarse+.16*fine+.24*(noise2(P.xy*.14)-.5);
        base+=vec3(.021,.025,-.01)*sin(1.11*P.y);
    }
    if(tag==8){
        base*=1.-.11*seam(plane.x*4.2,.12)-.083*seam(plane.y*3.6,.14)+coarse*.18;
    }
    if(tag==7){
        vec3 f=texture(randoms,(plane*4.18+.5)/1024.).rgb-.5;
        base*=.968+.17*coarse+.36*f.g+.25*fine;
        base*=mix(vec3(.79,.91,.90),vec3(.98,1.,.91),smoothstep(1.,10.,P.z));
        n=normalize(n*.82+vec3(0,0,.3)+f*.62);
    }
    if(tag==9){
        vec2 v=vec2(plane.x/3.4,plane.y/3.);
        base*=1.-(1.-seam(v.x,.18))*(1.-seam(v.y,.23))*.081;
    }
    float nd=dot(n,sunDir);
    float nl=max(0.,nd);
    if(tag==7)nl=clamp(.17+nd*.72,0.,1.);
    float occ=nl>0.?shadow(P+orig*(.05+.087*(1.-nl))+sunDir*.044,nl):0.;
    float light=nl*occ;
    vec3 ambient=mix(vec3(.183,.156,.165),vec3(.435,.524,.648),n.z*.5+.5);
    vec3 lighting=ambient+vec3(1.12,.935,.70)*light;
    vec3 col=base*sqrt(lighting);
    if(tag==7)col+=vec3(.028,.036,.002)*light;
    if(tag==2||tag==3){
        vec3 r=reflect(d,n);
        if(tag==3){
            vec3 t=texture(randoms,P.xy*vec2(1.8,8.)/1024.).rgb-.5;
            r=reflect(d,normalize(n+.061*t));
            col=mix(col,vec3(.55,.75,.89),.11+.34*pow(1.-abs(dot(d,n)),3.));
            col+=t.r*.116+fine*.04+coarse*.043;
            col+=vec3(1.,.82,.53)*pow(max(dot(sunDir,r),0.),1110.);
        }else{
            float refl=smoothstep(-.21,.4,r.z+.092*coarse);
            vec3 env=mix(vec3(.15,.24,.29),vec3(.74,.865,.939),refl);
            col=mix(col,env,.24+.36*pow(1.-abs(dot(d,n)),3.));
            col+=coarse*.041;
        }
    }
    if(tag==6)col+=vec3(.18,.12,.06)*pow(max(dot(reflect(d,n),sunDir),0.),18.);
    // Compressed highlight shoulder, then distance-dependent aerial perspective
    float v=max(max(col.r,col.b),col.g);
    if(v>.885)col*=(.885+.112*(1.-exp(-8.*(v-.885))))/v;
    float haze=1.-exp(-.00095*dist*exp(-max(eye.z-22.,0.)*.0028)-max(0.,length(P.xy-vec2(5,460))-663.)*.0025);
    vec3 air=mix(vec3(.75,.838,.904),vec3(.87,.924,.98),smoothstep(350.,1350.,dist));
    col=mix(col,air,haze);
    if(seconds<6.87 && actualZ>1.6 && construction<190.){
        float row=floor(P.z/1.13);
        vec2 unit=vec2(floor((plane.x+mod(row,2.)*1.8)/3.6),row);
        float rand=textureLod(randoms,(unit+.5)/1024.,0.).r;
        float edge=construction-actualZ-rand*5.;
        vec3 electric=mix(vec3(.034,.20,.34),vec3(.11,.82,.99),.34*nl+.36*rand);
        float finish=smoothstep(-1.,4.,edge);
        col=mix(mix(electric,col,finish)+vec3(.48,.82,1.)*(1.-smoothstep(0.,2.,abs(edge))),col,(seconds<4.5?smoothstep(3.7,4.39,seconds):smoothstep(6.57,6.85,seconds)));
    }
    result=vec4(col,1.);
}






