"""Reference UTC offsets for tests/timezones.test.cjs, from Python's zoneinfo (the IANA time zone database installed on the
machine; its version is written into the file). For 40 zones with eventful histories (war time, double summer time, zones that
moved, half-hour and 45-minute zones, the date line) it lists:
  - every change of offset between 1900 and 2030, with the local clock time one hour before and one hour after it;
  - random local times in every decade;
  - local times just before and after midnight on the day of a change.
Clock times that happen twice (when clocks go back) or never (when they go forward) are kept apart, with both possible offsets.
Run: python3 tools/audit/tz_ref.py   (writes tests/tz-reference.json)
"""
import json, os, random, datetime as dt
from zoneinfo import ZoneInfo

ZONES = ['Asia/Kolkata', 'Asia/Dhaka', 'Asia/Karachi', 'Asia/Kathmandu', 'Asia/Colombo', 'Asia/Dubai', 'Asia/Singapore', 'Asia/Kuala_Lumpur',
         'Asia/Tokyo', 'Asia/Shanghai', 'Asia/Hong_Kong', 'Asia/Jerusalem', 'Asia/Tehran', 'Asia/Kabul', 'Asia/Yangon', 'Asia/Jakarta',
         'Europe/London', 'Europe/Dublin', 'Europe/Paris', 'Europe/Berlin', 'Europe/Moscow', 'Europe/Istanbul', 'Africa/Cairo',
         'Africa/Johannesburg', 'Africa/Nairobi', 'America/New_York', 'America/Chicago', 'America/Denver', 'America/Phoenix',
         'America/Los_Angeles', 'America/Halifax', 'America/St_Johns', 'America/Sao_Paulo', 'America/Caracas', 'America/Mexico_City',
         'Australia/Sydney', 'Australia/Adelaide', 'Australia/Perth', 'Pacific/Auckland', 'Pacific/Apia']
UTC = dt.timezone.utc
rnd = random.Random(20261211)

def off(z, t_utc):
    return t_utc.astimezone(z).utcoffset().total_seconds() / 3600

def transitions(z, y0=1900, y1=2031):
    t = dt.datetime(y0, 1, 1, 12, tzinfo=UTC); prev = off(z, t); out = []
    while t.year < y1:
        n = t + dt.timedelta(days=1); o = off(z, n)
        if o != prev:
            lo, hi = t, n                      # find the minute of the change
            while (hi - lo) > dt.timedelta(minutes=1):
                mid = lo + (hi - lo) / 2
                if off(z, mid) == prev: lo = mid
                else: hi = mid
            out.append((hi, prev, o))
        t, prev = n, o
    return out

def local_parts(z, t_utc):
    l = t_utc.astimezone(z)
    return l.strftime('%Y-%m-%d'), l.strftime('%H:%M')

def offsets_for_local(z, date, time):
    """All offsets that this local clock time can have (two for a time that happens twice, none for one that never happens)."""
    y, m, d = map(int, date.split('-')); hh, mm = map(int, time.split(':'))
    found = set()
    for fold in (0, 1):
        l = dt.datetime(y, m, d, hh, mm, tzinfo=z, fold=fold)
        u = l.astimezone(UTC)
        if u.astimezone(z).replace(tzinfo=None) == l.replace(tzinfo=None): found.add(l.utcoffset().total_seconds() / 3600)
    return sorted(found)

cases, special = [], []
for name in ZONES:
    z = ZoneInfo(name)
    for t, o1, o2 in transitions(z):
        for u in (t - dt.timedelta(hours=1) - dt.timedelta(minutes=max(0, (o1 - o2) * 60)), t + dt.timedelta(hours=1) + dt.timedelta(minutes=max(0, (o1 - o2) * 60))):
            date, time = local_parts(z, u); offs = offsets_for_local(z, date, time)
            (cases if len(offs) == 1 else special).append({'zone': name, 'date': date, 'time': time, 'offsets': offs, 'kind': 'next to a change'})
        # the clock times inside the change: twice (clocks back) or never (clocks forward)
        mid = t + dt.timedelta(minutes=abs(o2 - o1) * 30)
        date, time = local_parts(z, mid if o2 < o1 else t)
        if o2 > o1:   # forward: the hour after the change in the old clock never happens
            l = (t + dt.timedelta(hours=o1)).replace(tzinfo=None) + dt.timedelta(minutes=abs(o2 - o1) * 30)
            date, time = l.strftime('%Y-%m-%d'), l.strftime('%H:%M')
        offs = offsets_for_local(z, date, time)
        special.append({'zone': name, 'date': date, 'time': time, 'offsets': offs, 'kind': 'twice' if len(offs) == 2 else 'never' if not offs else 'once', 'change': [o1, o2]})
        # midnight on the day of the change
        for hhmm in ('00:05', '23:55'):
            date = (t + dt.timedelta(hours=o1)).strftime('%Y-%m-%d'); offs = offsets_for_local(z, date, hhmm)
            (cases if len(offs) == 1 else special).append({'zone': name, 'date': date, 'time': hhmm, 'offsets': offs, 'kind': 'midnight on a change day'})
    for decade in range(1900, 2031, 10):
        for _ in range(4):
            y = rnd.randint(decade, min(decade + 9, 2030)); m = rnd.randint(1, 12); d = rnd.randint(1, 28); hh = rnd.randint(0, 23); mm = rnd.randint(0, 59)
            date, time = f'{y:04d}-{m:02d}-{d:02d}', f'{hh:02d}:{mm:02d}'; offs = offsets_for_local(z, date, time)
            (cases if len(offs) == 1 else special).append({'zone': name, 'date': date, 'time': time, 'offsets': offs, 'kind': 'random'})
ver = open('/usr/share/zoneinfo/tzdata.zi').readline().split()[-1] if os.path.exists('/usr/share/zoneinfo/tzdata.zi') else 'unknown'
out = {'source': f'Python zoneinfo, IANA tz database {ver}', 'generated': str(dt.date.today()), 'zones': ZONES, 'cases': cases, 'special': special}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests', 'tz-reference.json'), 'w'), separators=(',', ':'))
print(len(cases), 'clock times with one offset,', len(special), 'that happen twice or never')
