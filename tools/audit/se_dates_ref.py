"""Every date of the sky page (sign and nakshatra changes, stations, greatest distance from the Sun, oppositions, meetings of planets, full and new moons,
equinoxes and solstices, the Moon nearest and farthest) with Swiss Ephemeris, for part 5 of tests/gati_311_browser_test.py. Indian Standard Time.
  python tools/audit/se_dates_ref.py EPHE_DIR OUT.json year year ..."""
import json, sys
import swisseph as swe
swe.set_ephe_path(sys.argv[1]); swe.set_sid_mode(swe.SIDM_LAHIRI); SW=swe.FLG_SWIEPH; SI=SW|swe.FLG_SIDEREAL; YEARS=[int(y) for y in sys.argv[3:]]
P=dict(Sun=0,Moon=1,Mercury=2,Venus=3,Mars=4,Jupiter=5,Saturn=6,Rahu=10); ang=lambda a,b:((a-b+540)%360)-180
L=lambda i,t,f=SI: swe.calc_ut(t,i,f)[0][0]
def cross(g,a,b,st,lim=30):
    o=[];t=a;ga=g(a)
    while t<b:
        u=min(t+st,b);gb=g(u)
        if (ga<0)!=(gb<0) and abs(ga-gb)<lim:
            lo,hi,gl=t,u,ga
            for _ in range(40):
                m=(lo+hi)/2;gm=g(m)
                if (gm<0)==(gl<0): lo,gl=m,gm
                else: hi=m
            o.append(hi)
        t,ga=u,gb
    return o
def steps(i,size,a,b,st,off=0):
    f=lambda t:int(((L(i,t)+off)%360)//size); o=[];t=a;s=f(a)
    while t<b:
        u=min(t+st,b);q=f(u)
        if q!=s:
            lo,hi=t,u
            for _ in range(36):
                m=(lo+hi)/2
                if f(m)==s: lo=m
                else: hi=m
            o.append(hi);s=q
        t=u
    return o
def least(g,a,b,st):   # local minima
    o=[];t=a+st;x,y=g(a),g(t)
    while t<b:
        z=g(t+st)
        if y<=x and y<z:
            lo,hi=t-st,t+st
            for _ in range(60):
                p,q=lo+(hi-lo)/3,hi-(hi-lo)/3
                if g(p)<g(q): hi=q
                else: lo=p
            o.append((lo+hi)/2)
        t+=st;x,y=y,z
    return o
out={}
for y in YEARS:
    a=swe.julday(y,1,1,0)-5.5/24;b=swe.julday(y+1,1,1,0)-5.5/24;E={}
    E['rashi']=sorted(t for n in ('Mars','Mercury','Jupiter','Venus','Saturn','Rahu') for t in steps(P[n],30,a,b,.2)); E['sank']=steps(0,30,a,b,.5)
    E['nak']=sorted(t for n in ('Sun','Mars','Mercury','Jupiter','Venus','Saturn','Rahu') for t in steps(P[n],360/27,a,b,.2)); E['nak']=sorted(E['nak']+steps(10,360/27,a,b,.5,180))
    E['vakri']=sorted(t for n in ('Mercury','Venus','Mars','Jupiter','Saturn') for t in cross(lambda t:swe.calc_ut(t,P[n],SI|swe.FLG_SPEED)[0][3],a,b,.5))
    el=lambda n,t:ang(L(P[n],t,SW),L(0,t,SW))
    E['elong']=sorted(t for n in ('Mercury','Venus') for t in least(lambda t:-abs(el(n,t)),a-1,b+1,.5) if a<=t<b and abs(el(n,t))>15)
    E['opp']=sorted(t for n in ('Mars','Jupiter','Saturn') for t in cross(lambda t:ang(L(P[n],t,SW),L(0,t,SW)+180),a,b,.5))
    F=['Mars','Mercury','Jupiter','Venus','Saturn']; E['yuti']=sorted(t for i in range(5) for k in range(i+1,5) for t in cross(lambda t:ang(L(P[F[i]],t,SW),L(P[F[k]],t,SW)),a,b,.25))
    E['moon']=sorted(cross(lambda t:ang(L(1,t,SW),L(0,t,SW)),a,b,.5)+cross(lambda t:ang(L(1,t,SW),L(0,t,SW)+180),a,b,.5))
    E['season']=sorted(t for q in range(4) for t in cross(lambda t:ang(L(0,t,SW),q*90),a,b,1))
    d=lambda t:swe.calc_ut(t,1,SW)[0][2]; E['apsis']=sorted(t for t in least(d,a-1,b+1,.5)+least(lambda t:-d(t),a-1,b+1,.5) if a<=t<b)
    out[y]={k:[round(t,5) for t in v] for k,v in E.items()}
json.dump(out,open(sys.argv[2],'w'),separators=(',',':')); print({k:sum(len(e[k]) for e in out.values()) for k in out[YEARS[0]]})
