"""The words on the map: frequent nouns plus hand-picked groups, minus what doesn't belong."""
import json,os
DATA=os.environ.get("DATA","data"); HERE=os.path.dirname(os.path.abspath(__file__))
EXTRA={"en":"""cookie hot cold warm cool big small large tiny old young new good bad happy sad angry tired hungry thirsty rich poor fast slow easy difficult long short tall beautiful ugly clean dirty wet dry loud quiet strong weak cheap expensive healthy sick red blue green yellow white black brown pink purple gray sweet sour salty bitter delicious dangerous safe dark bright heavy empty full wrong true false smart stupid brave lonely
eat drink sleep run walk swim fly drive ride read write sing dance cook bake buy sell pay love hate laugh cry speak listen hear watch teach learn study win lose die live help play sit stand jump climb wash cut open close
monday tuesday wednesday thursday friday saturday sunday january february april june july august september october november december
paris london berlin rome tokyo boston vienna madrid moscow france germany italy spain japan china canada australia
dog cat horse cow pig sheep goat chicken duck goose rabbit mouse rat hamster lion tiger bear wolf fox elephant giraffe monkey snake frog turtle bee ant butterfly eagle owl parrot shark whale dolphin squirrel deer kitten puppy donkey penguin
strawberry raspberry blueberry cherry apple pear banana orange lemon grape pineapple mango peach apricot plum melon watermelon tomato potato onion carrot cucumber garlic cabbage bread butter cheese egg ham sausage soup rice noodle pasta pizza salad cake cookie chocolate sugar salt pepper honey jam
coffee tea milk juice water beer wine whiskey vodka champagne tequila rum lemonade
piano guitar violin flute trumpet drum cello harp clarinet saxophone
car bus train plane bicycle bike motorcycle truck taxi ship boat helicopter tractor tram subway
shirt coat hat dress skirt tie sweater jacket shoe sock glove scarf belt pants boots
doctor nurse teacher lawyer dentist engineer farmer policeman pilot cook waiter soldier baker carpenter plumber surgeon mechanic
mother father brother sister son daughter uncle aunt cousin grandmother grandfather wife husband niece nephew
rain snow wind storm fog thunder lightning ice
king queen prince princess emperor knight
football soccer tennis golf basketball baseball chess volleyball hockey
hammer nail saw screwdriver axe shovel scissors knife fork spoon plate cup bowl pan
table chair bed sofa couch lamp shelf desk carpet mirror
nose mouth ear eye arm leg foot hand finger knee shoulder tooth hair
physics chemistry biology math history geography
gold silver iron copper wood glass paper plastic""".split(),
"de":"""heiß kalt warm kühl groß klein winzig alt jung neu gut schlecht glücklich traurig wütend müde hungrig durstig reich schnell langsam leicht schwierig lang kurz schön hässlich sauber schmutzig nass trocken laut leise stark schwach billig teuer gesund krank rot blau grün gelb weiß schwarz braun rosa grau süß sauer salzig bitter lecker gefährlich sicher dunkel hell schwer leer voll falsch wahr klug dumm mutig einsam
trinken schlafen laufen schwimmen fliegen fahren lesen singen tanzen kochen backen kaufen verkaufen bezahlen lieben hassen lachen weinen sprechen hören sehen lernen gewinnen verlieren sterben helfen spielen sitzen stehen springen klettern waschen schneiden öffnen schließen""".split()}
NOUN_DE="""Cookie Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag Januar Februar März April Juni Juli August September Oktober November Dezember
Paris London Berlin Rom Tokio Boston Wien Madrid Moskau Hamburg München Frankreich Deutschland Italien Spanien Japan China Kanada Australien
Hund Katze Pferd Kuh Schwein Schaf Ziege Huhn Ente Gans Kaninchen Hase Maus Ratte Hamster Löwe Tiger Bär Wolf Fuchs Elefant Giraffe Affe Schlange Frosch Schildkröte Biene Ameise Schmetterling Adler Eule Papagei Hai Wal Delfin Eichhörnchen Reh Kater Esel Pinguin
Erdbeere Kirsche Apfel Birne Banane Orange Zitrone Traube Ananas Pfirsich Pflaume Melone Wassermelone Tomate Kartoffel Zwiebel Karotte Gurke Knoblauch Kohl Brot Brötchen Butter Käse Ei Schinken Wurst Suppe Reis Nudeln Pizza Salat Kuchen Keks Schokolade Zucker Salz Pfeffer Honig Marmelade
Kaffee Tee Milch Saft Wasser Bier Wein Rotwein Whisky Wodka Champagner Limonade Mineralwasser Orangensaft
Klavier Gitarre Geige Flöte Trompete Trommel Cello Harfe Schlagzeug
Auto Wagen Bus Zug Flugzeug Fahrrad Motorrad Lastwagen Taxi Schiff Boot Hubschrauber Traktor Straßenbahn
Hemd Mantel Hut Kleid Rock Krawatte Pullover Jacke Hose Schuhe Socken Handschuhe Schal Gürtel Mütze Stiefel
Arzt Ärztin Krankenschwester Lehrer Lehrerin Anwalt Zahnarzt Ingenieur Bauer Polizist Pilot Koch Kellner Soldat Bäcker Mechaniker Apotheker
Mutter Vater Bruder Schwester Sohn Tochter Onkel Tante Cousin Cousine Großmutter Großvater Oma Opa Ehefrau Ehemann Nichte Neffe
Regen Schnee Wind Sturm Nebel Donner Blitz Eis Gewitter Hagel
König Königin Prinz Prinzessin Kaiser Ritter
Fußball Tennis Golf Basketball Schach Volleyball
Hammer Nagel Säge Schraubenzieher Axt Schaufel Schere Messer Gabel Löffel Teller Tasse Schüssel Pfanne
Tisch Stuhl Bett Sofa Sessel Lampe Regal Schreibtisch Teppich Spiegel
Nase Mund Ohr Auge Arm Bein Fuß Hand Finger Knie Schulter Zahn Haare
Physik Chemie Biologie Mathematik Geschichte Erdkunde
Gold Silber Eisen Kupfer Holz Glas Papier Plastik""".split()
DROP={"en":"""kalman gunter igor ivy shit ass sex suicide porn dung mosque hijab religion faith faithful mass reply none lack thou hell center colour mum neighbour behaviour favor cop guy bunch pop wrong arrest yen reality fool idiot lot thing stuff bit kind sort sake ease subject percent copy matter sense use chance way end point part side none sight majority existence pride devil terms term minute virus coronavirus pandemic medication victim slave abuse rape gun bomb cancer poison grave funeral corpse funeral abortion liar""",
"de":"""gib hör wißt könntest schau blöd weise sieh frag halt letztemal iss schneit hilf zieh besseres entschuldige zeig schreib hol öffne glaub guck beeil wurdest dummes schalte wirf schlimmes lauf danke leid äpfel gläser wölfe bären götter hühner witze herzens zurzeit last fahr klappe achte setz okay mail scheiße arsch selbstmord sex leiche islam moschee papst religion bibel markku ziri marie jack laura last recht art gang kerl alter handschuhe wut? schande mist närrin narr dummkopf idiot erwachsene bescheid leg stich glied amerikaner japaner kanadier kanadierin engländer italiener ausländer letzter ende teil weile sache ding menge fall lage hinsicht erwägung zeitlang art lust ahnung lkw gas reifen bezug mars bisschen verfügung facebook union bord kapitel rest unrecht französischlehrer stock schulter? rad weg million prozent dutzend drittel viertel hälfte kilo jude virus gift bombe vegetarier jugendliche fremder tatarisch euro dollar yen fett füller ii glas? haufen virus krebs mord mörder pistole gewehr leiche"""}
def words(lang):
    V={l.split("\t")[0]:int(l.split("\t")[1]) for l in open(f"{DATA}/vocab_{lang}.txt",encoding="utf8")}
    drop=set(DROP[lang].split()); mn={"en":25,"de":20}[lang]
    nouns=json.load(open(f"{HERE}/cand_{lang}.json",encoding="utf8"))["NOUN"][:{"en":900,"de":1000}[lang]]
    if lang=="en":
        PN=set("monday tuesday wednesday thursday friday saturday sunday january february april june july august september october november december paris london berlin rome tokyo boston vienna madrid moscow france germany italy spain japan china canada australia".split())
        show={w:(w.capitalize() if w in PN else w) for w in EXTRA["en"]+nouns}
    else:
        show={w:w for w in EXTRA["de"]}
        for w in NOUN_DE: show.setdefault(w.lower(),w)
        for w in nouns: show.setdefault(w,w.capitalize())
    keep=set(EXTRA[lang])|({w.lower() for w in NOUN_DE} if lang=="de" else set())
    miss=[w for w in show if V.get(w,0)<mn and w in keep]
    out={w:s for w,s in show.items() if V.get(w,0)>=mn and (w not in drop)}
    return out,V,miss
if __name__=="__main__":
    for l in("en","de"):
        o,V,m=words(l); print(l,len(o),"missing:",m)
