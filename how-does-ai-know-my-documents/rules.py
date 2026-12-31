"""The made-up house rules, in both languages. They were fixed before the questions were written."""
RULES = {
    "de": [
        ("Ruhezeiten", "Von 13 bis 15 Uhr und von 22 bis 6 Uhr ist im Haus Ruhe zu halten, an Sonn- und Feiertagen den ganzen Tag."),
        ("Lärmende Arbeiten", "Arbeiten mit Hammer und Maschinen sind montags bis samstags von 9 bis 12 Uhr erlaubt."),
        ("Treppenhaus", "Das Treppenhaus wird wöchentlich im Wechsel gereinigt. Der Plan hängt im Erdgeschoss."),
        ("Fahrräder", "Fahrräder gehören in den Keller. Im Hausflur dürfen sie nicht stehen, denn er ist Fluchtweg."),
        ("Tiere", "Hunde und Katzen dürfen nur mit schriftlicher Zustimmung der Vermieterin gehalten werden. Kleintiere sind erlaubt."),
        ("Balkone", "Grillen mit Holzkohle ist auf Balkonen verboten. Ein Elektrogrill ist erlaubt."),
        ("Waschküche", "Die Waschmaschinen stehen allen zur Verfügung, werktags von 7 bis 20 Uhr."),
        ("Abfall", "Abfälle sind zu trennen. Sperrmüll wird nur nach Anmeldung bei der Stadt abgeholt."),
        ("Haustür", "Die Haustür ist von 22 bis 6 Uhr geschlossen zu halten."),
        ("Frost", "Bei Frost sind die Fenster im Keller und auf dem Dachboden zu schließen."),
        ("Schlüssel", "Geht ein Schlüssel verloren, ist die Vermieterin sofort zu benachrichtigen. Der Austausch des Schlosses kostet 180 Euro."),
        ("Garten", "Im Garten dürfen Kinder bis 20 Uhr spielen. Wer etwas pflanzen möchte, fragt vorher nach."),
    ],
    "en": [
        ("Quiet hours", "The building must be quiet from 1 to 3 pm and from 10 pm to 6 am, and all day on Sundays and public holidays."),
        ("Noisy work", "Work with hammers and machines is allowed from 9 am to noon, Monday to Saturday."),
        ("Stairwell", "Tenants take weekly turns cleaning the stairwell. The schedule hangs on the ground floor."),
        ("Bicycles", "Bicycles belong in the basement. They may not stand in the hallway, because it is an escape route."),
        ("Animals", "Dogs and cats may be kept only with the landlady's written consent. Small pets are allowed."),
        ("Balconies", "Charcoal grills are forbidden on balconies. Electric grills are allowed."),
        ("Laundry room", "The washing machines are open to everyone on working days from 7 am to 8 pm."),
        ("Waste", "Waste must be sorted. Bulky items are collected only after registering with the city."),
        ("Front door", "The front door must be kept closed from 10 pm to 6 am."),
        ("Frost", "In frosty weather, the windows in the basement and the attic must be closed."),
        ("Keys", "If a key is lost, the landlady must be told at once. Replacing the lock costs 180 euros."),
        ("Garden", "Children may play in the garden until 8 pm. Anyone who wants to plant something asks first."),
    ],
}
passages = lambda lang: [f"§ {i} {title}: {text}" for i, (title, text) in enumerate(RULES[lang], 1)]
