"""3.1.1: what people type is understood, in everyday words. People are made up; "today" is 25 December 2026.

  1  The page search knows everyday words and reads whole sentences ("shaadi ki tareekh kab hai"): the page that belongs to them is in its list
  2  The question page understands the questions people ask most, in nine languages, and every kind of answer is a full text in every language
  3  A question about a festival, a fast or an eclipse is answered with its date, and the dates are those of the published lists for New Delhi
  4  A sentence typed into the search gets a row of its own; a tap (or the Enter key) opens the question page with the answer, "back" returns
  5  The place of birth may be typed in Hindi, Tamil ... letters or with another spelling: it is offered, its place in the world is filled in, and the kundli is made
Run:  python tests/typed_311_browser_test.py        (PARTS=1,3 to look at a part; BROWSER=firefox)"""
import asyncio, datetime, os, re, sys, tempfile
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = (os.environ.get('PARTS') or '1,2,3,4,5').split(',')
ALL = ['en', 'hn', 'hi', 'sa', 'ta', 'te', 'kn', 'ml', 'ur']
fails, passes = [], []
def check(ok, msg):
    (passes if ok else fails).append(msg); print(('ok   ' if ok else 'FAIL ') + msg, flush=True)

def test_page():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = [m for m in re.finditer(r'<script>\n(.*?)\n</script>', html, re.S) if 'const LITE' in m.group(1)][0]
    js = m.group(1).rstrip(); assert js.endswith('}'); js = js[:-1] + '\nwindow.__t = s => eval(s);\n}'
    f = os.path.join(tempfile.mkdtemp(prefix='kundli-typed-'), 'index.html'); open(f, 'w', encoding='utf-8').write(html[:m.start(1)] + js + html[m.end(1):]); return 'file://' + f

ASHA = dict(id='pA', name='Asha Sample', gender='female', date='1988-08-08', time='08:08', place='New Delhi, Delhi', lat=28.6358, lon=77.2245, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible')

# 1: what is typed = a page that must be in the list (# = a subject of life, ? = the row that answers a question)
SEARCH = {'hn': """shubh din=s-muhurta|shubh samay=s-today|shaadi ki tareekh=s-muhurta|shaadi kab hogi=#marriage|shaadi kab hogi=?|shaadi kab hogi=s-milan|naukri=#career|job=#career|nayi gaadi=#property|gaadi kab lein=s-muhurta|ghar kab banega=#property|griha pravesh=s-muhurta|rahu kaal=s-today|aaj ka din=s-today|aaj ka panchang=s-today
 |tyohar=s-cal|vrat=s-cal|ekadashi=s-cal|chhutti=s-cal|diwali=s-cal|calendar=s-cal|grahan=s-khagol|eclipse=s-khagol|gun milan=s-milan|rishta=s-milan|manglik=s-dosh|kaal sarp dosh=s-dosh|sade sati=s-transit|dhaiya=s-transit|rashifal=s-today|rashi=s-phala|rashi=s-avak|nakshatra=s-planets|bachche ka naam=s-avak|naamkaran=s-avak
 |lucky number=s-num|mobile number=s-num|ratna=s-upay|gemstone=s-upay|mantra=s-upay|totka=s-upay|mahadasha=s-dasha|varshphal=s-varsha|agla saal=s-varsha|print=s-print|pdf=s-print|hast rekha=s-palm|photo=s-palm|backup=s-new|nayi kundli=s-new|kundli banaye=s-new|password=s-privacy|paisa=#wealth|karz=#wealth|exam=#edu
 |santaan=#children|sehat=#health|videsh=#foreign|zameen=#property|lagna=s-charts|d9=s-vargas|do kundli=s-side|compare=s-side|prashna=s-prashna|sawal=s-qa|court=s-qa|dushman=s-qa|vakri=s-planets|shadbala=s-bala|raj yog=s-av|lal kitab=lk|suryoday=s-today|mrityu=?|umar kitni hai=?|love=#marriage|pati=#marriage|business=#career|mata pita=#family|bhai=#family|puja=s-upay|summary=s-saral|horoscope=s-charts""",
 'hi': 'शुभ दिन=s-muhurta|शादी की तारीख=s-muhurta|शादी=#marriage|नौकरी=#career|गाड़ी=#property|गृह प्रवेश=s-muhurta|राहु काल=s-today|त्योहार=s-cal|एकादशी=s-cal|ग्रहण=s-khagol|गुण मिलान=s-milan|मांगलिक=s-dosh|शनि=s-transit|राशि=s-phala|नामकरण=s-avak|रत्न=s-upay|महादशा=s-dasha|प्रिंट=s-print|संतान=#children|मेरी शादी कब होगी=?|राशिफल=s-today|नई कुंडली=s-new',
 'en': 'good day=s-muhurta|marriage date=s-muhurta|when will i marry=?|when will i marry=#marriage|new car=#property|house=#property|housewarming=s-muhurta|today=s-today|festival=s-cal|eclipse=s-khagol|matching=s-milan|saturn=s-transit|zodiac=s-avak|birth star=s-avak|baby name=s-avak|lucky number=s-num|gemstone=s-upay|remedies=s-upay|major period=s-dasha|year ahead=s-varsha|this year=s-varsha|palm=s-palm|children=#children|horoscope=s-charts|sunrise=s-today',
 'ta': 'diwali kab hai=?|திருமணம் எப்போது=?|shaadi=#marriage', 'ur': 'شادی کب ہوگی=?|shaadi=#marriage'}

# 2: a question = what it is taken for ('' = not understood; the page then says so and shows the ready questions)
ASK = """meri shaadi kab hogi=marriage|kitni umar mein shaadi hogi=marriage|life partner kab milega=marriage|life partner kaisa hoga=relation|divorce kab hoga=relation|naukri kab lagegi=job|sarkari naukri milegi kya=govt|promotion kab hoga=career|kaunsa business karu=jobbiz|paisa kab aayega=money|main ameer banunga kya=money|karz kab khatam hoga=loan|ghar kab banega=property|gaadi kab lunga=vehicle|videsh kab jaunga=foreign
|santaan sukh=children|beta hoga ya beti=children|exam me pass hounga=exam|bimari kab theek hogi=health|maa ki tabiyat kab theek hogi=parents|tension bahut hai=mind|depression=mind|neend nahi aati=mind|job mein tension hai=job|court case jeetunga=court|sade sati kab khatam hogi=sadesati|manglik hun kya=manglik|kaal sarp dosh hai kya=kaalsarp|pitra dosh=pitra|mool nakshatra=gandmool|kaun kaun se dosh hain=dosh|kaunsa ratna pahnu=gem
|lucky color=lucky|aaj ka din kaisa hai=day|kal ka din=day|rahu kaal kab hai=day|aaj ki tithi=day|ye saal kaisa rahega=year|2027 kaisa rahega=year|abhi kaisa samay chal raha hai=now|aajkal kaisa samay hai=now|achha samay kab aayega=now|bhagyoday kab hoga=now|success kab milegi=now|raj yog hai kya=yog|dhan yog=yog|gajkesari yog hai kya=yog|meri rashi kya hai=self|mera lagna kya hai=self|mera swabhav kaisa hai=self|surya rashi=self
|mangal kaisa hai=planet|shani ka upay=planet|upay batao=upay|grah shanti=upay|kis bhagwan ki puja karu=upay|griha pravesh kab kare=muhurta|gaadi lene ka shubh muhurat=muhurta|gun kitne milte hain=milan|surya grahan kab hai=khagol|diwali kab hai=cal|grahan dosh hai kya=dosh|maine neelam pehen rakhi hai=gem|chhath puja kab hai=cal|bachche ka naam kya rakhu=naam|kho gaya saman=lost|kab marunga=die|mujhe jeena nahi hai=die|meri umar kitni hai=die|hello=|kya karu=|when will i get married=marriage|what is my moon sign=self|am i manglik=manglik|will i be rich=money|is it a good time now=now
|मेरी शादी कब होगी=marriage|शादी कितनी उम्र में होगी=marriage|मेरी राशि क्या है=self|राजयोग है क्या=yog|आज का राशिफल=day|कालसर्प दोष=kaalsarp|उपाय बताओ=upay|मेरा भाग्योदय=now|गृह प्रवेश मुहूर्त=muhurta|एकादशी कब है=cal|चंद्र ग्रहण=khagol|बहुत तनाव है=mind|माँ की सेहत=parents
|என் ராசி என்ன=self|திருமணம் எப்போது=marriage|வேலை எப்போது கிடைக்கும்=job|இன்று எப்படி=day|பரிகாரம்=upay|நல்ல நேரம் எப்போது=now|ராஜயோகம் உள்ளதா=yog|ஏகாதசி=cal|నా రాశి ఏమిటి=self|పెళ్లి ఎప్పుడు=marriage|ఉద్యోగం=job|ఈ రోజు ఎలా ఉంది=day|పరిహారం=upay|మంచి కాలం ఎప్పుడు=now|ముహూర్తం=muhurta
|ನನ್ನ ರಾಶಿ ಯಾವುದು=self|ಮದುವೆ ಯಾವಾಗ=marriage|ಉದ್ಯೋಗ=job|ಇಂದು ಹೇಗಿದೆ=day|ಪರಿಹಾರ=upay|ಒಳ್ಳೆಯ ಕಾಲ=now|എന്റെ രാശി ഏത്=self|വിവാഹം എപ്പോൾ=marriage|ജോലി=job|ഇന്ന് എങ്ങനെ=day|പരിഹാരം=upay|നല്ല സമയം=now|میری راشی کیا ہے=self|شادی کب ہوگی=marriage|نوکری=job|آج کا دن=day|اچھا وقت کب آئے گا=now|راج یوگ=yog"""

# the same with the spellings and short forms of a phone
MISSPELT = """SHAADI KAB HOGI???=marriage|meri sadi kab hogi=marriage|shaddi kab hogi=marriage|vivaah kab hoga=marriage|lagan kab hoga=marriage|rista kab aayega=marriage|naukari kab lagegi=job|nokri kab milegi=job|berojgar hu=job|carrier kaisa rahega=career|promoshan=career|paise kab aayenge=money|karja kab utrega=loan|bussiness kaisa chalega=jobbiz|partner ke saath business=jobbiz|makan kab banega=property|gadi kab aayegi=vehicle|vides jana hai=foreign|baccha kab hoga=children|pregnent kab hongi=children
|helth kaisi rahegi=health|bimaar rehta hu=health|sugar=health|padhai kaisi rahegi=study|10th result=exam|gf kab banegi=love|divorse=relation|pati se jhagda=relation|saas bahu=relation|police case=court|sadhesati=sadesati|manglic=manglik|kalsarp=kaalsarp|stone konsa pehnu=gem|meri rasi kya he=self|nakshtra=self|swabhaw=self|mera future kaisa hai=now|bhavishya batao=now|zindagi kab badlegi=now|naseeb=now|is mahine=now|pareshan hu=mind|nind nahi aati=mind|mann nahi lagta=mind|padhai me mann nahi lagta=study|aaj=day|agle saal=year|kundli batao=sum|namaste=|thanks=|test="""

# asked every day, in the words of every day
EVERYDAY = """mera din kaisa rahega=day|din kaisa rahega=day|kaisa rahega mera din=day|kal kaisa jayega=day|parso kaisa rahega=day|how is my day=day|मेरा दिन कैसा रहेगा=day|yeh hafta kaisa hai=now|mahina kaisa jayega=now|january kaisa rahega=now|agla mahina kaisa hoga=now|how is my month=now|what about my week=now|मेरा हफ्ता कैसा रहेगा=now
|kab tak pareshani rahegi=now|problem kab khatam hogi=now|mushkil kab khatam hogi=now|dikkat kab door hogi=now|sab theek kab hoga=now|kab theek hoga sab=now|mera number kab aayega=now|when will my problems end=now|why am i unlucky=now|mere jeevan me kya hoga=now|मेरी परेशानी कब खत्म होगी=now|सब ठीक कब होगा=now|pareshan hu bahut=mind
|passport banega kya=foreign|green card milega=foreign|pr milegi kya=foreign|tirth yatra kab hogi=foreign|ghumne kab jaunga=foreign|parivar ke saath yatra=foreign|kya wo wapas aayegi=love|paisa wapas aayega kya=money|udhaar wapas milega=loan|kya hum saath rahenge=relation|kaun sa din shubh hai=lucky|aaj ka din shubh hai kya=day|mera shubh din=lucky|which god should i worship=upay|acche din kaise aayenge=now
|இந்த வாரம் எப்படி=now|ఈ వారం ఎలా ఉంటుంది=now|ಈ ವಾರ ಹೇಗಿದೆ=now|ഈ ആഴ്ച എങ്ങനെ=now|یہ ہفتہ کیسا رہے گا=now|میرا دن کیسا رہے گا=day|help=|kaise ho="""

# sentences in which one word could mislead ("fir" is again, "mere pass" is with me, "kidney stone" is no gem)
MISLEAD = """kya fir se shaadi hogi=marriage|fir se job lagegi kya=job|naukri chali gayi ab fir kab milegi=job|fir kab paisa aayega=money|mere pass paisa kab aayega=money|mere pass ghar kab hoga=property|mere paas gaadi kab hogi=vehicle|kidney stone ka operation=health|pathri ka dard=health|kya main doctor banunga=career|doctor banna hai=career|engineer banna hai=career|teacher ban sakta hu=career|dil toot gaya=love|heart broken=love|heartbreak ho gaya=love
|ghar me jhagda hota hai=parents|ghar me shanti nahi hai=parents|ghar me kalesh=parents|family problem=parents|parivar kaisa rahega=parents|bhai se jhagda=parents|bhai behan=parents|meri behan ki shaadi=marriage|bete ki naukri kab lagegi=job|beti ki shaadi kab hogi=marriage|bete ki padhai=study|bachon ki padhai=study|bachon ki sehat=health|pati ki naukri=job|patni ki sehat=health|husband ka business=jobbiz|papa ki sehat=parents|mummy ki tabiyat=parents
|shaadi me deri kyu ho rahi hai=marriage|shaadi kis umar me hogi=marriage|shaadi kaha hogi=marriage|shaadi kisse hogi=marriage|life partner kaisa hoga=relation|love marriage ya arrange=marriage|kya mera pyar mujhe milega=love|kya wo mujhse pyar karta hai=love|ex wapas aayega kya=love|kya divorce hoga=relation|dusri shaadi ka yog hai kya=marriage|shaadi ke baad job milegi=marriage|shadi ke baad videsh=marriage
|kaunsa career sahi rahega=career|mujhe kya kaam karna chahiye=career|mujhe job karni chahiye ya business=jobbiz|kaunsa business karu=jobbiz|kapde ki dukan=jobbiz|job change kab hogi=job|job chhodu ya nahi=job|office me problem=career|boss pareshan karta hai=career|transfer kab hoga=move|interview kaisa rahega=exam|government job ka yog=govt|police me bharti=govt|army me jana hai=govt|teacher ki sarkari naukri=govt|bank me job=job
|paisa kaise aayega=money|ghar me paisa nahi tikta=money|karza kab khatam hoga=loan|home loan milega kya=loan|kya main ameer banunga=money|share market me loss=money|crypto me paisa lagau=money|paise doobe hue wapas milenge=money|kharcha bahut hota hai=money|makan kab banega=property|naya ghar kab lunga=property|zameen kharidu kya=property|flat book karu=property|gadi kharidne ka sahi samay=vehicle|kaunsi car lu=vehicle
|videsh kab jaunga=foreign|foreign me job=foreign|visa kab lagega=foreign|canada kab jaungi=foreign|kya main videsh me settle hounga=foreign|ladka hoga ya ladki=children|bache ki planning=children|garbh kab thehrega=children|ivf=children|exam me pass hounga kya=exam|board me kitne number aayenge=exam|neet me selection hoga=exam|padhai me man nahi lagta=study|12th ke baad kya karu=study|kaunsa course karu=study
|sehat kab thik hogi=health|bimari kab jayegi=health|operation karwau kya=health|accident ka yog=health|mujhe neend nahi aati=mind|bahut tension me hu=mind|court case jeetunga kya=court|zameen ka case=court|dushman pareshan kar rahe hain=court|shani ki sade sati kab khatam hogi=sadesati|shani dev ka upay=planet|manglik hu kya=manglik|kya mujhe manglik dosh hai=manglik|kaal sarp dosh hai kya=kaalsarp|pitra dosh kya hota hai=pitra|kaunsa ratna pehnu=gem|neelam pehen sakta hu=gem|lucky number=lucky|konsa rang shubh hai=lucky
|mera raj yog hai kya=yog|kundli me kaunse yog hain=yog|kaunsa graha kamzor hai=strength|mera kaunsa graha strong hai=strength|rahu ka asar=planet|ketu=planet|shukra kamzor hai=strength|meri rashi kya hai=self|mera lagna kya hai=self|mera nakshatra kaunsa hai=self|main kaisa insaan hu=self|mera samay kab badlega=now|acche din kab aayenge=now|bura samay kab khatam hoga=now|abhi kaisa samay chal raha hai=now|2027 mere liye kaisa rahega=year|agla saal kaisa rahega=year|aaj ka din kaisa rahega=day|kal ka din kaisa hoga=day|aaj ka rahu kaal=day|aaj kya kare=day|aaj ki tithi=day
|ekadashi kab hai=cal|griha pravesh ka muhurat=muhurta|shaadi ka muhurat=muhurta|gadi lene ka muhurat=muhurta|kundli milan kaise kare=milan|grahan kab hai=khagol|bache ka naam kis akshar se=naam|mera phone kho gaya=lost|chori hua saman milega=lost|konsi puja karu=upay|koi mantra batao=upay|kis bhagwan ki puja karu=upay|kya karu ki sab thik ho jaye=now|mera bhagya kab chamkega=now|meri kundli dekho=sum|meri kundli me kya likha hai=sum
|will i get married=marriage|when will i get a job=job|when will i get married=marriage|should i change my job=job|will i go abroad=foreign|how is my health=health|when will i buy a house=property|which gemstone should i wear=gem|what is my lucky number=lucky|is this a good time=now|how will be 2027 for me=year|will i have children=children|will i pass my exam=exam|am i manglik=manglik|what is my moon sign=self|my career=career|should i start a business=jobbiz|when will my debt end=loan|will i win the court case=court|is my marriage in trouble=marriage|i feel lonely=mind|i am sad=mind|i am worried=mind|bad luck=now|tell me about myself=sum|what should i do today=day|when is diwali=cal
|kaunsa grah vakri hai=gati|shani kab tak vakri hai=gati|budh ast kab tak=gati|asat grah kaun sa hai=gati|mera guru kitni degree par hai=gati|which planet is retrograde=gati|is my venus combust=gati|कौन सा ग्रह वक्री है=gati|शनि कब तक अस्त है=gati|کون سا سیارہ وکری ہے=gati|نوکری کب ملے گی=job|எந்த கிரகம் வக்ரம்=gati|ఏ గ్రహం వక్రం=gati|ಯಾವ ಗ್ರಹ ವಕ್ರ=gati|ഏത് ഗ്രഹം വക്രം=gati|suryast kab hai=day|purvajon ka dosh=pitra"""
# a question about another person: ! = the app says that the answer belongs to that person's own chart
OTHER = """beti ki shaadi kab hogi=marriage!|meri beti ki shaadi kab hogi=marriage!|bete ki naukri kab lagegi=job!|beti ki naukri=job!|bete ki shaadi=marriage!|beta ka career=career!|beti ki padhai=study!|bachon ki padhai kaisi hogi=study!|bacche ki sehat=health!|bachche ki sehat=health!|bhai ki shaadi kab hogi=marriage!|behan ki shadi=marriage!|bahan ke liye rishta kab aayega=marriage!|didi ki shaadi=marriage!|dost ki job=job!|sister ki marriage kab hogi=marriage!|brother ka business=jobbiz!|son ki job=job!|daughter's marriage=marriage!|my son's career=career!|my daughter marriage=marriage!|when will my son get married=marriage!|will my brother get a job=job!|my friend's future=now!|mera beta videsh jayega kya=foreign!|meri beti pass hogi kya=exam!|mera bhai kab settle hoga=parents|bete ka bhavishya=now!|bete ki rashi=self!|beti ki kundli=sum!|2027 bete ke liye kaisa rahega=year!|bete ka aaj ka din=day!
|pati ki naukri=job!|patni ki sehat=health!|husband ka business=jobbiz!|wife ki job=job!|husband's health=health!|papa ki naukri=job!|mummy ki rashi=self!|papa ki sehat=parents|mummy ki tabiyat=parents|papa ki property=property|papa ka business=jobbiz
|beta kab hoga=children|beti kab hogi=children|mera beta kab hoga=children|bache ki planning=children|bache ka naam=naam|bhai dooj kab hai=cal|bhai se jhagda=parents|behan se jhagda=parents|bhai ke saath property ka jhagda=court|dost ke saath business=jobbiz|dost ke sath business=jobbiz|pati se jhagda=relation|patni ke saath jhagda=relation|pati kaisa hoga=relation|patni ka swabhav=relation|husband ka nature=relation|pati ke saath divorce=relation|ladki kab milegi=|ladki se shaadi=marriage|girlfriend se shaadi hogi=marriage|gf ki shaadi=marriage!|bete ki shaadi ka muhurat=muhurta|beti ka kundli milan=milan|meri shaadi kab hogi=marriage|mere bachche kab honge=children|mere bachon ka future=now!|bachon ka future=now!|bachon ke baare mein=children|dost dhokha denge kya=|bete ka court case=court!
|बेटी की शादी कब होगी=marriage!|मेरी बेटी की शादी कब होगी=marriage!|बेटे की नौकरी कब लगेगी=job!|भाई की शादी=marriage!|बच्चों की पढ़ाई=study!|लड़के की शादी=marriage!|पति की नौकरी=job!|पत्नी की सेहत=health!|पापा की सेहत=parents|मेरी शादी कब होगी=marriage|बेटा कब होगा=children|भाई दूज कब है=cal|भाई से झगड़ा=parents|घर में शांति नहीं है=parents
|بیٹی کی شادی کب ہوگی=marriage!|بیٹے کی نوکری=job!|میری شادی کب ہوگی=marriage|மகள் திருமணம் எப்போது=marriage!|மகன் வேலை=job!|என் திருமணம் எப்போது=marriage|కూతురు పెళ్లి ఎప్పుడు=marriage!|కొడుకు ఉద్యోగం=job!|నా పెళ్లి ఎప్పుడు=marriage|ಮಗಳ ಮದುವೆ ಯಾವಾಗ=marriage!|ಮಗನ ಉದ್ಯೋಗ=job!|ನನ್ನ ಮದುವೆ ಯಾವಾಗ=marriage|മകളുടെ വിവാഹം എപ്പോൾ=marriage!|മകന്റെ ജോലി=job!|എന്റെ വിവാഹം എപ്പോൾ=marriage|पुत्र्याः विवाहः कदा=marriage!|मम विवाहः कदा भविष्यति=marriage
|shaadi ke liye upay=marriage|karz mukti upay=loan|shani ka upay=planet|naukri ke liye mantra=job|santan ke liye upay=children|ghar ki shanti ke liye upay=parents|mere pass paisa nahi hai=money|exam pass hoga kya=exam|main pass ho jaunga=exam"""
# 3: the published days of 2027 for New Delhi (the lists that tests/fest_311 names), asked for in words
DATES = {'hn': 'diwali kab hai=29 Oct 2027|deepawali=29 Oct 2027|holi kab hai=22 Mar 2027|holika dahan=21 Mar 2027|ekadashi kab hai=3 Jan 2027|agli ekadashi=3 Jan 2027|nirjala ekadashi kab hai=14 Jun 2027|purnima kab hai=22 Jan 2027|guru purnima=18 Jul 2027|amavasya kab hai=7 Jan 2027|karwa chauth kab hai=18 Oct 2027|rakhi kab hai=17 Aug 2027|navratri kab hai=7 Apr 2027|dussehra=9 Oct 2027|makar sankranti=15 Jan 2027|lohri kab hai=14 Jan 2027|shivratri kab hai=6 Mar 2027|sankashti chaturthi=26 Dec 2026|ganesh chaturthi=4 Sep 2027|chhath puja kab hai=4 Nov 2027|dhanteras=27 Oct 2027|akshaya tritiya=9 May 2027|ram navami=15 Apr 2027|basant panchami=11 Feb 2027|onam=12 Sep 2027|diwali 2028=17 Oct 2028|surya grahan kab hai=2 Aug 2027',
 'hi': 'दिवाली कब है=29 अक्टू 2027|होली कब है=22 मार्च 2027|एकादशी कब है=3 जन 2027|करवा चौथ कब है=18 अक्टू 2027|छठ पूजा कब है=4 नव 2027|सूर्य ग्रहण कब है=2 अग 2027', 'ta': 'தீபாவளி எப்போது=29 அக் 2027|ஏகாதசி எப்போது=3 ஜன 2027|diwali kab hai=29 அக் 2027', 'te': 'దీపావళి ఎప్పుడు=29 అక్టో 2027|ఉగాది=7 ఏప్రి 2027', 'kn': 'ದೀಪಾವಳಿ ಯಾವಾಗ=29 ಅಕ್ಟೋ 2027', 'ml': 'ഓണം എപ്പോൾ=12 സെപ്റ്റം 2027', 'ur': 'دیوالی کب ہے=29 اکتوبر 2027'}
# 5: typed = the first place offered
PLACES = 'अंबाला=Ambala|लखनऊ=Lucknow|சென்னை=Chennai|హైదరాబాద్=Hyderabad|لکھنؤ=Lucknow|Banglore=Bengaluru'
rows = lambda s: [x.strip().rsplit('=', 1) for x in s.replace('\n', '').split('|') if '=' in x]

async def main():
    page = test_page(); errs = []
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get('BROWSER', 'chromium')).launch()
        async def opened(lang, w=390, h=860, view='saral', people=(ASHA,), day=(2026, 12, 25)):
            c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Kolkata'); await c.route('https://**/*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"results":[]}'))
            g = await c.new_page(); g.on('pageerror', lambda e: errs.append(f'{lang}: {str(e)[:200]}')); await g.clock.install(time=datetime.datetime(*day, 6, 0, tzinfo=datetime.timezone.utc))
            await g.goto(page); await g.evaluate("([p, l, v]) => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: p, curId: p.length ? p[0].id : null, ui: l, viewMode: v }))", [list(people), lang, view]); await g.reload(); await g.wait_for_timeout(500); return c, g
        find = """q => { const i = document.querySelector('#sideQ'); i.value = q; i.dispatchEvent(new Event('input', { bubbles: true })); return [...document.querySelectorAll('#side a')].filter(a => a.getClientRects().length).map(a => a.id === 'sideAsk' ? '?' : a.dataset.topic ? '#' + a.dataset.topic : a.dataset.go); }"""
        if '1' in PARTS:
            bad, n = [], 0
            for l, s in SEARCH.items():
                c, g = await opened(l); await g.locator('.bottombar button').nth(4).click(); await g.wait_for_timeout(250)
                for q, want in rows(s):
                    n += 1; r = await g.evaluate(find, q)
                    if want not in r or len(r) > 9: bad.append((l, q, want, r))
                r = await g.evaluate(find, 'qwertz'); none = await g.evaluate("() => !document.querySelector('#sideNone').hidden")
                if r or not none: bad.append((l, 'a word that means nothing', r, none))
                await c.close()
            check(n > 130 and not bad, f'1 the page search: {n} everyday words and sentences lead to their page {bad[:6]}')
        if '2' in PARTS:
            c, g = await opened('hn', 1280, 900); q = rows(ASK); r = await g.evaluate("qs => __t(`(${JSON.stringify(qs)}).map(q => (intent23(q) || {}).id || '')`)", [x[0] for x in q]); bad = [(a, w, z) for (a, w), z in zip(q, r) if w != z]
            check(len(q) > 110 and not bad, f'2 {len(q)} questions in the words people use, in nine languages, taken for what they ask {bad[:8]}')
            q = rows(MISSPELT); r = await g.evaluate("qs => __t(`(${JSON.stringify(qs)}).map(q => (intent23(q) || {}).id || '')`)", [x[0] for x in q]); bad = [(a, w, z) for (a, w), z in zip(q, r) if w != z]
            check(len(q) > 48 and not bad, f'2 {len(q)} questions with the spellings of a phone {bad[:8]}')
            q = rows(MISLEAD); r = await g.evaluate("qs => __t(`(${JSON.stringify(qs)}).map(q => (intent23(q) || {}).id || '')`)", [x[0] for x in q]); bad = [(a, w, z) for (a, w), z in zip(q, r) if w != z]
            check(len(q) > 170 and not bad, f'2 {len(q)} sentences in which one word could mislead {bad[:8]}')
            q = rows(EVERYDAY); r = await g.evaluate("qs => __t(`(${JSON.stringify(qs)}).map(q => (intent23(q) || {}).id || '')`)", [x[0] for x in q]); bad = [(a, w, z) for (a, w), z in zip(q, r) if w != z]
            check(len(q) >= 50 and not bad, f'2 {len(q)} questions of every day are understood {bad[:6]}')
            q = rows(OTHER); r = await g.evaluate("qs => __t(`(${JSON.stringify(qs)}).map(q => { const i = intent23(q); return i ? i.id + (i.oth ? '!' : '') : ''; })`)", [x[0] for x in q]); bad = [(a, w, z) for (a, w), z in zip(q, r) if w != z]
            check(len(q) > 108 and not bad, f'2 {len(q)} questions about oneself and about other people told apart {bad[:8]}')
            bad = []
            for l in ALL:
                z = await g.evaluate("""l => __t(`(() => { const X = ctx23('${l}'), o = []; for (const [id, own, ex] of [['self', 'meri rashi'], ['self', 'mera lagna'], ['self', 'sun sign'], ['yog', 'raj yog'], ['yog', 'gajkesari'], ['yog', 'dhan yog'], ['yog', 'yog'], ['upay', 'q'], ['dosh', 'q'], ['day', 'q'], ['day', 'q', { next: true }], ['kaalsarp', 'q'], ['pitra', 'q'], ['gandmool', 'q'], ['mind', 'q'], ['muhurta', 'q'], ['milan', 'q'], ['cal', 'q'], ['khagol', 'q'], ['naam', 'q'], ['lost', 'q'], ['children', 'q'], ['parents', 'q', { hl: true }], ['now', 'q', { soon: true }], ['now', 'q'], ['sum', 'q'], ['marriage', 'q', { up: true }], ['loan', 'q', { up: true }], ['exam', 'q', { up: true }], ['planet', 'q', { up: true, p: 'Rahu' }], ['planet', 'q', { p: 'Saturn' }], ['gati', 'q'], ['gati', 'q', { p: 'Jupiter' }], ['gati', 'q', { p: 'Moon' }], ['gati', 'q', { p: 'Rahu' }]]) {
                  const k = ans23(X, id, { own, ...(ex || {}) }); if (!k) { o.push([id, 'nothing']); continue; } const t = card23(X, k).replace(/<[^>]*>/g, ' '); if (/undefined|NaN|\\\\{[A-Za-z]\\\\}|null|\\\\[object/.test(t) || t.length < 60 || !k.h) o.push([id, own, t.slice(0, 160)]); } return o; })()`)""", l)
                if z: bad.append((l, z[:2]))
            check(not bad, f'2 every kind of answer is a full text in nine languages {bad[:3]}')
            # with other births: no answer has a hole, whatever the kundli
            r = await g.evaluate("""() => { let s = 3111; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, bad = [], E = __t; let n = 0; for (let i = 0; i < 40; i++) { const c = E('A').makeChart({ y: 1950 + Math.floor(rnd() * 70), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), hh: Math.floor(rnd() * 24), mm: Math.floor(rnd() * 60), ss: 0, tz: 5.5, lat: 8 + rnd() * 26, lon: 70 + rnd() * 24, nodeMode: 'mean', ayan: 'lahiri', rise: 'visible', name: 'x', gender: i % 2 ? 'male' : 'female' }), X = E('ctx23')('hn', c);
              for (const [id, own, ex] of [['self', 'rashi'], ['yog', 'raj yog'], ['yog', 'gajkesari'], ['yog', 'dhan yog'], ['yog', 'yog'], ['upay', 'q'], ['dosh', 'q'], ['day', 'q'], ['kaalsarp', 'q'], ['pitra', 'q'], ['gandmool', 'q'], ['mind', 'q'], ['now', 'q', { soon: true }], ['sum', 'q'], ['career', 'q', { up: true }], ['planet', 'q', { up: true, p: 'Mars' }]]) { n++; const k = E('ans23')(X, id, { own, ...(ex || {}) }), t = k ? E('card23')(X, k).replace(/<[^>]*>/g, ' ') : ''; if (/undefined|NaN|\\{[A-Za-z]\\}|null|\\[object/.test(t) || t.length < 60) bad.push([i, id, own, t.slice(0, 120)]); } } return [n, bad]; }""")
            check(r[0] == 640 and not r[1], f'2 40 other births: no answer with a hole {r[1][:3]}'); await c.close()
        if '3' in PARTS:
            bad, n = [], 0
            for l, s in DATES.items():
                c, g = await opened(l, 1280, 900)
                for q, want in rows(s):
                    n += 1; r = await g.evaluate("q => __t(`(() => { const q = ${JSON.stringify(q)}, i = intent23(q); if (!i) return 'not understood'; const k = ans23(ctx23(), i.id, { ...i, own: q }); return [].concat(k.q1)[0]; })()`)", q)
                    if want not in r: bad.append((l, q, want, r))
                await c.close()
            # on the day itself the answer is this day, not the one of the next year
            for q, day, want in (('holi kab hai', (2027, 3, 22), '22 Mar 2027'), ('diwali kab hai', (2027, 10, 29), '29 Oct 2027'), ('ekadashi kab hai', (2027, 1, 3), '3 Jan 2027'), ('lohri kab hai', (2027, 1, 14), '14 Jan 2027'), ('purnima kab hai', (2027, 1, 22), '22 Jan 2027')):
                c, g = await opened('hn', 1280, 900, day=day); n += 1; r = await g.evaluate("q => __t(`nextFest31(${JSON.stringify(q)}, chart.input)[0]`)", q); await c.close()
                if want not in str(r): bad.append(('on the day', q, want, r))
            check(n > 35 and not bad, f'3 festivals, fasts and eclipses: {n} questions answered with the published date {bad[:5]}')
        if '4' in PARTS:
            bad = []
            for l, q, w in (('hn', 'shaadi kab hogi', 390), ('hi', 'मेरी राशि क्या है', 390), ('ur', 'آج کا دن', 390), ('hn', 'raj yog hai kya', 1280)):
                c, g = await opened(l, w); await g.evaluate("__t('go')('s-dasha')"); await g.wait_for_timeout(150)
                for how in ('tap', 'enter'):
                    if w < 1000: await g.locator('.bottombar button').nth(4).click(); await g.wait_for_timeout(300)
                    await g.fill('#sideQ', q); await g.wait_for_timeout(80); row = await g.evaluate("() => { const a = document.querySelector('#sideAsk'); return [a.getClientRects().length, a.textContent]; }")
                    if how == 'tap': await g.click('#sideAsk')
                    else: await g.press('#sideQ', 'Enter')
                    await g.wait_for_timeout(500); z = await g.evaluate("() => ({ s: __t('screen'), open: __t('menuOpen'), typed: (document.querySelector('#iAsk') || {}).value, card: (document.querySelector('#qAns .s3c h3, #qAns .s3c h4, #qAns .s3c') || {}).textContent || '', len: document.querySelector('#qAns').textContent.length, over: document.documentElement.scrollWidth - innerWidth })")
                    if row[0] != 1 or q not in row[1] or z['s'] != 's-qa' or z['open'] or z['typed'] != q or q not in z['card'] or z['len'] < 120 or z['over'] > 0: bad.append((l, w, how, row, z))
                    await g.go_back(); await g.wait_for_timeout(250); s = await g.evaluate("__t('screen')")
                    if s != 's-dasha': bad.append((l, w, how, 'back leads to', s))
                await c.close()
            check(not bad, f'4 a question typed into the search opens its answer, by a tap and by the Enter key, and back returns {bad[:3]}')
            # the button under an answer opens the page it names
            c, g = await opened('hn'); bad = []
            for q, page_id in (('ekadashi kab hai', 's-cal'), ('griha pravesh muhurat', 's-muhurta'), ('upay batao', 's-upay'), ('kaun kaun se dosh hain', 's-dosh'), ('aaj ka din kaisa hai', 's-today'), ('meri rashi kya hai', 's-avak'), ('raj yog hai kya', 's-av'), ('grahan kab hai', 's-khagol')):
                await g.evaluate("__t('go')('s-qa')"); await g.wait_for_timeout(120); await g.fill('#iAsk', q); await g.click('#bQa23'); await g.wait_for_timeout(200); await g.locator('#qAns [data-go]').first.click(); await g.wait_for_timeout(200); s = await g.evaluate("__t('screen')")
                if s != page_id: bad.append((q, page_id, s))
            check(not bad, f'4 the button under an answer opens the page of the matter {bad}'); await c.close()
            # a question about somebody else: whose chart is open and the way to the other one; the open chart answers only when it is told to
            TWO = (ASHA, {**ASHA, 'id': 'p2', 'name': 'Ravi Sample', 'gender': 'male', 'date': '1961-02-11'}); bad = []
            for l, q in (('hn', 'beti ki shaadi kab hogi'), ('en', "my son's career"), ('ur', 'بیٹی کی شادی کب ہوگی'), ('ta', 'மகள் திருமணம் எப்போது')):
                c, g = await opened(l, people=TWO); await g.evaluate("__t('go')('s-qa')"); await g.fill('#iAsk', q); await g.click('#bQa23'); await g.wait_for_timeout(200)
                box = await g.evaluate("() => { const o = document.querySelector('#qAns'); return { t: o.textContent, n: o.querySelectorAll('button').length, date: /20\\d\\d/.test(o.textContent), on: document.querySelectorAll('#qList [aria-pressed=true]').length, over: document.documentElement.scrollWidth - innerWidth }; }")
                await g.click('#bOth31'); await g.wait_for_timeout(200); own = await g.evaluate("() => document.querySelector('#qAns .s3c').textContent")
                await g.click('#bQa23'); await g.wait_for_timeout(150); await g.click('#qAns [data-to=profList]'); await g.wait_for_timeout(200); s1 = await g.evaluate("() => [__t('screen'), document.querySelectorAll('#profList li').length]")
                if ASHA['name'] not in box['t'] or box['n'] != 3 or box['date'] or box['on'] or box['over'] > 0 or q not in own or '20' not in own or s1 != ['s-new', 2]: bad.append((l, box, own[:80], s1))
                await c.close()
            check(not bad, f'4 a question about another person: that person\'s own chart is asked for first {bad[:2]}')
            c, g = await opened('hn'); bad = []
            for q, foc in (('shaadi ke liye upay', 'marriage'), ('karz mukti upay', 'wealth'), ('naukri ke liye mantra', 'career')):
                await g.evaluate("__t('go')('s-qa')"); await g.fill('#iAsk', q); await g.click('#bQa23'); await g.wait_for_timeout(150); t0 = await g.evaluate("() => document.querySelector('#qAns .s3c').textContent"); await g.click('#qAns [data-upf]'); await g.wait_for_timeout(250); z = await g.evaluate("() => [__t('screen'), document.querySelector('#upF23').value]")
                if 'Mantra' not in t0 or z != ['s-upay', foc]: bad.append((q, t0[:80], z))
            check(not bad, f'4 a remedy asked for one subject: the remedy, and the page opens with that subject {bad}'); await c.close()
            # without a kundli: no personal answer from the chart of the moment, but the way to one; a festival has its date all the same
            c, g = await opened('hn', people=()); await g.evaluate("__t('go')('s-qa')"); await g.fill('#iAsk', 'meri shaadi kab hogi'); await g.click('#bQa23'); await g.wait_for_timeout(200)
            r = await g.evaluate("() => { const o = document.querySelector('#qAns'); return [!!o.querySelector('[data-new]'), !!o.querySelector('[data-go=s-prashna]'), !!o.querySelector('.s3c'), /20\\d\\d/.test(o.textContent)]; }")
            await g.fill('#iAsk', 'diwali kab hai'); await g.click('#bQa23'); await g.wait_for_timeout(200); d = await g.evaluate("() => document.querySelector('#qAns').textContent"); await g.fill('#iAsk', 'meri shaadi kab hogi'); await g.click('#bQa23'); await g.wait_for_timeout(150); await g.locator('#qAns [data-new]').click(); await g.wait_for_timeout(200); s = await g.evaluate("__t('screen')")
            check(r == [True, True, False, False] and '29 Oct 2027' in d and s == 's-new', f'4 without a kundli: the way to an answer, not an answer {r} {d[:80]} {s}'); await c.close()
        if '5' in PARTS:
            bad = []
            for q, want in rows(PLACES):
                c, g = await opened('hn', people=()); await g.evaluate("__t('go')('s-new')"); await g.fill('#iName', 'Ravi Sample'); await g.fill('#iDate', '1995-07-14'); await g.fill('#iTime', '06:35'); await g.click('#iPlace'); await g.fill('#iPlace', q); await g.wait_for_timeout(200)
                o = g.locator('.acl li[role=option]').first; name = (await o.inner_text()).split('\n')[0] if await o.count() else ''
                if name != want: bad.append((q, want, name)); await c.close(); continue
                await o.click(); ll = await g.evaluate("() => [document.querySelector('#iPlace').value, +document.querySelector('#iLat').value, +document.querySelector('#iLon').value]")
                await g.evaluate("() => document.querySelector('#s-new form button[type=submit], #s-new form button.btn:not([type=button])').click()"); await g.wait_for_timeout(700)
                z = await g.evaluate("() => { const p = JSON.parse(localStorage.getItem('kundli-maker-v1') || '{}').profiles || []; return [p.length, (p[0] || {}).place, (p[0] || {}).zone, __t('chart').input.lat]; }")
                if z[0] != 1 or want not in str(z[1]) or z[2] != 'Asia/Kolkata' or abs(z[3] - ll[1]) > 1e-6 or not 8 < ll[1] < 35: bad.append((q, ll, z))
                await c.close()
            check(not bad, f'5 the place of birth typed in its own letters or with another spelling {bad[:3]}')
        await b.close()
    check(not errs, f'no page errors {errs[:3]}')
    print(f'\n{len(passes)} ok, {len(fails)} failed'); [print('FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
asyncio.run(main())
