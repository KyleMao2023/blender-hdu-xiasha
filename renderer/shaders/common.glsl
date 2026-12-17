#version 450 core
uniform vec3 eye,pose;
uniform float aspect,seconds;
uniform sampler2D randoms;
const vec3 sunDir = normalize(vec3(.68,-.73,.9));
const vec3 sunX = normalize(vec3(.73,.68,0.));
const vec3 sunY = cross(sunDir,sunX);
vec3 sunView(vec3 p,int k){
    if(k==3){
        vec3 q=p-vec3(eye.xy+vec2(sin(pose.x),cos(pose.x))*min(220.,75.+eye.z*.7),0.);
        float s=clamp(128.+eye.z*.8,130.,600.);
        return vec3(dot(q,sunX)/s,dot(q,sunY)/s,-dot(q,sunDir)/1700.);
    }
    p-=k==1?vec3(0,458,10):vec3(6,309,16);
    vec2 halfWidth=k==1?vec2(815,613):vec2(318,261);
    return vec3(vec2(dot(p,sunX),dot(p,sunY))/halfWidth,-dot(p,sunDir)/1800.);
}
mat3 basis(){
    float a=pose.x,t=pose.y;
    vec3 r=vec3(cos(a),-sin(a),0),v=vec3(sin(a),cos(a),0),up=vec3(0,0,1);
    return mat3(r,v*sin(t)+up*cos(t),v*cos(t)-up*sin(t));
}
float noise2(vec2 p){
    vec2 f=fract(p);
    return textureLod(randoms,(floor(p)+f*f*(3.-2.*f)+.5)/1024.,0.).r;
}
float fbm(vec2 p){
    return noise2(p)*.5+noise2(p*2.09)*.25+noise2(p*4.23)*.15+noise2(p*8.73)*.1;
}
vec3 sky(vec3 d){
    vec3 clear=mix(vec3(.9,.925,.959),vec3(.31,.62,.86),smoothstep(-.1,.45,d.z));
    if(d.z>0.01){
        vec2 pos=d.xy*1.5/(d.z+.055);
        float cloud=smoothstep(.48,.74,fbm(pos)+.09*fbm(pos*5.));
        clear=mix(clear,vec3(1.,.975,.945),cloud*.8*smoothstep(.01,.18,d.z));
    }
    return clear;
}




