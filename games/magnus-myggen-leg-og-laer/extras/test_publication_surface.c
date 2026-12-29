#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
/* Evidence I/O failure is distinct from window/upload failures (2, 3, 4). */
static FILE *open_evidence(const char *path,const char *mode){FILE*f=fopen(path,mode);if(!f)exit(10);return f;}
static void close_evidence(FILE*f,int written){int closed=fclose(f);if(!written||closed!=0)exit(10);}
static void pump(void){MSG m;while(PeekMessageA(&m,0,0,0,PM_REMOVE)){TranslateMessage(&m);DispatchMessageA(&m);}}
static LRESULT CALLBACK proc(HWND h,UINT m,WPARAM w,LPARAM l){if(m==WM_PAINT){PAINTSTRUCT p;BeginPaint(h,&p);EndPaint(h,&p);return 0;}return DefWindowProcA(h,m,w,l);}
static void mark(const char*s){FILE*f=open_evidence("C:\\stage.txt","w");int ok=fprintf(f,"%s\n",s)>=0;close_evidence(f,ok);}
int main(void){
 WNDCLASSA wc={0};HWND a,b;HDC da,db,mem;HBITMAP bm,old;BITMAPINFO bi={0};BITMAPFILEHEADER bf={0};void *bits;DWORD pixels[320*240];RECT ra={0,0,320,240},rb={0,0,160,120};HBRUSH gray,red;DWORD t,e;FILE*f;int x,y,n;
 wc.lpfnWndProc=proc;wc.hInstance=GetModuleHandleA(0);wc.lpszClassName="TargetSurfaceFixture";RegisterClassA(&wc);
 a=CreateWindowA(wc.lpszClassName,"Owned Publication Fixture",WS_POPUP|WS_VISIBLE,40,40,320,240,0,0,wc.hInstance,0);
 b=CreateWindowA(wc.lpszClassName,"Owned Unrelated Window",WS_POPUP|WS_VISIBLE,400,40,160,120,0,0,wc.hInstance,0);if(!a||!b)return 2;
 da=GetDC(a);db=GetDC(b);gray=CreateSolidBrush(RGB(128,128,128));red=CreateSolidBrush(RGB(220,20,40));FillRect(da,&ra,gray);FillRect(db,&rb,gray);
 t=GetTickCount();do{pump();Sleep(5);}while(GetTickCount()-t<700);
 bi.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);bi.bmiHeader.biWidth=320;bi.bmiHeader.biHeight=-240;bi.bmiHeader.biPlanes=1;bi.bmiHeader.biBitCount=32;bi.bmiHeader.biCompression=BI_RGB;
 mem=CreateCompatibleDC(da);bm=CreateDIBSection(mem,&bi,DIB_RGB_COLORS,&bits,0,0);old=SelectObject(mem,bm);
 for(y=0;y<240;y++)for(x=0;x<320;x++)pixels[y*320+x]=((x/40)%2?0x00df2311:0x0013adf1)^((y/40)%2?0x00406080:0);
 FillRect(db,&rb,red); /* Unrelated pending output must remain pending. */
 SetLastError(0x1234);n=SetDIBitsToDevice(mem,0,0,320,240,0,0,0,240,pixels,&bi,DIB_RGB_COLORS);e=GetLastError();if(n!=240)return 3;
 bf.bfType=0x4d42;bf.bfOffBits=sizeof(bf)+sizeof(BITMAPINFOHEADER);bf.bfSize=bf.bfOffBits+sizeof(pixels);
 f=open_evidence("C:\\dc.bmp","wb");{int ok=fwrite(&bf,sizeof(bf),1,f)==1;ok=(fwrite(&bi.bmiHeader,sizeof(BITMAPINFOHEADER),1,f)==1)&&ok;ok=(fwrite(bits,sizeof(pixels),1,f)==1)&&ok;close_evidence(f,ok);}
 f=open_evidence("C:\\api.txt","w");{int ok=fprintf(f,"memory_result=%d error=%lu\n",n,(unsigned long)e)>=0;close_evidence(f,ok);}
 mark("memory");Sleep(1800);
 SetLastError(0x1234);n=SetDIBitsToDevice(da,0,0,320,240,0,0,0,240,pixels,&bi,DIB_RGB_COLORS);e=GetLastError();if(n!=240)return 4;
 f=open_evidence("C:\\api.txt","a");{int ok=fprintf(f,"window_result=%d error=%lu\n",n,(unsigned long)e)>=0;close_evidence(f,ok);}
 mark("target");Sleep(1800);pump();mark("finalpump");Sleep(1000);
 SelectObject(mem,old);DeleteObject(bm);DeleteDC(mem);ReleaseDC(a,da);ReleaseDC(b,db);DeleteObject(gray);DeleteObject(red);DestroyWindow(a);DestroyWindow(b);mark("done");return 0;
}
