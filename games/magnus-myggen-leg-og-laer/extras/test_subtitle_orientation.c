#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef WORD (WINAPI *load_fn)(LPCSTR);typedef DWORD (WINAPI *proc_fn)(WORD,LPCSTR);typedef DWORD (WINAPI *map_fn)(LPCVOID);typedef void (WINAPI *unmap_fn)(DWORD);typedef BOOL (WINAPI *call_fn)(DWORD,DWORD,DWORD,LPVOID,LPDWORD);typedef HANDLE (WINAPI *handle_fn)(WORD,int);
int main(void){
 FILE*f=fopen("C:\\TEXTRESULT.TXT","w");if(!f)return 90;
 HMODULE k=LoadLibraryA("krnl386.exe16");load_fn load=(load_fn)(void*)GetProcAddress(k,"LoadLibrary16");proc_fn proc=(proc_fn)(void*)GetProcAddress(k,"GetProcAddress16");map_fn map=(map_fn)(void*)GetProcAddress(k,"MapLS");unmap_fn unmap=(unmap_fn)(void*)GetProcAddress(k,"UnMapLS");call_fn call=(call_fn)(void*)GetProcAddress(k,"K32WOWCallback16Ex");handle_fn handle=(handle_fn)(void*)GetProcAddress(k,"K32WOWHandle32");if(!load||!proc||!map||!unmap||!call||!handle)return 91;
 WORD gdi=load("gdi.exe");DWORD create=proc(gdi,(LPCSTR)53),del=proc(gdi,(LPCSTR)68);int failures=0;
 HDC screen=GetDC(NULL);const WCHAR text[]=L"Hmm, lad mig se - det er jo et brev til Frode Flagermus...";
 for(int sign=0;sign<2;sign++){
  BITMAPINFO*info=calloc(1,sizeof(BITMAPINFOHEADER)+256*sizeof(RGBQUAD)+640*480);BYTE*bits=(BYTE*)&info->bmiColors[256];info->bmiHeader.biSize=40;info->bmiHeader.biWidth=640;info->bmiHeader.biHeight=sign?-480:480;info->bmiHeader.biPlanes=1;info->bmiHeader.biBitCount=8;info->bmiHeader.biClrUsed=256;
  for(int i=1;i<256;i++){info->bmiColors[i].rgbGreen=i;info->bmiColors[i].rgbBlue=i;}
  DWORD sm=map(info),sd=map("DIRDIB"),args[4]={sm,0,0,sd},rv=0;BOOL called=call(create,0,sizeof(args),args,&rv);WORD dc16=LOWORD(rv);HDC dc=(HDC)handle(dc16,4);if(!called||!dc){fprintf(f,"create_failed\n");return 92;}
  HFONT font=CreateFontW(-12,0,0,0,700,0,0,0,0,0,0,0,0,L"Liberation Sans");HGDIOBJ oldfont=SelectObject(dc,font);SetTextAlign(dc,TA_BASELINE|TA_LEFT);SetBkMode(dc,TRANSPARENT);SetTextColor(dc,0x10ff00fe);IntersectClipRect(dc,28,391,614,406);
  BOOL ok=ExtTextOutW(dc,28,402,0x1000,NULL,text,lstrlenW(text),NULL);GdiFlush();int raw=0,minrow=480,maxrow=-1;for(int y=0;y<480;y++)for(int x=0;x<640;x++)if(bits[y*640+x]){raw++;if(y<minrow)minrow=y;if(y>maxrow)maxrow=y;}
  HDC target=CreateCompatibleDC(screen);HBITMAP bm=CreateCompatibleBitmap(screen,640,480);HGDIOBJ oldbm=SelectObject(target,bm);PatBlt(target,0,0,640,480,BLACKNESS);
  int rows=SetDIBitsToDevice(target,19,250,600,225,19,5,0,480,bits,info,DIB_RGB_COLORS);GdiFlush();int visible=0;for(int y=391;y<406;y++)for(int x=28;x<614;x++)if(GetPixel(target,x,y)!=0)visible++;
  fprintf(f,"height=%ld text_ok=%d raw=%d raw_rows=%d,%d upload_rows=%d subtitle_pixels=%d\n",info->bmiHeader.biHeight,ok,raw,minrow,maxrow,rows,visible);fflush(f);if(!ok||!raw||!visible)failures++;
  SelectObject(target,oldbm);DeleteObject(bm);DeleteDC(target);SelectObject(dc,oldfont);DeleteObject(font);WORD da[1]={dc16};call(del,0,sizeof(da),da,&rv);unmap(sm);unmap(sd);free(info);
 }
 ReleaseDC(NULL,screen);fprintf(f,"failures=%d\n",failures);fclose(f);return failures?1:0;
}