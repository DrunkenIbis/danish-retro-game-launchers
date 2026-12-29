/* Ordinary GDI fixture: exclusively self-created DCs and bitmaps. */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const WCHAR text[]=L"Hmm, lad mig se - det er jo et brev til Frode Flagermus...";
/* Public d3dkmthk.h ABI, documented by Microsoft Learn. */
typedef struct {void *memory;UINT format,width,height,pitch;HDC device;PALETTEENTRY *colors;HDC dc;HANDLE bitmap;} CREATE_MEMORY;
typedef struct {HDC dc;HANDLE bitmap;} DESTROY_MEMORY;
typedef LONG (WINAPI *create_fn)(CREATE_MEMORY*);
typedef LONG (WINAPI *destroy_fn)(const DESTROY_MEMORY*);
static int memory_test(FILE*f,HDC screen) {
 create_fn create=(create_fn)(void*)GetProcAddress(GetModuleHandleA("gdi32.dll"),"D3DKMTCreateDCFromMemory");
 destroy_fn destroy=(destroy_fn)(void*)GetProcAddress(GetModuleHandleA("gdi32.dll"),"D3DKMTDestroyDCFromMemory");
 if(!create||!destroy){fprintf(f,"P8 BLOCKED missing documented entrypoint\n");return 1;}
 BYTE *bits=calloc(640,480);PALETTEENTRY colors[256]={0};
 if(!bits)return 1;
 for(int i=1;i<256;i++){colors[i].peGreen=i;colors[i].peBlue=i;}
 CREATE_MEMORY req={bits,0x29,640,480,640,screen,colors,0,0};
 LONG status=create(&req);fprintf(f,"P8 create_status=%08lx\n",status);
 if(status||!bits){free(bits);return 1;}
 int failures=0;
 HFONT font=CreateFontW(-12,0,0,0,700,0,0,0,ANSI_CHARSET,OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,DEFAULT_QUALITY,DEFAULT_PITCH,L"Liberation Sans");HGDIOBJ oldfont=SelectObject(req.dc,font);
 SetTextAlign(req.dc,TA_BASELINE|TA_LEFT);SetBkMode(req.dc,TRANSPARENT);
 struct {WORD version,count;PALETTEENTRY entries[256];} logical_palette={0x300,256,{{0}}};
 memcpy(logical_palette.entries,colors,sizeof(colors));HPALETTE pal=CreatePalette((LOGPALETTE*)&logical_palette),oldpal=NULL;
 for(int mode=0;mode<5;mode++) {
  if(mode==3){oldpal=SelectPalette(req.dc,pal,FALSE);RealizePalette(req.dc);}
  memset(bits,0,640*480);SetTextColor(req.dc,mode==4?0x10ff00fe:mode==0?RGB(0,255,255):mode==1?PALETTERGB(0,255,255):PALETTEINDEX(255));
  BOOL ok=ExtTextOutW(req.dc,28,402,0x1000,NULL,text,lstrlenW(text),NULL);GdiFlush();
  int raw=0,logical=0;for(int i=0;i<640*480;i++)if(bits[i])raw++;
  for(int y=380;y<415;y++)for(int x=20;x<400;x++)if(GetPixel(req.dc,x,y)!=0)logical++;
  fprintf(f,"P8 color_mode=%d text_ok=%d raw_changed=%d logical_changed=%d\n",mode,ok,raw,logical);
  if(mode==4) {
   int minrow=480,maxrow=-1;for(int y=0;y<480;y++)for(int x=0;x<640;x++)if(bits[y*640+x]){if(y<minrow)minrow=y;if(y>maxrow)maxrow=y;}
   fprintf(f,"P8 DIBINDEX raw_rows=%d,%d\n",minrow,maxrow);
   struct {BITMAPINFOHEADER h;WORD indices[256];} upload={0};upload.h.biSize=sizeof(upload.h);upload.h.biWidth=640;upload.h.biPlanes=1;upload.h.biBitCount=8;upload.h.biClrUsed=256;
   for(int i=0;i<256;i++)upload.indices[i]=i;
   HDC target=CreateCompatibleDC(screen);HBITMAP target_bm=CreateCompatibleBitmap(screen,640,480);HGDIOBJ oldbm=SelectObject(target,target_bm);HPALETTE targetpal=SelectPalette(target,pal,FALSE);RealizePalette(target);
   for(int sign=0;sign<2;sign++){
    upload.h.biHeight=sign?-480:480;PatBlt(target,0,0,640,480,BLACKNESS);
    int copied=SetDIBitsToDevice(target,19,250,600,225,19,5,0,480,bits,(BITMAPINFO*)&upload,DIB_PAL_COLORS);GdiFlush();
    int visible=0;for(int y=391;y<406;y++)for(int x=28;x<614;x++)if(GetPixel(target,x,y)!=0)visible++;
    fprintf(f,"P8 exact_upload height=%ld retval=%d subtitle_pixels=%d\n",upload.h.biHeight,copied,visible);
   }
   SelectPalette(target,targetpal,FALSE);SelectObject(target,oldbm);DeleteObject(target_bm);DeleteDC(target);
  }
  /* Mode 2 has no matching selected logical palette: observational only. */
  if(!ok||(mode!=2 && (!raw||!logical)))failures++;
 }
 if(oldpal)SelectPalette(req.dc,oldpal,FALSE);
 DeleteObject(pal);
 SelectObject(req.dc,oldfont);DeleteObject(font);DESTROY_MEMORY end={req.dc,req.bitmap};status=destroy(&end);fprintf(f,"P8 destroy_status=%08lx\n",status);free(bits);return failures+(status!=0);
}
int main(void) {
 FILE *f=fopen("C:\\TEXTRESULT.TXT","w"); if(!f)return 90;
 HDC screen=GetDC(NULL); int failures=0;
 fprintf(f,"screen_bpp=%d\n",GetDeviceCaps(screen,BITSPIXEL));
 for(int kind=0;kind<6;kind++) for(int clipped=0;clipped<2;clipped++) {
  int depths[]={1,4,8,24,32,0},bpp=depths[kind];
  HDC dc=CreateCompatibleDC(screen),dst=CreateCompatibleDC(screen);
  struct {BITMAPINFOHEADER h; RGBQUAD c[256];} info={0};
  info.h.biSize=sizeof(info.h);info.h.biWidth=640;info.h.biHeight=-480;info.h.biPlanes=1;info.h.biBitCount=bpp;info.h.biCompression=BI_RGB;
  if(bpp<=8 && bpp){info.h.biClrUsed=1u<<bpp;for(unsigned i=0;i<info.h.biClrUsed;i++){info.c[i].rgbBlue=info.c[i].rgbGreen=255*i/(info.h.biClrUsed-1);info.c[i].rgbRed=0;}}
  void *bits=NULL;HBITMAP bm=bpp?CreateDIBSection(screen,(BITMAPINFO*)&info,DIB_RGB_COLORS,&bits,NULL,0):CreateCompatibleBitmap(screen,640,480);
  HBITMAP out=CreateCompatibleBitmap(screen,640,480);if(!bm||!out){fprintf(f,"allocation_failed bpp=%d\n",bpp);failures++;continue;}
  HGDIOBJ old=SelectObject(dc,bm),oldout=SelectObject(dst,out);
  PatBlt(dc,0,0,640,480,BLACKNESS);PatBlt(dst,0,0,640,480,BLACKNESS);
  HFONT font=CreateFontW(-12,0,0,0,700,0,0,0,ANSI_CHARSET,OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,DEFAULT_QUALITY,DEFAULT_PITCH,L"Liberation Sans");HGDIOBJ oldfont=SelectObject(dc,font);
  SetTextAlign(dc,TA_BASELINE|TA_LEFT);SetBkMode(dc,TRANSPARENT);SetTextColor(dc,RGB(0,255,255));
  if(clipped)IntersectClipRect(dc,0,0,640,380);
  RECT clip;GetClipBox(dc,&clip);WCHAR face[128];GetTextFaceW(dc,128,face);SIZE extent;GetTextExtentPoint32W(dc,text,lstrlenW(text),&extent);
  BOOL ok=ExtTextOutW(dc,28,402,0x1000,NULL,text,lstrlenW(text),NULL);GdiFlush();
  int changed=0,copied=0;for(int y=380;y<415;y++)for(int x=20;x<400;x++)if(GetPixel(dc,x,y)!=RGB(0,0,0))changed++;
  BOOL blit=BitBlt(dst,0,0,640,480,dc,0,0,SRCCOPY);GdiFlush();
  for(int y=380;y<415;y++)for(int x=20;x<400;x++)if(GetPixel(dst,x,y)!=RGB(0,0,0))copied++;
  fprintf(f,"bpp=%d excluded_clip=%d text_ok=%d blit_ok=%d changed=%d copied=%d extent=%ld,%ld color=%08lx align=%u clip=%ld,%ld,%ld,%ld\n",bpp,clipped,ok,blit,changed,copied,extent.cx,extent.cy,GetTextColor(dc),GetTextAlign(dc),clip.left,clip.top,clip.right,clip.bottom);fflush(f);
  if(!ok||!blit||(!clipped && (!changed||copied!=changed))||(clipped && (changed||copied)))failures++;
  if(bpp==32&&!clipped){FILE*p=fopen("C:\\TEXTVISIBLE.PPM","wb");if(p){fprintf(p,"P6\n640 60\n255\n");for(int y=370;y<430;y++)for(int x=0;x<640;x++){COLORREF c=GetPixel(dst,x,y);fputc(GetRValue(c),p);fputc(GetGValue(c),p);fputc(GetBValue(c),p);}fclose(p);}}
  SelectObject(dc,oldfont);DeleteObject(font);SelectObject(dc,old);SelectObject(dst,oldout);DeleteObject(bm);DeleteObject(out);DeleteDC(dc);DeleteDC(dst);
 }
 failures+=memory_test(f,screen);ReleaseDC(NULL,screen);fprintf(f,"failures=%d\n",failures);fclose(f);return failures?1:0;
}
