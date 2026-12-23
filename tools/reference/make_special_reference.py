"""Reference values for tests/special_300.test.cjs, from Swiss Ephemeris (pip install pyswisseph): awkward births (a crowded
house, midnight, abroad, summer time, far north, war time) and births seconds before and after a change of lagna, Moon sign,
nakshatra and Sun sign. Lahiri ayanamsa, mean node. Run from the repository root: python3 tools/reference/make_special_reference.py"""
import swisseph as s, json, math
s.set_sid_mode(s.SIDM_LAHIRI)
P=dict(Sun=s.SUN,Moon=s.MOON,Mars=s.MARS,Mercury=s.MERCURY,Jupiter=s.JUPITER,Venus=s.VENUS,Saturn=s.SATURN,Rahu=s.MEAN_NODE)
FL=s.FLG_MOSEPH|s.FLG_SIDEREAL|s.FLG_SPEED
def jd(y,m,d,hh,mm,ss,tz): return s.julday(y,m,d,hh+mm/60+ss/3600)-tz/24
def lon(j,p): return s.calc_ut(j,P[p],FL)[0][0]
def asc(j,la,lo): return s.houses_ex(j,la,lo,b'P' if abs(la)<66 else b'W',s.FLG_SIDEREAL|s.FLG_MOSEPH)[1][0]
OR=['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury']; YR=[7,20,6,10,7,18,16,19,17]
def dasha(j,m):
    n=m/(360/27); i=int(n); f=n-i; k=i%9; out=[]; st=j-f*YR[k]*365.25
    for q in range(9):
        a=(k+q)%9; t=st
        for r in range(9):
            b=(a+r)%9; out.append([OR[a],OR[b],t]); t+=YR[a]*YR[b]/120*365.25
        st+=YR[a]*365.25
    return out
def sr(j,age):
    L=lon(j,'Sun'); t=j+age*365.25636
    for _ in range(20):
        d=((lon(t,'Sun')-L+540)%360)-180; t-=d/0.9856
        if abs(d)<1e-9: break
    return t
def rec(c):
    n,y,m,d,hh,mm,la,lo,tz=c[:9]; ss=c[9] if len(c)>9 else 0; j=jd(y,m,d,hh,mm,ss,tz); L={p:lon(j,p) for p in P}; L['Ketu']=(L['Rahu']+180)%360
    v=[]
    for age in (1,30,64):
        t=sr(j,age); v.append([age,t,asc(t,la,lo),[lon(t,p) for p in P]])
    return dict(name=n,inp=[y,m,d,hh,mm,ss,la,lo,tz],jd=j,lon=L,asc=asc(j,la,lo),dasha=dasha(j,L['Moon']),varsha=v)
C=[["stellium: 8 grah ek rashi, Feb 1962", 1962, 2, 5, 6, 30, 28.6139, 77.209, 5.5], ["aadhi raat 00:00", 1988, 7, 15, 0, 0, 19.076, 72.8777, 5.5], ["23:59, saal ka aakhri minute", 1999, 12, 31, 23, 59, 13.0827, 80.2707, 5.5], ["New York, garmi ka samay", 1990, 7, 4, 14, 20, 40.7128, -74.006, -4], ["London, BST", 1985, 6, 15, 4, 45, 51.5074, -0.1278, 1], ["Sydney (dakshini golardh, DST)", 2001, 1, 10, 17, 5, -33.8688, 151.2093, 11], ["Kathmandu 5:45", 1995, 11, 3, 11, 11, 27.7172, 85.324, 5.75], ["Reykjavik 64N", 1979, 3, 21, 9, 0, 64.1466, -21.9426, 0], ["Bharat yuddh samay 6:30 (1943)", 1943, 5, 20, 20, 15, 22.5726, 88.3639, 6.5], ["Purana: 1901", 1901, 1, 1, 12, 0, 25.3176, 82.9739, 5.89], ["Naya: 2025", 2025, 10, 20, 18, 40, 17.385, 78.4867, 5.5], ["San Francisco, 29 Feb leap", 2000, 2, 29, 3, 33, 37.7749, -122.4194, -8], ["Singapore (bhumadhya rekha ke paas)", 1972, 8, 18, 22, 10, 1.3521, 103.8198, 7.5]]; 
# exact edges: a lagna change, a Moon sign change, a Moon nakshatra change, found to the second, then 20 s before and after
def edge(f,j0,span,step):
    a=j0; k=f(a)
    while a<j0+span:
        b=a+step
        if f(b)!=k:
            for _ in range(60):
                c=(a+b)/2
                if f(c)==k: a=c
                else: b=c
            return b
        a=b
la,lo,tz=28.6139,77.209,5.5; j0=jd(1994,4,14,7,0,0,tz)
E=[('Lagna badalne ke 30 s',edge(lambda j:int(asc(j,la,lo)//30),j0,.2,.002)),('Chandra rashi badalne ke 60 s',edge(lambda j:int(lon(j,'Moon')//30),j0,3,.02)),('Nakshatra badalne ke 60 s',edge(lambda j:int(lon(j,'Moon')//(360/27)),j0,3,.02)),('Surya sankranti ke 10 min',edge(lambda j:int(lon(j,'Sun')//30),jd(1994,1,1,0,0,0,tz),40,.2))]
for (n,j),w in zip(E,(30,60,60,600)):
    for sg,t in ((-1,'pehle'),(1,'baad')):
        q=j+sg*w/86400+tz/24; y,m,d,h=s.revjul(q); sec=round(h*3600); C.append([f'{n} {t}',y,m,d,sec//3600,sec//60%60,la,lo,tz,sec%60])
json.dump({'made': 'pyswisseph ' + s.version + ' (Moshier), Lahiri, mean node; see tools/reference/make_special_reference.py', 'charts': [rec(c) for c in C]}, open('tests/special-reference.json', 'w'), separators=(',', ':')); print(len(C))
