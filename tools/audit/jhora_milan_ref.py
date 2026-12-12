"""Kundli milan reference from PyJHora (jhora/horoscope/match/compatibility.py) for every pair of Moon nakshatra-padas:
108 x 108 = 11,664 ordered (groom, bride) pairs. North: the eight koota scores; South: the ten porutham verdicts.
Output: logs/jhora_milan.json. Run with PyJHora on PYTHONPATH (see tools/audit/README or REFERENCE.md)."""
import json, os, sys
from jhora import const
from jhora.horoscope.match import compatibility as cm

out = []
for bn in range(1, 28):
    for bp in range(1, 5):
        for gn in range(1, 28):
            for gp in range(1, 5):
                n = cm.Ashtakoota(bn, bp, gn, gp, method=const.CHART_STYLE.NORTH_INDIAN)
                s = cm.Ashtakoota(bn, bp, gn, gp, method=const.CHART_STYLE.SOUTH_INDIAN_REGULAR)
                north = [n.varna_porutham()[0], n.vasiya_porutham()[0], n.nakshathra_porutham()[0], n.yoni_porutham()[0],
                         n.raasi_adhipathi_porutham()[0], n.gana_porutham()[0], n.raasi_porutham()[0], n.naadi_porutham()[0]]
                south = [s.dina_porutham_south(), s.gana_porutham_south(), s.mahendra_porutham_south(), s.sthree_dheerga_porutham_south(),
                         s.yoni_porutham_south(), s.raasi_porutham_south(), s.raasi_adhipathi_porutham_south(), s.vasiya_porutham_south(),
                         s.rajju_porutham_south(), s.vedha_porutham_south()]
                out.append([bn, bp, gn, gp, north, [bool(x) for x in south]])
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs', 'jhora_milan.json')
json.dump({'source': 'PyJHora compatibility.py', 'order_north': ['varna', 'vashya', 'tara', 'yoni', 'maitri', 'gana', 'bhakoot', 'nadi'],
           'order_south': ['dina', 'gana', 'mahendra', 'stree', 'yoni', 'rasi', 'rasiAdhi', 'vasya', 'rajju', 'vedha'], 'pairs': out}, open(dst, 'w'))
print(len(out), 'pairs ->', dst)
