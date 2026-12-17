layout(location=0) in vec3 point;
layout(location=1) in vec4 color;
layout(location=2) in vec4 mat0;
layout(location=3) in vec4 mat1;
layout(location=4) in vec4 row2;
uniform int shadowIdx;
out vec3 P;
flat out vec4 paint;
out float construction;
out float actualZ;
void main(){
    vec4 v=vec4(point,1.);
    P=vec3(dot(v,mat0),dot(v,mat1),dot(v,row2));
    paint=color;
    if(shadowIdx>0)gl_Position=vec4(sunView(P,shadowIdx),1.);
    else{
        actualZ=P.z;
        construction=200.;
        if(seconds<4.5){
            vec2 center=vec2(mat0.w,mat1.w);
            bool vegetation=abs(row2.z)>2.;
            float phase=.44+clamp((center.y+60.)/1010.,0.,1.)*1.86+min(.59,abs(center.x)*.0012);
            if(vegetation)phase+=.69;
            if(abs(P.x)>490. || P.y>990. || P.y< -55.)phase=2.4;
            float front=max(0.,(seconds*1.24-phase)*29.);
            construction=front;
            P.z=min(P.z,front+max(P.z,0.)*.018);
            if(vegetation)P.z=min(actualZ,max(-1.,actualZ-19.+front*.84));
        }
        if(seconds>=4.5 && seconds<6.87 && abs(P.x)<52. && abs(P.y)<6. && actualZ>.25){
            int id=int(color.a*255.+.5);
            float front=(seconds-4.5)*24.;
            if(id>=16 && id<32){
                float rowdelay=float(id%8)*.294;
                float q=smoothstep(-.4,4.2,front-row2.w-rowdelay);
                P.xy+=vec2(1.1*sin(float(id*17)), -1.82)*(1.-q);
                P.z-=1.9*(1.-q);
                construction=front-rowdelay;
            }else{
                if(P.x<33. || P.x>45.)front-=.039*abs(P.x);
                P.z=min(P.z,max(.001,front));
                construction=front;
            }
        }
        vec3 camera=(P-eye)*basis();
        gl_Position=vec4(camera.xy*vec2(1.,aspect)/pose.z,.35,camera.z);
    }
}




