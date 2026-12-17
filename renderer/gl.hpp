#define NOMINMAX
#include <windows.h>
#include <GL/gl.h>
#include <GL/glext.h>
#include <cstdlib>
#include <cstdio>
extern "C" { __declspec(dllexport) DWORD NvOptimusEnablement = 1; }
void setup(){
 HWND win=CreateWindowA("STATIC","Campus render",WS_POPUP,0,0,16,16,0,0,GetModuleHandle(0),0);
 HDC dc=GetDC(win);PIXELFORMATDESCRIPTOR p={};
 p.nSize=sizeof(p);p.nVersion=1;p.dwFlags=PFD_DRAW_TO_WINDOW|PFD_SUPPORT_OPENGL|PFD_DOUBLEBUFFER;
 p.iPixelType=PFD_TYPE_RGBA;p.cColorBits=32;p.cDepthBits=24;
 SetPixelFormat(dc,ChoosePixelFormat(dc,&p),&p);wglMakeCurrent(dc,wglCreateContext(dc));
 fprintf(stderr,"%s %s\n",glGetString(GL_RENDERER),glGetString(GL_VERSION));
}

