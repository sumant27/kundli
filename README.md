# Kundli Report Maker

Free kundli software in Hindi, English, Hinglish, Sanskrit, Tamil, Telugu, Kannada and Malayalam. Version 2.1.3.

**Open the app:** https://sumant27.github.io/kundli/

- Kundli charts (North, South, East) that you can turn to any house or planet, planets with degree, retro and combust, one-page full chart sheet; drishti lines on every chart, divisional charts included; a crowded house (even eight planets in one sign) stays inside its own lines
- Birth time to the second (optional), in the main form and for the Milan partner
- Past, present and future reading: every antardasha from birth, the five running dasha levels with transits, pratyantar by pratyantar for the next three years, and every mahadasha and antardasha up to age 120 (the calculation horizon, not a lifespan prediction)
- Eight life areas (career, money, marriage, children, property, health, travel and foreign, spiritual growth), each with the chart factors that support it, those that hold it back, conflicting signs, its divisional chart and its timing windows
- Planet-by-planet and house-by-house reading, lagna phal, Moon-nakshatra phal, tatwa balance, yogas named and explained in the reader's language
- Vimshottari down to prana dasha with a "dasha on any date" lookup, 120-year dasha phal, Yogini, Ashtottari (with Abhijit), Shodashottari, Dwadashottari, Chara dasha (K.N. Rao or PVR school)
- Varshphal for every year of life (1 to 120) from the exact solar return, with the Tajik year lord, Mudda dasha, Panchavargiya Bala, Itthasala / Ishrafa and 32 sahams
- Transit wheel with date slider and play, Ashtakavarga transit strength for the next 12 months, Sade Sati and ingress dates
- Shadbala (checked part by part against B.V. Raman's worked example, with Yuddha bala), Bhava bala, Ashtakavarga, Shodashvarga, KP system and horary with a significator worksheet (star lord, sub lord and sub-sub lord levels, and event checks), Jaimini (karakas, arudhas, argala), special lagnas, Sarvatobhadra chakra
- Lal Kitab chart, dasha, pakka ghar and rin; Navagraha yantras
- Remedies (upay) worked out for each kundli, concern and date, from the easiest step to a full anushthan, with whom to give daan to, the planet's plant and its puja offering: which planets to strengthen, calm or keep in balance and why (lordship for that lagna, dasha on that date, Sade Sati, doshas), a gem only where the chart allows one, and the same plan on screen, in print and in the Word report
- Life events with dasha links and double transit, and a birth-time rectification helper
- Khagol-Bhugol: solar and lunar eclipses for any place (sparsh, sammilan, madhya, unmeelan, moksh, sutak, grastodaya and grastast, a table for India's main cities, the next eclipse seen there), tonight's sky (rising, setting, brightness, where and when to look, a sky map), the year's planet dates (rashi and nakshatra changes, vakri and margi, ast and uday, graha yuddha, sankranti, equinoxes and solstices, oppositions, the Moon nearest and farthest) and the place's own astronomy (akshansh and deshantar, local time, Ujjain deshantar, palabha, charakhanda, rising time of each rashi, lagna table, ritu, noon shadow and zero-shadow days)
- Dosh check, Kundli milan (Ashtakoot, 10 porutham, Manglik with its cancellation, groom and bride roles you can set, Word and HTML download, and matching with every saved kundli), Muhurta, Panchang, Choghadiya, month calendar, ephemeris, numerology, biorhythm, ghati-pal and ishta kaal
- Six ayanamsas (Lahiri, Raman, KP, Yukteshwar, Fagan-Bradley, Sayana) and two sunrise conventions; births anywhere on Earth, including polar day and polar night
- Full Word report download and print / PDF of any page
- AI-written full report and your own questions: log in at OpenRouter (Google or email, free models available), or make a key with your own Google account (free Gemini), OpenAI or Anthropic account and paste it once; the key stays on your device
- Works offline after the first visit; installs like an app
- Private by design: no account, no ads, no tracking; saved kundlis stay on your device, a key can be kept for one session only, and one button deletes everything ([privacy](privacy.html))

Apps: [Windows (.exe)](downloads/Kundli-Report-Maker-Setup.exe) · [Mac (.dmg)](downloads/Kundli-Report-Maker-Mac.dmg) · [Android (.apk)](downloads/Kundli-Report-Maker.apk) · [iPhone (.ipa)](downloads/Kundli-Report-Maker-iPhone.ipa) ([how to install](downloads/Pehle-Ye-Padhein-iPhone.txt)). On iPhone the simplest way is Safari > Share > Add to Home Screen. Checksums: [SHA256SUMS.txt](downloads/SHA256SUMS.txt). The Windows app has no code-signing certificate (SmartScreen may ask once) and the Mac app is not notarized by Apple (macOS asks once); the Android app keeps one signing key from version to version, so an update keeps your saved kundlis. Before replacing an installed app, save a backup file from the app anyway. Each released file is tested as you get it: see the Android, Windows, Mac and iPhone workflows and [REFERENCE.md](REFERENCE.md).

## Languages

Hinglish, Hindi and English cover every screen and the whole Word report. Tamil, Telugu, Kannada and Malayalam now cover every screen, table and reading as well (machine-checked; a native-speaker review is still welcome). Sanskrit shows the main screens in Sanskrit and the rest in Hindi; a full Sanskrit report, and reports in Punjabi, Gujarati, Marathi, Bengali, Odia, Nepali and Urdu, are written by the AI in Pro.

## Accuracy checks

Planet positions, the mean node and the true node match Swiss Ephemeris (Lahiri, with its own ephemeris files) to within about 3 arcseconds on 1000 random moments from 1900 to 2099, and the ascendant to within 6 arcseconds up to 60° latitude. A second, fresh Swiss Ephemeris run (600 moments 1900-2100, 200 of them beyond the polar circles) checks the same plus the MC, the Sun's and Moon's right ascension and declination and the direction of motion; the lagna is the rising point of the ecliptic at every latitude.
Shadbala is compared with PyJHora on 200 random charts and 240 more charts cover the divisional charts and the dashas: every value either agrees or has a reason that the test itself checks ([REFERENCE.md](REFERENCE.md), "Changes and checks in 2.1.1").
Birth time zones match the IANA time zone database on 14,844 clock times in 40 zones from 1900 to 2030 (India's war time and its local time before 1906 included); every other date shown (panchang, calendar, ephemeris, muhurta, dasha on a date) uses the offset of that date.
Kundli milan is compared with PyJHora on all 11,664 groom/bride nakshatra-pada pairs; every difference is a listed table difference ([REFERENCE.md](REFERENCE.md), "Changes and checks in 2.1.2").
Each fault found in 2.1.1 and in 2.1.2 has a check that fails on that version and passes now (exact nakshatra, pada and divisional edges, birth-time trial minutes, polar lagna, seconds, two open tabs, chart labels in crowded houses and more); switching kundlis is checked on every screen, and an update from the previous release keeps every saved kundli.
Divisional charts D2 to D60, panchang, sunrise, Ashtakavarga, Vimshottari to prana level, Yogini, Ashtottari, Shodashottari, Dwadashottari, Chara dasha, chara karakas, arudhas, special lagnas and Tajika sahams are compared with PyJHora (the open Python port of Jagannatha Hora) on eight charts.
Eclipses agree with NASA's canon (2018 to 2030: greatest eclipse within 3 seconds, magnitudes within 0.0006) and with the Government of India table for the eclipse of 21 June 2020 (local times within a minute); moonrise and moonset agree with published times to the minute.
[REFERENCE.md](REFERENCE.md) lists the tools, versions, sample sizes, tolerances and the few known differences of method.

Run the checks: `node --test tests/*.cjs`, and in a browser (needs Playwright) `python tests/ppf_browser_test.py`, `tests/app_browser_test.py`, `tests/upay_kp_browser_test.py`, `tests/privacy_polar_browser_test.py`, `tests/consistency_browser_test.py`, `tests/regress_212_browser_test.py`, `tests/regress_213_browser_test.py`, `tests/chart_geometry_browser_test.py`, `tests/switch_browser_test.py` and `tests/sw_upgrade_browser_test.py`. GitHub runs all of them after every change, builds the Mac and iPhone apps and starts each one (the iPhone app in the iOS simulator) before it is published.
