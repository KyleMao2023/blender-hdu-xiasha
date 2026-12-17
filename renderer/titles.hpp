#include <sstream>
#include <map>
#include <cassert>
// Antialiased, resolution-independent markers. Type is rasterised locally only once, at 3x.
namespace CampusTitles {
using u8=unsigned char;
constexpr unsigned ice=0x65f8fa,snow=0xfaffff,amber=0xffce61,deep=0x031126;
float sat(float a){return min(1.f,max(0.f,a));}
float ease(float t){ t=sat(t);return t*t*(3-2*t);}
struct Mask{
    int w=0,h=0;
    vector<u8> a;
};
map<string,Mask> cache;
Mask &typeImg(const string &txt,int px,bool digits=false,int pad=0){
    string k=txt+to_string(px)+"/"+to_string(pad)+"/"+to_string(digits);
    auto &m=cache[k];if(m.w||txt.empty())return m;
    int n=MultiByteToWideChar(CP_UTF8,0,txt.data(),txt.size(),0,0);
    wstring str(n,L' ');MultiByteToWideChar(CP_UTF8,0,txt.data(),txt.size(),str.data(),n);
    HDC dc=CreateCompatibleDC(0);
    HFONT f=CreateFontW(-px*3,0,0,0,FW_BOLD,0,0,0,DEFAULT_CHARSET,OUT_TT_ONLY_PRECIS,CLIP_DEFAULT_PRECIS,ANTIALIASED_QUALITY,DEFAULT_PITCH,digits?L"Bahnschrift":L"Microsoft YaHei");
    auto prev=SelectObject(dc,f);
    SetTextCharacterExtra(dc,pad*3);
    SIZE sz{};GetTextExtentPoint32W(dc,str.data(),n,&sz);
    int w=((sz.cx+20)/3+1)*3,h=((sz.cy+20)/3+1)*3;
    BITMAPINFO bi{};bi.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);bi.bmiHeader.biWidth=w;bi.bmiHeader.biHeight=-h;bi.bmiHeader.biPlanes=1;bi.bmiHeader.biBitCount=32;
    void* raw=nullptr;auto bmp=CreateDIBSection(dc,&bi,DIB_RGB_COLORS,&raw,nullptr,0);
    auto orig=SelectObject(dc,bmp);
    SetBkMode(dc,TRANSPARENT);SetTextColor(dc,RGB(255,255,255));
    memset(raw,0,w*h*4);TextOutW(dc,9,9,str.data(),n);GdiFlush();
    int x0=w,y0=h,x1=-1,y1=-1;
    auto data=(u8*)raw;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++)if(data[(y*w+x)*4]>0){
        x0=min(x,x0);x1=max(x,x1);y0=min(y,y0);y1=max(y,y1);
    }
    if(x1>x0&&y1>y0){
        m.w=(x1-x0)/3+1;m.h=(y1-y0)/3+1;m.a.assign(m.w*m.h,0);
        for(int i=0;i<m.h;i++)for(int j=0;j<m.w;j++){
            int v=0;
            for(int y=y0+i*3;y<=min(y0+i*3+2,y1);y++)
                for(int x=x0+j*3;x<=min(x0+j*3+2,x1);x++)v+=data[(y*w+x)*4];
            m.a[i*m.w+j]=(v+4)/9;
        }
    }
    SelectObject(dc,orig);SelectObject(dc,prev);DeleteObject(bmp);DeleteObject(f);DeleteDC(dc);return m;
}
struct Mark{
    float start,end,x,y,z,a,b,c,d;
    string title,sub,en;
};
vector<Mark> marks;
void init(){
    if(!marks.empty())return;
    ifstream f("flight/landmarks.txt");
    string s;
    while(getline(f,s)){
        if(s.empty()||s[0]=='#')continue;
        istringstream in(s);
        Mark m{};
        if(!(in>>m.start>>m.end>>m.x>>m.y>>m.z>>m.a>>m.b>>m.c>>m.d))continue;
        in>>ws;getline(in,m.title,'|');getline(in,m.sub,'|');getline(in,m.en);
        if(m.en.size()&&m.en.back()=='\r')m.en.pop_back();
        marks.push_back(m);
    }
    if(marks.size()!=29){fprintf(stderr,"Expected 29 callouts.\n");exit(41);}
}
struct Page{
    u8* pix;
    int W,H;
    float s,t;
    void dot(int x,int y,unsigned col,float a){
        if(x<0||x>=W||y<0||y>=H||a<.002f)return;
        u8* p=pix+4*(y*W+x);
        a=min(a,1.f);
        p[0]+=int(a*(float(col>>16)-p[0]));
        p[1]+=int(a*(float((col>>8)&255)-p[1]));
        p[2]+=int(a*(float(col&255)-p[2]));
    }
    void text(const Mask &m,int x,int y,unsigned col,float alpha,int clip=20000){
        for(int i=0;i<m.h;i++)for(int j=0;j<min(clip-x,m.w);j++){
            auto v=m.a[i*m.w+j];
            if(v)dot(x+j,y+i,col,(alpha/255)*v);
        }
    }
    void rect(int x,int y,int w,int h,unsigned col,float a){
        for(int i=y;i<y+h;i++)for(int j=x;j<x+w;j++)dot(j,i,col,a);
    }
    void line(float X,float Y,float x1,float y1,float width,unsigned col,float a){
        float dx=x1-X,dy=y1-Y,L=dx*dx+dy*dy;
        if(L<.01f)return;
        float r=width*.5f+.54f;
        bool hor=fabsf(dx)>fabsf(dy);
        if(!hor){swap(X,Y);swap(dx,dy);}
        for(int x=int(X+min(0.f,dx)-r);x<X+max(0.f,dx)+r+1;x++){
            float ymid=Y+dy*sat((x-X)/dx);
            for(int y=int(ymid-1.5f*r);y<ymid+1.5f*r+1;y++){
                float k=sat(((x-X)*dx+(y-Y)*dy)/L);
                float f=x-X-k*dx,g=y-Y-k*dy;
                dot(hor?x:y,hor?y:x,col,a*sat(r-sqrtf(f*f+g*g)));
            }
        }
    }
    void ring(float x,float y,float R,float r,unsigned col,float a){
        if(a<=.002f)return;
        for(int j=int(y-R-1);j<=y+R+1;j++)for(int i=int(x-R-1);i<=x+R+1;i++){
            float d=hypotf(i-x,j-y);
            dot(i,j,col,a*sat(R+.5f-d)*(r>0?sat(d+.5f-r):1.f));
        }
    }
    void mark(const Mark& m,Cam cam){
        float dt=t-m.start,left=m.end-t;
        if(dt<0||left<0)return;
        float dx=m.x-cam.x,dy=m.y-cam.y,dz=m.z-cam.z;
        float u=dx*cosf(cam.yaw)-dy*sinf(cam.yaw),v=dx*sinf(cam.yaw)+dy*cosf(cam.yaw);
        float h=v*sinf(cam.dn)+dz*cosf(cam.dn),d=v*cosf(cam.dn)-dz*sinf(cam.dn);
        float x=W*.5f+(W*cam.mm/36)*u/d,y=H*.5f-(W*cam.mm/36)*h/d;
        if(d<0||x<0||x>W||y<0||y>H)return;
        float alpha=ease(dt*9)*ease(left*4.4f);
        auto &name=typeImg(m.title,lround(s*(mobile?50:48)));
        auto &note=typeImg(m.sub,lround(s*(mobile?37:35)));
        auto &en=typeImg(m.en,lround(s*(mobile?21:20)),true,max(1,int(2*s)));
        int pad=lround(25*s),w=max({name.w,note.w,en.w+int(31*s),int(139*s)})+pad*2;
        int ht=lround(52*s)+name.h+en.h+(note.h?note.h+lround(13*s):0);
        float bx=(mobile?m.c:m.a)*W,by=(mobile?m.d:m.b)*H;
        bx+=(x-bx)*.085f;by+=(y-by)*.065f;
        int X=clamp(int(roundf(bx-w*.5f)),int(.049*W),int(W*(mobile?.888f:.953f))-w);
        int Y=clamp(int(roundf(by-ht*.5f)),int(.096*H),int(H*(mobile?.808f:.91f))-ht);
        bool above=(mobile?m.d:m.b)<.5f;
        bool flank=!mobile && (m.en=="XUELIN ST." || m.en=="RESIDENCES" || m.en=="LIBRARY" || m.en=="CAMPUS ART" || m.en=="DINING  03" || m.en=="ANNEX");
        float ax=X+(bx>W*.5f?.24f:.76f)*w,ay=above?Y+ht:Y;
        float bend=ay+(above?1:-1)*min(21*s,abs(y-ay)*.24f);
        float bx2=ax;
        if(flank){
            ax=X+(bx<W*.5f?w:0);ay=Y+ht*.56f;
            bend=ay;
            bx2=ax+(bx<W*.5f?1:-1)*22*s;
        }
        float r=ease(dt/.33f);
        float px=x+(bx2-x)*r,py=y+(bend-y)*r;
        auto path=[&](float a,float b,float c,float d){
            line(a,b,c,d,6.8f*s,deep,.62f*alpha);
            line(a,b,c,d,3.3f*s,ice,.93f*alpha);
            line(a,b,c,d,1.32f*s,snow,alpha);
        };
        path(x,y,px,py);
        if(dt>.33f)path(bx2,bend,bx2+(ax-bx2)*ease((dt-.33f)*14),bend+(ay-bend)*ease((dt-.33f)*14));
        float pulse=fmodf(dt,1.4f)/1.4f;
        ring(x,y,s*(15+19*pulse),s*(13+19*pulse),ice,(1-pulse)*.83f*alpha);
        ring(x,y,14.5f*s,0,deep,alpha*.86f);
        ring(x,y,13*s,10.3f*s,ice,alpha);
        ring(x,y,6.5f*s,0,snow,alpha);
        float open=ease((dt-.17f)/.285f);
        if(open<.005f)return;
        int end=X+int(w*open);
        int cham=round(s*15.f);
        for(int i=0;i<ht;i++){
            int j0=max(0,cham-i),j1=w-max(0,cham-(ht-i));
            for(int j=j0;j<j1&&X+j<end;j++){
                float mix=float(j)/w;
                dot(X+j,Y+i,0x02162a,alpha*(.96f-mix*.115f));
                if(i==0||i==ht-1||j==j0||j==j1-1)dot(X+j,Y+i,ice,alpha*.78f);
            }
        }
        rect(X+cham,Y,int(min(w*open,w*.39f)),max(2,int(4*s)),ice,alpha);
        if(open<.99f)rect(end-1,Y+2,int(4*s)+1,ht-4,snow,alpha*(1-open*.6f));
        int ey=Y+int(18*s),ny=ey+en.h+int(12*s);
        float ta=ease((dt-.265f)/.185f)*alpha;
        if(ta<=0)return;
        text(en,X+pad,ey,ice,ta,end-pad/2);
        text(name,X+pad,ny,snow,ta,end-pad/2);
        if(note.h)text(note,X+pad,ny+name.h+round(13*s),0xc7f5ff,ta,end-pad/2);
        if(open>.97f){
            for(int i=0;i<3;i++){
                float rx=X+w-19*s-i*8*s;
                line(rx,ey,rx-4*s,ey+en.h,3*s,i==0?amber:ice,alpha*(i==0?1.f:.48f));
            }
            ring(ax,ay,4.3f*s,0,ice,alpha);
        }
    }
    void poster(){
        const float cy=mobile?.247f*H:.169f*H;
        const int cx=W/2;
        float fadeEnd=mobile?.464f*H:.398f*H;
        for(int i=0;i<H;i++){
            float b=(mobile?.93f:.9f)*(1-ease((i/fadeEnd-.28f)/.72f));
            b=max(b,ease((i*1.f/H-.835f)/.19f)*.59f);
            if(b<=.002f)continue;
            rect(0,i,W,1,deep,b);
            if(i<fadeEnd){
                float g=(1-ease(i/fadeEnd))*.078f;
                if(i%int(46*s)==0)rect(0,i,W,1,ice,g);
                for(int x=cx%int(46*s);x<W;x+=int(46*s))dot(x,i,ice,g);
            }
        }
        auto &cn=typeImg("飞越杭电",round((mobile?155:138)*s),false,int(17*s));
        auto &school=typeImg("杭州电子科技大学  ·  下沙校区",lround((mobile?39:33)*s),false,int(4*s));
        auto &en=typeImg("H D U     /     X I A S H A",lround((mobile?30:23)*s),true,int(2*s));
        int ny=round(cy-cn.h*.5f);
        text(cn,cx-cn.w/2+3,ny+5,deep,.57f);
        text(cn,cx-cn.w/2,ny,snow,1);
        int ty=ny-school.h-int((mobile?49:30)*s),by=ny+cn.h+int((mobile?53:31)*s);
        text(school,cx-school.w/2,ty,ice,1);
        text(en,cx-en.w/2,by,snow,1);
        for(int j:{-1,1}){
            int h=by+en.h/2;
            line(cx+j*(en.w/2+27*s),h,cx+j*(cn.w/2-6*s),h,2.3*s,ice,.96);
            ring(cx+j*(cn.w/2-6*s),h,5*s,0,amber,1);
        }
    }
    void title(bool last){
        float elapsed=last?t-84.35f:t;
        float a=last?ease(elapsed/.7f):(.86f+.14f*ease(t*6))*ease((3.18f-t)/.68f);
        if(a<.001f)return;
        float cy=last?(mobile?.184f:.113f)*H:.48f*H;
        int px=round((last?(mobile?82:76):136)*s);
        auto &cn=typeImg(last?"杭州电子科技大学":"飞越杭电",px,false,int((last?4:17)*s));
        auto &caption=typeImg(last?"HANGZHOU DIANZI UNIVERSITY":"H D U    /    X I A S H A",round((last?23:27)*s),true,int((last?5:2)*s));
        int cx=W/2;
        int y=round(cy-cn.h*.5f+(1-a)*18*s);
        int capY=y+cn.h+int(32*s);
        int mid=capY+caption.h/2;
        float hh=(last?205:320)*s,hw=(cn.w/2+340*s);
        if(last){
            for(int row=0;row<H*.42f;row++){
                float dark=a*(mobile?.92f:.87f)*(1.-ease((row/float(H)-(mobile?.1f:0.f))/(mobile?.304f:.37f)));
                rect(0,row,W,1,deep,dark);
            }
        }else for(int i=max(0,int(cy-hh*1.58f));i<min(H,int(cy+hh*1.58f));i++){
            float y2=(i-cy)/hh;
            for(int j=max(0,int(cx-hw*1.5f));j<min(W,int(cx+hw*1.5f));j++){
                float x2=(j-cx)/hw;
                float d=sat(1.13f-.68f*(y2*y2+x2*x2));
                dot(j,i,0x031731,ease(d)*a*(last?.76f:.81f));
            }
        }
        if(!last){
            auto &tag=typeImg("杭州电子科技大学   ·   下沙校区",int(33*s),false,int(3*s));
            text(tag,cx-tag.w/2,y-int(41*s)-tag.h,snow,a);
        }
        text(cn,cx-cn.w/2+2,y+3,deep,.44f*a);
        text(cn,cx-cn.w/2,y,snow,a);
        text(caption,cx-caption.w/2,capY,ice,a);
        for(int j:{-1,1}){
            float x0=cx+j*(caption.w*.5f+26*s);
            float x1=x0+j*(last?54.f:122.f)*s*(last?a:.55f+.45f*ease(t));
            line(x0,mid,x1,mid,2.25f*s,ice,a);
            ring(x1,mid,4*s,0,amber,a);
        }
    }
};
}
void titles(vector<unsigned char>& pixels,int W,int H,Cam c,float sec){
    using namespace CampusTitles;
    init();Page page{pixels.data(),W,H,min(W,H)/1080.f,sec};
    if(enabled("HDU_POSTER")){page.poster();return;}
    if(sec<3.2f)page.title(false);
    if(sec>84.3f)page.title(true);
    for(auto &m:marks)page.mark(m,c);
}





