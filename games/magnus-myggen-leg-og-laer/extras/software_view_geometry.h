#ifndef MM1_VIEW_GEOMETRY_H
#define MM1_VIEW_GEOMETRY_H
/* Presentation only: the source framebuffer always remains 640x480. */
typedef struct { int x,y,w,h; } Rect;
static inline Rect fit(int w, int h) {
    Rect r={0,0,w,h};
    if ((long long)w*480 > (long long)h*640) r.w=(int)((long long)h*640/480);
    else r.h=(int)((long long)w*480/640);
    if(r.w<1) r.w=1;
    if(r.h<1) r.h=1;
    r.x=(w-r.w)/2; r.y=(h-r.h)/2;
    return r;
}
static inline int point(Rect r,int px,int py,int *x,int *y) {
    int inside=px>=r.x && py>=r.y && px<r.x+r.w && py<r.y+r.h;
    px=px<r.x?0:(px>=r.x+r.w?r.w-1:px-r.x);
    py=py<r.y?0:(py>=r.y+r.h?r.h-1:py-r.y);
    *x=(int)((long long)px*640/r.w); *y=(int)((long long)py*480/r.h);
    return inside;
}
#endif
