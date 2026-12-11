"""Year, month and weekday lords of Shadbala from PyJHora (git 6fca1477) for 300 random dates, for jhora_yearlord_compare.cjs."""
import json, random, sys
from jhora.panchanga import drik
from jhora import utils, const
from jhora.horoscope.chart import strength
drik.set_ayanamsa_mode('LAHIRI'); const.set_node_mode(False)
random.seed(7); out=[]
W=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']
for i in range(300):
    y=random.randint(1900,2050); m=random.randint(1,12); d=random.randint(1,28); hh=random.randint(0,23); mi=random.randint(0,59)
    place=drik.Place('x',28.6,77.2,5.5); jd=utils.julian_day_number((y,m,d),(hh,mi,0))
    a=strength._abdadhipathi(jd,place); ms=strength._masadhipathi(jd,place); v=strength._vaaradhipathi(jd,place)
    out.append({'d':[y,m,d,hh,mi],'abda':W[a.index(15)],'masa':W[ms.index(30)],'vara':W[v.index(45)]})
import os
d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'logs'); os.makedirs(d,exist_ok=True)
json.dump(out,open(os.path.join(d,'jhora_yearlord.json'),'w'))
print(len(out))
