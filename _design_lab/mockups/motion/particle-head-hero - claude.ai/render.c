// Step 2 core: depth raster + additive gaussian splats.  gcc -O3 -march=native -ffast-math -shared -fPIC
#include <math.h>
#include <string.h>
#include <stdlib.h>
// z-buffer. xy in pixels, z = distance toward camera (bigger = nearer)
void raster(const float*p,const int*t,int nt,int W,int H,float*zb){
  for(int i=0;i<W*H;i++)zb[i]=-1e9f;
  for(int i=0;i<nt;i++){
    const float*a=p+3*t[3*i],*b=p+3*t[3*i+1],*c=p+3*t[3*i+2];
    float d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
    if(fabsf(d)<1e-9f)continue;
    int x0=(int)ceilf(fminf(a[0],fminf(b[0],c[0]))-.5f),x1=(int)floorf(fmaxf(a[0],fmaxf(b[0],c[0]))-.5f);
    int y0=(int)ceilf(fminf(a[1],fminf(b[1],c[1]))-.5f),y1=(int)floorf(fmaxf(a[1],fmaxf(b[1],c[1]))-.5f);
    if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
    float id=1/d;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
      float px=x+.5f,py=y+.5f;
      float v=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))*id;
      float w=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))*id;
      if(v<-1e-4f||w<-1e-4f||v+w>1.0001f)continue;
      float z=a[2]+v*(b[2]-a[2])+w*(c[2]-a[2]);
      if(z>zb[y*W+x])zb[y*W+x]=z;
    }
  }
}
// visibility 0..1 of points against zb, soft over 'soft' depth units after 'bias'
void visible(const float*p,int n,int W,int H,const float*zb,float bias,float soft,float*out){
  for(int i=0;i<n;i++){
    int x=(int)floorf(p[3*i]),y=(int)floorf(p[3*i+1]);
    if(x<0||y<0||x>=W||y>=H){out[i]=1;continue;}
    float d=zb[y*W+x]-p[3*i+2]-bias;
    float v=1-d/soft; out[i]=v<0?0:v>1?1:v;
  }
}
// additive gaussian splat. xy px, s = sigma px, c = rgb (peak)
void splat(const float*xy,int stride,const float*s,const float*c,int n,int W,int H,float*img){
  for(int i=0;i<n;i++){
    float r=c[3*i],g=c[3*i+1],b=c[3*i+2];
    if(r+g+b<.002f)continue;
    float X=xy[stride*i]-.5f,Y=xy[stride*i+1]-.5f,S=s[i],R=3.0f*S+.5f;
    int x0=(int)ceilf(X-R),x1=(int)floorf(X+R),y0=(int)ceilf(Y-R),y1=(int)floorf(Y+R);
    if(x1<0||y1<0||x0>=W||y0>=H)continue;
    if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
    float k=-.5f/(S*S),ex[128];
    if(x1-x0>=128)continue;
    for(int x=x0;x<=x1;x++)ex[x-x0]=expf(k*(x-X)*(x-X));
    for(int y=y0;y<=y1;y++){
      float ey=expf(k*(y-Y)*(y-Y));float*q=img+3*(y*W+x0);
      for(int x=x0;x<=x1;x++,q+=3){float e=ey*ex[x-x0];q[0]+=r*e;q[1]+=g*e;q[2]+=b*e;}
    }
  }
}
// additive antialiased line, gaussian profile sigma s, colour per end
void lines(const float*l,const float*c,int n,float s,int W,int H,float*img){
  float k=-.5f/(s*s),R=2.6f*s+.5f;
  for(int i=0;i<n;i++){
    const float*a=l+4*i,*u=c+3*i; if(u[0]+u[1]+u[2]<.002f)continue;
    float dx=a[2]-a[0],dy=a[3]-a[1],L=sqrtf(dx*dx+dy*dy); if(L<.5f)continue; dx/=L;dy/=L;
    int steep=fabsf(dy)>fabsf(dx);
    float p0=steep?a[1]:a[0],p1=steep?a[3]:a[2],q0=steep?a[0]:a[1];
    float m=steep?dx/dy:dy/dx,cs=steep?fabsf(dy):fabsf(dx);
    if(p0>p1){float t=p0;p0=p1;p1=t;q0=steep?a[2]:a[3];}
    int P=steep?H:W,Q=steep?W:H,i0=(int)ceilf(p0-.5f),i1=(int)floorf(p1-.5f);
    if(i0<0)i0=0;if(i1>=P)i1=P-1;
    for(int p=i0;p<=i1;p++){
      float q=q0+m*(p+.5f-p0)-.5f;int a0=(int)ceilf(q-R/cs),a1=(int)floorf(q+R/cs);
      if(a0<0)a0=0;if(a1>=Q)a1=Q-1;
      for(int j=a0;j<=a1;j++){float d=(j-q)*cs,e=expf(k*d*d);
        float*o=img+3*(steep?(p*W+j):(j*W+p));o[0]+=u[0]*e;o[1]+=u[1]*e;o[2]+=u[2]*e;}
    }
  }
}
// variable-radius dart throwing (blue noise); points come in random order. returns kept count, keep[] flags
int poisson(const float*p,const float*r,int n,float cell,int*keep){
  int HS=1<<20,*head=malloc(HS*sizeof(int)),*next=malloc(n*sizeof(int)),k=0;
  for(int i=0;i<HS;i++)head[i]=-1;
  #define HH(x,y,z) (((unsigned)(x)*73856093u^(unsigned)(y)*19349663u^(unsigned)(z)*83492791u)&(HS-1))
  for(int i=0;i<n;i++){
    const float*a=p+3*i;int cx=floorf(a[0]/cell),cy=floorf(a[1]/cell),cz=floorf(a[2]/cell),m=(int)ceilf(r[i]/cell),ok=1;
    for(int x=cx-m;x<=cx+m&&ok;x++)for(int y=cy-m;y<=cy+m&&ok;y++)for(int z=cz-m;z<=cz+m&&ok;z++)
      for(int j=head[HH(x,y,z)];j>=0;j=next[j]){const float*b=p+3*j;
        float d=(a[0]-b[0])*(a[0]-b[0])+(a[1]-b[1])*(a[1]-b[1])+(a[2]-b[2])*(a[2]-b[2]);
        if(d<r[i]*r[i]){ok=0;break;}}
    keep[i]=ok; if(ok){unsigned h=HH(cx,cy,cz);next[i]=head[h];head[h]=i;k++;}
  }
  free(head);free(next);return k;
}
