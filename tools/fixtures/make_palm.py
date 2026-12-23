# Makes tests/fixtures/palm-*.jpg: a drawn open palm with soft shading and four creases, made from scratch (no photo of a person).
# Run from the repository root: python3 tools/fixtures/make_palm.py   (needs numpy and opencv-python)
import cv2, numpy as np, sys
rng=np.random.default_rng(5); S=2; W,H=900,1200
def P(x,y): return (int(x*S),int(y*S))
mask=np.zeros((H*S,W*S),np.uint8)
wrist=[(330,1190),(345,1050),(290,900),(262,740),(270,600),(300,560),(420,535),(520,535),(620,560),(660,600),(668,740),(640,900),(585,1050),(590,1190)]
cv2.fillPoly(mask,[np.array([P(*q) for q in wrist],np.int32)],255)
def cap(m,a,b,ra,rb):
    a=np.array(a,float); b=np.array(b,float); n=40
    for t in np.linspace(0,1,n): c=a+(b-a)*t; cv2.circle(m,P(*c),int((ra+(rb-ra)*t)*S),255,-1,cv2.LINE_AA)
F={'i':[(318,590),(292,430),(280,320),(272,225)],'m':[(415,560),(410,385),(408,262),(406,160)],'r':[(512,565),(528,405),(536,290),(542,198)],'l':[(610,610),(655,480),(680,395),(700,318)],'t':[(330,960),(205,820),(140,715),(95,620)]}
R={'i':(48,41,38,34),'m':(50,43,40,36),'r':(48,41,38,34),'l':(41,35,32,29),'t':(75,50,44,37)}
fm={}
for k,q in F.items():
    m=np.zeros_like(mask)
    for j in range(3): cap(m,q[j],q[j+1],R[k][j],R[k][j+1])
    fm[k]=m; mask=np.maximum(mask,m)
mask=cv2.GaussianBlur(mask,(0,0),3*S); mask=((mask>127)*255).astype(np.uint8); soft=cv2.GaussianBlur(mask,(0,0),1.5*S).astype(np.float32)/255
dist=cv2.distanceTransform(mask,cv2.DIST_L2,5)/S
bg=np.zeros((H*S,W*S,3),np.float32); bg[:]=(92,84,70); yy,xx=np.mgrid[0:H*S,0:W*S].astype(np.float32); bg+=((xx/(W*S))*22-10)[...,None]
skin=np.zeros_like(bg); skin[:]=(150,178,226); shade=np.clip(dist/55,0,1)**.6; skin*=(.62+.38*shade)[...,None]
sm=np.zeros((H*S,W*S),np.float32)
for (x,y),r,v in [((360,900),95,.09),((585,860),85,.07),((320,610),45,.06),((415,590),45,.05),((512,590),45,.05),((605,640),42,.05),((455,790),95,-.10)]: sm+=v*np.exp(-(((xx/S-x)**2+(yy/S-y)**2)/(2*r*r)))
skin*=(1+sm)[...,None]; skin[...,2]*=1.0+.03*np.clip(sm*8,0,1)
cr=np.zeros((H*S,W*S),np.float32)
def curve(p,w,d):
    p=np.array(p,float); t=np.linspace(0,1,120); n=len(p)-1; from math import comb
    pts=sum(comb(n,i)*((1-t)**(n-i))[:,None]*(t**i)[:,None]*p[i] for i in range(n+1)); m=np.zeros((H*S,W*S),np.uint8)
    cv2.polylines(m,[(pts*S*8).astype(np.int32)],False,255,int(w*S),cv2.LINE_AA,3); return cv2.GaussianBlur(m,(0,0),1.1*S).astype(np.float32)/255*d
for p,w,d in [([(285,705),(430,690),(500,830),(455,1035)],5,.5),([(285,700),(400,715),(520,770),(610,850)],5,.45),([(655,715),(560,650),(450,660),(375,585)],5,.48),([(470,1010),(475,880),(455,760),(430,610)],3.4,.34)]: cr=np.maximum(cr,curve(p,w,d))
for k,q in F.items():   # finger joints
    for j in ((1,2) if k!='t' else (1,2)):
        a=np.array(q[j],float); b=np.array(q[j+1],float); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]]); r=R[k][j]*.8; cr=np.maximum(cr,curve([a-n*r,a+u*3,a+n*r],3,.3))
    a=np.array(q[0],float); b=np.array(q[1],float); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]]); c=a+u*(38 if k!='t' else 60); r=R[k][0]*.75
    if k!='t': cr=np.maximum(cr,curve([c-n*r,c+u*3,c+n*r],3.4,.32))
    # fingers side by side: a soft shadow along each edge
    e=fm[k]; ed=cv2.GaussianBlur(cv2.morphologyEx(e,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)),(0,0),3*S).astype(np.float32)/255; ed[int(560*S):]=0; skin*=(1-.35*ed)[...,None]
tint=np.array([.75,.86,.95],np.float32); skin*=(1-cr[...,None]*(1.25-tint*.55))
g=rng.normal(0,1,(H,W)).astype(np.float32); g=cv2.resize(cv2.GaussianBlur(g,(0,0),.8),(W*S,H*S))*5; skin+=g[...,None]
img=bg*(1-soft[...,None])+skin*soft[...,None]; img=cv2.resize(np.clip(img,0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA)
cv2.imwrite('tests/fixtures/palm-drawn.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,88])
cv2.imwrite('tests/fixtures/palm-blur.jpg',cv2.resize(cv2.GaussianBlur(img,(0,0),9),(450,600)),[cv2.IMWRITE_JPEG_QUALITY,80]); cv2.imwrite('tests/fixtures/palm-dark.jpg',(img*.12).astype(np.uint8)); cv2.imwrite('tests/fixtures/palm-cut.jpg',img[:840],[cv2.IMWRITE_JPEG_QUALITY,85]); cv2.imwrite('tests/fixtures/palm-left.jpg',img[:,::-1],[cv2.IMWRITE_JPEG_QUALITY,85])
