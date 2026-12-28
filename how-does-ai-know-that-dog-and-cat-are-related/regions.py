"""Names for the regions of the map. The words of a group only say where its name goes; they have no part in the layout."""
import numpy as np
GROUPS = {"en": {"body": "knee neck leg shoulder hand finger ear nose eye throat mouth", "clothes": "sweater shirt jacket coat skirt pants boots hat tie", "animals": "dog cat lion elephant giraffe rabbit fox owl penguin goose", "food": "rice meat chicken carrot onion soup potato pasta pizza",
  "fruit": "apple banana peach pear cherry mango pineapple strawberry", "drinks": "beer wine vodka whiskey rum tequila champagne", "music": "piano violin guitar trumpet cello harp drum flute", "sports": "football basketball baseball hockey tennis soccer", "family": "uncle aunt cousin nephew niece grandmother brother sister",
  "months": "January April July August October December", "weekdays": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday", "school": "physics chemistry math university student teacher biology", "weather": "wind snow storm rain thunder cold fog", "cities": "London Paris Berlin Rome Madrid Vienna Tokyo",
  "-jobs": "nurse surgeon lawyer engineer carpenter plumber doctor mechanic", "-colours": "red blue green yellow black white brown pink purple", "-countries": "France Germany Italy Spain Japan China Canada", "-feelings": "happiness joy passion anger pity fear", "-tools": "hammer nail axe scissors knife screwdriver", "-water": "lake river sea ocean coast beach", "-furniture": "table chair desk couch sofa bench", "-crime": "thief police prison jail crime murder"},
 "de": {"Sprachen": "Französisch Japanisch Spanisch Englisch Italienisch Arabisch", "Tiere": "Hund Katze Löwe Bär Hase Affe Giraffe Ente Pferd", "Musik": "Klavier Geige Gitarre Flöte Trompete Harfe", "Sport": "Tennis Golf Basketball Fußball Volleyball", "Kleidung": "Hose Jacke Krawatte Hemd Kleid Mantel", "Farben": "grau blau schwarz braun rot grün gelb",
  "Essen": "Suppe Kartoffel Fleisch Nudeln Reis Gemüse Salat", "Obst": "Apfel Birne Banane Pfirsich Ananas Orange", "Getränke": "Wodka Whisky Champagner Rotwein Bier Wein Limonade", "Monate": "Dezember Januar Juli August September Oktober", "Familie": "Vater Mutter Bruder Schwester Tante Onkel Cousin", "Länder": "China Japan Italien Deutschland Spanien Frankreich",
  "Medizin": "Medizin Fieber Arzt Krankenhaus Krankenschwester Apotheker", "Wetter": "kalt warm Wetter Temperatur Winter Klima", "Körper": "Ohr Bein Schulter Arm Hand Finger Nase", "-Wochentage": "Montag Dienstag Mittwoch Donnerstag Freitag Samstag", "-Städte": "London Paris Berlin Hamburg Wien Madrid", "-Gefühle": "glücklich traurig hungrig wütend müde einsam",
  "-Metalle": "Gold Silber Kupfer Eisen Stahl", "-Werkzeug": "Hammer Säge Axt Schraubenzieher Messer", "-Verkehr": "Zug Bus Taxi Bahnhof Flughafen Straßenbahn", "-Meer": "Meer See Schiff Boot Hafen Küste", "-Künstler": "Dichter Musiker Künstler Schriftsteller Autor"}}
# The map is 330 by 412 pixels on a phone and 750 by 562 on a computer, for 1,060 units each way. A leading "-" keeps a name off phones.
PHONE, DESK = (1060 / 330, 1060 / 412), (1060 / 750, 1060 / 562)
def place(lang, words, X, Y):
    ix = {w: i for i, w in enumerate(words)}; taken = []; out = []
    for name, group in GROUPS[lang].items():
        wide = name[0] == "-"; name = name.lstrip("-"); g = [ix[w] for w in group.split() if w in ix]; c = np.median([X[g], Y[g]], axis=1)
        core = [i for i in g if np.hypot(X[i] - c[0], Y[i] - c[1]) < 80] or g; best = None
        for up in range(-9, 10):
            for right in range(-8, 9):
                x, y = c[0] + right * 14, c[1] + up * 14; cost = 0
                for (sx, sy) in ([DESK] if wide else [PHONE, DESK]):
                    w, h = (len(name) * 7.4 + 4) * sx / 2, 9 * sy
                    if x - w < -25 or x + w > 1025 or y - h < -25 or y + h > 1025: cost += 99
                    cost += 3 * int(((np.abs(X - x) < w) & (np.abs(Y - y) < h)).sum())
                    cost += sum(99 for a, b, m, aw in taken if abs(a - x) < w + (m * 7.4 + 4) * sx / 2 + 4 and abs(b - y) < 2 * h and (sx == DESK[0] or not aw))
                cost += np.hypot((x - np.mean(X[core])) / 20, (y - np.mean(Y[core])) / 20)
                if best is None or cost < best[0]: best = (cost, x, y)
        taken.append((best[1], best[2], len(name), wide)); out.append({"name": name, "x": round(best[1]), "y": round(best[2]), **({"wide": True} if wide else {})})
    return out
