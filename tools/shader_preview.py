import os,re,sys,math,zipfile,io,numpy as np
os.environ['PYOPENGL_PLATFORM']='egl'; os.environ['EGL_PLATFORM']='surfaceless'
from OpenGL import EGL as G; from OpenGL.GL import *; from PIL import Image,ImageDraw
import ctypes
from OpenGL.EGL import *
dpy=eglGetDisplay(EGL_DEFAULT_DISPLAY); a,b=ctypes.c_int(),ctypes.c_int(); eglInitialize(dpy,a,b); eglBindAPI(EGL_OPENGL_API)
cfg=(EGLConfig*1)(); n=ctypes.c_int(); eglChooseConfig(dpy,(EGLint*5)(EGL_RENDERABLE_TYPE,EGL_OPENGL_BIT,EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,EGL_NONE),cfg,1,n)
ctx=eglCreateContext(dpy,cfg[0],EGL_NO_CONTEXT,(EGLint*1)(EGL_NONE)); sf=eglCreatePbufferSurface(dpy,cfg[0],(EGLint*5)(EGL_WIDTH,16,EGL_HEIGHT,16,EGL_NONE)); assert eglMakeCurrent(dpy,sf,sf,ctx)
S='GoDeep-Shader/shaders/'
def src(p):
    t=open(S+p).read()
    while '#include' in t: t=re.sub(r'#include "/(.*?)"',lambda m:open(S+m[1]).read(),t)
    return t
def prog(n):
    ids=[]
    for e,k in (('vsh',GL_VERTEX_SHADER),('fsh',GL_FRAGMENT_SHADER)):
        s=glCreateShader(k); glShaderSource(s,src(n+'.'+e)); glCompileShader(s)
        if not glGetShaderiv(s,GL_COMPILE_STATUS): raise SystemExit(f'{n}.{e}: '+glGetShaderInfoLog(s).decode())
        ids.append(s)
    p=glCreateProgram(); [glAttachShader(p,s) for s in ids]; glBindAttribLocation(p,11,'mc_Entity'); glLinkProgram(p)
    if not glGetProgramiv(p,GL_LINK_STATUS): raise SystemExit(n+' link: '+glGetProgramInfoLog(p).decode())
    return p
names=sorted({os.path.relpath(os.path.join(r,f),S)[:-4] for r,_,fs in os.walk(S) for f in fs if f.endswith('.vsh') and '/lib' not in r})
P={n:prog(n) for n in names}; print('compiled',len(P),'programs')
if len(sys.argv)<2: sys.exit()
# ---- world
Z=zipfile.ZipFile('/home/claude/pack/overrides/resourcepacks/GoDeep-Textures-26.3-CTM-v3.zip')
def tex(im):
    im=im.convert('RGBA').resize((128,128)).transpose(Image.FLIP_TOP_BOTTOM); t=glGenTextures(1); glBindTexture(GL_TEXTURE_2D,t)
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,128,128,0,GL_RGBA,GL_UNSIGNED_BYTE,im.tobytes()); glGenerateMipmap(GL_TEXTURE_2D)
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST); return t
rng=np.random.default_rng(3)
def noise(c,v): 
    a=np.clip(np.array(c)+rng.integers(-v,v,(16,16,1)),0,255).astype('u1'); return Image.fromarray(np.broadcast_to(a,(16,16,3)).copy())
zt=lambda n:Image.open(io.BytesIO(Z.read(f'assets/minecraft/textures/block/{n}.png')))
T={1:tex(zt('stone')),2:tex(noise((98,158,72),14)),3:tex(noise((134,96,67),12)),4:tex(zt('oak_log')),5:tex(noise((62,118,46),22)),6:tex(zt('oak_planks')),7:tex(zt('cobblestone')),8:tex(noise((40,90,200),6)),9:tex(noise((255,226,150),10))}
N=128;H=72; W=np.zeros((N,H,N),'u1'); X,Zz=np.meshgrid(range(N),range(N),indexing='ij')
hh=(38+7*np.sin(X/13.)+6*np.cos(Zz/17.+X/40.)+3*np.sin((X+Zz)/6.)).astype(int)
for y in range(H): W[:,y,:][y<=hh]=1; W[:,y,:][y==hh]=2; W[:,y,:][(y<hh)&(y>hh-4)]=3
W[:,33:36,:][W[:,33:36,:]==0]=8; W[:,:33,:][(W[:,:33,:]==0)]=1
W[W[:,:,:]==2]=2
for i in range(26):
    x,z=rng.integers(6,N-6,2); y=hh[x,z]
    if y<37 or (abs(x-64)<7 and abs(z-64)<9): continue
    W[x-2:x+3,y+4:y+6,z-2:z+3]=5; W[x-1:x+2,y+6:y+8,z-1:z+2]=5; W[x,y+1:y+6,z]=4
y0=hh[60,40]; W[56:64,y0+1:y0+5,34:42]=6; W[57:63,y0+1:y0+4,35:41]=0; W[59:61,y0+1:y0+3,41]=0; W[55:65,y0+5,33:43]=7
xs,ys,zs=np.mgrid[0:N,0:H,0:N]
cave=(((xs-64)/ (15+4*np.sin(zs/7.)))**2+((ys-14)/ (8+2*np.sin(xs/5.+zs/9.)))**2<1)&(zs>14)&(zs<116); W[cave]=0
for i in range(40):
    x,z=rng.integers(50,78),rng.integers(20,112); W[x,2:rng.integers(6,13),z]=1 if i%2 else 7
torch=[]
for x,z in ((58,70),(72,56),(62,44),(70,30)):
    ys_=np.nonzero((W[x,:26,z]==0))[0]
    if len(ys_): W[x,ys_[0],z]=9; torch.append((x,ys_[0],z))
W[61,y0+1,37]=9; torch.append((61,y0+1,37))
top=np.where(W.any(1),H-1-np.argmax((W[:,::-1,:]>0)&(W[:,::-1,:]!=5),1),0)
D=[((1,0,0),[(1,0,1),(1,0,0),(1,1,0),(1,1,1)]),((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),((0,1,0),[(0,1,1),(1,1,1),(1,1,0),(0,1,0)]),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(1,0,0),(0,0,0),(0,1,0),(1,1,0)])]
pad=np.pad(W,1); batch={}
solid=(pad>0)&(pad!=8)
for d,q in D:
    nb=np.roll(pad,[-k for k in d],(0,1,2))[1:-1,1:-1,1:-1]
    for m in T:
        vis=(W==m)&((nb==0)|((nb==8)&(m!=8)))
        c=np.argwhere(vis)
        if not len(c): continue
        f=c+np.array(d); fx,fz=np.clip(f[:,0],0,N-1),np.clip(f[:,2],0,N-1)
        sky=np.where(f[:,1]>=top[fx,fz],1.,np.where(f[:,1]>28,.6,0.))
        bl=np.zeros(len(c)); 
        for t in torch: bl=np.maximum(bl,1-np.abs(c-np.array(t)).sum(1)/15.)
        if m==9: bl[:]=1
        v=(c[:,None]+np.array(q)[None]).astype('f4'); uv=np.broadcast_to(np.array([(0,0),(1,0),(1,1),(0,1)],'f4'),(len(c),4,2)).copy()
        # corner AO
        ao=np.ones((len(c),4),'f4')
        for i,o in enumerate(q):
            s=[ (2*k-1) if d[j]==0 else 0 for j,k in enumerate(o)]; ax=[j for j in range(3) if d[j]==0]; cnt=0
            for use in ([ax[0]],[ax[1]],ax):
                g=f+1+np.array([s[j] if j in use else 0 for j in range(3)]); g=np.clip(g,0,np.array(pad.shape)-1); cnt=cnt+solid[g[:,0],g[:,1],g[:,2]]
            ao[:,i]=1-.17*cnt
        a=np.zeros((len(c),4,16),'f4'); a[...,:3]=v; a[...,3:6]=d; a[...,6:8]=uv; a[...,8]=np.clip(bl,0,1)[:,None]*240; a[...,9]=sky[:,None]*240; a[...,10:13]=ao[...,None] if m!=8 else 1; a[...,13]=1; a[...,14]=10 if m==8 else 20 if m==9 else 0
        batch.setdefault(m,[]).append(a.reshape(-1,16))
batch={m:np.concatenate(v) for m,v in batch.items()}; print({m:len(v)//4 for m,v in batch.items()})
bufs={}
for m,v in batch.items(): b=glGenBuffers(1); glBindBuffer(GL_ARRAY_BUFFER,b); glBufferData(GL_ARRAY_BUFFER,v.nbytes,v,GL_STATIC_DRAW); bufs[m]=(b,len(v))
def tgt(w,h,depth_only=False):
    f=glGenFramebuffers(1); glBindFramebuffer(GL_FRAMEBUFFER,f); r=[]
    for at,i,fm,ty in ((GL_COLOR_ATTACHMENT0,GL_RGBA8,GL_RGBA,GL_UNSIGNED_BYTE),(GL_DEPTH_ATTACHMENT,GL_DEPTH_COMPONENT24,GL_DEPTH_COMPONENT,GL_FLOAT)):
        t=glGenTextures(1); glBindTexture(GL_TEXTURE_2D,t); glTexImage2D(GL_TEXTURE_2D,0,i,w,h,0,fm,ty,None); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST); glFramebufferTexture2D(GL_FRAMEBUFFER,at,GL_TEXTURE_2D,t,0); r.append(t)
    return f,r
w,h=880,495; F1,(c1,d1)=tgt(w,h); F2,(c2,d2)=tgt(w,h); SM=2048; FS,(cs,ds)=tgt(SM,SM)
def look(f,u=(0,1,0)):
    f=np.array(f,float);f/=np.linalg.norm(f); s=np.cross(f,u);s/=np.linalg.norm(s); u=np.cross(s,f); M=np.eye(4);M[0,:3]=s;M[1,:3]=u;M[2,:3]=-f; return M
def persp(fov,n,f): t=1/math.tan(math.radians(fov)/2); return np.array([[t*h/w,0,0,0],[0,t,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
def draw(p,U,ids,pr,mv,cam):
    glUseProgram(p); glMatrixMode(GL_PROJECTION); glLoadMatrixd(pr.T); glMatrixMode(GL_MODELVIEW); glLoadMatrixd(mv.T)
    L=lambda n:glGetUniformLocation(p,n)
    for k,v in U.items():
        l=L(k)
        if l<0: continue
        if isinstance(v,np.ndarray): glUniformMatrix4fv(l,1,GL_TRUE,v.astype('f4'))
        elif isinstance(v,tuple) and len(v)==2: glUniform2i(l,*v)
        elif isinstance(v,tuple): glUniform3f(l,*v)
        elif isinstance(v,int): glUniform1i(l,v)
        else: glUniform1f(l,v)
    if L('gtexture')>=0: glUniform1i(L('gtexture'),0)
    for n,u in (('shadowtex1',2),('colortex0',3),('depthtex0',4)):
        if L(n)>=0: glUniform1i(L(n),u)
    if ids is None: 
        glBegin(GL_QUADS); [ (glTexCoord2f(a,b),glVertex2f(2*a-1,2*b-1)) for a,b in ((0,0),(1,0),(1,1),(0,1))]; glEnd(); return
    glActiveTexture(GL_TEXTURE1); glMatrixMode(GL_TEXTURE); glLoadMatrixd((np.diag([1/256,1/256,1,1])+np.array([[0,0,0,8/256],[0,0,0,8/256],[0]*4,[0]*4])).T); glActiveTexture(GL_TEXTURE0); glLoadIdentity(); glMatrixMode(GL_MODELVIEW); glTranslated(*[-c for c in cam])
    for m in ids:
        if m not in bufs: continue
        b,cnt=bufs[m]; glBindTexture(GL_TEXTURE_2D,T[m]); glBindBuffer(GL_ARRAY_BUFFER,b); o=lambda k:ctypes.c_void_p(4*k)
        glEnableClientState(GL_VERTEX_ARRAY);glVertexPointer(3,GL_FLOAT,64,o(0)); glEnableClientState(GL_NORMAL_ARRAY);glNormalPointer(GL_FLOAT,64,o(3)); glEnableClientState(GL_COLOR_ARRAY);glColorPointer(4,GL_FLOAT,64,o(10))
        glClientActiveTexture(GL_TEXTURE0);glEnableClientState(GL_TEXTURE_COORD_ARRAY);glTexCoordPointer(2,GL_FLOAT,64,o(6)); glClientActiveTexture(GL_TEXTURE1);glEnableClientState(GL_TEXTURE_COORD_ARRAY);glTexCoordPointer(2,GL_FLOAT,64,o(8))
        glEnableVertexAttribArray(11); glVertexAttribPointer(11,1,GL_FLOAT,False,64,o(14)); glDrawArrays(GL_QUADS,0,cnt); glDisableVertexAttribArray(11)
        for u in (GL_TEXTURE1,GL_TEXTURE0): glClientActiveTexture(u); glDisableClientState(GL_TEXTURE_COORD_ARRAY)
        for u in (GL_VERTEX_ARRAY,GL_NORMAL_ARRAY,GL_COLOR_ARRAY): glDisableClientState(u)
        glBindBuffer(GL_ARRAY_BUFFER,0)
def shot(cam,dir,ang,yoff=0,eye=240,dim='',held=0,water=0):
    # sun path like Iris: rises east (+x), tilted by sunPathRotation
    t=math.radians(ang); r=math.radians(-30); sd=np.array([math.cos(t),math.sin(t)*math.cos(r),-math.sin(t)*math.sin(r)]); li=sd if sd[1]>0 else -sd
    mv=look(dir); pr=persp(70,.05,400); smv=look(-li,(0,0,1) if abs(li[1])<.99 else (1,0,0)); smv[2,3]=-100.; spr=np.diag([1/96,1/96,-2/256,1.]); spr[2,3]=-1.
    U=dict(gbufferModelView=mv,gbufferModelViewInverse=np.linalg.inv(mv),shadowModelView=smv,shadowProjection=spr,gbufferProjectionInverse=np.linalg.inv(pr),cameraPosition=(float(cam[0]),float(cam[1]+yoff),float(cam[2])),
      sunPosition=tuple(map(float,mv[:3,:3]@sd*100)),shadowLightPosition=tuple(map(float,mv[:3,:3]@li*100)),eyeBrightnessSmooth=(0,eye),isEyeInWater=water,heldBlockLightValue=held,heldBlockLightValue2=0,far=192.,nightVision=0.,blindness=0.,frameTimeCounter=10.)
    glEnable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND)
    glBindFramebuffer(GL_FRAMEBUFFER,FS); glViewport(0,0,SM,SM); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); draw(P['shadow'],U,[1,2,3,4,5,6,7,9],spr,smv,cam)
    glActiveTexture(GL_TEXTURE2); glBindTexture(GL_TEXTURE_2D,ds); glActiveTexture(GL_TEXTURE0)
    glBindFramebuffer(GL_FRAMEBUFFER,F1); glViewport(0,0,w,h); glClearColor(1,0,1,1); glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); glEnable(GL_CULL_FACE); draw(P[dim+'gbuffers_terrain'],U,[1,2,3,4,5,6,7,9],pr,mv,cam)
    glActiveTexture(GL_TEXTURE3); glBindTexture(GL_TEXTURE_2D,c1); glActiveTexture(GL_TEXTURE4); glBindTexture(GL_TEXTURE_2D,d1); glActiveTexture(GL_TEXTURE0)
    glBindFramebuffer(GL_READ_FRAMEBUFFER,F1); glBindFramebuffer(GL_DRAW_FRAMEBUFFER,F2); glBlitFramebuffer(0,0,w,h,0,0,w,h,GL_DEPTH_BUFFER_BIT,GL_NEAREST); glBindFramebuffer(GL_FRAMEBUFFER,F2); glDisable(GL_DEPTH_TEST); glDepthMask(False); draw(P[dim+'deferred'],U,None,np.eye(4),np.eye(4),cam); glDepthMask(True)
    glEnable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA); draw(P[dim+'gbuffers_water'],U,[8],pr,mv,cam)
    e=glGetError(); assert e==0,e
    return Image.frombytes('RGB',(w,h),glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE)).transpose(Image.FLIP_TOP_BOTTOM)
c=(66.5,float(hh[66,88])+6,88.5); dr=(-.12,-.16,-1); cv=(64.5,13.,100.5)
V=[('Day',shot(c,dr,55)),('Sunset',shot((100.5,58.,70.5),(-1,-.12,.05),173)),('Night',shot(c,(.3,.12,-1),-60)),('Upper caves',shot(cv,(0,-.05,-1),55,eye=0,yoff=20)),('Deep caves (holding a torch)',shot(cv,(0,-.05,-1),55,eye=0,yoff=-50,held=14)),('Nether',shot(cv,(0,-.05,-1),55,eye=0,dim='world-1/'))]
out=Image.new('RGB',(w*2,h*3)); d=ImageDraw.Draw(out)
from PIL import ImageFont; ft=ImageFont.load_default(26)
for i,(n,im) in enumerate(V): p=(i%2*w,i//2*h); out.paste(im,p); d.text((p[0]+16,p[1]+12),n,fill='white',font=ft,stroke_width=3,stroke_fill='black')
out.save('preview.png')
