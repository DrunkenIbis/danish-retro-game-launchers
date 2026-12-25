/* CPU-only X11 fixed-framebuffer presenter. No game code or GPU dependency. */
#define _POSIX_C_SOURCE 200809L
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/keysym.h>
#include <dlfcn.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "software_view_geometry.h"
static volatile sig_atomic_t running=1;
static void stop(int s) { (void)s; running=0; }
static int (*motion)(Display*,int,int,int,unsigned long);
static int (*button)(Display*,unsigned int,Bool,unsigned long);
static int (*key)(Display*,unsigned int,Bool,unsigned long);
static unsigned char held[256],buttons[256];
static void release(Display *d) {
    for(int k=0;k<256;k++) {
        if(held[k]) {key(d,held[k],False,0);held[k]=0;}
        if(buttons[k]) {button(d,k,False,0);buttons[k]=0;}
    }
    XFlush(d);
}
int main(int argc,char **argv) {
    if(argc!=3) {fprintf(stderr,"Usage: software-view INNER_DISPLAY INNER_AUTH\n");return 2;}
    Display *outer=XOpenDisplay(NULL);
    if(!outer) {fprintf(stderr,"Cannot open outer X11 display\n");return 1;}
    setenv("XAUTHORITY",argv[2],1);
    Display *inner=XOpenDisplay(argv[1]);
    if(!inner) {fprintf(stderr,"Cannot open authenticated inner X11 display\n");return 1;}
    if(DisplayWidth(inner,DefaultScreen(inner))!=640 || DisplayHeight(inner,DefaultScreen(inner))!=480) {
        fprintf(stderr,"Inner framebuffer must remain 640x480\n");return 1;
    }
    void *lib=dlopen("libXtst.so.6",RTLD_NOW|RTLD_LOCAL);
    if(!lib) {fprintf(stderr,"Missing XTest: %s\n",dlerror());return 1;}
    *(void **)(&motion)=dlsym(lib,"XTestFakeMotionEvent");
    *(void **)(&button)=dlsym(lib,"XTestFakeButtonEvent");
    *(void **)(&key)=dlsym(lib,"XTestFakeKeyEvent");
    int opcode,event,error;
    if(!motion || !button || !key || !XQueryExtension(inner,"XTEST",&opcode,&event,&error)) return 1;
    int screen=DefaultScreen(outer),width=640,height=480;
    Window w=XCreateSimpleWindow(outer,RootWindow(outer,screen),0,0,width,height,0,0,0);
    XStoreName(outer,w,"Magnus & Myggen - skalerbart vindue");
    XClassHint cls={"mm1-software-view","MM1SoftwareView"};XSetClassHint(outer,w,&cls);
    XSizeHints hints={0};hints.flags=PMinSize;hints.min_width=320;hints.min_height=240;XSetWMNormalHints(outer,w,&hints);
    Atom close_atom=XInternAtom(outer,"WM_DELETE_WINDOW",False);
    XSetWMProtocols(outer,w,&close_atom,1);
    XSelectInput(outer,w,ExposureMask|StructureNotifyMask|PointerMotionMask|ButtonPressMask|ButtonReleaseMask|KeyPressMask|KeyReleaseMask|FocusChangeMask);
    XMapWindow(outer,w);XFlush(outer);
    GC gc=XCreateGC(outer,w,0,NULL);
    XImage *dst=NULL;
    signal(SIGTERM,stop);signal(SIGINT,stop);
    printf("WINDOW %lu\n",w);fflush(stdout);
    while(running) {
        Rect r=fit(width,height);
        for(int n=0;n<256 && XPending(outer);n++) {
            XEvent e;XNextEvent(outer,&e);
            if(e.type==ConfigureNotify) {
                int nw=e.xconfigure.width,nh=e.xconfigure.height;
                if(nw<1 || nh<1 || nw>8192 || nh>8192 || (long long)nw*nh>32000000) {running=0;break;}
                if(nw!=width || nh!=height) {
                    width=nw;height=nh;
                    if(dst) {XDestroyImage(dst);dst=NULL;}
                    r=fit(width,height);
                }
            } else if(e.type==MotionNotify || e.type==ButtonPress || e.type==ButtonRelease) {
                int x,y,px=e.type==MotionNotify?e.xmotion.x:e.xbutton.x;
                int py=e.type==MotionNotify?e.xmotion.y:e.xbutton.y;
                int inside=point(r,px,py,&x,&y);
                motion(inner,DefaultScreen(inner),x,y,0);
                if(e.type!=MotionNotify && e.xbutton.button<256) {
                    unsigned b=e.xbutton.button;
                    if(e.type==ButtonPress && inside) {button(inner,b,True,0);buttons[b]=1;}
                    if(e.type==ButtonRelease && buttons[b]) {button(inner,b,False,0);buttons[b]=0;}
                }
            } else if(e.type==KeyPress || e.type==KeyRelease) {
                unsigned c=e.xkey.keycode;
                if(c<256) {
                    if(e.type==KeyPress) {
                        KeySym sym=XLookupKeysym(&e.xkey,0);
                        unsigned mapped=XKeysymToKeycode(inner,sym);
                        if(mapped) {key(inner,mapped,True,0);held[c]=(unsigned char)mapped;}
                    } else if(held[c]) {key(inner,held[c],False,0);held[c]=0;}
                }
            } else if(e.type==FocusOut) release(inner);
            else if(e.type==ClientMessage && (Atom)e.xclient.data.l[0]==close_atom) {
                /* Route close through the game's own confirmation/save flow. */
                release(inner);unsigned esc=XKeysymToKeycode(inner,XK_Escape);
                key(inner,esc,True,0);key(inner,esc,False,0);
            } else if(e.type==DestroyNotify) running=0;
        }
        XFlush(inner);
        if(!running) break;
        XImage *src=XGetImage(inner,DefaultRootWindow(inner),0,0,640,480,AllPlanes,ZPixmap);
        if(!src) {fprintf(stderr,"Inner framebuffer unavailable\n");break;}
        int indexed=src->depth==8 && src->bits_per_pixel==8 && DefaultVisual(inner,DefaultScreen(inner))->class==PseudoColor;
        if(!dst) {
            dst=XCreateImage(outer,DefaultVisual(outer,screen),DefaultDepth(outer,screen),ZPixmap,0,NULL,width,height,32,0);
            if(!dst || dst->bits_per_pixel!=32 || (!indexed && (src->bits_per_pixel!=32 || src->byte_order!=dst->byte_order || src->red_mask!=dst->red_mask || src->green_mask!=dst->green_mask || src->blue_mask!=dst->blue_mask))) {
                fprintf(stderr,"Unsupported X11 pixel format (requires matching 32-bit TrueColor storage)\n");XDestroyImage(src);running=0;break;
            }
            dst->data=calloc((size_t)dst->bytes_per_line,height);
            if(!dst->data) {XDestroyImage(src);running=0;break;}
            fprintf(stderr,"PRESENT %dx%d viewport=%d,%d %dx%d inner=640x480\n",width,height,r.x,r.y,r.w,r.h);
        }
        uint32_t palette[256];
        if(indexed) {
            int count=0;Colormap *installed=XListInstalledColormaps(inner,DefaultRootWindow(inner),&count);
            Colormap map=count>0?installed[0]:DefaultColormap(inner,DefaultScreen(inner));
            XColor colors[256];for(int c=0;c<256;c++)colors[c].pixel=c;
            XQueryColors(inner,map,colors,256);if(installed)XFree(installed);
            unsigned long masks[3]={dst->red_mask,dst->green_mask,dst->blue_mask};
            for(int c=0;c<256;c++) {
                unsigned values[3]={colors[c].red,colors[c].green,colors[c].blue};palette[c]=0;
                for(int channel=0;channel<3;channel++) {
                    unsigned shift=0;unsigned long mask=masks[channel];
                    if(!mask)continue;
                    while(!(mask&1)){mask>>=1;shift++;}
                    palette[c]|=(uint32_t)(((unsigned long)values[channel]*mask/65535)<<shift);
                }
            }
        }
        for(int y=0;y<r.h;y++) {
            unsigned char *row=(unsigned char*)src->data+(size_t)(y*480/r.h)*src->bytes_per_line;
            uint32_t *from=(uint32_t*)row;
            uint32_t *to=(uint32_t*)(dst->data+(size_t)(r.y+y)*dst->bytes_per_line)+r.x;
            for(int x=0;x<r.w;x++) to[x]=indexed?palette[row[x*640/r.w]]:from[x*640/r.w];
        }
        XPutImage(outer,w,gc,dst,0,0,0,0,width,height);XFlush(outer);XDestroyImage(src);
        struct timespec delay={0,33000000};nanosleep(&delay,NULL);
    }
    release(inner);
    if(dst) XDestroyImage(dst);
    XFreeGC(outer,gc);XDestroyWindow(outer,w);XCloseDisplay(inner);XCloseDisplay(outer);dlclose(lib);
    return 0;
}
