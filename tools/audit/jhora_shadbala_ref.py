"""200 random charts: Shadbala parts from PyJHora (git 6fca1477ce868459d95fe8227e0c0e55803ea134, github.com/naturalstupid/PyJHora)
for jhora_shadbala_compare.cjs. Needs PyJHora and pyswisseph on PYTHONPATH."""
import json, random
from jhora.panchanga import drik
from jhora import utils, const
from jhora.horoscope.chart import strength, charts
drik.set_ayanamsa_mode('LAHIRI'); const.set_node_mode(False)
random.seed(2026); out = []
F = {'uchcha': lambda jd, pl, pp: strength._uchcha_bala(pp), 'sapta': lambda jd, pl, pp: strength._sapthavargaja_bala1(jd, pl),
     'oja': lambda jd, pl, pp: strength._ojayugama_bala(pp, charts.navamsa_chart(pp)), 'kendradi': lambda jd, pl, pp: strength._kendra_bala(pp),
     'drekkana': lambda jd, pl, pp: strength._dreshkon_bala(pp), 'dig': lambda jd, pl, pp: strength._dig_bala(jd, pl),
     'natho': lambda jd, pl, pp: strength._nathonnath_bala(jd, pl), 'paksha': lambda jd, pl, pp: strength._paksha_bala(jd, pl),
     'tribhaga': lambda jd, pl, pp: strength._tribhaga_bala(jd, pl), 'abda': lambda jd, pl, pp: strength._abdadhipathi(jd, pl),
     'masa': lambda jd, pl, pp: strength._masadhipathi(jd, pl), 'vara': lambda jd, pl, pp: strength._vaaradhipathi(jd, pl),
     'hora': lambda jd, pl, pp: strength._hora_bala(jd, pl), 'ayana': lambda jd, pl, pp: strength._ayana_bala(jd, pl),
     'chesta': lambda jd, pl, pp: strength._cheshta_bala_new(jd, pl, use_epoch_table=False), 'drik': lambda jd, pl, pp: strength._drik_bala(jd, pl)}
while len(out) < 200:
    y = random.randint(1952, 2049); m = random.randint(1, 12); d = random.randint(1, 28); hh = random.randint(0, 23); mi = random.randint(0, 59)
    lat = round(random.uniform(-55, 60), 2); lon = round(random.uniform(-179, 179), 2); tz = round(lon / 15 * 2) / 2
    pl = drik.Place('x', lat, lon, tz); jd = utils.julian_day_number((y, m, d), (hh, mi, 0))
    pp = charts.rasi_chart(jd, pl)
    r = {'in': [y, m, d, hh, mi, lat, lon, tz]}
    try:
        for k, f in F.items(): r[k] = [round(float(x), 3) for x in list(f(jd, pl, pp))[:7]]
        b, mm = charts.benefics_and_malefics(jd, pl, exclude_rahu_ketu=True); r['mercBen'] = 3 in b
    except Exception as e:
        continue
    out.append(r)
import os
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs'); os.makedirs(d, exist_ok=True)
json.dump(out, open(os.path.join(d, 'jhora_shadbala.json'), 'w'))
print(len(out))
