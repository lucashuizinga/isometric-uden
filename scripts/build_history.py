"""Uden van toen: a guided tour along the town's history, as an overlay for the viewer.

Texts are written for this map from the BHIC (Uden in jaartallen), nl.wikipedia, ReliWiki, the Rijksmonumentenregister
and the other sources named per stop. Photos are Wikimedia Commons files with an open licence (Rijksdienst voor het
Cultureel Erfgoed, CC BY-SA 4.0, and others); they are downloaded once and published with the site, with credits.

Output: data/build/history.json and data/build/history/*.jpg
"""

import hashlib
import json
import re
import subprocess
import time
import urllib.parse
import urllib.request

from config import BUILD, CX, CY
from geo import wgs_to_rd

# Fourteen stops, oldest first, from the castle at the Vorstenburg to MuzeRijk; route_order turns them into a walk.
STOPS = [
    dict(
        year="ca. 1200",
        title="Kasteel en klooster aan de Vorstenburg",
        latlon=(51.65576, 5.60721),
        text="Rond 1200 stond aan de Vorstenburg het kasteel van de heren van Uden. In 1652 bouwden de Kruisheren er een klooster, dat in 1713 overging naar de Birgittinessen uit Koudewater. Napoleon liet het klooster in 1812 in beslag nemen, maar de zusters keerden terug en wonen hier nog altijd. Sinds 1974 zit in een vleugel het museum dat nu Museum Krona heet.",
        photos=[
            ("Vorstenburgh.jpg", "Abdij Maria Refugie in 2010, Kasteelbeer, CC BY-SA 3.0 NL"),
            ("Birgittenessenklooster - Uden - 20210878 - RCE.jpg", "Het Birgittinessenklooster in 1956, Flip Delemarre (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
        ],
        source=("BHIC, Uden in jaartallen", "https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen"),
        more="https://abdijuden.nl/",
    ),
    dict(
        year="1638",
        title="De buurtschap Bitswijk",
        latlon=(51.66912, 5.60899),
        text="Ten noorden van het dorp lag de buurtschap Bitswijk, een lint van boerderijen langs een weg die al vóór 1832 bestond. In 1638 vonden de Kruisheren, na hun verbanning uit 's-Hertogenbosch, hier onderdak in een boerderij. In 1890 bouwde de firma J.N. van de Putten op de Bitswijk een graan- en oliemolen. Tot ongeveer 1950 bleef het hier groen en landelijk.",
        photos=[
            ("Kadasterkaart 1811 Uden Section B-5 de Hengstheuvel.jpg", "Kadasterkaart van 1811 met de Bitswijk, Nationaal Archief, publiek domein"),
            ("Voorgevel nr. L 404 - Bitswijk - 20488567 - RCE.jpg", "Een boerderij aan de Bitswijk in 1947, G.J.A. Bouma (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
        ],
        source=("Gemeente Uden, Cultuurhistorie Bitswijk (bestemmingsplan Kop van Bitswijk 2013)", "https://ruimtelijkeplannen.nl/documents/NL.IMRO.0856.BPKopvBitswijk2013-VA01/tb_NL.IMRO.0856.BPKopvBitswijk2013-VA01_4.pdf"),
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
    ),
    dict(
        year="1711",
        title="Onze Lieve Vrouw ter Linde",
        latlon=(51.66141, 5.60959),
        text="Na 1667 kwamen pelgrims naar Uden voor Onze Lieve Vrouw ter Linde, na verhalen over wonderlijke genezingen; in 1696 trokken er vier grote processies naar het dorp. In 1711 kwam een nieuwe Mariakapel op de plek van de omgewaaide Marialinde, en de Kruisheren bouwden er hun klooster naast. De kapel die er nu staat is van Caspar Franssen en dateert uit 1904 en 1905.",
        photos=[
            ("Kapel vanuit het zuid-westen - Uden - 20210837 - RCE.jpg", "De oude kruisherenkapel in maart 1904, kort voor de afbraak, maker onbekend (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
            ("T.T Kapel Kruisheren Uden.JPG", "De Kruisherenkapel in 2012, MHB Verkuijlen, CC BY-SA 3.0 NL"),
        ],
        source=("BHIC, Uden in jaartallen", "https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen"),
        more="https://nl.wikipedia.org/wiki/Kruisherenkapel",
    ),
    dict(
        year="1811",
        title="De standerdmolen",
        latlon=(51.66123, 5.60282),
        text="In 1811 kreeg Uden deze standerdmolen, toen nog tussen de huidige Helenastraat en Hooihofstraat. Rond 1917 tot 1919 is hij verplaatst naar het open veld bij de Aalstweg, waar hij meer wind vangt. Vanaf 1922 was hij van de molenaarsfamilie Jetten, en zo kwam hij aan zijn naam.",
        photos=[
            ("Standaardmolen - Uden - 20210896 - RCE.jpg", "De Molen van Jetten in oktober 1961, W.A. Korpershoek (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
            ("Molen, reproductie van oude foto - Uden - 20210914 - RCE.jpg", "Oude foto van de molen, reproductie door Joop de Koning (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
        ],
        source=("Wikipedia, Molen van Jetten", "https://nl.wikipedia.org/wiki/Molen_van_Jetten"),
        more="https://www.molenvanjetten.nl/",
    ),
    dict(
        year="1868",
        title="Het Prilleke op de Biggenmarkt",
        latlon=(51.65685, 5.61640),
        text="De Markt heette vroeger de Biggenmarkt: een grasveld met boerderijen eromheen, waar de weekmarkt tot bloei kwam. Vanaf 1868 stond hier het Prilleke, een linde die in kelkvorm was gesnoeid. Op 20 mei 2006 brak de boom af in een voorjaarsstorm, en nog dezelfde nacht zaagden mensen er stukken af als aandenken.",
        photos=[
            ("Markt met Raadhuis - Uden - 20286163 - RCE.jpg", "De Markt met het oude raadhuis in 1993, Paul van Galen (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
        ],
        source=("Boomzorg, Herrijzenis van het Prilleke in Uden (Henry Kuppen)", "https://www.boomzorg.nl/upload/artikelen/bz213prilleke.pdf"),
        more="https://nl.wikipedia.org/wiki/Uden_(plaats)",
    ),
    dict(
        year="1873",
        title="Het Duits Lijntje",
        latlon=(51.6547, 5.6207),
        text="Op 15 juli 1873 werd de spoorlijn van Boxtel naar Wesel geopend, en Uden kreeg een station aan de Stationsstraat. Over dit Duits Lijntje reden ook vorsten: in 1899 passeerden de Duitse keizer en keizerin per trein. Het personenvervoer stopte in 1950 en het stationsgebouw is in 1982 gesloopt.",
        photos=[
            ("Station uden.jpg", "Station Uden rond 1900, maker onbekend, via Guadalajara, CC BY-SA 3.0"),
            ("Overweguden01.jpg", "Een overgebleven overweg van het Duits Lijntje, Pim van Tend, CC BY 3.0"),
        ],
        source=("BHIC, Uden in jaartallen", "https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen"),
        more="https://nl.wikipedia.org/wiki/Station_Uden",
    ),
    dict(
        year="1886",
        title="De kerk brandt af",
        latlon=(51.65934, 5.61171),
        text="Op zondagmiddag 4 april 1886 brandde de oude Sint-Petruskerk af, die er sinds ongeveer 1300 stond, een stuk noordelijker dan de kerk van nu. In de fundamenten van de ruïne vond men een steen met de runentekst WOT. Pastoor Spierings liet aan de Kerkstraat een nieuwe kerk bouwen naar ontwerp van Carl Weber, die bisschop Godschalk op 13 en 14 april 1890 wijdde.",
        photos=[
            ("Udenstpetrus1886.jpg", "De ruïne van de oude Sint-Petruskerk na de brand van 1886, maker onbekend, publiek domein"),
            ("Interieur - Uden - 20210829 - RCE.jpg", "Interieur van de Sint-Petruskerk in 1972, Gerard Dukker (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
        ],
        source=("BHIC, Uden in jaartallen", "https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen"),
        more="https://nl.wikipedia.org/wiki/Sint-Petrus%27_Stoel_van_Antiochi%C3%ABkerk_(Uden)",
    ),
    dict(
        year="1925",
        title="Volleybal in het missiehuis",
        latlon=(51.65143, 5.63294),
        text="Aan de Volkelseweg hadden de zusters Ursulinen sinds 1845 een pensionaat voor meisjes; in 1911 werd het missiehuis Sint-Willibrord van de paters van Steyl. Pater Simon Buis bracht in 1925 het volleybal mee uit Amerika, en in dit missiehuis werd het spel voor het eerst in Nederland gespeeld. In augustus 1944 bliezen de Duitsers het gebouw op; nu ligt hier het gemeentelijk sportpark.",
        photos=[
            ("Kapel Ursulinenklooster Uden, BM-Z117-174002 (J David).jpg", "De kapel van pensionaat Nazareth in 1896, Jules David (Erfgoedcentrum Nederlands Kloosterleven), publiek domein"),
            ("Pensionaat Ursulinenklooster Uden (J David).jpg", "Leerlingen van pensionaat Nazareth rond 1896, Jules David, publiek domein"),
        ],
        source=("Wikipedia, Missiehuis (Uden)", "https://nl.wikipedia.org/wiki/Missiehuis_(Uden)"),
        more="https://nl.wikipedia.org/wiki/Simon_Buis",
    ),
    dict(
        year="1938",
        title="Een raadhuis aan de Markt",
        latlon=(51.65685, 5.61680),
        text="Aan de Markt verrees in 1937 en 1938 een nieuw raadhuis naar ontwerp van Cor Roffelsen. Het bleef het bestuurscentrum tot 1980; op 29 januari 1981 opende ernaast het nieuwe gemeentehuis. De oude raadzaal is nu de trouwzaal van Uden.",
        photos=[
            ("Oude Raadhuis Uden.jpg", "Het oude raadhuis in 2008, Jurgen Pigmans, CC BY-SA 3.0 NL"),
            ("NL-Uden-Raadhuis 1937.jpg", "Het raadhuis uit 1937 in de avondzon, 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
        ],
        source=("Rijksmonumentenregister, monument 512980", "https://monumentenregister.cultureelerfgoed.nl/monumenten/512980"),
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
    ),
    dict(
        year="1943",
        title="Weggevoerd uit de Sint-Janstraat",
        latlon=(51.65765, 5.61027),
        text="In de Sint-Janstraat woonde de joodse familie Van Zwanenbergh. In 1943 werden David, Judith en Antoinetta van Zwanenbergh opgepakt, via Westerbork naar Sobibor gebracht en daar vermoord. Drie struikelstenen in de stoep noemen hun namen; aan de Veghelsedijk 34 ligt een steen voor Helena Seijffers, die hetzelfde lot trof.",
        photos=[
            ("Stolperstein für David van Zwanenbergh (Uden).jpg", "Struikelsteen voor David van Zwanenbergh in 2023, Francisco Peralta Torrejón, CC BY-SA 4.0"),
        ],
        source=("Werkgroep Struikelstenen Uden", "https://www.struikelstenen-uden.nl/"),
        more="https://nl.wikipedia.org/wiki/Lijst_van_Stolpersteine_in_Maashorst",
    ),
    dict(
        year="1944",
        title="Bevrijding en de erebegraafplaats",
        latlon=(51.66380, 5.61190),
        text="Op 19 september 1944 trok het Britse leger Uden binnen. Tijdens Operatie Market Garden reden dagelijks duizenden legervoertuigen door Uden over de Corridor, en op 22 september raakte de voorhoede van een Amerikaans parachutistenbataljon in Uden ingesloten toen Duitse troepen de weg afsneden. Op Uden War Cemetery liggen 703 oorlogsslachtoffers, op de plek waar tot 1886 de oude Sint-Petruskerk stond.",
        photos=[
            ("NL-Uden-Uden War Cemetery (5).jpg", "Uden War Cemetery in 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
            ("NL-Uden-Uden War Cemetery.jpg", "Uden War Cemetery in 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
        ],
        source=("BHIC, Uden in jaartallen", "https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen"),
        more="https://www.europeremembers.com/pois/551/surrounded-in-uden",
    ),
    dict(
        year="1964",
        title="Een wijk vol instrumenten",
        latlon=(51.67081, 5.61847),
        text="Op 3 november 1964 ging de Rondweg-Noord open, en ten oosten van de oude buurtschap Bitswijk verrees in een paar jaar een nieuwe wijk. De meeste straten kregen de naam van een muziekinstrument, van Klarinetstraat tot Xylofoonstraat. Volgens de BAG is het grootste deel van de huizen tussen 1964 en 1970 gebouwd, en in 1965 kreeg de wijk een eigen parochie, de Heilige Geest.",
        photos=[
            ("NIMH - 2011 - 0505 - Aerial photograph of Uden, The Netherlands - 1920 - 1940.jpg", "Luchtfoto van Uden tussen 1920 en 1940, maker onbekend (NIMH), CC BY-SA 4.0"),
        ],
        source=("BHIC, Uden in jaartallen", "https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen"),
        more="https://www.ruimtelijkeplannen.nl/documents/NL.IMRO.1991.BPwoongebieden-VA02/b_NL.IMRO.1991.BPwoongebieden-VA02_tb1.pdf",
    ),
    dict(
        year="1965",
        title="Knoerissenrijk",
        latlon=(51.65901, 5.61634),
        text="In 1965 werd carnavalsstichting De Knoerissen opgericht, en sindsdien heet Uden met carnaval Knoerissenrijk. De naam verwijst naar de biggen- en varkensmarkt van vroeger: de inwoners heten dan Knoerissen en Mienekes, geregeerd door prinsen uit het geslacht Porcellus. Daarvoor stonden Udenaren bekend als Keienschijters, naar de oerstenen in de Udense bodem.",
        photos=[
            ("Uden Varkens Hanneke Mols-van Gool Mondriaanplein.jpg", "Varkens van Hanneke Mols-van Gool op het Mondriaanplein in 2025, WoodenSpoon, CC BY-SA 4.0"),
        ],
        source=("Wikipedia, Uden (plaats)", "https://nl.wikipedia.org/wiki/Uden_(plaats)"),
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
    ),
    dict(
        year="2014",
        title="Van sporthalkerk tot MuzeRijk",
        latlon=(51.67083, 5.61648),
        text="In 1967 kreeg de Bitswijk aan de Klarinetstraat de Heilige Geestkerk, een sober gebouw zonder toren dat door de week dienst deed als sportzaal. Na de sluiting in 1994 bouwden leden van volleybalclub Saturnus de kerk in 1996 eigenhandig om tot sporthal De Ring, met de kantine op het oude altaar. In december 2013 werd het eerste deel van MuzeRijk opgeleverd, in 2014 is de kerk gesloopt en in 2015 volgden de appartementen. Scholen, zorg, sport en het buurthuis zitten nu onder één dak.",
        photos=[],
        source=("ReliWiki, Uden, Klarinetstraat 2, Heilige Geest", "https://reliwiki.nl/index.php/Uden,_Klarinetstraat_2_-_Heilige_Geest_(1967_-_1994)"),
        more="https://buurthuis-muzerijk.nl/",
    ),
]


def commons_thumb(name, width=960):  # Wikimedia only serves a fixed set of thumbnail widths
    h = hashlib.md5(name.encode()).hexdigest()
    q = urllib.parse.quote(name)
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}"


def download(url, tries=6):
    """Wikimedia rate-limits bursts of thumbnail requests; wait politely and retry."""
    req = urllib.request.Request(url, headers={"User-Agent": "isometric-uden/0.1 (personal map)"})
    for attempt in range(tries):
        try:
            data = urllib.request.urlopen(req, timeout=60).read()
            time.sleep(3)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404 and "/thumb/" in url:
                # No thumbnail wider than the original: let Commons pick the size (it serves the original if smaller).
                name = urllib.parse.unquote(url.rsplit("/", 2)[-2])
                return download(f"https://commons.wikimedia.org/wiki/Special:FilePath/{urllib.parse.quote(name)}?width=960", tries)
            if e.code != 429 or attempt == tries - 1:
                raise
            time.sleep(15 * (attempt + 1))


def route_order(stops):
    """Visit the stops as a route over the map instead of by date: the first and last stay put, the rest is a
    nearest-neighbour path tidied with 2-opt, so dots that lie together come one after another. Stops on the same
    spot (the old and the new church) keep their chronological order."""
    first, last, middle = stops[0], stops[-1], stops[1:-1]
    dist = lambda a, b: ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** 0.5
    path, todo = [first], middle[:]
    while todo:
        nxt = min(todo, key=lambda s: (dist(path[-1], s), stops.index(s)))
        path.append(nxt)
        todo.remove(nxt)
    path.append(last)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(path) - 2):
            for j in range(i + 1, len(path) - 1):
                before = dist(path[i - 1], path[i]) + dist(path[j], path[j + 1])
                after = dist(path[i - 1], path[j]) + dist(path[i], path[j + 1])
                if after < before - 0.01:
                    path[i : j + 1] = path[i : j + 1][::-1]
                    improved = True
    # Places within 40 m of each other (church, parsonage, Sunday school) in chronological order.
    i = 0
    while i < len(path):
        j = i
        while j + 1 < len(path) - 1 and i > 0 and dist(path[j + 1], path[i]) < 40:
            j += 1
        year = lambda st: int(m.group()) if (m := re.search(r"\d{4}", st["year"])) else 9999
        path[i : j + 1] = sorted(path[i : j + 1], key=lambda st: (year(st), stops.index(st)))
        i = j + 1
    return path


def main():
    out_dir = BUILD / "history"
    out_dir.mkdir(parents=True, exist_ok=True)
    stops = []
    for i, s in enumerate(STOPS, start=1):
        x, y = s["at"] if "at" in s else wgs_to_rd(*s["latlon"])
        stop = {"n": i, "year": s["year"], "title": s["title"], "text": s["text"], "x": round(x, 1), "y": round(y, 1),
                "h": s.get("h", 0), "zoom": s.get("zoom", 1.2),
                "source": {"label": s["source"][0], "url": s["source"][1]}, "more": s.get("more")}
        stop["photos"] = []
        for k, (name, credit) in enumerate(s.get("photos", [])):
            dst = out_dir / f"{i:02d}_{k}.jpg"
            if not dst.exists():
                dst.write_bytes(download(commons_thumb(name)))
                subprocess.run(["magick", str(dst), "-resize", "640x640>", "-quality", "82", str(dst)], check=True)
            stop["photos"].append({"src": f"history/{dst.name}", "credit": credit,
                                   "url": f"https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(name)}"})
        stops.append(stop)
    stops = route_order(stops)
    for n, stop in enumerate(stops, start=1):
        stop["n"] = n
    # A version in every photo URL, so browsers never show a cached photo that has since been replaced.
    version = hashlib.md5(b"".join(f.read_bytes() for f in sorted(out_dir.glob("*.jpg")))).hexdigest()[:8]
    for stop in stops:
        for ph in stop["photos"]:
            ph["src"] += f"?v={version}"
    (BUILD / "history.json").write_text(json.dumps({"stops": stops}, ensure_ascii=False, indent=1))
    print(f"{len(stops)} stops, {sum(len(s['photos']) for s in stops)} photos on {sum(bool(s['photos']) for s in stops)} stops")


if __name__ == "__main__":
    main()
