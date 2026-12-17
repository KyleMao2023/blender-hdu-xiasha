#include "gl.hpp"
#include <algorithm>
#include <vector>
#include <cmath>
#include <random>
#include <chrono>
#include <string>
#include <fstream>
#include <cstring>
#include <io.h>
#include <fcntl.h>
using namespace std;
PFNGLGENBUFFERSPROC glGenBuffers;
PFNGLBINDBUFFERPROC glBindBuffer;
PFNGLBUFFERDATAPROC glBufferData;
PFNGLENABLEVERTEXATTRIBARRAYPROC glEnableVertexAttribArray;
PFNGLVERTEXATTRIBPOINTERPROC glVertexAttribPointer;
PFNGLVERTEXATTRIBDIVISORPROC glVertexAttribDivisor;
PFNGLCREATEPROGRAMPROC glCreateProgram;
PFNGLCREATESHADERPROC glCreateShader;
PFNGLSHADERSOURCEPROC glShaderSource;
PFNGLCOMPILESHADERPROC glCompileShader;
PFNGLGETSHADERIVPROC glGetShaderiv;
PFNGLGETSHADERINFOLOGPROC glGetShaderInfoLog;
PFNGLATTACHSHADERPROC glAttachShader;
PFNGLLINKPROGRAMPROC glLinkProgram;
PFNGLGETPROGRAMIVPROC glGetProgramiv;
PFNGLGETPROGRAMINFOLOGPROC glGetProgramInfoLog;
PFNGLUSEPROGRAMPROC glUseProgram;
PFNGLGENFRAMEBUFFERSPROC glGenFramebuffers;
PFNGLBINDFRAMEBUFFERPROC glBindFramebuffer;
PFNGLFRAMEBUFFERTEXTURE2DPROC glFramebufferTexture2D;
PFNGLCHECKFRAMEBUFFERSTATUSPROC glCheckFramebufferStatus;
PFNGLGETUNIFORMLOCATIONPROC glGetUniformLocation;
PFNGLUNIFORM1IPROC glUniform1i;
PFNGLUNIFORM1FPROC glUniform1f;
PFNGLUNIFORM2FPROC glUniform2f;
PFNGLUNIFORM3FPROC glUniform3f;
PFNGLACTIVETEXTUREPROC glActiveTexture;
PFNGLDRAWARRAYSINSTANCEDPROC glDrawArraysInstanced;
PFNGLGENERATEMIPMAPPROC glGenerateMipmap;
void loadGL(){
setup();
glGenBuffers=reinterpret_cast<decltype(glGenBuffers)>(wglGetProcAddress("glGenBuffers"));
glBindBuffer=reinterpret_cast<decltype(glBindBuffer)>(wglGetProcAddress("glBindBuffer"));
glBufferData=reinterpret_cast<decltype(glBufferData)>(wglGetProcAddress("glBufferData"));
glEnableVertexAttribArray=reinterpret_cast<decltype(glEnableVertexAttribArray)>(wglGetProcAddress("glEnableVertexAttribArray"));
glVertexAttribPointer=reinterpret_cast<decltype(glVertexAttribPointer)>(wglGetProcAddress("glVertexAttribPointer"));
glVertexAttribDivisor=reinterpret_cast<decltype(glVertexAttribDivisor)>(wglGetProcAddress("glVertexAttribDivisor"));
glCreateProgram=reinterpret_cast<decltype(glCreateProgram)>(wglGetProcAddress("glCreateProgram"));
glCreateShader=reinterpret_cast<decltype(glCreateShader)>(wglGetProcAddress("glCreateShader"));
glShaderSource=reinterpret_cast<decltype(glShaderSource)>(wglGetProcAddress("glShaderSource"));
glCompileShader=reinterpret_cast<decltype(glCompileShader)>(wglGetProcAddress("glCompileShader"));
glGetShaderiv=reinterpret_cast<decltype(glGetShaderiv)>(wglGetProcAddress("glGetShaderiv"));
glGetShaderInfoLog=reinterpret_cast<decltype(glGetShaderInfoLog)>(wglGetProcAddress("glGetShaderInfoLog"));
glAttachShader=reinterpret_cast<decltype(glAttachShader)>(wglGetProcAddress("glAttachShader"));
glLinkProgram=reinterpret_cast<decltype(glLinkProgram)>(wglGetProcAddress("glLinkProgram"));
glGetProgramiv=reinterpret_cast<decltype(glGetProgramiv)>(wglGetProcAddress("glGetProgramiv"));
glGetProgramInfoLog=reinterpret_cast<decltype(glGetProgramInfoLog)>(wglGetProcAddress("glGetProgramInfoLog"));
glUseProgram=reinterpret_cast<decltype(glUseProgram)>(wglGetProcAddress("glUseProgram"));
glGenFramebuffers=reinterpret_cast<decltype(glGenFramebuffers)>(wglGetProcAddress("glGenFramebuffers"));
glBindFramebuffer=reinterpret_cast<decltype(glBindFramebuffer)>(wglGetProcAddress("glBindFramebuffer"));
glFramebufferTexture2D=reinterpret_cast<decltype(glFramebufferTexture2D)>(wglGetProcAddress("glFramebufferTexture2D"));
glCheckFramebufferStatus=reinterpret_cast<decltype(glCheckFramebufferStatus)>(wglGetProcAddress("glCheckFramebufferStatus"));
glGetUniformLocation=reinterpret_cast<decltype(glGetUniformLocation)>(wglGetProcAddress("glGetUniformLocation"));
glUniform1i=reinterpret_cast<decltype(glUniform1i)>(wglGetProcAddress("glUniform1i"));
glUniform1f=reinterpret_cast<decltype(glUniform1f)>(wglGetProcAddress("glUniform1f"));
glUniform2f=reinterpret_cast<decltype(glUniform2f)>(wglGetProcAddress("glUniform2f"));
glUniform3f=reinterpret_cast<decltype(glUniform3f)>(wglGetProcAddress("glUniform3f"));
glActiveTexture=reinterpret_cast<decltype(glActiveTexture)>(wglGetProcAddress("glActiveTexture"));
glDrawArraysInstanced=reinterpret_cast<decltype(glDrawArraysInstanced)>(wglGetProcAddress("glDrawArraysInstanced"));
glGenerateMipmap=reinterpret_cast<decltype(glGenerateMipmap)>(wglGetProcAddress("glGenerateMipmap"));
}
string readfile(string file){
    ifstream s("renderer/shaders/"+file);
    if(!s){fprintf(stderr,"Cannot open %s\n",file.c_str());exit(1);}
    return string(istreambuf_iterator<char>(s),{});
}
GLuint program(string v,string f){
    GLuint p=glCreateProgram();
    char log[8192];GLint ok;
    for(int i=0;i<2;i++){
        GLuint s=glCreateShader(i?GL_FRAGMENT_SHADER:GL_VERTEX_SHADER);
        const char* src=i?f.c_str():v.c_str();
        glShaderSource(s,1,&src,nullptr);glCompileShader(s);glGetShaderiv(s,GL_COMPILE_STATUS,&ok);
        if(!ok){glGetShaderInfoLog(s,sizeof(log),0,log);fprintf(stderr,"%s\n",log);exit(2);}
        glAttachShader(p,s);
    }
    glLinkProgram(p);glGetProgramiv(p,GL_LINK_STATUS,&ok);
    if(!ok){glGetProgramInfoLog(p,sizeof(log),0,log);fprintf(stderr,"%s\n",log);exit(3);}
    return p;
}
struct XYZ{float x,y,z;};
struct Vertex{float x,y,z;unsigned rgba;};
struct Instance{float m[12];};
struct Model{int n,first;float radius;vector<Instance> instances,motion;};
struct Cam{float x,y,z,yaw,dn,mm;};
vector<Model> scene;
vector<Cam> flight;
GLuint vb,ib;int totalFrames=0,frame=0;
bool mobile=false;
void load(){
    FILE *f=fopen("work/campus.bin","rb");if(!f){perror("mesh");exit(1);}
    int groups;fread(&groups,4,1,f);vector<Vertex> all;
    while(groups--){
        Model o;int n;fread(&o.n,4,1,f);fread(&n,4,1,f);o.first=all.size();all.resize(o.first+o.n);
        fread(&all[o.first],16,o.n,f);o.instances.resize(n);fread(o.instances.data(),48,n,f);
        float rr=0;for(int i=o.first;i<(int)all.size();i++){
            Vertex v=all[i];rr=max(rr,v.x*v.x+v.y*v.y+v.z*v.z);
        }
        o.radius=sqrtf(rr);scene.push_back(o);
    }
    fclose(f);
    f=fopen("work/motion.bin","rb");if(!f)return exit(19);
    int id,count;fread(&totalFrames,4,1,f);
    while(fread(&id,4,1,f)){
        fread(&count,4,1,f);
        auto &model=scene.at(id);if(count!=int(model.instances.size()))exit(20);
        model.motion.resize(size_t(count)*totalFrames);
        if(fread(model.motion.data(),sizeof(Instance),model.motion.size(),f)!=model.motion.size())exit(21);
    }
    fclose(f);
    f=fopen(mobile?"work/portrait.bin":"work/flight.bin","rb");if(!f){perror("camera");exit(1);}
    Cam c;while(fread(&c,sizeof(c),1,f))flight.push_back(c);fclose(f);
    fprintf(stderr,"%d verts %d frames\n",(int)all.size(),(int)flight.size());
    glGenBuffers(1,&vb);glBindBuffer(GL_ARRAY_BUFFER,vb);glBufferData(GL_ARRAY_BUFFER,16*all.size(),all.data(),GL_STATIC_DRAW);
    glEnableVertexAttribArray(0);glVertexAttribPointer(0,3,GL_FLOAT,GL_FALSE,16,0);
    glEnableVertexAttribArray(1);glVertexAttribPointer(1,4,GL_UNSIGNED_BYTE,GL_TRUE,16,(void*)12);
    glGenBuffers(1,&ib);glBindBuffer(GL_ARRAY_BUFFER,ib);
    for(int i=0;i<3;i++){
        glEnableVertexAttribArray(2+i);glVertexAttribPointer(2+i,4,GL_FLOAT,GL_FALSE,48,(void*)(uintptr_t)(i*16));glVertexAttribDivisor(2+i,1);
    }
}
void draw(Cam* c,int pass=0){
    vector<Instance> vis;
    for(auto &o:scene){
        if((pass==1&&!o.motion.empty())||(pass==2&&o.motion.empty()))continue;
        if(pass==2){
            size_t k=0;
            for(auto &i:o.instances)i=o.motion[totalFrames*(k++)+frame];
        }
        vis.clear();
        for(auto &i:o.instances){
            if(c){
                float x=i.m[3]-c->x,y=i.m[7]-c->y,z=i.m[11]-c->z;
                float u=x*cosf(c->yaw)-y*sinf(c->yaw), v=x*sinf(c->yaw)+y*cosf(c->yaw);
                float h=v*sinf(c->dn)+z*cosf(c->dn),w=v*cosf(c->dn)-z*sinf(c->dn);
                float r=o.radius*(!o.motion.empty()?1.25f:(o.instances.size()>1?i.m[10]*1.14f:1.01f));
                if(w < -r || fabsf(u)>w*18/c->mm+r*1.5f || fabsf(h)>w*(mobile?32.f:10.125f)/c->mm+r*1.3f)continue;
            }
            vis.push_back(i);
        }
        if(vis.empty())continue;
        glBufferData(GL_ARRAY_BUFFER,vis.size()*48,vis.data(),GL_STREAM_DRAW);
        glDrawArraysInstanced(GL_TRIANGLES,o.first,o.n,vis.size());
    }
}
struct Target{
    GLuint color=0,depth=0,fb=0;int w,h;
    void init(int X,int Y,bool col,bool dep,bool comp=false){
        w=X;h=Y;glGenFramebuffers(1,&fb);glBindFramebuffer(GL_FRAMEBUFFER,fb);
        for(int i=0;i<2;i++){
            if((i&&!dep)||(!i&&!col))continue;
            GLuint &id=i?depth:color;glGenTextures(1,&id);glBindTexture(GL_TEXTURE_2D,id);
            glTexImage2D(GL_TEXTURE_2D,0,i?GL_DEPTH_COMPONENT32F:GL_RGBA8,w,h,0,i?GL_DEPTH_COMPONENT:GL_RGBA,i?GL_FLOAT:GL_UNSIGNED_BYTE,0);
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,comp?GL_LINEAR:GL_NEAREST);
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,comp?GL_LINEAR:GL_NEAREST);
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
            if(comp)glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_COMPARE_MODE,GL_COMPARE_REF_TO_TEXTURE);
            glFramebufferTexture2D(GL_FRAMEBUFFER,i?GL_DEPTH_ATTACHMENT:GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,id,0);
        }
        if(!col){glDrawBuffer(GL_NONE);glReadBuffer(GL_NONE);}
        if(glCheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE){fprintf(stderr,"Framebuffer error\n");exit(5);}
    }
    void use(){
        glBindFramebuffer(GL_FRAMEBUFFER,fb);
        glViewport(0,0,w,h);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
    }
};
void tex(GLuint prog,const char *name,int idx,GLuint id){
    glActiveTexture(GL_TEXTURE0+idx);glBindTexture(GL_TEXTURE_2D,id);
    glUniform1i(glGetUniformLocation(prog,name),idx);
}
void camera(GLuint prog,Cam c){
    glUseProgram(prog);
    glUniform1f(glGetUniformLocation(prog,"seconds"),frame/60.f);
    glUniform1f(glGetUniformLocation(prog,"aspect"),mobile?.5625f:16.f/9.f);
    glUniform3f(glGetUniformLocation(prog,"eye"),c.x,c.y,c.z);
    glUniform3f(glGetUniformLocation(prog,"pose"),c.yaw,c.dn,18/c.mm);
}
// PowerShell on Windows can pass a defined but empty environment variable.
bool enabled(const char *name){
    const char *value = getenv(name);
    return value && *value && strcmp(value,"0")!=0;
}
#include "titles.hpp"
int main(int argc,char**argv){
    if(argc<6 || argc>7){
        fprintf(stderr,"Usage: render width samples first stop step [output.mp4]\n");
        return 1;
    }
    mobile=enabled("PORTRAIT");
    loadGL();load();
    int W=atoi(argv[1]),H=mobile?W*16/9:W*9/16,ss=atoi(argv[2]),begin=atoi(argv[3]),end=atoi(argv[4]),skip=atoi(argv[5]);
    if(W<1 || H<1 || ss<1 || skip<1 || !flight.size() || end>int(flight.size()) || begin<0 || end<=begin || !ss || !skip)return 1;
    string common=readfile("common.glsl");
    GLuint sun=program(common+readfile("mesh.vert"),"#version 450\nvoid main(){}");
    GLuint lit=program(common+readfile("mesh.vert"),common+readfile("lit.frag"));
    GLuint post=program("#version 450\nvoid main(){vec2 uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,0.,1.);}",common+readfile("post.frag"));
    glClearColor(0,0,0,0);glEnable(GL_DEPTH_TEST);
    Target shadow[2],sceneBuf,down,moving;moving.init(4096,4096,false,true,true);
    for(int i=0;i<2;i++){
        shadow[i].init(8192,8192,false,true,true);shadow[i].use();
        glUseProgram(sun);glUniform1i(glGetUniformLocation(sun,"shadowIdx"),i+1);draw(nullptr,1);
    }
    auto clipControl=reinterpret_cast<PFNGLCLIPCONTROLPROC>(wglGetProcAddress("glClipControl"));
    clipControl(GL_LOWER_LEFT,GL_ZERO_TO_ONE);
    glClearDepth(0.);glDepthFunc(GL_GREATER);
    sceneBuf.init(W*ss,H*ss,true,true);down.init(W,H,true,false);
    GLuint noise;glGenTextures(1,&noise);glBindTexture(GL_TEXTURE_2D,noise);
    mt19937 gen(2604);vector<unsigned> arr(1024*1024);for(auto &x:arr)x=gen();
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1024,1024,0,GL_RGBA,GL_UNSIGNED_BYTE,arr.data());
    glGenerateMipmap(GL_TEXTURE_2D);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
    vector<unsigned char> pix(W*H*4);
    glUseProgram(lit);tex(lit,"movingMap",5,moving.depth);tex(lit,"farMap",0,shadow[0].depth);tex(lit,"nearMap",1,shadow[1].depth);tex(lit,"randoms",2,noise);
    glUseProgram(post);tex(post,"pic",3,sceneBuf.color);tex(post,"dep",4,sceneBuf.depth);tex(post,"randoms",2,noise);
    glUniform1i(glGetUniformLocation(post,"factor"),ss);
    glUniform2f(glGetUniformLocation(post,"res"),W,H);
    auto start=chrono::steady_clock::now();
    FILE* stream=nullptr;
    if(argc>6){
        // The encoder only writes fixed project-relative outputs.
        const string dst=argv[6];
        if(dst!="work/Wide.mp4" && dst!="work/Phone.mp4")return 9;
        string cmd=string("ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgba -s ")+to_string(W)+"x"+to_string(H)+" -framerate 60/"+to_string(skip)+" -i - -an -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709 -c:v libx264 -preset fast -crf 17 -maxrate 32M -bufsize 64M -g 120 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "+string("\"")+argv[6]+"\"";
        stream=_popen(cmd.c_str(),"wb");if(!stream)return 9;
    }
    for(int t=begin;t<end;t+=skip){
        Cam c=flight[t];frame=min(t,totalFrames-1);
        // Optional guide for the local player: 1215 m square, north up.
        if(enabled("HDU_GUIDE"))c={12,450,1800,0,1.57079632679f,30.f};
        if(enabled("HDU_POSTER")){
            Cam options[]={{7,-116,17,0,-.113f,mobile?35.f:35.f},
                           {-8,-106,72,.086f,mobile?.175f:.298f,mobile?40.f:43.f},
                           {13,-78,13,-.048f,mobile?-.184f:-.117f,mobile?26.f:24.f}};
            c=options[t%3];
        }
        clipControl(GL_LOWER_LEFT,GL_NEGATIVE_ONE_TO_ONE);glClearDepth(1.);glDepthFunc(GL_LESS);glEnable(GL_DEPTH_TEST);
        moving.use();camera(sun,c);glUniform1i(glGetUniformLocation(sun,"shadowIdx"),3);draw(nullptr,2);
        clipControl(GL_LOWER_LEFT,GL_ZERO_TO_ONE);glClearDepth(0.);glDepthFunc(GL_GREATER);
        sceneBuf.use();glEnable(GL_DEPTH_TEST);camera(lit,c);draw(&c);
        down.use();glDisable(GL_DEPTH_TEST);camera(post,c);
        Cam prior=(t==0 || t==270 || enabled("HDU_POSTER") || enabled("HDU_GUIDE")) ? c : flight[t-1];
        glUniform3f(glGetUniformLocation(post,"priorEye"),prior.x,prior.y,prior.z);
        glUniform3f(glGetUniformLocation(post,"priorPose"),prior.yaw,prior.dn,18/prior.mm);
        glDrawArrays(GL_TRIANGLES,0,3);
        glReadPixels(0,0,W,H,GL_RGBA,GL_UNSIGNED_BYTE,pix.data());
        if(!enabled("NO_HUD"))titles(pix,W,H,c,t/60.f);
        if(stream){
            if(fwrite(pix.data(),1,pix.size(),stream)!=pix.size()){fprintf(stderr,"Encode error");return 2;}
        }else{
            char fn[64];sprintf(fn,mobile?"work/p%04d.ppm":"work/f%04d.ppm",t);FILE *im=fopen(fn,"wb");fprintf(im,"P6\n%d %d\n255\n",W,H);
            for(int i=0;i<W*H;i++)memmove(&pix[i*3],&pix[i*4],3);
            fwrite(pix.data(),3,W*H,im);fclose(im);
        }
        if(t==begin||(t-begin)%30==0||t+skip>=end){
            fprintf(stderr,"%d / %d • %.2fs • GL %x\n",t,end,chrono::duration<double>(chrono::steady_clock::now()-start).count(),glGetError());
        }
    }
    return stream?_pclose(stream):0;
}















