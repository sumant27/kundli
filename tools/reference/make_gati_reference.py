"""The exact beginning and end of each retrograde and combust stretch around random moments, from Swiss Ephemeris alone
(pyswisseph with sepl_18.se1 and semo_18.se1). tests/gati-reference.json holds 260 of 1,500 such moments.
Run:  EPHE=<folder of the .se1 files> python tools/reference/make_gati_reference.py 1500 out.json"""
import json, os, random, sys
import swisseph as swe
swe.set_ephe_path(os.environ.get('EPHE', '.')); swe.set_sid_mode(swe.SIDM_LAHIRI); F=swe.FLG_SWIEPH|swe.FLG_SIDEREAL|swe.FLG_SPEED
P=dict(Mercury=2,Venus=3,Mars=4,Jupiter=5,Saturn=6,Moon=1); LIM=dict(Moon=(12,12),Mars=(17,17),Mercury=(14,12),Jupiter=(11,11),Venus=(10,8),Saturn=(15,15))
def pos(p,j): r=swe.calc_ut(j,P[p],F)[0]; return r[0],r[3]
def ret(p): return lambda j: p!='Moon' and pos(p,j)[1]<0
def com(p):
    def f(j):
        L,s=pos(p,j); S=swe.calc_ut(j,0,F)[0][0]; return abs((L-S+540)%360-180)<LIM[p][1 if s<0 else 0]
    return f
def edge(f,a,b):
    fa=f(a)
    while abs(b-a)>1e-5:
        m=(a+b)/2
        if f(m)==fa: a=m
        else: b=m
    return (a+b)/2
def span(f,j,h):
    a=j
    if not f(j):
        while not f(a):
            a+=h
            if a-j>1000: return None
        s=edge(f,a-h,a)
    else:
        while f(a): a-=h
        s=edge(f,a,a+h); a=j
    while f(a): a+=h
    return [s,edge(f,a-h,a)]
random.seed(909); out=[]
for _ in range(int(sys.argv[1])):
    j=swe.julday(random.randint(1901,2096),random.randint(1,12),random.randint(1,28),random.random()*24)
    r={}
    for p in P:
        fr,fc=ret(p),com(p); h=0.25 if p=='Moon' else 1
        r[p]=[None if p=='Moon' else [fr(j),span(fr,j,h)],[fc(j),span(fc,j,h) if (p!='Moon' or fc(j)) else None]]
    out.append([j,r])
json.dump(out,open(sys.argv[2],'w'))
