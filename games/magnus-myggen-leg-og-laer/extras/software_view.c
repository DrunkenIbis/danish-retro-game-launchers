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
/* Stable XFixes client ABI (runtime loaded, like XTest; no SDK required).
 * Pixels are native unsigned longs containing premultiplied 0xAARRGGBB. */
typedef struct {
    short x,y;
    unsigned short width,height,xhot,yhot;
    unsigned long cursor_serial;
    unsigned long *pixels;
    Atom atom;
    const char *name;
} CursorImage;
static CursorImage *(*cursor_image)(Display*);
static Bool (*fixes_version)(Display*,int*,int*);
static unsigned char held[256],buttons[256];
static void paint_cursor(XImage *dst,Rect r,const CursorImage *c,int px,int py) {
    int left=px-(int)c->xhot*r.w/640,top=py-(int)c->yhot*r.h/480;
    int cw=((int)c->width*r.w+639)/640,ch=((int)c->height*r.h+479)/480;
    unsigned long masks[3]={dst->red_mask,dst->green_mask,dst->blue_mask};
    for(int y=0;y<ch;y++) {
        int dy=top+y;
        if(dy<r.y || dy>=r.y+r.h)continue;
        for(int x=0;x<cw;x++) {
            int dx=left+x;
            if(dx<r.x || dx>=r.x+r.w)continue;
            uint32_t argb=(uint32_t)c->pixels[(size_t)(y*480/r.h)*c->width+x*640/r.w];
            unsigned a=argb>>24;
            if(!a)continue;
            unsigned long before=XGetPixel(dst,dx,dy),after=before;
            for(int channel=0;channel<3;channel++) {
                unsigned shift=0;unsigned long mask=masks[channel];
                if(!mask)continue;
                while(!(mask&1)){mask>>=1;shift++;}
                unsigned old=(unsigned)(((before&masks[channel])>>shift)*255/mask);
                unsigned value=((argb>>(16-channel*8))&255)+(old*(255-a)+127)/255;
                if(value>255)value=255;
                after=(after&~masks[channel])|((value*mask/255)<<shift);
            }
            XPutPixel(dst,dx,dy,after);
        }
    }
}
static void release(Display *d) {
    for(int k=0;k<256;k++) {
        if(held[k]) {key(d,held[k],False,0);held[k]=0;}
        if(buttons[k]) {button(d,k,False,0);buttons[k]=0;}
    }
    XFlush(d);
}
/* Native fallback stays in this event loop: no child-process/modal wait.
 * First X preserves the game's save flow. Repeated X only offers a choice;
 * neither a timeout nor another titlebar click can silently discard progress. */
static Rect close_box(int width,int height) {
    int w=width<580?width-20:560;
    return (Rect){(width-w)/2,(height-144)/2,w,144};
}
static int close_choice(Rect r,int x,int y) {
    int bw=(r.w-60)/2;
    if(y<r.y+96 || y>=r.y+128)return 0;
    if(x>=r.x+20 && x<r.x+20+bw)return 1;
    if(x>=r.x+r.w-20-bw && x<r.x+r.w-20)return 2;
    return 0;
}
static void close_dialog(Display *d,Window w,GC gc,Rect r) {
    int bw=(r.w-60)/2;
    XSetForeground(d,gc,0xeeeeee);XFillRectangle(d,w,gc,r.x,r.y,r.w,r.h);
    XSetForeground(d,gc,0);XDrawRectangle(d,w,gc,r.x,r.y,r.w-1,r.h-1);
    const char *lines[]={"Tvangsluk spillet?","Ikke-gemte fremskridt mistes.","Vaelg Annuller for at fortsaette."};
    for(int n=0;n<3;n++)XDrawString(d,w,gc,r.x+20,r.y+25+20*n,lines[n],(int)strlen(lines[n]));
    XDrawRectangle(d,w,gc,r.x+20,r.y+96,bw,32);
    XDrawRectangle(d,w,gc,r.x+r.w-20-bw,r.y+96,bw,32);
    XDrawString(d,w,gc,r.x+30,r.y+117,"Tvangsluk",9);
    XDrawString(d,w,gc,r.x+r.w-10-bw,r.y+117,"Annuller",8);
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
    void *fixes=dlopen("libXfixes.so.3",RTLD_NOW|RTLD_LOCAL);
    if(!fixes) {fprintf(stderr,"Missing XFixes cursor transport: %s\n",dlerror());return 1;}
    *(void **)(&cursor_image)=dlsym(fixes,"XFixesGetCursorImage");
    *(void **)(&fixes_version)=dlsym(fixes,"XFixesQueryVersion");
    int major=2,minor=0;
    if(!cursor_image || !fixes_version || !fixes_version(inner,&major,&minor) || major<2) {
        fprintf(stderr,"Inner XFixes >=2 cursor transport required\n");return 1;
    }
    int screen=DefaultScreen(outer),width=640,height=480;
    Window w=XCreateSimpleWindow(outer,RootWindow(outer,screen),0,0,width,height,0,0,0);
    XStoreName(outer,w,"Magnus & Myggen - skalerbart vindue");
    XClassHint cls={"mm1-software-view","MM1SoftwareView"};XSetClassHint(outer,w,&cls);
    XSizeHints hints={0};hints.flags=PMinSize;hints.min_width=320;hints.min_height=240;XSetWMNormalHints(outer,w,&hints);
    Atom close_atom=XInternAtom(outer,"WM_DELETE_WINDOW",False);
    Atom protocols=XInternAtom(outer,"WM_PROTOCOLS",False);
    XSetWMProtocols(outer,w,&close_atom,1);
    XSelectInput(outer,w,ExposureMask|StructureNotifyMask|PointerMotionMask|ButtonPressMask|ButtonReleaseMask|KeyPressMask|KeyReleaseMask|FocusChangeMask);
    char zero=0;XColor black={0};
    Pixmap blank=XCreateBitmapFromData(outer,w,&zero,1,1);
    Cursor hidden=XCreatePixmapCursor(outer,blank,blank,&black,&black,0,0);
    XFreePixmap(outer,blank);
    int focused=0,cursor_hidden=0,last_x=-1,last_y=-1;
    int close_requested=0,confirm_close=0,confirm_press=0,forced_exit=0;
    XMapWindow(outer,w);XFlush(outer);
    GC gc=XCreateGC(outer,w,0,NULL);
    XImage *dst=NULL;
    signal(SIGTERM,stop);signal(SIGINT,stop);
    printf("WINDOW %lu\n",w);fflush(stdout);
    while(running) {
        Rect r=fit(width,height);
        for(int n=0;n<256 && XPending(outer);n++) {
            XEvent e;XNextEvent(outer,&e);
            if(confirm_close && (e.type==ButtonPress || e.type==ButtonRelease || e.type==MotionNotify || e.type==KeyPress || e.type==KeyRelease)) {
                if(e.type==ButtonPress && e.xbutton.button==1)
                    confirm_press=close_choice(close_box(width,height),e.xbutton.x,e.xbutton.y);
                else if(e.type==ButtonRelease && e.xbutton.button==1) {
                    int choice=close_choice(close_box(width,height),e.xbutton.x,e.xbutton.y);
                    if(choice && choice==confirm_press) {
                        if(choice==1) {forced_exit=1;running=0;}
                        else {confirm_close=0;close_requested=0;}
                    }
                    confirm_press=0;
                } else if(e.type==KeyPress && XLookupKeysym(&e.xkey,0)==XK_Escape) {
                    confirm_close=0;close_requested=0;confirm_press=0;
                }
                continue;
            }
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
                motion(inner,DefaultScreen(inner),x,y,0);last_x=x;last_y=y;
                if(e.type!=MotionNotify && e.xbutton.button<256) {
                    unsigned b=e.xbutton.button;
                    if(e.type==ButtonPress && inside) {close_requested=0;button(inner,b,True,0);buttons[b]=1;}
                    if(e.type==ButtonRelease && buttons[b]) {button(inner,b,False,0);buttons[b]=0;}
                }
            } else if(e.type==KeyPress || e.type==KeyRelease) {
                unsigned c=e.xkey.keycode;
                if(c<256) {
                    if(e.type==KeyPress) {
                        close_requested=0;
                        KeySym sym=XLookupKeysym(&e.xkey,0);
                        unsigned mapped=XKeysymToKeycode(inner,sym);
                        if(mapped) {key(inner,mapped,True,0);held[c]=(unsigned char)mapped;}
                    } else if(held[c]) {key(inner,held[c],False,0);held[c]=0;}
                }
            } else if(e.type==FocusOut) {focused=0;confirm_press=0;release(inner);}
            else if(e.type==FocusIn) focused=1;
            else if(e.type==ClientMessage && e.xclient.window==w && e.xclient.message_type==protocols && e.xclient.format==32 && (Atom)e.xclient.data.l[0]==close_atom) {
                release(inner);
                if(close_requested) {confirm_close=1;confirm_press=0;}
                else {
                    close_requested=1;
                    unsigned esc=XKeysymToKeycode(inner,XK_Escape);
                    key(inner,esc,True,0);key(inner,esc,False,0);
                }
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
        /* XGetImage omits the X server cursor. Sample the ORIGINAL inner
         * cursor each frame (also catches animation/blank ShowCursor state),
         * then composite at the real outer hotspot, not a quantized position.
         * Poll pointer so resize/stationary focus changes cannot leave ghosts. */
        Window root_return,child_return;int rx,ry,px,py,ix,iy;unsigned state;
        int active=!confirm_close && focused && XQueryPointer(outer,w,&root_return,&child_return,&rx,&ry,&px,&py,&state)
                   && point(r,px,py,&ix,&iy);
        if(active!=cursor_hidden) {
            if(active)XDefineCursor(outer,w,hidden);else XUndefineCursor(outer,w);
            cursor_hidden=active;
        }
        if(active) {
            /* Resize can change input mapping without a MotionNotify. */
            if(ix!=last_x || iy!=last_y) {
                motion(inner,DefaultScreen(inner),ix,iy,0);last_x=ix;last_y=iy;
            }
            XSync(inner,False);
            CursorImage *c=cursor_image(inner);
            if(!c) {fprintf(stderr,"Inner cursor image unavailable\n");XDestroyImage(src);running=0;break;}
            paint_cursor(dst,r,c,px,py);XFree(c);
        }
        XPutImage(outer,w,gc,dst,0,0,0,0,width,height);
        if(confirm_close)close_dialog(outer,w,gc,close_box(width,height));
        XFlush(outer);XDestroyImage(src);
        struct timespec delay={0,33000000};nanosleep(&delay,NULL);
    }
    release(inner);
    if(dst) XDestroyImage(dst);
    XFreeCursor(outer,hidden);XFreeGC(outer,gc);XDestroyWindow(outer,w);XCloseDisplay(inner);XCloseDisplay(outer);dlclose(fixes);dlclose(lib);
    return forced_exit?75:0;
}
