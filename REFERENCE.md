# Reference checks

This file says what the app's calculations are checked against, how many samples are used, how close they must agree, and where a difference is a known difference of method rather than an error.

Every check below runs automatically on GitHub after each change (the **Tests** workflow), and can be run on any computer:

```
node --test tests/*.cjs                       # engine, dasha, reference data, sky engine, desktop copies
pip install playwright && python -m playwright install chromium
python tests/ppf_browser_test.py              # the prediction report in a real browser
python tests/app_browser_test.py              # taps on a phone, Khagol-Bhugol screen, backup and restore
```

## Reference tools and versions

| Tool | Version | Used for |
|---|---|---|
| Swiss Ephemeris `swetest` (Astrodienst) | 2.10.04, built from source | planet and node longitudes |
| PyJHora, the open Python port of Jagannatha Hora | 5.0.8.2, git `6fca147` (30 Nov 2026) | vargas, panchang, sunrise, Ashtakavarga, dashas to prana level, Chara dasha, Jaimini, special lagnas, sahams |
| pyswisseph (under PyJHora) | 2.10.04, git `91ec656` | |
| K.S. Charak, *Varshaphala*, ch. VI | worked example | Tajik Panchavargiya Bala |

Settings used for the references: Lahiri ayanamsa; Swiss Ephemeris apparent geocentric longitudes in UT; PyJHora with its default true node, sunrise at the centre of the Sun's disc and a 365.25-day dasha year (the same year the app uses, so the method itself is compared).

## Datasets in `tests/`

| File | Made by | Contents |
|---|---|---|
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
| Chara dasha, P.V.R. Narasimha Rao and K.N. Rao methods | 8 × 2 × 12 | same sign, years within 0.01 | none differ |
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
- **Engine** (`tests/engine.test.cjs`): KP day lord from local sunrise, Tara koota, Shadbala hora, Ashtottari with Abhijit, Tajik Panchavargiya Bala against Charak's worked example, Delta-T continuity.
- **Features** (`tests/features.test.cjs`): numerology, Navagraha yantras, ghati-pal conversion, Lal Kitab rin.
- **Varshphal** (`tests/varsha.test.cjs`): four births, every year of age 0 to 119: the year starts when the Sun is back at its birth longitude (within 0.1″), one sidereal year apart, and the Muntha moves one sign a year.
- **Remedies and KP worksheet in a browser** (`tests/upay_kp_browser_test.py`): 24 charts covering all twelve lagnas, all eleven concerns (264 plans). A planet is strengthened only when it is a functional benefic for that lagna and calmed only when it is a functional malefic or a node; a gem is offered only for a strengthened benefic that owns neither the 6th nor the 8th house, nor the 12th unless it also owns a kendra or trikona (BPHS: the 12th lord gives the results of its other house; the lagna lord excepted), and is not Saturn, and a strong lagna lord never gets one; the plan follows the concern and the dasha on either side of a boundary date; the same input gives the same plan; the screen, the HTML report and the Word report show the same planets and the same first action; a saved list warns when the birth details change; every remedy line exists in all eight languages; every pick has a plant remedy and, where daan is chosen, whom to give it to; the remedy library repeats no line and puts the puja with its offering first; the traditional Budh remedies (Tulsi on Wednesday, durva to Ganesh, green moong and cloth to a Kinnar, a young girl, a student or a Brahmin, green fodder to a cow, Vishnu Sahasranama) are present; no remedy text uses frightening or absolute words. KP worksheet: each level is the right lord, planet and star-lord houses equal the KP "houses signified" table, event results follow their rule, and the screen fills in every language.
- **One chart, one verdict** (`tests/consistency_browser_test.py`): twelve charts (all lagnas), eight languages. Each planet card's verdict matches the class of that planet's dasha periods; a favourable planet that is weak reads "good, but slowly" on its card and wherever its periods are judged, and no other planet gets that note; a life area is never the opposite of its main house's card; no card repeats a sentence (a planet that rules two houses gets one sentence for both); remedies only strengthen planets their card calls favourable and only calm planets their card says to handle with care.
- **Privacy and polar births in a browser** (`tests/privacy_polar_browser_test.py`): the Privacy screen in every language; a key kept "only for this session" never reaches localStorage; "Delete all data" asks first and then removes every saved kundli, setting and key; births in polar day or night (Tromsø, Svalbard, Alert, McMurdo, latitude 89.9°) make a chart, show the polar note, and every screen opens without errors.
- **Prediction report in a browser** (`tests/ppf_browser_test.py`): twelve charts (all lagnas) and eight languages. Every section is present; all eight life areas show what supports, what holds back and, where they exist, the conflicting signs; the five running dasha levels; the pratyantar timeline; every antardasha from birth; every mahadasha to age 120; entered life events; no empty or broken values; the same input gives the same report; and the results differ from chart to chart. These checks test the software. They do not and cannot show whether a prediction comes true.
- **Desktop copies** (`tests/desktop.test.cjs`): the Windows setup and the Mac app carry exactly the current `index.html`, `sw.js` and manifest. The Mac build also compares the files its built-in server delivers with the repository before it publishes.

## Methods added in 2.0.0

- **Shodashottari (116 years) and Dwadashottari (112 years)**, BPHS ch. 46: the 27 nakshatras are dealt to the eight lords in turn, from Pushya going forward (Shodashottari: Sun 11, Mars 12, Jupiter 13, Saturn 14, Ketu 15, Moon 16, Mercury 17, Venus 18) and from Revati going back (Dwadashottari: Sun 7, Jupiter 9, Ketu 11, Mercury 13, Rahu 15, Mars 17, Saturn 19, Moon 21). The screen says whether each applies: Shodashottari when the lagna is in the Sun's hora in Shukla paksha or the Moon's hora in Krishna paksha, Dwadashottari when the navamsa lagna is Taurus or Libra.
- **KP significator worksheet**: houses of a planet are the house it occupies (Placidus cusps) and the houses it owns; Rahu and Ketu also carry their sign lord's houses, as the planet itself or as another planet's star lord. Levels shown: the planet, its star lord, its sub lord, the sub lord's star lord, its sub-sub lord. Event check: the sub lord of the event's main cusp, judged by its star lord's houses and confirmed by its own sub lord; event groups marriage 2-7-11, job 2-6-10-11, business 2-7-10-11, education 4-9-11, children 2-5-11, house 4-11-12, foreign 3-9-12 (K.S. Krishnamurti, KP Readers).
- **Traditional remedies per planet**: whom the daan goes to (Sun: father-figures or a temple priest; Moon: mother or an elderly woman, Shiva temple; Mars: a brother or young man, Hanuman temple; Mercury: young girls, a student, a Kinnar or a Brahmin; Jupiter: a teacher or Brahmin; Venus: young girls or women, Lakshmi temple; Saturn: labourers, the elderly poor, people with a disability; Rahu: cleaners; Ketu: a sadhu or a Ganesh temple). The planet's plant follows the Navagraha van samidhas (Aak, Palash, Khair, Apamarg, Peepal, Gular, Shami, Durva, Kusha), with Tulsi for Mercury and the banana plant for Jupiter as commonly done. Metals follow BPHS (gold is Jupiter's, bronze Mercury's), so gold is not suggested for Mercury. Each plan runs from the easiest step to the most involved (daily conduct, seva for the house the planet sits in, mantra, daan, plant, puja, path, fast, full japa) and starts on the planet's weekday in Shukla paksha.
- **Numerology advice**: a number suits the person when its planet is a friend of both the moolank and bhagyank planets (best), of one and neutral to the other (good); the person's own moolank and bhagyank count at least as good. Mobile, house and vehicle numbers are judged by their digit total, last digit and repeated unfriendly digits; name spellings are suggested only as an option.
- **Polar births**: where the Sun does not rise or set on the birth day, sunrise-based items (panchang day, hora, kaal, day or night birth) use the sunrise and sunset at latitude 65° on the same meridian, and the chart says so. KP cusps (Placidus) are not drawn beyond 66°.

## What these checks do not cover

- Interpretation is a matter of tradition and judgement. The report explains each statement with the chart factors behind it and shows conflicting signs, but no reference software can say whether a reading is right for a person.
- Charts before 1900 and after 2099 use the same formulas, but the Swiss Ephemeris sample covers 1900 to 2098.
- The text in Tamil, Telugu, Kannada and Malayalam was translated without a native-speaker review. Since 2.0.0 every screen, table and reading in these languages is translated (checked by `tests/` and a screen-by-screen audit that flags any English heading or paragraph); brand names and the menu names of other programs stay as those programs show them.
