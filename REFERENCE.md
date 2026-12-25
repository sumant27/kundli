# Reference checks

This file says what the app's calculations are checked against, how many samples are used, how close they must agree, and where a difference is a known difference of method rather than an error.

Every check below runs on GitHub on the release branch before a version is published (the **Tests** workflow), and can be run on any computer:

```
node --test tests/*.cjs                       # engine, dasha, reference data (Shadbala and 240 charts against PyJHora, every
                                              # difference explained), time zones, sky engine, desktop copies
node tools/audit/se_compare.cjs               # 1000 moments against Swiss Ephemeris
node tools/audit/jhora_milan_compare.cjs      # 11,664 milan pairs against PyJHora (also run by tests/milan.test.cjs)
pip install playwright && python -m playwright install chromium
python tests/ppf_browser_test.py              # the prediction report in a real browser
python tests/app_browser_test.py              # taps on a phone, Khagol-Bhugol screen, Varga and Lal Kitab views in 9 languages, backup and restore
python tests/ai_browser_test.py               # AI sign-in, own keys, answers and errors, against stand-ins for the AI companies
python tests/regress_212_browser_test.py      # the faults found in 2.1.1 (each fails on 2.1.1)
python tests/regress_213_browser_test.py      # the faults found in 2.1.2 (each fails on 2.1.2)
python tests/chart_geometry_browser_test.py   # chart labels inside their houses, 3 styles, 9 languages (Urdu too)
python3 tools/audit/se_fresh.py SWETEST EPHE   # a fresh Swiss Ephemeris reference (tests/se-fresh-reference.json)
python tests/switch_browser_test.py           # switching kundlis leaves nothing behind, on every screen
python tests/sw_upgrade_browser_test.py       # update from the previous release with an offline copy and saved kundlis
node tools/audit/jhora_kalachakra_compare.cjs ASTRO   # Kalachakra dasha against PyJHora on 260 charts (needs the engine file)
python tests/features_220_browser_test.py      # 2.2.0: no birth time, Western chart, Kalachakra and Bhrigu screens, hast rekha, Milan workings, worksheets
python tests/lock_220_browser_test.py          # 2.2.0: app lock and password-protected backups
python tests/print_220_browser_test.py         # the kundli print in 9 languages: one page as it comes, more when more is ticked, never small letters; the report header
python tests/desk_220_browser_test.py          # 2.2.0: groups, two kundlis side by side, keyboard shortcuts
python tests/report_220_browser_test.py        # 2.2.0: the new parts in the Word and HTML reports and in what the AI is told
python tests/urdu_220_browser_test.py          # 2.2.0: Urdu right to left, measurements in order, reports
python tests/fit_300_browser_test.py           # every word inside its box, no text on text: 42 screens, 9 languages, both views, 320 to 1440 px; how to install on a phone
python tests/mobile_220_browser_test.py        # on a phone (Pixel 7; BROWSER=webkit as an iPhone 13): every screen in 9 languages (VIEW=saral: the simple view)
python tests/sense_300_browser_test.py         # 3.0.0: the simple view: rules worked out twice on random charts, no contradictions, crowded house, questions, prashna, events, filters, milan, reports
python tests/palm_300_browser_test.py          # 3.0.0: hast rekha from a photo
python tests/detail_310_browser_test.py        # 3.1.0: a page for every subject, taps on every planet of every chart, aspects and yogas in words, one word for one time
node --test tests/day_311.test.cjs             # 3.1.1: the panchang of a day against 262 published times for New Delhi, 2,000 random days and places, the Vikram year
node --test tests/place_311.test.cjs tests/engine_311.test.cjs   # 3.1.1: places by the sound of their names; the quicker search for sign changes gives the same moments
node --test tests/fest_311.test.cjs            # 3.1.1: vrat and tyohar against published lists for New Delhi, India and California, and the years with a special rule
python tests/typed_311_browser_test.py         # 3.1.1: everyday words, questions, festival dates and place names in ten scripts, as people type them
python tests/gati_311_browser_test.py          # 3.1.1: who is retrograde or combust, from when until when, against Swiss Ephemeris; the block in nine languages
python tests/jhora_second_browser_test.py      # 3.1.1: conditional dashas, Shodhya Pinda, Vimshopaka, special lagnas, times of a day, yogas, against PyJHora
python tests/jhora_third_browser_test.py       # 3.1.1: ties of lords, friendship, drishti, Mudda dasha, argala, Tajik pairs, against PyJHora
python tests/views_311_browser_test.py         # 3.1.1: what one page says, every other page says: 24 parts
python tests/jump_311_browser_test.py          # 3.1.1: a button that leads to a place on another page shows its heading
node tools/audit/se_wide_compare.cjs           # 3.1.1: KP, varshphal, rising and setting, the limbs of a day, eclipses, sign changes, against Swiss Ephemeris (also tests/se_wide.test.cjs)
node --test tests/tara_311.test.cjs            # 3.1.1: from when until when Jupiter and Venus cannot be seen, against published dates of six cities
python tests/look_311_browser_test.py          # 3.1.1: nothing cut off or empty on any page, the menu of a phone, the short print on two pages, pages that do what they say
python3 tools/audit/many/many.py numbers 0 5000      # 3.1.0: random kundlis worked out again by a second program
python3 tools/audit/many/many.py words 0 5000 hn 2   # 3.1.0: every page of random kundlis read back (hn, hi, en, sa, ta, te, kn, ml, ur)
```

The released app files have their own workflows (Android, Windows, Mac, iPhone) and the 200 charts run in every language
(`full-audit.yml`); see "Changes and checks in 2.1.1". The faults found in 2.1.1 and 2.1.2 have their own checks, each of which
fails on that version and passes now; see "Changes and checks in 2.1.2" and "... in 2.1.3".

## Reference tools and versions

| Tool | Version | Used for |
|---|---|---|
| Swiss Ephemeris `swetest` (Astrodienst) | 2.10.04, built from source | planet and node longitudes |
| PyJHora, the open Python port of Jagannatha Hora | 5.0.8.2, git `6fca1477ce868459d95fe8227e0c0e55803ea134` (github.com/naturalstupid/PyJHora, 30 Nov 2026; newer than the 5.0.6 release on PyPI) | vargas, panchang, sunrise, Ashtakavarga, dashas to prana level, Chara dasha, Jaimini, special lagnas, sahams |
| pyswisseph (under PyJHora) | 2.10.04, git `91ec656` | |
| K.S. Charak, *Varshaphala*, ch. VI | worked example | Tajik Panchavargiya Bala |
| B.V. Raman, *Graha and Bhava Balas* | worked example, 16 Oct 1918 | Shadbala, every part |

Settings used for the references: Lahiri ayanamsa; Swiss Ephemeris apparent geocentric longitudes in UT; PyJHora with its default true node, sunrise at the centre of the Sun's disc and a 365.25-day dasha year (the same year the app uses, so the method itself is compared).

## Datasets in `tests/`

| File | Made by | Contents |
|---|---|---|
| `special-reference.json` | `tools/reference/make_special_reference.py` | 21 awkward births (3.0.0): positions, lagna, 81 antardashas each, three solar returns each |
| `se-reference.json` | `tools/reference/make_se_reference.py` | 300 dates from 1900 to 2098: Sun to Saturn, mean node and true node |
| `jhora-reference.json` | `tools/reference/make_jhora_reference.py` | 8 charts: positions, D2 to D60, panchang, sunrise and sunset, Ashtakavarga, Vimshottari, Yogini, Ashtottari, Shodashottari and Dwadashottari, Chara dasha (two methods), chara karakas, arudha padas, special lagnas; 1,000 prana-level dasha rows (2 charts); 256 saham values (8 charts) |

The 8 charts are neutral (historic dates or made-up births), never anyone's private data: Delhi 15 Aug 1947 00:05, New York 10 Mar 1985 14:30, Sydney 1 Jan 2000 06:00, Oslo 20 Dec 1975 03:15, Chennai 15 May 2010 23:45, Kolkata 2 Apr 1935 23:40, Mumbai 12 Nov 2023 17:30, London 21 Jun 1962 12:00. They cover both hemispheres, a far-north latitude, births before sunrise, near midnight and in the day, and 1935 to 2023.

Running either script again with the same tool versions gives the same file (checked: the Swiss Ephemeris file is reproduced to the last digit).

## Results

| What is compared | Samples | Allowed in the test | Largest difference found |
|---|---|---|---|
| Sun to Saturn, Swiss Ephemeris | 300 dates × 7 | 3″ | Mars 2.04″ (Moon 1.50″, Venus 1.34″, Jupiter 1.30″, Saturn 1.28″, Mercury 0.85″, Sun 0.43″) |
| Mean node, Swiss Ephemeris | 300 | 3″ | 0.10″ |
| True node, Swiss Ephemeris | 300 | 5″ | 2.45″ |
| Planets and lagna, PyJHora | 8 × 10 | 60″ | 45.3″, see note 1 |
| Divisional charts D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 | 1,200 placements | same sign | none differ |
| Tithi, nakshatra and pada, yoga, karana, weekday | 8 charts | same | none differ |
| Sunrise and sunset (centre of disc) | 16 | 20 s | 1.7 s |
| Ashtakavarga of Sun, Mars, Mercury, Jupiter, Saturn | 8 charts × 5 × 12 | same bindus | none differ |
| Ashtakavarga of Moon and Venus | 8 charts | totals 49 and 52, SAV 337 | see note 2 |
| Vimshottari antardasha starts | 240 | 0.5 day | 3.4 hours, see note 3 |
| Vimshottari down to prana level | 1,000 rows | 1 s after aligning the start | below 0.001 s, see note 3 |
| Yogini mahadasha starts | 40 | 0.5 day | 0.9 hours |
| Ashtottari mahadasha starts | 35 | 0.5 day | 0.9 hours, see note 4 |
| Shodashottari and Dwadashottari antardasha starts, same lords | 2 × 240 | 0.5 day | 3.4 hours, see note 3 |
| Chara dasha: the app's K.N. Rao / P.V.R. method against PyJHora's PVN_RAO, the app's "±1 year" method against PyJHora's KN_RAO | 8 × 2 × 12 | same sign, years within 0.01 | none differ (240 more charts: see 2.1.1) |
| Chara karakas (8, with Rahu) and arudha padas A1 to A12 | 8 charts | same | none differ |
| Sree lagna | 8 | 0.5° | within limit |
| Bhava, hora and ghati lagna | 8 × 3 | gap equals the Sun's motion since sunrise | see note 5 |
| Tajika sahams, day and night formulas | 256 | 2′ | 1.36′ |

Notes:

1. PyJHora gives geometric longitudes; the app gives apparent ones, like Swiss Ephemeris by default and printed panchangs. The two differ by aberration and light time, up to about 45″. Against Swiss Ephemeris the app agrees within about 2″.
2. PyJHora's Moon table differs in three rows (benefic places counted from the Moon, Mars and Jupiter) and its Venus table in one row (from Mars). The app keeps the rows printed in Brihat Parashara Hora Shastra (R. Santhanam's translation) and in B.V. Raman's *Ashtakavarga System of Prediction*, which most Indian software also uses. The totals (49, 52 and 337) are the same either way.
3. The dasha balance depends on the Moon's exact position, so the small difference of note 1 moves the whole Vimshottari timeline by a constant 1 to 2 hours. With that constant removed, all 1,000 prana-level starts agree to the second.
4. The app gives Abhijit its own share in Saturn's Ashtottari group, PyJHora does not, so a chart with the Moon in Purva Ashadha, Uttara Ashadha or Shravana is left out of this check (one of the eight).
5. The app counts bhava, hora and ghati lagna from the Sun's position at sunrise, as in BPHS; PyJHora counts from the Sun's position at birth. For births after that day's sunrise the gap equals the Sun's motion since sunrise within 0.05°; for births before sunrise it stays below that motion plus 0.2°.

## Khagol-Bhugol (sky and place)

`tests/khagol.test.cjs` checks the sky engine against `tests/khagol-reference.json`, which holds published numbers copied from their sources:

| What is compared | Source | Samples | Allowed in the test | Largest difference found |
|---|---|---|---|---|
| Lunar eclipses 2018 to 2029: greatest eclipse (TD) | NASA, *Five Millennium Catalog of Lunar Eclipses* (Espenak and Meeus) | 28 | 3 s | 1.8 s |
| Their gamma, penumbral and umbral magnitude | same | 28 × 3 | 0.0003, 0.0006 | 0.0001, 0.00024 |
| Their penumbral, partial and total durations | same | 62 | 0.5 min | 0.37 min |
| Solar eclipses 2018 to 2030: type (total, annular, hybrid, partial) | NASA, *Five Millennium Catalog of Solar Eclipses* | 30 | same | none differ |
| Their greatest eclipse (TD), gamma and magnitude | same | 30 × 3 | 4 s, 0.0003, 0.0006 | 2.5 s, 0.0001, 0.0004 |
| Annular eclipse of 21 June 2020 from 14 Indian cities: begin, maximum, end, annular phase | Government of India (Ministry of Earth Sciences) press release, 16 June 2020 | 14 × 3, plus 4 × 2 | 1 min; 0.4 min | 0.7 min (Mumbai end); annular phase 0.2 min |
| Their magnitude and obscuration | same | 14 × 2 | 0.01; 1% | 0.005; 0.5% |
| Moonrise and moonset, New Delhi | published tables | 7 × 2 | the same minute | all the same minute |
| Equinoxes and solstices of 2026 | published UTC minute | 4 | 1.5 min | under 1 min |
| Nutation, Moon distance, Sun and Venus places, sidereal time | Meeus, *Astronomical Algorithms*, worked examples 22.a, 47.a, 25.b, 33.a, 12.a | 5 | 0.01″ to 1″, 1 km | within limits |

Method: the Earth's shadow is enlarged by Danjon's rule, as in NASA's canon since 2009; the Moon's mean limb radius is k = 0.2724880 for partial phases and 0.2722810 for total and annular phases; places on the Earth use the WGS84 ellipsoid. City times depend on the exact coordinates: the Government of India table does not give the coordinates it used, so the test uses the app's own city list, which explains the small differences.

Planet events (rashi and nakshatra changes, retrograde and direct stations, combustion) are worked out from the same nirayana positions that are checked against Swiss Ephemeris above, and refined to the minute. Indian almanacs that use another variant of Lahiri can differ by a few minutes: Drik Panchang gives Makar Sankranti 2026 at 15:13 IST, the app 15:07 IST.

## Other automatic checks

- **Dasha structure** (`tests/dasha.test.cjs`): twelve charts, one for each lagna; mahadasha, antardasha, pratyantar, sookshma and prana periods are continuous and nested from birth to age 120; the dasha found for any date contains that date at every level; the balance at birth follows the Moon in its nakshatra.
- **Engine** (`tests/engine.test.cjs`): KP day lord from local sunrise, Tara koota, Shadbala against Raman's worked example (all parts), Yuddha bala, year and month lords, Mercury's company, Shadbala hora, Ashtottari with Abhijit, Tajik Panchavargiya Bala against Charak's worked example, Delta-T continuity.
- **Features** (`tests/features.test.cjs`): numerology (names, birth numbers, endings, ranking), remedy start times, the AI sign-in's PKCE storage and state, Kemadruma on both pages, Navagraha yantras, ghati-pal conversion, Lal Kitab rin.
- **Varshphal** (`tests/varsha.test.cjs`): four births, every year of age 0 to 119: the year starts when the Sun is back at its birth longitude (within 0.1″), one sidereal year apart, and the Muntha moves one sign a year.
- **Remedies and KP worksheet in a browser** (`tests/upay_kp_browser_test.py`): 24 charts covering all twelve lagnas, all eleven concerns (264 plans). A planet is strengthened only when it is a functional benefic for that lagna and calmed only when it is a functional malefic or a node; a gem is offered only for a strengthened benefic that owns neither the 6th nor the 8th house, nor the 12th unless it also owns a kendra or trikona (BPHS: the 12th lord gives the results of its other house; the lagna lord excepted), and is not Saturn, and a strong lagna lord never gets one; the plan follows the concern and the dasha on either side of a boundary date; the same input gives the same plan; the screen, the HTML report and the Word report show the same planets and the same first action; a saved list warns when the birth details change; every remedy line exists in all nine languages (Urdu takes the Hinglish remedy text, as the app does); every pick has a plant remedy and, where daan is chosen, whom to give it to; the remedy library repeats no line and puts the puja with its offering first; the traditional Budh remedies (Tulsi on Wednesday, durva to Ganesh, green moong and cloth to a Kinnar, a young girl, a student or a Brahmin, green fodder to a cow, Vishnu Sahasranama) are present; no remedy text uses frightening or absolute words. KP worksheet: each level is the right lord, planet and star-lord houses equal the KP "houses signified" table, event results follow their rule, and the screen fills in every language.
- **One chart, one verdict** (`tests/consistency_browser_test.py`): twelve charts (all lagnas), nine languages. Each planet card's verdict matches the class of that planet's dasha periods; a favourable planet that is weak reads "good, but slowly" on its card and wherever its periods are judged, and no other planet gets that note; a life area is never the opposite of its main house's card; no card repeats a sentence (a planet that rules two houses gets one sentence for both); remedies only strengthen planets their card calls favourable and only calm planets their card says to handle with care.
- **Privacy and polar births in a browser** (`tests/privacy_polar_browser_test.py`): the Privacy screen in every language; a key kept "only for this session" never reaches localStorage; "Delete all data" asks first and then removes every saved kundli, setting and key; births in polar day or night (Tromsø, Svalbard, Alert, McMurdo, latitude 89.9°) make a chart, show the polar note, and every screen opens without errors.
- **Prediction report in a browser** (`tests/ppf_browser_test.py`): twelve charts (all lagnas) and nine languages. Every section is present; all eight life areas show what supports, what holds back and, where they exist, the conflicting signs; the five running dasha levels; the pratyantar timeline; every antardasha from birth; every mahadasha to age 120; entered life events; no empty or broken values; the same input gives the same report; and the results differ from chart to chart. These checks test the software. They do not and cannot show whether a prediction comes true.
- **Desktop copies** (`tests/desktop.test.cjs`): the Windows setup and the Mac app carry exactly the current `index.html`, `sw.js` and manifest. The Mac build also compares the files its built-in server delivers with the repository before it publishes.

## Methods added in 2.0.0

- **Shodashottari (116 years) and Dwadashottari (112 years)**, BPHS ch. 46: the 27 nakshatras are dealt to the eight lords in turn, from Pushya going forward (Shodashottari: Sun 11, Mars 12, Jupiter 13, Saturn 14, Ketu 15, Moon 16, Mercury 17, Venus 18) and from Revati going back (Dwadashottari: Sun 7, Jupiter 9, Ketu 11, Mercury 13, Rahu 15, Mars 17, Saturn 19, Moon 21). The screen says whether each applies: Shodashottari when the lagna is in the Sun's hora in Shukla paksha or the Moon's hora in Krishna paksha, Dwadashottari when the navamsa lagna is Taurus or Libra.
- **KP significator worksheet**: houses of a planet are the house it occupies (Placidus cusps) and the houses it owns; Rahu and Ketu also carry their sign lord's houses, as the planet itself or as another planet's star lord. Levels shown: the planet, its star lord, its sub lord, the sub lord's star lord, its sub-sub lord. Event check: the sub lord of the event's main cusp, judged by its star lord's houses and confirmed by its own sub lord; event groups marriage 2-7-11, job 2-6-10-11, business 2-7-10-11, education 4-9-11, children 2-5-11, house 4-11-12, foreign 3-9-12 (K.S. Krishnamurti, KP Readers).
- **Traditional remedies per planet**: whom the daan goes to (Sun: father-figures or a temple priest; Moon: mother or an elderly woman, Shiva temple; Mars: a brother or young man, Hanuman temple; Mercury: young girls, a student, a Kinnar or a Brahmin; Jupiter: a teacher or Brahmin; Venus: young girls or women, Lakshmi temple; Saturn: labourers, the elderly poor, people with a disability; Rahu: cleaners; Ketu: a sadhu or a Ganesh temple). The planet's plant follows the Navagraha van samidhas (Aak, Palash, Khair, Apamarg, Peepal, Gular, Shami, Durva, Kusha), with Tulsi for Mercury and the banana plant for Jupiter as commonly done. Each plan runs from the easiest step to the most involved (daily conduct, seva for the house the planet sits in, mantra, daan, plant, puja, path, fast, full japa) and starts on the planet's weekday in Shukla paksha.
- **Numerology advice**: a number suits the person when its planet is a friend of both the moolank and bhagyank planets (best), of one and neutral to the other (good); the person's own moolank and bhagyank count at least as good. Mobile, house and vehicle numbers are judged by their digit total (see 2.1.0 below); name spellings are suggested only as an option.
- **Polar births**: where the Sun does not rise or set on the birth day, sunrise-based items (panchang day, hora, kaal, day or night birth) use the sunrise and sunset at latitude 65° on the same meridian, and the chart says so. KP cusps (Placidus) are not drawn beyond 66°.

## Changes and checks in 2.1.0

An outside review (another AI assistant) listed possible faults. Each one was checked against the published sources and the app's own code; what was right was fixed and locked in a test, what was not is noted here.

**Shadbala, checked against B.V. Raman's worked example** (`tests/engine.test.cjs`). Every part now matches the book within rounding, except two places where the book itself is off or uses old tables:
- Fixed: the Sun's and the Moon's Chesta bala were counted twice (their Ayana and Paksha bala are already doubled inside Kala bala, as in the book). Their Chesta row is now 0 and the screen says why.
- Fixed: Mercury counts as a malefic in Paksha and Drik bala (and in Bhava bala aspects) when it shares its sign with more malefics than benefics (Sun, Mars, Saturn, Rahu, Ketu, waning Moon against Jupiter, Venus, waxing Moon; on a tie the nearer planet decides). In the 1918 example Mercury sits with the Sun.
- Fixed: year and month lords follow Raman's Ahargana (Table I): the book's year Saturn and month Mercury are reproduced, and PyJHora agrees on 209 of 209 random dates after 1951 (`tools/audit/jhora_yearlord_compare.cjs`; PyJHora counts no leap days before its 1951 base).
- Fixed: Chesta bala averaged two longitudes the long way round when they lay on both sides of 0° Aries (wrong by up to 40 virupas in about one chart in ten).
- Added: Yuddha bala (BPHS 27.20). When two of Mars, Mercury, Jupiter, Venus and Saturn are within 1°, the difference of their strength up to Hora bala, divided by the difference of their disc diameters (9.4, 6.6, 190.4, 16.6, 158.0), goes to the planet to the north and is taken from the other.
- Kept: the minimum Shadbala of the Sun is 390 virupas (6.5 rupas, BPHS and Raman; PyJHora uses 300). Mars's Dig bala is 55.42 in the 1918 chart; the book prints 64.30, above the 60-virupa maximum, because an arc over 180° was not taken from 360°. Mean longitudes come from modern elements; Raman's tables (from Kedarnath Dutt's *Book of Fate*) put Mercury's seeghrocha about 12° and Venus's about 2° elsewhere in 1918, so their Chesta can differ by a few virupas from table-based software. No aspect counts more than 60 virupas.
- (Superseded in 2.1.1 by a check that explains every single difference, see below.) 200 random charts against PyJHora (`tools/audit/jhora_shadbala_compare.cjs`): Uchcha, Saptavargaja, Oja-yugma, Kendradi, Drekkana, Dig, Paksha, Tribhaga, Abda, Vara, Ayana agree; the remaining differences are PyJHora's own (whole sign as moolatrikona, arcs over 180°, a weekday that changes at UT midnight for Hora bala, day and night split at 12:00 clock time for Nathonnatha, the long-way average in Chesta).
- Bhava bala stays lord's Shadbala + Bhava Dig bala + aspects on the bhava madhya (BPHS 27; Phaladeepika IV.24). Extra points for occupants or for day and night signs, which some authors add, are not included because no source for them could be checked.

**Yogas**
- Kemadruma: the Yoga page and the Dosh page now use one rule. It is cancelled when one of Mars to Saturn is in a kendra from the lagna or from the Moon; the Moon itself is not counted.
- Neecha Bhanga: the same test now decides the promise score, the strength word (a planet with cancelled debilitation is not called weak only for being debilitated) and the life areas.
- The Yoga list says where the rules come from: most from BPHS, Brihat Jataka and Phaladeepika; Kaal Sarp, Grahan, Guru-Chandal and similar doshas are later traditions. Gajakesari keeps the basic rule (Jupiter in a kendra from the Moon) and is marked weaker when Jupiter is debilitated or combust.
- The past-years list no longer says that matching events prove the birth time; it says a good match supports it. Spells shorter than about three months are joined to the nearer phase, and the heading says so.

**Remedies**
- Start time: a planet's own hora is the first twelfth of the daylight (not a fixed hour); if it is running already the window starts now. Rahu and Ketu have no hora of their own, so for them only "the evening after sunset" is given, with no end time. The text says it is a traditional suggestion, not a full muhurta.
- The plants are the graha-shanti samidhs in the order of the planets: arka, palasha, khadira, apamarga, pippala, udumbara, shami, durva, kusha (Yajnavalkya Smriti 1.295-308; the same list in Agni Purana ch. 164 and Garuda Purana ch. 101). Daan items follow the common Navagraha daan lists.

**Numerology**: the total of the digits decides. The last digit and repeated digits are only side notes, shown when the total does not suit. For a new number the app lists the last digits that make the total suit while keeping the other digits, and it can rank a list of numbers pasted by the user (for example those an operator offers). It warns not to give up a working mobile number or a registered vehicle number, or to change a legal name, only for numerology.

**AI sign-in**: the PKCE verifier lives only in the tab's session storage (copies left in localStorage by older versions are removed), a pending sign-in expires after 30 minutes, a returning code needs the exact state, and an unrelated `?code=` in the address is left alone. The desktop helper hands a code out once, only for its state, within 5 minutes (tested in the private source). Besides the OpenRouter login, the AI screen now guides the person to make a key with their own Google account at Google AI Studio (free Gemini allowance), OpenAI or Anthropic; the chat apps themselves do not let other apps sign in.

**Large-sample audit** (`tools/audit/`, logs in `tools/audit/logs/`):
- `sample_audit.py`: 200 random charts (1900-2099, 55°S to 72°N, 20 beyond the polar circles, mean and true node, three ayanamsas), every screen in one of 9 languages each (Urdu since 2.2.0), a phone-sized window for every fifth chart; checks page errors, broken values, empty screens, card-dasha agreement, repeated sentences, Shadbala sums, Kemadruma on both pages, remedies for all eleven concerns, numerology. The Tests workflow runs it on every change, and 48 charts again in Firefox and in WebKit.
- (Superseded in 2.1.1: that sample was made without Swiss Ephemeris's data files, see below.) `se_sample.py` + `se_compare.cjs`: 200 random moments against Swiss Ephemeris: planets within 2", mean node 0.1", true node within 33", ascendant within 25" (93" at 66° latitude, where the ascendant moves fastest).

## Changes and checks in 3.1.1

The planets, the dashas, the strengths and the verdicts of a kundli are the ones of 3.1.0. After it was out, every page was looked at once more the way a person sees it, on a phone and on a laptop, and what a page says was compared with what it does and with published lists.

**Dates put right**

- **Vrat and tyohar.** A festival was placed by its tithi at its time of day alone. The panchang texts know more, and without it Raksha Bandhan 2026 stood a day early and Holi, Akshaya Tritiya, Karwa Chauth, Dussehra or Chhath a day off in some years. The rules now: Holika Dahan and Raksha Bandhan keep away from Bhadra (and move to the next day only if Purnima lasts long enough there: three and a half prahars, three muhurtas); Akshaya Tritiya needs three muhurtas after sunrise; when Chaturthi meets no moonrise, Karwa Chauth is the day it rules at sunrise; Dussehra looks at Shravana nakshatra; Janmashtami is the later of two midnights; Chhath goes by the tithi at sunrise; an Ekadashi that rules two sunrises is kept on the second, and one whose Dwadashi touches no sunrise a day earlier, so that the fast can be broken (the Smarta rule)
- **22 more days** in the month calendar: Lohri, Sheetala Ashtami, Parashurama and Narasimha Jayanti, Vat Savitri, Shani Jayanti, Vat Purnima, Ganga Dussehra (in the adhik month when Jyeshtha comes twice), Rath Yatra, Hariyali and Kajari Teej, Varalakshmi Vratam, Onam, Rishi Panchami, Radha Ashtami, Pitru Paksha and Sarva Pitru Amavasya, Tulsi Vivah, Kaal Bhairav Jayanti, Vivah Panchami, Gita and Dattatreya Jayanti; Purnima, Amavasya and each sankranti stand in the list of the month too
- **Muhurta** offered wedding days in Kharmas. Now the stretches in which tradition keeps no wedding are left out and named: Kharmas (the Sun in Dhanu or Meena), Chaturmas (Devshayani to Dev Uthani Ekadashi), an adhik month, Jupiter or Venus out of sight near the Sun, with three days before and after (see *Seen and not seen* below), and Holashtak; for mundan also Dakshinayan; for a vehicle, a business or land only Kharmas and the adhik month; none for a journey or a naming. One box brings them back. If nothing is left, the next open day is named. An hour before sunrise is listed under the evening before, with its own date beside it. The month calendar names the same stretches. The lists published for New Delhi for 2027 (96 wedding days, 45 for a new house) showed three finer points, now kept: Kharmas is closed by whole days, sunrise to sunrise, with the day of the Sankranti itself; a wedding is not set in the first quarter of Magha and Mula or the last quarter of Revati; a new house is entered only in Magha, Phalguna, Vaishakha, Jyeshtha, Kartika and Margashirsha, counted from new moon to new moon (and a mundan is not kept in Chaitra). For a vehicle, a business, land, a naming, a mundan and the start of studies the box *daytime only* is ticked at first. Under the result the page says which weekdays it keeps to, and that a printed almanac may take others too and so show more days

**What a page said and what it did**

- "Tap a day" in the month calendar did nothing; it opens that day now, and the word for the day (good, plain, with care) is one judgement on both pages. The day of the birth star is a plain day, never a good one for something new
- On the pages of a day, of the transit wheel and of the biorhythm the card above went on speaking of today after another date was chosen; the simple view of the worksheet asked for a date and had no field for it
- In the Simple view the numerology form asked for a mobile, house and vehicle number, a partner and a list of numbers and gave no answer; each has a card now, with a word (good, neutral, avoid), the sum and what to do. A muhurta list goes away when the form above it is changed, so it never stands under another question
- The page of planet strength named the planet with the fewest points as the weakest while the page of positions named another (a planet close to the Sun, for example). Both name the same planets now; the order by points stands beside it, with the reason why the two can differ
- About a ruling planet the list of the houses could say "sits well, in house 11" and a subject of life "in house 11, where it has to work harder". One sentence now, from one judgement: its house and what it can do
- **Gems.** A planet that rules house 5 or 9 and a hard house too (Jupiter for Leo, Saturn for Virgo and others) was "do not wear" though the cards called it a helper; it is "only after an expert check" or "not needed" now, and no helper has its gem refused. The three stones that most software names (life, benefic, lucky: lords of the lagna, house 5 and house 9) are shown, each with the verdict of this chart
- **Ghaat chakra**, the one table of a usual janam patri that was missing, stands on the Avakhada page: month, tithis, weekday, nakshatra, quarter of the day, lagna and Moon sign by the birth Moon, after the Muhurta Chintamani, for a long journey or a dispute only. Ghaat yoga and karana are left out, because the published lists do not agree on them
- **Janmashtami** has a second line, *(Vaishnava)*, in the years in which the public holiday falls a day later (2025, 2027)
- **Letters for a name.** The letter of the own quarter was listed again among "the others", and names with it did not come first

**What people type**

- **A sentence in the page search** ("shaadi ki tareekh kab hai") found nothing, because every word had to stand in the name of a page. The small words are left aside now, the pages with the most of the others are shown, and many more everyday words are known (gemstone, rashifal, nayi kundli, the names of the festivals). What reads like a question gets a row of its own, which opens the question page with the answer
- **The question page** knew the ready questions in other words, but not a third of the questions people ask most: when a good time comes, the own rashi, lagna or nature, a raja yoga, Kaal Sarp or another dosh, a remedy or a mantra, the day today or tomorrow, a muhurat, a name for a child. They are answered now from the same cards as on the other pages. "At what age will I marry" was taken for a question about the length of life; it is one about marriage. Who writes that the mind is heavy gets the words of care and the telephone number beside the answer
- **"When is Diwali?"** Fasts, festivals and eclipses are answered with their date, from the same rules as the month calendar (`tests/typed_311_browser_test.py` asks for 41 of them in seven languages and compares with the published days)
- **Without a kundli** a personal question was answered from the chart of the present moment, with a note above. It is not answered from it any more; the way to an answer is shown (the birth details, or the Prashna page)
- **The place of birth** may be typed in its own letters (Hindi, Tamil, Telugu, Kannada, Malayalam, Urdu, Bengali, Punjabi, Gujarati, Odia) or with another spelling (Banglore): names are compared by their sound, on the device and without the internet. `tests/place_311.test.cjs` holds some 270 usual names, and each brings its place first

**The start of the app** is about 40 percent quicker: the sign changes of Jupiter and Saturn over a whole life, which took nearly half of it, are looked for in a shorter way with the same result to the last bit (`tests/engine_311.test.cjs`, and 82,000 sign changes compared with the old way)

**Old phones.** Android 10 may still carry a browser part (WebView) of 2019. It drops every style rule, and stops a script, at a selector it does not know, and it knows no space between the parts of a row. The build writes such selectors out in the old way and gives margins instead of the missing space; `tests/oldphone_311.test.cjs` and the start of the app on Android 10 watch over it

**What the eye found**



- **Finding a page on a phone.** The list of all 43 pages stood about six screens down on the home page. Now the last button of the bar at the foot is *Menu*: it opens the whole list, and a word typed there (in the chosen language, or an everyday English, Hinglish or Hindi word such as "shaadi", "naukri", "grahan") leaves only the pages that belong to it; the ten subjects of life are found by name too. The same search stands over the list beside the page on a computer. The back button of the phone closes the menu first
- **Tables wider than their place.** Some were cut off at the right edge without a word: the ghati-pal values, the biorhythm table and the transit table on a phone, the dasha tables on a laptop, and in the Expert view of the Western chart the very column that says what an aspect does. Now the words in a table wrap first; when that is not enough, the names in the first column stay in view while the rest slides, and a line above says that there is more
- **Lists of planets on a phone** take two short lines for each planet instead of seven; the coloured dot no longer floats away from its name
- **The short print** promises one or two pages, but the parts ticked at the start filled three. The words and the advice of a subject now share a paragraph and the default print fits two pages in every language; the column with the state of each planet, which was empty, is filled
- **Muhurta** begins with an everyday purpose (marriage) instead of an open list of 114 choices; the lists are there for those who choose themselves and in the Expert view. In the Simple view the result is the date, the time and its length
- **Jeevan phal** shows the lagna, its lord, the rashi and the nakshatra that its name promises, before the subjects
- **The Word report** still had the old short list of yogas ("weak: Mercury combust") beside the new one that says yes or no and why; it is gone. Every table gives its columns room by what stands in them (the table of the year's periods took three pages, now one), no row and no chart is cut by the end of a page, the state of each planet is written, a sentence no longer stands as a heading. The file follows Word's own schema (checked with the published XSD)
- **The saved web report** was wider than a phone, so the phone showed it in tiny letters; now the big planet table becomes a card for each planet there, and the first facts have a line for the name and one for the value
- **Sarvatobhadra chakra and Vimshopak** have enough room on a laptop, and long nakshatra names stay in one piece
- Coloured labels no longer break over two lines; a link in the browser's blue has the colour of the app; the table of upagrahas, which stood without a heading in the Simple view, belongs to the Expert view; the selector "see the kundli from" has its name beside it

**The check** (`tests/look_311_browser_test.py`): all 44 screens with their answers brought out, both views, 9 languages, at 360, 820 and 1280 px: nothing cut off without its line, no empty column, no broken label, no unstyled link, no floating dot; the menu with its search, its four ways to close and the back button; the short print of random births in every language, A4 and Letter, never more than two pages. The saved web report is opened on a phone and the Word report is read back in every language: no empty column, no doubled mark, no row or chart that may be cut. A tap on every day of a month, the cards above the date fields, the wedding days of 2026 (all among the days drikpanchang.com gives for New Delhi) and 250 random births on which strength, rulers and gems must be told in the same words on every page.

**The page of a day** used to give the names of the limbs at sunrise and no time at which they end. Now it is a whole panchang: tithi, nakshatra, yoga and karana with the time each ends and what follows, sunrise and sunset, moonrise and moonset, the signs of the Moon and the Sun, the month in both countings, Vikram and Shaka year, the fasts and festivals of the day, the good times (Brahma, Abhijit, Vijaya, Amrit, Nishita) and the ones to avoid (Rahu kaal, Yamaganda, Gulika, Dur muhurta, Varjya, Bhadra, Panchak, Disha shool), in nine languages, on paper two pages. The conventions: a day runs from sunrise to sunrise; Dur muhurta by weekday after the Muhurta Chintamani (Sunday 14, Monday 9 and 12, Tuesday 4 and the 7th of the night, Wednesday 8, Thursday 6 and 12, Friday 4 and 9, Saturday 1 and 2), so there is no Abhijit on a Wednesday; Varjya and Amrit begin at the ghati of the star (Mula has two Varjyas) and last four of its sixty parts; clock times are given to the nearest minute.

**The check** (`tests/day_311.test.cjs`): 225 times of twelve days as drikpanchang.com prints them for New Delhi and 37 more of six other days, all within two minutes. Against Swiss Ephemeris the end of a tithi is right to three seconds (the Moon's distance from the Sun differs by 1.7" at most over 900 moments from 1900 to 2100); Drik's own tithis end about a minute earlier. Moonrise and moonset are for the upper edge of the Moon as the eye sees it; Drik takes the middle of the Moon without the bending of light, which is 4 to 5 minutes later and earlier. The check also brought out a fault of older versions: for a birth in the first days of January that fell into the lunar month of Margashirsha (amanta) the Vikram and Shaka year in the kundli was one too high.

**Also new**: matching by the birth star alone (star and charan of both, or the charan whose letter begins the name), with the 36 points and the ten porutham; it gives what the full match gives, tried on 120,000 pairs of random births, and says so where the middle of Dhanu or Makar inside a charan leaves two totals possible. The month page has the list of all fasts and festivals of the year. The sign changes of Jupiter, Saturn and Rahu from 2025 to 2028 and a rising sign agree with published tables to two or three minutes.

**The dark look** of a phone had pages that could not be read: six colours were used but never defined, so white stayed under light letters (the subjects of life, the reading of the houses, the year's table). They are defined now, and part 9 of the check measures the contrast of every text on every page in both looks.

**The muhurta finder** leaves out Pitru Paksha and Holashtak for purchases, a new business and the start of studies too; house warming looks for the stars of a new house (fixed and soft: Rohini, the three Uttaras, Mrigashira, Chitra, Anuradha, Revati), and all its days of 2026 are among the published ones; the days that tradition counts good in themselves (Akshaya Tritiya, Dussehra, Dhanteras, Vasant Panchami, Dev Uthani and the first day of Chaitra, each for the works it is kept for) are named when they are not inside a stretch that is left out. The list of a whole year used to stop in October without a word when more than 300 pieces were found; the pieces are joined first now. In browsers without a month field (Firefox and Safari on a computer) the month pages have a list of months and a list of years.

**The festival dates** (`tests/fest_311.test.cjs`): 79 dates of the drikpanchang.com list for New Delhi 2026, every Ekadashi among them; 39 dates of lists for India 2027; 40 dates for Lancaster, California, 2027 (another latitude, another time zone, summer time); 97 dates of 2012 to 2025 in the very years in which the simple rule of a tithi gives the wrong day; and 1900 to 2199 without a hole: each festival once a year, Holi the day after the fire. Lists differ among themselves: for 2027 the holiday list of the Government of India has Holi on 23 March, the rule of the texts and most panchangs 22 March.

### Build 31101: retrograde and combust with their dates, and a second look at every calculation

**Who is retrograde, who is combust, since when and until when.** The page of the planets has a block for it, in both views and nine languages: at birth (the planet, its degree, the first and the last day, what it means), in the sky now (nine planets with their degree, "now, until ..." or "next: from ... to ..."), whether such things come from birth or from the ancestors (from the birth; tradition ties only Pitra dosh to the ancestors, and the block says whether it is in this kundli), and how exact the degrees are. The planet table of the Simple view shows both states too; it did not on a phone before.

**Seen and not seen.** For a wedding or a new house tradition asks whether Jupiter and Venus can be *seen*, not how many degrees they stand from the Sun. The muhurta finder now works it out as Drik Panchang does: the planet stands on the horizon of the place while the Sun is a certain depth below it (Jupiter: 7.7° when it is last seen in the evening, 9.6° when it is first seen in the morning; Venus: 6.3° on both sides of its far meeting with the Sun, 5.5° and 6° around the near one). All 30 published dates tried (Delhi, London, Dubai, Jeddah, Auckland, Sydney) are met to the day (`tests/tara_311.test.cjs`). As in the published lists of wedding days, three days before (the "old" planet) and three after (the "infant" one) are left out as well; every day the finder offers for weddings and new houses in 2026 and 2027 is inside those lists. The kundli itself keeps the degrees of the table below (Jupiter 11°, Venus 10° and 8°), and the block explains why the dates differ a little.

**Against Swiss Ephemeris, every planet and more than the planets**

| What is compared | How many | Largest difference |
|---|---|---|
| Sun to Saturn, both nodes, lagna, on 20,000 births 1900 to 2099, the whole world | 200,000 | Sun 0.5″, Moon 1.7″, Mars 2.7″, Mercury 1.4″, Jupiter 2.0″, Venus 1.6″, Saturn 2.5″ (4.2″ in the hours when it stands right behind the Sun), mean node 0.1″, true node 4.0″, lagna 7.7″; the averages are under 0.7″ |
| Retrograde or not; combust or not | 100,000; 120,000 | none differ |
| Sign and house; nakshatra; pada | 360,000; 180,000; 180,000 | none; 1; 7 (all within 0.5″ of an edge) |
| First and last moment of a retrograde or combust stretch | 15,106 stretches | 5 minutes; 1.3 minutes |
| Every sign change of Saturn, Jupiter, mean and true node, 1850 to 2149 | 1,158 | 14, 34, 2 and 48 minutes (the long ones where the planet turns right on the edge) |
| End of tithi, karana, nakshatra, yoga and Moon sign on 4,000 days and places | 42,151 | 3.2 seconds |
| Sunrise, sunset; rising, setting; transit | 8,000; 55,906; 27,981 | 10 seconds; 47 seconds (far from the equator, where the path is flat); 0.3 seconds |
| KP: cusps; star, sub and sub-sub lords; houses of the planets | 48,000; 80,000; 32,000 | 17″, average 0.6″; none away from an edge; none |
| Bhava chalit after Sripati: middles and borders of the houses | 72,000 | 8″ |
| Varshphal: the moment of the year; its planets | 4,000; 28,000 | 13 seconds, average 4; 8″ |
| Altitude and azimuth; brightness | 56,000; 20,000 | 3.7″; 0.002 magnitudes |
| Solar eclipses as seen from 1,200 places; all 458 lunar eclipses 1900 to 2099 | 5,421; 1,491 | 5 seconds, size 0.002; 8 seconds, size 0.001 |
| Every date of the sky page in sixteen years from 1951 to 2061: changes of sign and nakshatra, stations, greatest distance from the Sun, oppositions, meetings of planets, full and new moons, equinoxes and solstices, the Moon nearest and farthest | 4,037 | none missing, none too many; 26 minutes where a planet turns on an edge, 19 for the nearest and farthest Moon, otherwise about two; new and full moons 3 seconds |
| Ayanamsas: Lahiri, Raman, KP, Yukteshwar, Fagan-Bradley | 20,000 | 1.6″ (the Moon's own difference) |

`tools/audit/se_wide_ref.py` makes the data, `tools/audit/se_wide_compare.cjs` compares; the log of 525,049 values is `tools/audit/logs/se_wide_4000.txt`, a smaller set (29,000 values) is a test.

**Against PyJHora, the open port of Jagannatha Hora** (5.0.8.5)

| What is compared | How many | Result |
|---|---|---|
| 6,000 births (500 with the Moon and 500 with the lagna right at an edge): Vimshottari, Shodashottari, Dwadashottari antardashas, Yogini, sunrise and sunset | 576,000 | all equal |
| Fifteen divisional charts; panchang; Ashtakavarga; karakas; arudhas; Ashtottari; Chara dasha in two schools | 1,229,518 | equal, or on two sides of an edge (the two programs' places are up to a minute of arc apart: geometric there, apparent here), or one of the named conventions above (`logs/jhora_wide_6000.txt`) |
| Shadbala of 2,000 births, every part; Kalachakra dasha of 2,000 births | 224,000; 180,000 | as in 2.1.1: equal or explained; all equal |
| Lunar month and extra (adhik) month of 4,000 dates | 8,000 | equal; on one day the new moon falls two minutes after sunrise |
| Another 6,000 births: Panchottari, Shatabdika, Chaturashiti-sama, Dwisaptati-sama, Shat-trimsha-sama and their conditions; Shodhya Pinda; Vimshopaka in four sets of charts; Bhava, Hora, Ghati, Sree and Indu lagna; Bhrigu Bindu; upagrahas of the Sun and Gulika; Rahu kaal, Yamaganda, Gulika, Abhijit; 24 horas; 16 choghadiyas; 22 yogas whose rule is the same in both; Manglik from three places, Guru Chandal, Shrapit | 1,070,476 | all equal (`logs/jhora_second_6000.txt`, `tests/jhora_second_browser_test.py`) |

**What these comparisons brought out, and what was put right**

- **The true node.** Who chooses the true node instead of the mean one got the day of Rahu's and Ketu's change of sign up to a week off when the node turned near the edge of a sign: a quick formula, up to 0.32° off, decided there. The full one decides now, for the change of signs and for the passing over the Bhrigu Bindu. The mean node, which the app uses unless told otherwise, was right to two minutes.
- **Two conditional dashas** are read as Jagannatha Hora reads them. *Panchottari*: the lagna in the Cancer twelfth part (P. V. R. Narasimha Rao; R. Santhanam's translation asks for the lagna itself in Cancer too). *Dwisaptati-sama*: the lord of the lagna in house 7 or the lord of house 7 in the lagna (P. V. R. Narasimha Rao, Sanjay Rath); it was the lord of the lagna in house 1 or 7, after that translation.
- **Shringataka and Hala**, two of the Nabhasa yogas, ask for planets in all three corners of the triangle, as the other figures ask for all their houses.
- **The brightness** of a planet follows the formulas of today's Astronomical Almanac (Mallama and Hilton 2018); the older ones were up to 0.3 off for Saturn.
- **The length of a muhurta** is written as hours and minutes (3:57); 3.9 hours could be read as 3 hours 9 minutes.

Conventions in which the two programs differ on purpose: in the reductions of the Ashtakavarga a sign is *occupied* when one of the seven planets stands in it (PyJHora counts the nodes and the lagna too); Vimshopaka gives 20 points for the own and the exaltation sign, with the seven-chart weights of BPHS 7 (5, 2, 3, 2½, 4½, 2, 1); the eighth part of the day without a lord comes last (BPHS 3; PyJHora puts it after Saturn's, which moves Kala, Mrityu, Ardhaprahara and Yamaghantaka but not Gulika); in the sixty-year dasha the 28 stars are counted with Abhijit after Uttara Ashadha and the years are shared by the stars of a group, as in Ashtottari. Sunapha, Anapha, Vesi and their like leave Rahu and Ketu out; Kahala, Parvata, Chamara, Vasumati and others follow B. V. Raman's wording, PyJHora that of P. V. R. Narasimha Rao.

**Hast rekha on real photos.** 45 hand pictures from public projects on GitHub were tried on this computer (none of them is kept here). Photos that show the whole palm are read in about two seconds; a cropped hand or a picture without one is turned down with the reason. On 14 phone photos whose lines people had marked by hand, the lines found lie from those marks, on average and measured by the width of the palm: heart line 0 to 2.6 %, head line 0.8 to 5.4 % (one faint line 8.8 %), life line 0.5 to 5.7 %; no line was taken for another, and twice the life line was called unclear instead of being guessed. A good photo whose wrist lay just under the edge of the picture was turned down as cut before; it is read now.

**The question box** understands many more ways of asking: misspellings of a phone ("shadhi", "nokri"), sentences in which one word could mislead (194 of them are a test), and questions about another person ("mere bete ki shaadi kab hogi"), which are not answered from the open kundli without asking first whose kundli to take. A question for a remedy opens the remedies of that very subject.

### Build 31102: a third look with Jagannatha Hora's method, and every page read against every other

**Two rules of yogas were wrong or too narrow, here and in the audit program alike**, so the audit could not see them. That is why a third comparison was made with a program written by other people.

- **The exchange of signs (Parivartana)** has its name from the two houses whose signs are swapped, that is from the houses in which the two planets stand (Phaladeepika 6.32 to 34: 28 pairs Maha, 8 Khala, 30 Dainya). Every house the two planets rule was looked at before, so in about 12 of 100 kundlis an exchange carried another name than it should.
- **Raja yoga and Dharma-Karmadhipati** ask for a tie (sambandha) between two lords: together in a sign, in each other's signs, or looking at each other. Looking at each other was taken as facing each other (7th) only. Mars and Saturn can do it without facing: Saturn in the 4th from Mars sees it with its 10th drishti and is seen with the 4th drishti of Mars. About 5 of 100 kundlis have a Raja yoga of this kind. The four ties are worked out in one place now, for the yogas, their cards and the strength of a planet.

**The third comparison with PyJHora** (6,000 births, 512,265 values, none unlike; `logs/jhora_third_6000.txt`, `tests/jhora_third_browser_test.py`, `tools/audit/jhora_third_ref.py`): which lords are tied (Raja yoga, Dharma-Karmadhipati), the five-fold friendship, whom a planet looks at, the sign drishti of Jaimini, the yearly Mudda dasha with its days, all planets on one side of the nodes, Gand Mool, argala on the lagna, and which planets of a chart close in on each other by the Tajik rule. The tables behind Amrit kaal, Varjya and Disha shool are the same in both programs. Where the two differ on purpose: PyJHora gives Vrishchika and Kumbha the stronger of two lords, the app one (Mars, Saturn: BPHS 4); it counts planets in neighbouring signs among the Tajik pairs, which the Tajika Neelakanthi leaves without drishti; and Dur muhurta follows the published panchangs here (Thursday the 6th and 12th muhurta, Friday the 4th and 9th).

**Every page read against every other.** The whole text was read for five made-up kundlis (a child, three adults, a woman of 73), and a machine then asked the same of many (`tests/views_311_browser_test.py`, 24 parts). Where two pages told one thing in two ways, one way was kept:

- the **better times** of a subject are one list on its card, in the answer to a question, on its own page and in the full view, for all ten subjects, inside the ages the subject is about; a child is not told about marriage before that age, and where the span is shorter than twenty years the heading says the ages
- the time of a subject looks at the **running planet's own standing** as well as at the subject: the period of a planet whose card calls it a helper is no time for care in its own subject unless the year asks for it, and a planet that needs care does not turn a time good by itself
- the word on a planet is that of its own card everywhere: on the page of a subject, on the remedies page, in the reports' lists, in the answers
- the **king of the year** in the answer about a calendar year is given with the dates of the years of life it touches, as on the Varshphal page
- the line that counts the **doshas** counts a light one among the light ones, as its card words it, and the stronger ones stand first
- a dosha that is cancelled asks for no remedy on any page; the reason beside a chosen remedy speaks of this kundli, not of the lagna in general
- the end of the running part and of the whole of Sade Sati are told with the day; the ages of the dashas are completed years on every page; one sidereal time; one rounding of degrees and minutes; one mark for retrograde
- **how strong a planet is**: its own or exaltation sign makes good one weakness (a low Shadbala, or closeness to the Sun), so an exalted planet with a low Shadbala is of ordinary strength and is no longer called weak; two weaknesses together still make it weak; Mercury, which is never far from the Sun, is not weak by its combustion alone. The sentence about its sign and the one about its weakness are now joined ("still, its full strength does not come through")
- **the year chart as a reason of a time** has the same word as on the page of that year: an antardasha or a phase can run through several years, and the average of their charts was told as "this year's chart supports it". Now the years that support (or ask for care) are named with their dates
- two reasons that seem to oppose each other in one phase (Saturn in a good place and Dhaiya, a helping and a pressing Yogini period) hold one after the other; they now carry their dates in every phase. In the running phase the periods of the dasha carry theirs too
- the line of better times names every stretch that holds one of the "most useful" times
- the text of a planet in a house said "strongest here" where the planet has the strength of direction (Dig bala), also of a planet that is debilitated in that sign; it now names the strength of direction
- a cancelled debilitation is a weak yoga when its planet is weak for another reason (combust, low Shadbala): before, the yoga was called strong while the planet's card said weak
- a remedy says "weak" only of a planet whose card says so, and a helper that is strong gets no remedy to strengthen it
- "support comes from" and "pressure comes from" say on what: the house of the subject. So Saturn can be a good main planet of a career and still press on its house
- the strength of the houses says whose strength it uses: the lord of the sign in which the bhava madhya falls (BPHS), which can be another planet than the lord of the house when the lagna stands at the edge of its sign

## Changes and checks in 3.1.0

**One word for one thing.** Until 3.0.0 each page judged time by its own method, so one page could say "good time" and another "care" for the same months. Now one time line of the whole life is made first and every page reads from it: the Vimshottari mahadasha and antardasha lords (their lordship, place, dignity, yogas, Shadbala and more), the Yogini dasha, the transits of Saturn and Jupiter from the Moon with their Ashtakavarga points, and the year chart (weight 0.25). Pieces shorter than 100 days are folded into their neighbour and, from ten days on, still listed inside it. Ten subjects of life have a line of their own on top of it (the ties of the running planets to the subject, Jupiter and the double transit). The rules the pages keep:

- a subject carries two words, never one: what is in the kundli (strong, medium, needs care) and how the time is now (good, mixed, needs care) with the last day of that phase
- a stretch of time has the same word on every page and in both views; the part a planet plays by itself is told with other words (helps, mixed, needs care)
- where a long period and the phase of today differ, the line says both: "good time (now: a time for care, until ...)"
- "better times" lie only in the good stretches of a subject and "times for care" only in the difficult ones, inside the ages at which the subject matters
- the borders between good, mixed and care were set on thousands of random charts, so that a word means the same for career as for marriage

**Conventions added, where schools differ**

| Subject | What the app follows |
|---|---|
| Yogas | 42 named yogas and the 32 Nabhasa yogas from BPHS, Brihat Jataka, Phaladeepika and B.V. Raman's *Three Hundred Important Combinations*; the rule used stands on each card. A yoga is "there" when its rule is met; "strong", "medium" or "weak" says how well its planets can give it (debilitated, combust, Shadbala under 90 % of the need, or in houses 6, 8, 12) |
| Neecha Bhanga | six grounds, each told with its planet: the lord of the sign, the planet exalted there, or the lord of the planet's own exaltation sign in a kendra from the lagna or the Moon; the sign's lord with it or looking at it; the planet exalted there with it; exchange with the sign's lord. One ground is medium, two or more strong; when the planet is combust or its Shadbala is under 90 % of the need, the yoga is weak |
| Strength of a planet in one word | strong: Shadbala 125 % of the need or more, or 100 % in its own, moolatrikona or exaltation sign; weak: debilitated without cancellation, combust (Mercury excepted) or Shadbala under 90 %, where a sign of its own or of exaltation makes good one of the last two; a combust planet other than Mercury is never strong. Rahu and Ketu by house: 3, 6, 10, 11 strong, 8 and 12 weak |
| Combust | within 12° (Moon), 17° (Mars), 14° (Mercury, 12° when retrograde), 11° (Jupiter), 10° (Venus, 8° when retrograde), 15° (Saturn) of the Sun, as in the Surya Siddhanta |
| Reductions of the Ashtakavarga | Trikona, then Ekadhipatya, then Rashi and Graha pinda after BPHS; the sum is the Shodhya Pinda |
| Conditional dashas | the condition and the counting of BPHS 46; shown as "applies" or "does not apply" with the condition written out |
| Gand Mool | the Moon in Ashwini, Ashlesha, Magha, Jyeshtha, Mula or Revati |
| Panchak, Bhadra | the Moon in Kumbha or Meena (the second half of Dhanishta to Revati); the Vishti karana |
| Papasamya | one point for each of the Sun, Mars, Saturn, Rahu and Ketu in houses 1, 2, 4, 7, 8, 12 from the lagna, half a point from the Moon, a quarter from Venus; the totals of the two are compared |
| Western aspects | conjunction and opposition 8°, trine and square 7°, sextile 5°; each pair has its effect in words, as a help or as something that asks for effort |
| Remedies | for the whole life the rulers of the running mahadasha and antardasha count, and Saturn during Sade Sati or Dhaiya; for one subject only the planets tied to it |
| Hora Bala | horas of 60 minutes from sunrise (B.V. Raman, Jagannatha Hora); the hora table of the Panchang divides day and night into twelve parts each. Both are in use, so the hora lord of some births differs from programs that use the second way here too |

**5,000 random kundlis, the numbers** (`tools/audit/many/`: `dump.js` writes what the app worked out, `check.py` works it out again). The second program shares no code with the app. It has its own Sun, Moon and planets from short published formulas (so they are compared within the error of those formulas, 0.01° for the Sun to 0.3° for Saturn; the exact positions are compared with Swiss Ephemeris, see above), and its own tables and rules written from the books. Births from 1900 to 2049, one in eight between 50° and 66° north. Compared are: sign, house, nakshatra and pada, retrograde and combust marks, dignity, the sixteen divisional charts, Vimshottari to the third level, Yogini, eight conditional dashas with their conditions, the seven Ashtakavarga tables with both reductions and the Shodhya Pinda, every part of Shadbala with Ishta and Kashta phala, house strength, the time of every Sade Sati and Dhaiya (looked at every 20 days of a life), the 42 yogas and 32 Nabhasa yogas with yes or no, Manglik and nine more doshas, tithi, yoga, karana, weekday, the height of the Sun at sunrise and sunset, the avakahada values, KP cusps and planets with their three lords, the Jaimini karakas, drishti, and the year chart with its lagna and Muntha. Result: **5,000 kundlis, 5.27 million comparisons, no difference beyond the error of the short formulas**.

**5,000 more, the words** (`words.js`). Every page of the Simple view, every subject, every question, the report and the Expert screens of each kundli are written out and read back by a program: one verdict for one subject, planet, house, yoga and dosha in the whole app; one word for one stretch of time, in tables, lists and brackets; the time lines without a gap; better times only in good stretches; the same yogas on every page; no empty sentence, no missing word, no gap. One birth in eight has no birth time. Result: **6,600 kundlis (5,000 in Hinglish, 200 in each of the other eight languages), about 1.1 million pages and 4.5 million verdicts read, no contradiction and no broken sentence**.

**Taps on a chart** (`tests/detail_310_browser_test.py`, `tests/chart_geometry_browser_test.py`): every planet of every chart in the three styles is tapped and the arrows are compared with the rule of its drishti (2,736 arrows, all right); the box names the planet that was tapped, in a house with eight planets too.

**Against other programs.** *Kundli Chakra* itself cannot be run here (a Windows program that needs a licence). Its public feature list was gone through point by point, and its public printed sample (29 August 1983) agrees in the ascendant (7″), the Moon's nakshatra and pada, the KP star, sub and sub-sub lords, both payas, the varga of the name letter and the hansak. The public sample report of RoxyAPI (4 July 1990) agrees in the divisional charts, the Ashtakavarga with its reductions and the parts of Shadbala to 0.05; only its hora lord is found by the other method named above. The public sample of One Kundli (1 January 2025) agrees in all seven Ashtakavarga tables, the Sarvashtakavarga, the sixteen divisional charts but for two planets that stand at the edge of a part, and in the parts of Shadbala that do not depend on a choice of method (Uchcha, Oja-yugma, Kendradi, Dig, Nathonnatha, Tribhaga, year, month and day lords); its planets lie up to 3.5′ from Swiss Ephemeris, and it takes a Moon one day after the new Moon as malefic, twelve-part horas, a need of 5 instead of 6.5 rupas for the Sun, and all of Aquarius as Saturn's moolatrikona.

**Faults found by these checks and put right**, beyond the points above: KP and Western (Placidus) cusps could be off by up to 3° between 62° and 66° latitude; a cancelled debilitation was judged by three grounds only; a kundli without a birth time stopped the new subject page; the Expert remedies could say "nothing needed" where the Simple view named a remedy, and for the whole life the rulers of the running dasha were looked at only when they were tied to the first house; the note under Bhava bala was that of the Bhrigu Bindu; the last period of a list was cut at the end of the list and judged by that piece; the sentence of the Shakata yoga left out a number; names of planets lacked their case ending in Telugu, Kannada and Malayalam sentences; sentences in Hindi, Sanskrit and Urdu ended with a Latin full stop where the program had put them together, and dates in an Urdu table came out in the wrong order; the Sanskrit view still showed about 1,600 Hindi words in its Expert screens (now none); the 108 readings of a planet in a house were missing in Tamil, Telugu, Kannada and Malayalam; the note on the AI login stayed in the old language after a change of language; the box of a planet stayed open over the next page.

**What GitHub runs.** Work happens on a branch `release-...`. There the tests, the 5,000 kundlis and the builds for Windows, Mac, iPhone and Android run and write their results into the branch (folder `ci/`); a check that fails shows in those files and never as a mail. The published branch only receives finished files, and nothing runs on it.

**Not done, and why.** The yearly chart of the Lal Kitab (varshphal by its own table of 120 years) is left out: the tables in circulation differ and no source was found that could be trusted. The wording in the South Indian languages, Urdu and Sanskrit is checked by machine, not yet by native readers. Readings are an interpretive model of the tradition, not measured facts.

## Changes and checks in 3.0.0

Every screen has two views. **Simple** (the first one a person sees) answers four things in plain words: what this is, what is in this kundli, what it does in life, what to do. **Expert** is the full technical screen of 2.2.0. The simple texts exist in all nine languages; a check compares every language with the English list by key, number of parts and placeholders.

**Conventions, where schools differ**

| Subject | What the app follows |
|---|---|
| Ayanamsa | Lahiri (Chitrapaksha) unless another of the six is chosen; the name is shown with the birth details |
| Manglik | Mars in 1, 2, 4, 7, 8 or 12 from the lagna, the Moon or Venus. Cancelled when Mars is in its own or exaltation sign, is with or looked at by Jupiter, or is in Gemini/Virgo in the 2nd, Aries/Scorpio in the 4th, Cancer/Capricorn in the 7th, Sagittarius/Pisces in the 8th, Taurus/Libra in the 12th; from Venus alone it is called partial |
| Kaal sarp | all seven planets on one side of the Rahu-Ketu axis, by degree |
| Kemadruma | nothing but the Sun, Rahu or Ketu in the 2nd, 12th or with the Moon; cancelled by a planet in a kendra from the Moon or the lagna |
| Lal Kitab rin | the nine widely used rules, by the planets' houses; teachers word them a little differently, and the screen says so |
| Bhrigu Bindu | half of the arc from Rahu forward through the zodiac to the Moon (mean node, Lahiri) |
| Bhrigu Chakra Paddhati | first year of life = house 1, then one house a year |
| Varshphal | the exact return of the sidereal Sun; Muntha moves one sign a year from the lagna |
| Numbers | moolank from the day, bhagyank from the whole date, naamank by Chaldean values (Pythagorean can be chosen); Lo Shu from the date with moolank and bhagyank |
| Prashna | the chart of the moment and place of asking; Tajik yogas between the lagna lord and the lord of the matter; KP 1 to 249 stays in the Expert view |

**Against Swiss Ephemeris** (`tests/special_300.test.cjs`, data from `tools/reference/make_special_reference.py`, pyswisseph 2.10.03, Lahiri, mean node): 21 awkward births: eight planets in one house (Feb 1962), 00:00 and 23:59, New York, London and Sydney in summer time, Kathmandu (5:45), Reykjavik (64° N), war time (6:30) in 1943, 1901, 2025, 29 February, near the equator, and births 30 to 60 seconds before and after a change of lagna, of Moon sign and of nakshatra, and 10 minutes around a Sun ingress. Every sign, house, nakshatra, pada and lagna, the start of all 81 antardashas, and the start, lagna, planets and Muntha of the varshphal at 1, 30 and 64 agree. Largest differences: planets 1.1″, lagna 0.4″, dasha 0.14 day, start of a varshphal 11 s.

**The same truth everywhere** (`tests/sense_300_browser_test.py` with `consistency_300.js`): on random charts (dates 1935 to 2024, all latitudes to 58°) the ten doshas, the main yogas and the nine Lal Kitab debts are worked out a second time, apart from the app's code, and compared; the verdict on career, money, marriage, health and studies must be the same in the summary, the questions and the predictions; the level of the running time the same in the summary, on the home screen, in the questions and in the dasha list; the remedies the same in the summary and on the remedy screen; no gem is suggested for a planet that rules only hard houses; no yoga is both formed and not formed; Ashtakavarga adds up to 337; no empty place in nine languages and no word of death or fear.

**Words inside their boxes** (`tests/fit_300_browser_test.py`): the phone test looks for things that stick out of the screen; this one looks for words that stick out of their own button, card or cell and for text on top of text, on all 42 screens with their answers brought out, in 9 languages, both views, at nine widths from 320 to 1440 px. It also reads the panel that tells how to put the app on an Android phone, an iPhone or a computer. The same panel is opened in a low window, where its last button must still be reachable. `STRETCH=0.03` sets the letters a little apart, as a stand-in for a phone with wider letters of its own.

**Hast rekha** (`tests/palm_300_browser_test.py`): the hand is found with the weights of Google MediaPipe Hands (Apache License 2.0) run by the app's own code on the device; against the original model the 21 points agree within about 1.4 pixels. The palm is straightened, the creases are followed as dark ridges, and a line is reported only when it stands out clearly; otherwise the app says that it is not clear and reads nothing from it. The test uses a palm drawn from scratch (`tools/fixtures/make_palm.py`) with four known creases: they are found on average within 2 to 6 pixels of a 900 pixel photo, and a sun line that is not there is not reported. Blurred, dark, cut and hand-less pictures are turned down with the reason. Palmistry is a tradition, not science; the reading never speaks of the length of life or of illness.

## Changes and checks in 2.2.0

2.2.0 adds the items asked for after 2.1.3 in one release. Each part has its own automatic check; the numbers below are what
those checks find today.

**Uranus, Neptune and Pluto** (`tests/outer_planets.test.cjs`): 500 moments against the Swiss Ephemeris C library (swetest with
its own ephemeris file, Lahiri and tropical, `tests/se-outer-reference.json`): within 3" (Pluto 4"). Pluto is given for 1885 to
2099 only (the series used is fitted to that span). They are shown only when turned on, and never enter dashas, yogas, strength,
Ashtakavarga or Milan: classical jyotish does not use them.

**Kalachakra dasha** (`tests/engine_220.test.cjs`, `tools/audit/jhora_kalachakra_compare.cjs`): BPHS chapter 46 as translated
by R. Santhanam (the Savya and Apasavya groups, the nine-sign sequence of each pada, Deha and Jeeva signs, the Manduka, Markati and
Simhavalokana jumps). Against PyJHora on 260 charts: all 2,340 mahadashas and all 21,060 antardashas agree in order and sign;
dates within 5.5 days, all of it from the Moon (the two programs' Moons differ by up to 1.4", and Kalachakra moves about three
months per minute of birth time). Other schools (B.V. Raman, Raghavacharya, Sanjay Rath) order the periods differently; the app
says so on the screen.

**Bhrigu Bindu and Bhrigu Chakra Paddhati**: the Bindu is the midpoint of the arc from Rahu forward to the Moon; the slow-planet
crossings come from the same engine as the transit screen. BCP gives one house per year of life from birth (house 1 in the first
year), with the cycle lords of each 12-year round as in the Saptarishis Astrology articles.

**No birth time**: the chart is read from the Moon sign (Chandra lagna); every part that needs the clock time is marked or left
out (lagna, houses, divisional lagnas, Western angles); the dasha dates are given for 12:00 with how far they can move; a card
shows what changes during the day (Moon nakshatra and pada, tithi, yoga, with the times). Milan shows both cases when the Moon
changes nakshatra that day. Checked in `tests/features_220_browser_test.py` and `tests/report_220_browser_test.py`.

**Western (tropical) chart**: Placidus, Equal or Whole-sign houses; beyond 66° latitude Placidus cannot be drawn and Equal
houses are used (the screen says so); aspects with the usual orbs (8° conjunction and opposition, 7° trine and square, 5°
sextile). The tropical longitudes are the same engine's (checked against Swiss Ephemeris above).

**Hast rekha (palmistry)**: lines traced on a photo are measured (lengths as a share of the palm, finger ratios) and fill the
answers, or the questions are answered without a photo; the reading follows Samudrik Shastra and common palmistry, gently worded
(no lifespan from the life line, no illness from any line). The photo stays on the device and is not saved; only the answers
and traced points are. Checked in the features test with a synthetic palm image. In the Android app the phone's camera apps are
offered beside the gallery: the camera app writes the picture to one address of the app's own, granted for that picture only.

**Kundli Milan**: each of the eight kootas now shows how its points came (the table row used), and for each person the 7th house,
its lord, the Navamsa, Venus and Jupiter, and the next five years' periods that touch marriage. The tables are the common North
Indian ones (Varna by the Moon sign's element, Vashya in five groups with Sagittarius and Capricorn split at 15°, Yoni horse and
deer 3); some books and programs use other Vashya, Tara or Yoni tables, so a total elsewhere can differ by a point or two
(the PyJHora comparison of 2.1.2 lists exactly which).

**Worksheets**: a date worksheet (the running dasha, the transit of every planet with its house from lagna and Moon and its own
Ashtakavarga points, and house by house), the calculation sheet of the birth moment (JD UT and TT, ΔT, mean and true ayanamsa,
true obliquity, nutation, GAST and local sidereal time, lagna and MC, and for each body the tropical and sidereal longitude,
latitude, speed, right ascension, declination and distance) and what changes if the birth time is a few minutes off.

**Vrat and tyohar** (`tests/fest_220.test.cjs`): each festival is its lunar month and tithi, kept on the day the tithi stands at
the festival's own time (sunrise, forenoon, midday, evening, midnight or moonrise) at the kundli's place; amanta months from the new
moons, a month without a sankranti is adhik (only its Padmini and Parama Ekadashi and the monthly vrats are kept); Holika Dahan
moves to the next evening when Bhadra fills the evening and Purnima still stands at the next sunrise; Makar and Mesha sankranti
after sunset are kept the next day. Against the dates published for New Delhi in 2026: 20 of 20 festivals agree (Makar Sankranti,
Maha Shivratri, Holika Dahan, Holi, Chaitra Navratri, Ram Navami, Hanuman Jayanti, Guru Purnima, Ganesh Chaturthi, Hartalika Teej,
Aja Ekadashi, Sharadiya Navratri, Durga Ashtami, Maha Navami, Dussehra, Papankusha Ekadashi, Sharad Purnima, Karwa Chauth, Narak
Chaturdashi, Diwali), and the 2025 Navratri end (Ashtami, Navami and Dussehra on three days). Every year has 24 to 26 Ekadashis,
two Pradosh a month and one Sankashti a month, the adhik month included. Regions and sampradayas sometimes keep a festival a
day apart (Vaishnava Janmashtami and Ekadashi); the screen says so.

**App lock and protected backups** (`tests/lock_220_browser_test.py`, 40 checks): PBKDF2-SHA256 with 310,000 rounds and a
16-byte salt gives an AES-256-GCM key; with the lock on, the browser keeps only the encrypted box (no kundli in plain form). A
locked app keeps working for a second tab, saves never replace the box while locked, a wrong password is refused, "forgot
password" removes the locked kundlis and keeps the settings, and a backup file can carry its own password. Nobody, the app's
maker included, can open a box without its password. The browser's own encryption is there in every app: the website (https),
Android (its private https address), the desktop apps (their local address) and the iPhone app (the simulator reports
`secure=1 subtle=1`).

**One-page print and print designer** (`tests/print_220_browser_test.py`): 27 PDFs (9 languages with Urdu, 3 kundlis, at the largest text
size) are each exactly one A4 page (595 x 842 points), Letter is 612 x 792; the text shrinks only as far as needed to fit. Name,
contact, logo (PNG, resized on the device) and colour make a header that can also go on the Word and HTML reports.

**Groups, side by side, keyboard** (`tests/desk_220_browser_test.py`, 25 checks): the planets of one kundli in the other's houses
are checked against the signs, and the close contacts (within 5°, conjunction or opposition) against the longitudes of every
pair. Opening another kundli starts the comparison from it, the same as opening it fresh (`tests/switch_browser_test.py`).

**All sixteen Tajik yogas** (`tests/tajik16.test.cjs`): the rules of Tajika Neelakanthi (Samjna Tantra) with the planets' mean
deeptamshas (Sun 15°, Moon 12°, Mars 8°, Mercury and Venus 7°, Jupiter and Saturn 9°). Each yoga is checked on a year chart built
to have it and on charts that must not, then 3,000 real year charts are checked for the rules that tie the yogas together
(Radda, Duhphali, Dutthottha, Durapha, Manau and the three Moon yogas only on an Itthasala pair, at most one Moon yoga for a
pair, never Ikkavala and Induvara together). Where the books
differ (Manau: Mars or Saturn in the faster planet's own sign and orb, as PVR Narasimha Rao and PyJHora read it; Duhphali: which
planet must be strong) the screen names the rule used.

**Reports and translations** (`tests/report_220_browser_test.py`, `tests/i18n_220.test.cjs`): the Word and HTML reports carry
the Kalachakra dasha, Bhrigu Bindu and the BCP year, the sixteen Tajik yogas, the hast rekha reading and, when turned on, the outer
planets; the AI brief carries the same, and says when the birth time is not known. Every 2.2.0 part is in Hindi, Hinglish and
English, and in Tamil, Telugu, Kannada, Malayalam and Urdu with the same keys, list lengths and placeholders as the English.

**Urdu** (`tests/urdu_220_browser_test.py`, 25 checks): the page turns right to left (the menu, tables, borders and padding
mirror; charts stay as drawn); every degree value, a time zone such as UTC+5:30 and a signed number stay in left-to-right order
inside invisible isolate marks (otherwise 22°04' shows as 04°22), and in the Word file such a value gets its own left-to-right run.
The calendar, numerology, events, gochar and sahams, KP worksheet, avakhada, quick questions and privacy page are in Urdu; the
long written readings (past-present-future, bhava, phala, upay) are in Hinglish for now and are set left to right. No screen at
phone or desktop width is wider than the window (a hidden measuring element far to the left made a right-to-left page 30,000
pixels wide; it now sits in the corner).

**On a phone** (`tests/mobile_220_browser_test.py`, 22 checks, Chromium as a Pixel 7 here and WebKit as an iPhone 13 and Firefox
on GitHub): all 41 screens in all 9 languages fit the phone (no sideways page scroll, nothing cut off outside a box that scrolls
on its own), and so do they with the phone turned sideways and on a 320 px phone (Hinglish, Tamil, Telugu, Malayalam, Urdu), and after each of 38 buttons
that bring out results or other views (milan, prashna, worksheet, chart styles, hast rekha tabs, calendar months; English and Urdu); the home tiles open every new screen; a kundli without a birth time is made with taps; a hast rekha line drawn with a
finger (real touch input) is kept and the page does not move under it; the app lock's password box fits and its lock screen
covers the whole phone; side by side puts each person's charts one under the other at full width (two side by side left the
planet names 6 px high; every chart screen now draws them at 9 px or more), and the one-page preview fits the width. On phones
the Western wheel's words are a little larger and the biorhythm graph scrolls sideways instead of shrinking its words to 6 px.

**Fixed on the way**: the privacy page was drawn in Hinglish at start-up whatever the saved language was, until the language
was changed by hand; it now follows the saved language. With the app lock on, a tab that had not yet heard of another tab's save
(its storage event late, as in a tab WebKit keeps asleep) sealed its own older list over it; each locked save, password change
and turning-off now first opens the stored box and takes in the other tab's kundlis by the same rule as an unlocked save
(`tests/lock_220_browser_test.py` part 4b writes a box behind the tab's back). On the Western wheel two labels could sit on
each other in Firefox; the labels are now spaced by their measured size and a label pushed past its neighbour is pushed back.
In Firefox the hast rekha page jumped up after every traced line (the photo was drawn again at 10 px for a moment, so the page
got shorter); the photo now keeps its size while it is drawn again, and the page is put back if a browser still moved it. In
Firefox and Safari the worksheet's list of quantities ran 40 to 70 px past the edge of a 390 px phone; the names now wrap and
the table sits in a box of its own. A locked tab that comes back to the front now takes in kundlis saved meanwhile in another
tab even when the browser passed on no storage event (WebKit, for pages opened as files). The language list at the top was
14 px on phones, and iPhone Safari zooms the page in on a tap on a list smaller than 16 px; it now opens at 16 px from a pill
that shows the language's own name (the list keeps the English names), and the pill's arrow, drawn in two halves, is no longer
broken in Urdu. The chart's lagna list is 16 px on phones too, and a phone turned sideways keeps the page's text sizes. The
hast rekha photo button asked a phone browser for the camera alone; it now offers the gallery and the camera. The iPhone app
now says why it may use the camera and the photos: iOS closes an app that opens the camera without saying why (the iPhone
workflow stops if either line is missing). The phone check itself measured with the window's innerWidth, which Chromium
on a phone widens to take in whatever is too wide, so in Chromium it could not see a page that was too wide; it now measures
the page's own width. Measured so, a 320 px phone had six screens a little too wide (the rows of choices on the Western, hast
rekha and Sarvatobhadra screens, the choghadiya and hora tables side by side on Today, and the bhava cards of Bhava and Phala,
at least 330 px each); a row of choices now lets its words go onto two lines, the two tables stand one under the other below
340 px, and no card is wider than the screen. At 280 px (a folded phone's outer screen) the buttons at the top sit closer, and
every screen fits there too. The monthly vrats (Pradosh, Sankashti, Masik Shivratri) were missing in
an adhik month. The Ekadashi names are now in each script, not only in Roman letters.

### Not done, and why

- **Lal Kitab varshphal**: it needs the Lal Kitab year table (which house each house goes to in each of 120 years, from the
  1952 edition). No open copy that can be checked was found, only printed books, and some web pages give a "one house a year"
  rule that the book does not use. Rather than guess, the table is left out; given a photo or scan of the table, it can be added
  and checked.
- **SPS and Manu ayanamsa**: there is no open, authoritative definition of either. An ayanamsa that cannot be checked would put
  every planet off by an unknown amount, so neither is offered.
- **Four sahams on purpose**: Mrityu, Apamrityu, Bandhana and Paradara (death, untimely death, imprisonment, adultery) are not
  shown; the app gives no death or fear points.
- **Urdu long readings** and **Sanskrit for the 2.2.0 parts**: in 2.2.0 Urdu's long readings were in Hinglish and Sanskrit showed the new parts
  in Hindi (Urdu was completed in 3.0.0, Sanskrit in 3.1.0).

## Changes and checks in 2.1.3

A fourth outside review (ChatGPT, on 2.1.2, delivered as its own "2.2.0-preview.2" and "2.2.0-rc.2" builds with an audit table)
listed faults and open items. Each claim was checked here with our own probes (not its code). The real faults are fixed and each
has a check that **fails on 2.1.2 and passes on 2.1.3** (run the same file with `KUNDLI_ROOT` pointing at a copy of 2.1.2).
Some claims were not faults; they are listed at the end with the reason.

`tests/fixes_213.test.cjs` (Node):
- **Exact edges**: an edge such as 3°20' or 20°00' (a pada start), or a D9, D7, D27 or D45 part start, is not an exact binary
  fraction, so the same edge came out a hair below or above and often fell in the part before: 319 of 1,615 nakshatra-pada edge
  cases and 2,067 of 50,150 divisional edge cases were wrong in 2.1.2 (D7 183, D9 149, D27 689, D45 1,046). One rule now holds in
  every function (`partOf`, `nakPos`, `varga`, the sign itself): a value within a billionth of a part below an edge counts as the
  edge. The D9, D10 and D7 stored on a chart's planets come from the same `varga`, so every screen agrees. A real position is never
  this close to an edge (a billionth of a nakshatra is 0.00005"), so no chart changes; tools that take a typed degree do.
- **Clock minutes from a JD**: a JD made from a whole minute came back as the minute before (JavaScript's Date cuts 08:04:59.9999
  to 08:04): 1,184 of the 1,440 minutes of a day at IST. The visible effect was the **birth-time trial** (rectification): +5 min
  showed, used and saved +4 min, +1 min could change nothing (2,576 of 4,800 trial times wrong). JD to date now rounds to the
  millisecond.
- **Polar lagna**: beyond the polar circles the textbook formula sometimes gives the point of the ecliptic setting in the west.
  The lagna is the rising point, so that one is taken (Swiss Ephemeris does the same; the MC stays the meridian point). In 2.1.2,
  66 of 200 polar moments in the fresh Swiss Ephemeris set had the lagna 180° off, and the Sripati houses then went round the
  circle twice. Checked by an independent horizon projection at 21 latitudes to 89° (the point is on the horizon and on the
  eastern side) and against Swiss Ephemeris.
- **Chart defaults**: a chart made without settings kept the ayanamsa and sunrise of the chart made before it (a Moon 24° off
  after a Sayana chart). No screen made a chart that way (each passes its settings), but the engine now always starts from Lahiri
  and the visible sunrise.
- **D13 and other divisions the app does not have** returned the D1 sign; they now return nothing.
- **Seconds** of a birth time were not checked (12:34:85 passed) and were dropped. Seconds now have a box of their own beside the
  time (main form and Milan partner: a time picker that shows seconds makes them compulsory in Chrome and Safari), are kept,
  used, shown and refused at 60 or more; a time without seconds is stored exactly as before.
- **Speed**: every chart searched Saturn's next hundred years at once for Sade Sati, nearly all of its 112 ms. The search now runs
  the first time Sade Sati is asked for, with that chart's own ayanamsa (a chart now takes about 1 ms).

`tests/regress_213_browser_test.py` (Chromium, Firefox and WebKit on GitHub; 14 checks, 11 fail on 2.1.2):
- the birth-time trial from a midnight birth: +5 min shows and saves 00:05, then -10 min shows 23:55 of the day before;
- seconds from their box to the chart, the full sheet and the Milan partner, and back into the box when the kundli is edited;
  75 seconds and a backup with 12:34:85 refused;
- **two open tabs**: each tab kept its own list of kundlis and wrote all of it back, so a save in an older tab wiped out a kundli
  just saved in another. A save now reads the stored list first: what another tab added is kept, what it deleted stays deleted,
  and this tab's own changes win for its own kundlis (checked also with the browser's 'storage' event held back, as WebKit was
  seen to do); where the event comes, the other tab's list shows at once;
- **a long Milan list**: matching with 300 saved kundlis took 26.4 s in 2.1.2 (the Saturn search for each); now 0.5 s.

`tests/chart_geometry_browser_test.py`: every planet label inside its own house, clear of the lines (a margin for the text halo)
and of the sign number, and no two labels on each other. North, South and East styles, degrees on and off, all eight languages,
2,904 charts each: the crowded chart of Delhi, 5 February 1962, 05:30 (eight bodies in Capricorn) in all 16 divisional charts,
4, 6 and 8 bodies in one sign for every sign and lagna, a Muntha mark, a rotated chart and an Arudha chart. **2.1.2: 11,682 of
23,232 drawings had a label outside its house or on another (the 1962 chart ran off the top of the North chart); 2.1.3: 0.** The
usual layout is kept where it fits (an ordinary chart looks the same); a crowded house gets the largest font that fits, then names
without degrees (the table and the hover card keep them), and last a squeezed row. Widths come from the browser's own font, and
row heights from the browser's own SVG text box (a fallback font for an Indian script, or another engine, can be taller).

### A fresh Swiss Ephemeris run

`tools/audit/se_fresh.py` runs the swetest program of the Swiss Ephemeris C library (2.10.04) with its own JPL-based files
(sepl_18.se1, semo_18.se1), Lahiri, on 600 random moments 1900-2100: 400 at 60°S to 66°N and 200 beyond the polar circles (66.6° to
89°, north and south), each at a random longitude. `tests/se_fresh.test.cjs` compares the app (largest differences):

| Quantity | Largest difference | Limit |
|---|---|---|
| Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn | 0.52", 1.56", 0.94", 1.37", 1.99", 1.38", 1.41" | 3" |
| Mean node / true node | 0.10" / 2.25" | 1" / 5" |
| Ascendant to 60° / 60-66.6° / beyond the polar circles | 4.7" / 1.5" / 3.8" (2.1.2: 66 of 200 polar moments 180° off) | 10" / 30" / 60" |
| MC | 2.2" | 10" |
| Sun right ascension (on the sky) / declination, of date | 0.49" / 0.23" | 3" |
| Moon right ascension (on the sky) / declination, of date | 1.50" / 0.43" | 3" |
| Direct or retrograde (Mercury to Saturn, faster than 0.02°/day) | 0 disagreements in 2,894 | 0 |

(swetest gives right ascension and declination in a sidereal frame when `-sid1` is set, so they come from a second call without it.)

### Claims that were not faults

- **"Moon Greenwich hour angle off by 4.18 arc seconds"** (30 August 2021, 16:11 UT, against the US Naval Observatory's celestial
  navigation service, 151.871882°). The app reproduces 151.873043° exactly, and Swiss Ephemeris gives 151.872872° (ARMC 221°49'14.07",
  Moon RA 69.9477046°): the app is 0.62" from Swiss Ephemeris, and USNO's figure is 3.56" from Swiss Ephemeris. The USNO API
  changelog (v4.0.1, 30 September 2022) says of the extra digits: "Accuracy is only guaranteed to values displayed on webpage", that
  is to 0.1 arc minute (6"). A 3" gate against a 0.1' source cannot fail the app; the test now checks the angle against Swiss
  Ephemeris (within 1") and against USNO within its 0.1'.
- **Kundli Milan totals agree with PyJHora for only 2,571 of 11,664 pairs**: every koota still agrees or differs by a listed table
  of a different source (see the 2.1.2 section); the totals add the differences up. Not a fault.
- **Broad deletion**: "delete all data" removes only this app's own keys (kundli*), and the offline worker deletes only its own old
  caches.
- **Restore without checks**: 2.1.2 already checked every record; only the seconds check was missing (now added).
- **Clock changes**: a time that came twice is flagged and the first (summer) one is used; a skipped time is flagged and read with the
  offset from before the change, as most software does. Unchanged.

### Still open

Not in the app: Kalachakra dasha, a chart for an unknown birth time (Moon and Sun ranges only), Uranus, Neptune and Pluto, Bhrigu
and SPS methods, a Western wheel, password-protected backups and profiles, a one-page A4 print, a print designer, Urdu (right to
left) screens, and palm reading (planned for 2.2). Not testable here: a real AI sign-in, Windows and Apple code signing (paid
certificates), Safari and phones by hand, and a native speaker's review of Tamil, Telugu, Kannada and Malayalam.

## Changes and checks in 2.1.2

A third outside review (ChatGPT, of 2.1.1) found faults in how screens share state and in Kundli Milan; our own sweep of
every screen found more of the same kind. Each fault below has a check in a real browser that **fails on 2.1.1 and passes on
2.1.2** (run the same file with `KUNDLI_ROOT` pointing at a copy of 2.1.1 to see the old faults).

`tests/regress_212_browser_test.py` (Chromium, Firefox and WebKit on GitHub; 22 checks, 21 of them fail on 2.1.1):
- **Milan roles**: the saved-list score and the full milan took the bride and groom from different rules when one person's
  gender was 'other' (18.5 against 17.5 for one pair). One function (`matchFor`) now decides the roles, makes the partner's chart
  with this kundli's ayanamsa, Rahu-Ketu and sunrise settings (before, the partner was read with the default ayanamsa) and gives
  every view its result: the screen, the saved-kundli list, the milan download and the full report. Roles can be set by hand
  (Groom / Bride); with no gender to go by, the open kundli is the groom and the screen says so.
- **Self-milan**: opening the partner as the main kundli kept the old partner, so the person was matched with himself (28/36).
  Opening another kundli, editing any partner field or deleting the partner now clears the result; a kundli is never matched with
  itself.
- **Manglik in Milan**: the milan showed only "Manglik by Mars from the Moon" where the Dosh page said "present, but cancelled".
  Both now use one function (`doshas`): placement, final status and the reason for the cancellation, for both people, also in the
  downloads.
- **Late AI replies**: a report or an answer still on its way when another kundli was opened was written into the new person's
  report (one test report had the summary of one person and seven sections of another). The request is now stopped and a late
  reply is dropped.
- **Summer time on other days**: Panchang, choghadiya, the month calendar, the ephemeris, muhurta search, dasha-on-a-date, event
  dashas, remedy start dates and the transit graph used the birth day's UTC offset for every day. They now use the offset of the
  day shown (`civilOff`, `instantOff`; 1 July 2026 in New York for a winter birth: sunrise 05:28, not 04:28). A month with a clock
  change shows both offsets in the ephemeris. The default day is today at the kundli's place (it was the UTC date, a day behind in
  India after midnight until 05:30).
- **Saving**: the 301st kundli silently pushed out the oldest; a restore reported "2 restored" when one was dropped; a full browser
  storage lost new kundlis without a word. Now up to 1000 kundlis, nothing is ever dropped, a refused save changes nothing and
  says so, and a restore reports what was really kept (and what was left out, with the reason).
- **Language reset**: choosing a remedy focus wrote over the saved language (Hindi came back as Hinglish). The remedy settings have
  their own place, and a language overwritten by 2.1.1 is read back on the first start of 2.1.2.
- **Birth-time trial**: a +5 minute rectification trial of one kundli was carried to the next one opened (and could have been
  saved to it). The trial now belongs to its own kundli.
- **True Rahu-Ketu**: they were always shown as retrograde; the true nodes now show their real motion (on 1 January 1990 they were
  moving forwards). Mean nodes stay always retrograde.
- **Rounding**: 12°59'59.8" was shown as 12°60'00"; seconds now round with the carry into minutes and degrees (also speed and
  clock times).
- **Muhurta windows**: a window kept the tithi, nakshatra, lagna and so on of its first moment and could run past the end of the
  search. A window now ends where any shown factor changes (found to about 20 seconds) and never past the search end.
- **Place box**: typing a new place name over a picked place kept the old place's coordinates (a chart for Delhi labelled London).
  The new name must now be a known place, or be picked again, or have its coordinates typed.
- **KP prashna 'now'**: it took the device's clock time; it is now the clock time at the chosen place.
- **One language in the HTML download**: facts, charts, tables and the disclaimer were in the screen's language and the reading in
  the report language. Everything is now in the report language.
- **Milan download**: the milan can be saved as Word or HTML (and is in the full report) with both births, the eight koots with
  each person's value, Manglik with reasons, the ten poruthams and the tables used.
- **Ingress dates** (found by the switch test below, which failed once on GitHub): the search for the next sign changes of
  Saturn, Jupiter and Rahu started at the present moment and stopped at 1.2 hours, so an ingress near midnight could show a day
  earlier or later depending on when the app was opened, and the true node's quick back-and-forth crossings could be found
  differently. The search now samples a fixed grid (half a day for the true node) and finds each moment to about a minute:
  25 start times over nine days give identical lists.

`tests/switch_browser_test.py` (68 checks): every screen, after switching from one kundli to another, must show exactly what it
shows when the second kundli is opened fresh, once untouched and once after its dates and selects were changed. On 2.1.1 eight
fail: the home table's graha sthiti (cached from the previous person), the Ghati date, the Khagol-Bhugol place, the AI hint, and
the dasha-on-a-date answer that did not follow its date box. 2.1.2: all pass (two screens reset a choice on purpose for a new
person, and the test allows exactly those: the Varshphal year and the Ghati date).

`tests/sw_upgrade_browser_test.py`: a browser with 2.1.1 saved offline and 12 saved kundlis with events gets the new files: 2.1.2
shows on the first visit, every kundli, event and setting is kept, the language written over by 2.1.1 comes back, and the new
offline copy opens without internet.

Also checked by hand with scripts on every screen in 8 languages: no page scrolls sideways on a 320 px phone.

### Kundli Milan against PyJHora: all 11,664 pairs

`tools/audit/jhora_milan_ref.py` + `jhora_milan_compare.cjs` (log `logs/jhora_milan_compare.txt`, test `tests/milan.test.cjs`):
every ordered groom/bride pair of Moon nakshatra-padas (108 × 108), North Indian eight koots and the ten South Indian poruthams.
On every pair the eight scores add up to the total and each is within its maximum. The tables of different sources differ, so
every difference is listed by kind and the test fails on any kind not listed here (a deliberate slip in one yoni cell is caught):

| Koot | Same as PyJHora | The difference, and the app's choice |
|---|---|---|
| Maitri, Gana, Nadi | 11,664 / 11,664 | none |
| Yoni | 11,536 | Horse with Deer: 3 here (the common table), 1 in PyJHora |
| Bhakoot | 11,583 | Cancer and Aquarius (6/8): 0 here; PyJHora's table gives 7 one way only, a slip in its table |
| Varna | 10,206 | Earth and air signs: here earth = Vaishya, air = Shudra (AstroSage and most North Indian tables); PyJHora the other way |
| Tara | 7,776 | PyJHora gives the 1.5 points for remainders 3, 5 and 7, the classical rule reversed; the app follows the classical rule (as Maitreya) |
| Vashya | 5,061 | The app uses the common North Indian table; PyJHora uses Saravali's, and groups Dhanu and Makar by pada number |

**Gana**, changed in 2.1.2: the bride's gana is the row and the groom's the column, table
`[[6,6,0],[5,6,0],[1,0,6]]` (Deva, Manushya, Rakshasa), as in Maitreya (Saravali), PyJHora, AstroYogi and onlinejyotish. Before,
the app used a groom-row table (Deva groom with Manushya bride 6, Manushya groom with Deva bride 5, Rakshasa groom with Deva
bride 1), so 3,888 of the 11,664 pairs now get one point more or less.

South Indian poruthams: Mahendra and Vasya agree on all 11,664 pairs; Stree Deergham agrees except where the app says "madhyam"
(PyJHora has no middle verdict). **Vasya**, changed in 2.1.2, is the Tamil directional table by the bride's rashi (as in
PyJHora; sources differ for Tula and Vrischika); before it was taken from the North Indian vashya score. Dina, Gana, Yoni, Rasi,
Rasi-adhipati, Rajju and Vedha differ by rule: PyJHora follows one Tamil panchangam with its own exceptions (and a few slips:
Pushya in two gana lists, `413` for 4 and 13 in a rajju list, and every star pair adding to 19, 28 or 37 counted as vedha,
which takes in pairs outside the classical vedha list). The app keeps the classical pairs and counts listed on the Milan screen.

## Changes and checks in 2.1.1

A second outside review (ChatGPT, of the public 2.1.0 files) asked for proof in place of statements. Each point is now a check
that runs on GitHub with its log in this repository; what the review found that was wrong in the app was fixed.

### Shadbala against PyJHora: every difference explained

`tools/audit/jhora_shadbala_compare.cjs --strict`, run by `tests/shadbala_reference.test.cjs`; summary in
`tools/audit/logs/jhora_shadbala_compare.txt`, every value that differs in `tools/audit/logs/jhora_shadbala_cases.csv`.

200 random charts (1952-2049, 55°S to 60°N), 16 parts × 7 planets = 22,400 values. For each value the script redoes PyJHora's
own arithmetic from PyJHora's own inputs (saved with the reference by `jhora_shadbala_ref.py`), which must give back PyJHora's
number, and works out the classical rule (Raman, BPHS) from the same inputs without the app's code. A value that does not agree
counts as explained only when the classical rule gives the app's number (within the measured difference of the two programs'
inputs) and the step between the two is a named PyJHora convention. Anything else fails the test, and the test also checks that
a deliberately wrong app (one Chesta, one Drik and one Nathonnatha value shifted) fails. Result: **0 unexplained**.

| Part | Agree | Explained | Reasons (count) |
|---|---|---|---|
| Uchcha, Kendradi, Drekkana, Tribhaga, Abda, Vara, Ayana | all 1,400 each | 0 | |
| Saptavargaja | 1,322 | 78 | PyJHora gives moolatrikona's 45 for the whole sign, not its degrees (75); PyJHora's geometric longitude falls across a division edge (3) |
| Oja-yugma | 1,399 | 1 | division edge (1) |
| Dig | 1,085 | 315 | PyJHora does not take an arc above 180° from 360° (315) |
| Nathonnatha | 1,046 | 354 | PyJHora turns a local midnight before 0:00 by the clock into a time after 0:00 (348); splits forenoon and afternoon at 12:00 by the clock, not at local noon (6) |
| Paksha | 1,028 | 372 | Sun-Moon distance above 180° not taken from 360° (288); waning Moon given the malefic value, where Raman gives the Moon the benefic value, doubled (100); Mercury's company, see below (12) |
| Masa | 1,396 | 4 | birth before sunrise: the Vedic day is still the previous date (4) |
| Hora | 1,064 | 336 | PyJHora's hora count does not start from the weekday lord (its first hora of a Sunday is Jupiter's) and its weekday changes at local noon (326); sunrise convention, see below (26) |
| Chesta | 1,016 | 384 | Chesta kendra above 180° not taken from 360° (198); PyJHora's mean longitudes (153); mean and true longitude averaged straight across 0° Aries (33) |
| Drik | 1,286 | 114 | special aspect added above the full 60 virupas (84); Mercury's company (37) |

- Chesta. The 33 large differences, up to 52 virupas, are PyJHora averaging the mean and true longitude straight across 0° Aries;
  the largest is also worked by hand in `tests/shadbala_reference.test.cjs` (22 Apr 2028 22:04, 7.95°N 166.77°W, Mars: PyJHora
  55.86, the classical rule from PyJHora's own inputs 4.14, the app 3.84). PyJHora's mean longitudes come from its own Ujjain
  1900 tables and differ from modern values by up to 13° for Mercury, 3.8° for Venus, 3.4° for Saturn, 3° for Mars, 1° for
  Jupiter and 0.6° for the Sun. The app's agree with Meeus (*Astronomical Algorithms*, Table 31.A) within 0.02°. Raman's
  worked example uses tables like PyJHora's, so for Mercury and Venus the app can differ from the book (up to about 4 virupas
  for Mercury).
- Mercury benefic or malefic agrees in 188 of 200 charts; PyJHora leaves Rahu or Ketu out of Mercury's company (10), counts the
  ascendant as the nearest "planet" in a tie (1), and in one chart the app's mean Ketu (209.92°) and PyJHora's true Ketu
  (210.22°) fall in different signs.
- Sunrise: PyJHora uses the centre of the Sun's disc without refraction, the app by default the upper limb with refraction
  (both are offered in the app's settings); births within a few minutes of an hora edge then get the next or previous hora.

### 240 more charts against PyJHora

`tools/audit/jhora_wide_compare.cjs --strict`, run by `tests/reference_wide.test.cjs`; data from `tools/audit/jhora_wide_ref.py`;
log `tools/audit/logs/jhora_wide_compare.txt`. 200 random charts (1900-2099, 60°S to 60°N) and 40 picked at edges (the Moon
0.01°-0.05° inside or past a nakshatra edge, the lagna inside or past a sign edge): all fifteen divisional charts (36,000
placements), Vimshottari antardashas (7,200), Yogini, Ashtottari, Shodashottari and Dwadashottari dashas, Chara dasha in two
methods, panchang, sunrise and sunset, Ashtakavarga, chara karakas and arudha padas. A deliberately wrong app fails it.
**Every difference explained** (236 of 74,618 values differ): 72 divisional placements, 5 Ashtakavarga rows, 2 karaka orders and 2 arudhas where a body stands
within a minute of arc of an edge (the app's own rule on PyJHora's longitude gives PyJHora's answer); Ashtottari with the Moon in
Purva Ashadha, Uttara Ashadha or Shravana (the app gives Abhijit its own share; without it the app's arithmetic gives PyJHora's
dates); one weekday for a birth between the two sunrise conventions; Chara dasha as below.

### Chara dasha corrected

K.N. Rao adds no year for an exalted lord and takes none for a debilitated one: "In calculating the periods I neither add one
extra year for exalted planet nor deduct one extra for debilitated period" (K.N. Rao, *Predicting through Jaimini's Chara
Dasha*), and P.V.R. Narasimha Rao's Parasara chara dasa makes no adjustment either. The app's K.N. Rao method added the year; it
no longer does. The adjustment, found in some books, stays available as a separate method. Against PyJHora on 240 charts: its
PVN_RAO years agree with the app's method; its KN_RAO option adds the year and agrees with the app's "±1 year" method, except that
PyJHora counts Mercury in Virgo as its own sign, not exalted (30 values). For the stronger co-lord of Scorpio and Aquarius the
two programs use different tie-break lists (the app: more planets with it, support from Jupiter, Mercury and the sign lord,
exaltation, sign type, further advanced; PyJHora's list ends with the co-lord giving more years): 2 charts of 240 differ.

### Swiss Ephemeris, with its own ephemeris files, and the ascendant

`tools/audit/se_sample.py` now uses Swiss Ephemeris's data files (`sepl_18.se1`, `semo_18.se1`) and 1000 random moments
(1900-2099, 60°S to 66°N); the 2.1.0 sample of 200 was made in Moshier mode (Swiss Ephemeris without its files), which is why the
true node differed by up to 33″. Now (`se_compare.cjs`, in the Tests run; log `logs/se_compare.txt`): Sun to Saturn within
2.2″ (limit 3″), mean node 0.1″, true node 3.0″ (limit 5″), ascendant 6.0″ up to 60° latitude (limit 10″) and 19.6″ near 66°
(limit 30″).
- Fixed: the ascendant, the MC and the KP cusps now use the apparent sidereal time and the true obliquity (nutation included),
  given against the mean equinox of date like the planets and the ayanamsa, as Swiss Ephemeris does. Before, they used the mean
  values: on the same 1000 moments off by up to 11.6″ at Indian latitudes (now 3.2″), 39″ elsewhere up to 60° and 159″ near
  the polar circle.

### Time zones

`tests/timezones.test.cjs`, data `tests/tz-reference.json` made by `tools/audit/tz_ref.py` with Python's zoneinfo (IANA time zone
database 2026e): 40 zones with eventful histories (war time, double summer time, zones that moved, half-hour and 45-minute
zones, the date line), every change of offset from 1900 to 2030 with the clock times one hour before and after it, midnight on
change days, and random times in every decade: 14,844 clock times, all equal to the IANA database. Left out, with the reason
in the test: Kuala Lumpur before 1901 (the browser's time zone data starts it at Singapore Mean Time). India: local mean time
of the birthplace before 1906, to the second; +6:30 war time from 1 Oct 1941 to 14 May 1942 and from 1 Sep 1942 to 14 Oct 1945.
- Fixed: a clock time that came twice (clocks went back) or never (clocks went forward) got either offset depending on the case.
  Now the first one (summer time) is used when it came twice, the offset from before the change when it never came, and the
  place line says so in every language (1,606 and 1,630 such clock times checked).
- Not modelled: Bombay Time (UTC+4:51) and Calcutta Time (UTC+5:53:20), kept for local use in those cities until 1955 and 1948.
  The app follows the IANA database (Indian Standard Time from 1906); for a birth written down in that local time, type the time
  zone by hand.

### AI

`tests/ai_browser_test.py` (in the Tests run), against stand-ins for the AI companies that check every request: OpenRouter
sign-in as in its PKCE documentation (openrouter.ai/docs/guides/overview/auth/oauth: the sign-in address with an S256 challenge
and a state that comes back unchanged; the code verifier must match the challenge; the key is saved; a wrong state, an expired
sign-in and a refused exchange are each turned down, the first two without exchanging the code); own keys for Gemini, OpenAI,
Claude and OpenRouter (their headers, the model list, a streamed answer, the chart details inside the question); the four error
messages; "only for this session"; and the no-key ChatGPT button (copies, opens chatgpt.com, nothing in the address). A sign-in
with a real account cannot be part of an automatic test. The privacy page now also says that the key is kept unencrypted in the
browser, and the AI settings say that OpenAI and Claude keys need prepaid credit on their developer sites, apart from their app
plans.

### The released app files, tested as users get them

- Android (`.github/workflows/android-release.yml`, logs in `ci/android-release/`): the released file's signing certificate is
  the one of 1.5.0, 2.0.0 and 2.1.0 (SHA-256 `00dbb8e3…7a36a0e0`, kept in `tests/android/signing-cert-sha256.txt`); on Android 15
  and Android 10 emulators it installs as an update over 1.5.0, 2.0.0 and 2.1.0 in turn, keeps the first-install time and a
  marker left in the app's storage (where saved kundlis live), starts, and shows all its screens without errors. The app itself
  is built in the private source repository, which this test does not need.
- Windows (`.github/workflows/windows-release.yml`, logs in `ci/windows-release/`): on Windows the released exe serves exactly
  this repository's files, to this computer only, and the app then works in a real browser (a kundli made, 14 screens filled,
  the kundli still saved when opened again). The exe has no code-signing certificate, so Windows SmartScreen may ask before the
  first start.
- Mac (`mac-app.yml`): built, started, and now used in a real browser the same way. Signed ad hoc, not notarized by Apple (that
  needs a paid Apple Developer account), so macOS asks once before opening it.
- iPhone (`ios-app.yml`): built and started in the simulator. The IPA is unsigned; it is installed with the user's own Apple ID
  (`downloads/Pehle-Ye-Padhein-iPhone.txt`).
- 200 charts in every language (`.github/workflows/full-audit.yml`, summary in `ci/full-audit/summary.txt`): each of the 200
  random charts of `sample_audit.py` goes through every screen in each of the eight languages, 1,600 runs. (The Tests run keeps
  the shorter form: 200 charts, one language each.)
- Before replacing an installed app, keep a backup file ("Save a backup file" in the app); an update normally keeps everything.

### Life-area readings are an interpretive model

The good / mixed / take-care labels of planets, dashas and life areas come from a scoring model written for this app from
classical factors. No classical text gives one numeric formula; these weights are the app's own, and the tests check that the
model is consistent (the same planet is not good on one screen and hard on another, readings and remedies agree), not that a
prediction comes true. The weights (`src/phal.js`, `src/ppfx.js`):
- Owning a house: 1st 2, 2nd 0.3, 3rd -0.8, 4th 0.7, 5th 2, 6th -1.5, 7th 0.4, 8th -2 (0 for the lagna lord), 9th 2.5, 10th 1,
  11th -0.6, 12th -0.3 (kendra lordship counts less for natural benefics and more for natural malefics); weight 0.55.
- Sitting in a house: 1st 0.8, 2nd 0.2, 3rd 0, 4th 0.6, 5th 0.8, 6th -0.6, 7th 0.6, 8th -0.9, 9th 0.9, 10th 0.8, 11th 0.6,
  12th -0.7 (natural malefics in the 3rd and 6th 0.5, in the 11th 0.8; Venus in the 12th 0.3; vipareeta lords 0.5). Rahu and
  Ketu: 1st -0.3, 2nd -0.4, 3rd 0.6, 4th -0.4, 5th -0.2, 6th 0.6, 7th -0.4, 8th -0.8, 9th -0.1, 10th 0.3, 11th 0.7, 12th -0.6,
  plus 0.3 of their sign lord's value.
- Dignity: exalted +1, moolatrikona +0.8, own +0.7, friend's sign +0.25, enemy's sign -0.35, debilitated -1 (-0.3 when the
  debilitation is cancelled); combust -0.5 (Mercury -0.2); a raja or dharma-karma yoga up to +0.6.
- Classical strength: Shadbala ratio multiplies the value (0.8 to 1.12); Ishta minus Kashta adds up to ±0.35; Vimshopaka ±0.15;
  Navamsa dignity ±0.3; aspects and conjunctions up to ±0.4 each. The total is kept between -3 and 3.5.
- Labels: good from 1.2, take care at 0.25 or below, mixed between. A dasha period is 0.55 × its mahadasha lord's value +
  0.45 × its antardasha lord's value + their relation (5th/9th from each other +0.3, 6th/8th -0.4, 12th -0.3, and so on).

## What these checks do not cover

- Interpretation is a matter of tradition and judgement. The report explains each statement with the chart factors behind it and shows conflicting signs, but no reference software can say whether a reading is right for a person.
- Charts before 1900 and after 2099 use the same formulas, but the Swiss Ephemeris samples cover 1900 to 2099.
- Chara dasha and other Jaimini methods differ from school to school (the stronger co-lord, the adjustment for an exalted lord);
  the app states which rule it follows, and PyJHora is a second program, not an authority.
- The text in Tamil, Telugu, Kannada and Malayalam was translated without a native-speaker review. Since 2.0.0 every screen, table and reading in these languages is translated (checked by `tests/` and a screen-by-screen audit that flags any English heading or paragraph); brand names and the menu names of other programs stay as those programs show them.
