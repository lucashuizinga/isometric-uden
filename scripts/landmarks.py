# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""Named places of Uden: style overrides and extra geometry for buildings, plus the viewer's place list.

Sources: BHIC (Uden in jaartallen), nl.wikipedia, ReliWiki, the Rijksmonumentenregister, buurthuis-muzerijk.nl and the
other links in each entry's `more`; photos from Wikimedia Commons with an open licence.

Output: data/build/landmarks.json
"""

import json

import numpy as np

from config import BUILD, RAW
from geo import wgs_to_rd

# Places with a story, researched for this map. Every text is written from the source in `more`; photos are
# Wikimedia Commons files with an open licence, credited in Dutch. `building` places light up the 3D BAG building at
# their address (or, without a house number, under their point); the others get a small disc.
PLACES = [
    # ---------- Bitswijk ----------
    dict(
        name="MuzeRijk",
        kind="Buurthuis · 2014",
        text="Het buurthuis van de Bitswijk, met onder één dak twee basisscholen (Speleon en Bedir), kinderopvang, een sportzaal, een zorginstelling en appartementen voor ouderen met dementie. Op dit terrein stond vanaf 1967 de Heilige Geestkerk, een sobere kerk zonder toren die in 1994 sloot, daarna sporthal De Ring werd en in 2014 is gesloopt. Vanuit hier rijden de witte golfkarretjes van de MuzeMobiel: vrijwilligers brengen minder mobiele buurtbewoners op werkdagen van 9 tot 5 naar MuzeRijk, de winkel, de huisarts of het ziekenhuis. Sinds de start in 2019 zijn dat meer dan 10.000 ritten.",
        address="Klarinetstraat 4",
        latlon=(51.67083, 5.61648),
        building=True,
        web="https://buurthuis-muzerijk.nl/",
        more="https://reliwiki.nl/index.php/Uden,_Klarinetstraat_2_-_Heilige_Geest_(1967_-_1994)",
    ),
    dict(
        name="De muziekbuurt",
        kind="Woonwijk · jaren zestig",
        text="De meeste straten in de Bitswijk zijn genoemd naar muziekinstrumenten, van Accordeonstraat en Hobostraat tot Tubastraat en Xylofoonstraat. Volgens de BAG is het grootste deel van de huizen tussen 1964 en 1970 gebouwd, kort nadat op 3 november 1964 de Rondweg-Noord openging. In 1965 werd de Heilige Geestparochie opgericht; haar kerk aan de Klarinetstraat volgde in 1967.",
        latlon=(51.67081, 5.61847),
        building=False,
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
    ),
    dict(
        name="Winkelcentrum Muziekplein",
        kind="Winkelcentrum · 1973",
        text="Het kleine winkelcentrum van de Bitswijk ligt aan de Kornetstraat, de brede weg van het centrum naar de Rondweg. De panden rond het plein zijn volgens de BAG in 1973 en 1974 gebouwd, met winkels beneden en appartementen erboven.",
        address="Muziekplein",
        latlon=(51.67025, 5.61418),
        building=True,
        more="https://www.ruimtelijkeplannen.nl/documents/NL.IMRO.1991.BPwoongebieden-VA02/b_NL.IMRO.1991.BPwoongebieden-VA02_tb1.pdf",
    ),
    dict(
        name="Buurtschap Bitswijk",
        kind="Beeldbepalend pand · 1890",
        text="Lang voor de wijk er kwam, was de Bitswijk een buurtschap: een lint van boerderijen langs een weg die al vóór 1832 bestond, en tot ongeveer 1950 bleef het hier groen en landelijk. In 1638 vonden de Kruisheren, na hun verbanning uit 's-Hertogenbosch, hier onderdak in een boerderij. In 1890 bouwde de firma J.N. van de Putten op de Bitswijk een graan- en oliemolen; in het pand Bitswijk 10 zat de oliefabriek.",
        address="Bitswijk 10",
        latlon=(51.66912, 5.60899),
        building=True,
        more="https://ruimtelijkeplannen.nl/documents/NL.IMRO.0856.BPKopvBitswijk2013-VA01/tb_NL.IMRO.0856.BPKopvBitswijk2013-VA01_4.pdf",
        photo=("Voorgevel nr. L 404 - Bitswijk - 20488567 - RCE.jpg",
               "Een boerderij aan de Bitswijk in 1947, G.J.A. Bouma (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
    ),
    dict(
        name="Ziekenhuis Bernhoven",
        kind="Ziekenhuis · 2013",
        text="Bernhoven ontstond op 1 januari 2000 uit de ziekenhuizen van Oss en Veghel en verhuisde op 30 maart 2013 naar deze nieuwbouw aan de Hengstheuvel. Bij het onderzoek voor de bouw vond archeoloog Leon van Hoof in 2007 een Romeins dorp met woonstalhuizen, bewoond in de eerste en tweede eeuw.",
        address="Nistelrodeseweg 10",
        latlon=(51.67357, 5.60685),
        building=True,
        web="https://www.bernhoven.nl/",
        more="https://nl.wikipedia.org/wiki/Ziekenhuis_Bernhoven",
        photo=("Unicorns.jpg",
               "Eenhoorns op de binnenplaats van Bernhoven in 2019, Vincent van Zeijst, CC BY-SA 4.0"),
    ),
    dict(
        name="FC Uden",
        kind="Voetbalclub",
        text="FC Uden speelt op sportpark De Vlasakker aan de Artillerieweg, aan de oostrand van de Bitswijk, met de kinderboerderij als buurman.",
        address="Artillerieweg 1",
        latlon=(51.67307, 5.62568),
        building=False,
        more="https://nl.wikipedia.org/wiki/Uden_(plaats)",
        photo=("Sportkantine FC Uden.jpg",
               "De kantine van FC Uden op De Vlasakker in 2013, MR.Stilic, CC BY-SA 3.0"),
    ),
    dict(
        name="Piusplein: toren en Mariakapel",
        kind="Gemeentelijk monument · 1937 en 1960",
        text="De toren hoorde bij de Pius X-kerk van architect Jan Strik, die in 1960 in gebruik kwam en in 2008 sloot. In 2023 werd bekend dat kerk en pastorie plaatsmaken voor woningen; de toren is gemeentelijk monument en blijft staan. In de zuidwesthoek van het plein staat een Mariakapelletje uit 1937, ontworpen door Jos Bedaux.",
        address="Piusplein",
        latlon=(51.66402, 5.61159),
        building=False,
        more="https://nl.wikipedia.org/wiki/Pius_X-kerk_(Uden)",
        photo=("Uden-piusplein-08070012.jpg",
               "Het Mariakapelletje op het Piusplein in 2017, Pim van Tend, CC BY-SA 4.0"),
    ),

    # ---------- Historisch Uden ----------
    dict(
        name="Sint-Petruskerk",
        kind="Rijksmonument · 1890",
        text="Nadat de middeleeuwse parochiekerk op zondag 4 april 1886 afbrandde, liet pastoor Spierings deze kerk bouwen naar ontwerp van Carl Weber; bisschop Godschalk wijdde haar in 1890 in, nog voor de torenspitsen af waren. Boven de viering staat een achtzijdige koepel, beschilderd door Jan Oosterman. Een van de klokken is gegoten uit het metaal van de klokken die bij de brand deels waren gesmolten.",
        address="Kerkstraat 24",
        latlon=(51.65934, 5.61171),
        building=True,
        more="https://nl.wikipedia.org/wiki/Sint-Petrus%27_Stoel_van_Antiochi%C3%ABkerk_(Uden)",
        photo=("St. Petrus Stoel te Antiochië, Uden 2025 8.jpg",
               "De Sint-Petruskerk in 2025, Joris, CC0"),
    ),
    dict(
        name="Kruisherenkapel en -klooster",
        kind="Rijksmonument · 1905",
        text="Na 1667 kwamen pelgrims naar Uden voor Onze Lieve Vrouw ter Linde, en in 1711 verrees hier een Mariakapel op de plek van de omgewaaide Marialinde. De Kruisheren bedienden die kapel en bouwden er hun klooster naast. De huidige kapel en het klooster zijn in 1904 en 1905 gebouwd naar ontwerp van Caspar Franssen; het klooster is nu een appartementencomplex.",
        address="Lieve Vrouwenplein 2",
        latlon=(51.66156, 5.61019),
        building=True,
        more="https://nl.wikipedia.org/wiki/Kruisherenkapel",
        photo=("Kruisherenkapel, Uden 2025 4.jpg",
               "De Kruisherenkapel in 2025, Joris, CC BY-SA 4.0"),
    ),
    dict(
        name="College van de Kruisheren",
        kind="Rijksmonument · 1885",
        text="De Kruisheren gaven in Uden al eeuwen les: Kruisheer Walterus Peynenborgh stichtte in 1743 een Latijnse school. Aan de Kerkstraat begonnen ze in 1886 het priestercollege van het Heilig Kruis, waaruit later het Udens College groeide.",
        address="Kerkstraat 7",
        latlon=(51.66062, 5.60976),
        building=True,
        more="https://monumentenregister.cultureelerfgoed.nl/monumenten/512976",
        photo=("T.T vm Collegegebouw Kruisheren Uden.JPG",
               "Het voormalige collegegebouw van de Kruisheren in 2012, MHB Verkuijlen, CC BY-SA 3.0 NL"),
    ),
    dict(
        name="Abdij Maria Refugie",
        kind="Rijksmonument · klooster sinds 1713",
        text="Rond 1200 stond aan de Vorstenburg het kasteel van de heren van Uden, en een deel ervan zit nog in dit kloostercomplex. De Kruisheren bouwden hier in 1652 een klooster, dat in 1713 overging naar de Birgittinessen van Koudewater bij Rosmalen. De zusters wonen er nog altijd.",
        address="Vorstenburg 1",
        latlon=(51.65576, 5.60721),
        building=True,
        web="https://abdijuden.nl/",
        more="https://nl.wikipedia.org/wiki/Maria_Refugie",
        photo=("Vorstenburgh.jpg",
               "Abdij Maria Refugie in 2010, Kasteelbeer, CC BY-SA 3.0 NL"),
    ),
    dict(
        name="Museum Krona",
        kind="Museum · 1974",
        text="Het museum begon in 1973 en 1974 als Museum voor Religieuze Kunst, bij de abdij Maria Refugie. Na een verbouwing door architect Cees Dam in 2018 en 2019 heet het Museum Krona. Er zijn middeleeuwse beelden, zeldzame monstransen van rond 1500, tienduizenden bidprentjes en een kruidentuin.",
        address="Veghelsedijk 25",
        latlon=(51.65533, 5.60680),
        building=False,
        web="https://www.museumkrona.nl/",
        more="https://nl.wikipedia.org/wiki/Museum_Krona",
        photo=("Uden - Museum voor Religieuze Kunst.jpg",
               "Het Museum voor Religieuze Kunst in 2005, Strikton, CC BY-SA 3.0"),
    ),
    dict(
        name="Markt en het Prilleke",
        kind="Plein · weekmarkt",
        text="De Markt was vroeger de Biggenmarkt, een groot grasveld met boerderijen eromheen, waar de weekmarkt tot bloei kwam; op maandagochtend is er nog altijd markt. Vanaf 1868 stond centraal op het plein het Prilleke, een in kelkvorm gesnoeide linde die het symbool van de Markt werd. Een voorjaarsstorm brak de boom op 20 mei 2006 af. In november 2012 werd besloten een nieuw Prilleke te planten.",
        address="Markt",
        latlon=(51.65685, 5.61640),
        building=False,
        more="https://www.boomzorg.nl/upload/artikelen/bz213prilleke.pdf",
        photo=("Markt met Raadhuis - Uden - 20286163 - RCE.jpg",
               "De Markt met het oude raadhuis in 1993, Paul van Galen (Rijksdienst voor het Cultureel Erfgoed), CC BY-SA 4.0"),
    ),
    dict(
        name="Oude Raadhuis",
        kind="Rijksmonument · 1937",
        text="Architect Cor Roffelsen ontwierp dit raadhuis, gebouwd in 1937 en 1938. Tot 1980 zat het gemeentebestuur hier. Na de verkoop in 1995 werd het grotendeels restaurant, maar de oude raadzaal is nog altijd de trouwzaal van Uden.",
        address="Markt 1",
        latlon=(51.65685, 5.61680),
        building=True,
        more="https://monumentenregister.cultureelerfgoed.nl/monumenten/512980",
        photo=("Oude Raadhuis Uden.jpg",
               "Het oude raadhuis in 2008, Jurgen Pigmans, CC BY-SA 3.0 NL"),
    ),
    dict(
        name="Gemeentehuis",
        kind="Gemeentehuis · 1981",
        text="Op 29 januari 1981 opende het nieuwe gemeentehuis van Uden aan de Markt; in 2001 kwam er een vleugel bij. Sinds 2022 is het het gemeentehuis van Maashorst, de gemeente die ontstond uit Uden en Landerd.",
        address="Markt 145",
        latlon=(51.65653, 5.61718),
        building=True,
        web="https://www.gemeentemaashorst.nl/",
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
        photo=("NL-Uden-City Hall.jpg",
               "Het gemeentehuis in 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
    ),
    dict(
        name="Molen van Jetten",
        kind="Rijksmonument · 1811",
        text="De enige overgebleven standerdmolen van Uden is in 1811 gebouwd, tussen de huidige Helenastraat en Hooihofstraat. Omdat hij daar te weinig wind ving, is hij rond 1917 tot 1919 enkele honderden meters verplaatst naar het open veld bij de Aalstweg. De naam komt van de molenaarsfamilie Jetten, die hem vanaf 1922 bezat.",
        address="Standerd 8",
        latlon=(51.66123, 5.60282),
        building=True,
        web="https://www.molenvanjetten.nl/",
        more="https://nl.wikipedia.org/wiki/Molen_van_Jetten",
        photo=("Uden - molen van Jetten in bedrijf.jpg",
               "De Molen van Jetten in bedrijf in 2008, Quistnix, CC BY-SA 2.5"),
    ),
    dict(
        name="Retraitehuis",
        kind="Rijksmonument · 1913",
        text="De missiezusters Dienaressen van de Heilige Geest, de blauwe zusters, trokken eind 1913 in dit klooster van architect Caspar Franssen, dat tot 1931 werd uitgebreid. Tussen 1997 en 1999 is het verbouwd tot kloosterverzorgingshuis.",
        address="Volkelseweg 30",
        latlon=(51.65418, 5.63371),
        building=True,
        more="https://monumentenregister.cultureelerfgoed.nl/monumenten/512983",
        photo=("T.T Retraitehuis Uden.JPG",
               "Het Retraitehuis in 2012, MHB Verkuijlen, CC BY-SA 3.0 NL"),
    ),
    dict(
        name="Station Uden",
        kind="Verdwenen station · 1873 tot 1950",
        text="Op 15 juli 1873 opende hier het station aan het Duits Lijntje, de spoorlijn van Boxtel naar Wesel. Naast het spoor, bij de huidige Losplaats, begon in 1882 een kunstmestfabriek. Personentreinen stopten in 1950 en het stationsgebouw, toen onderdak voor Turkse gastarbeiders, is in 1982 gesloopt.",
        latlon=(51.6547, 5.6207),
        building=False,
        more="https://nl.wikipedia.org/wiki/Station_Uden",
        photo=("Station uden.jpg",
               "Station Uden rond 1900, maker onbekend, via Guadalajara, CC BY-SA 3.0"),
    ),

    # ---------- Oorlog en herinnering ----------
    dict(
        name="Uden War Cemetery",
        kind="Erebegraafplaats · 1944",
        text="Op deze erebegraafplaats van de Commonwealth War Graves Commission liggen 703 slachtoffers uit de Tweede Wereldoorlog, bijna allemaal uit landen van het Gemenebest en twee uit Polen. Hier stond tot de brand van 4 april 1886 de oude Sint-Petruskerk; op initiatief van de Heemkundekring is de plattegrond van die kerk met stenen gemarkeerd.",
        address="Burgemeester Buskensstraat",
        latlon=(51.66380, 5.61190),
        building=False,
        web="https://www.cwgc.org/find-a-cemetery/cemetery/2082100/uden-war-cemetery/",
        more="https://nl.wikipedia.org/wiki/Uden_War_Cemetery",
        photo=("NL-Uden-Uden War Cemetery (5).jpg",
               "Uden War Cemetery in 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
    ),
    dict(
        name="Struikelstenen Sint-Janstraat",
        kind="Struikelstenen · 1943",
        text="Drie struikelstenen noemen David van Zwanenbergh, Judith van Zwanenbergh-van Leeuwen en Antoinetta van Zwanenbergh-Wijnhausen, die hier woonden. Ze werden in 1943 opgepakt, via Westerbork weggevoerd en in Sobibor vermoord. Een vierde Udense steen ligt aan de Veghelsedijk 34, voor Helena Seijffers.",
        address="St. Janstraat 25",
        latlon=(51.65765, 5.61027),
        building=False,
        web="https://www.struikelstenen-uden.nl/",
        more="https://nl.wikipedia.org/wiki/Lijst_van_Stolpersteine_in_Maashorst",
        photo=("Stolperstein für David van Zwanenbergh (Uden).jpg",
               "Struikelsteen voor David van Zwanenbergh in 2023, Francisco Peralta Torrejón, CC BY-SA 4.0"),
    ),
    dict(
        name="Missiehuis Sint-Willibrord",
        kind="Verdwenen klooster · 1845 tot 1944",
        text="Hier stond het pensionaat van de zusters Ursulinen, dat in 1911 het missiehuis Sint-Willibrord van de paters van Steyl werd. Pater Simon Buis bracht in 1925 het volleybal mee uit Amerika, en hier werd het spel voor het eerst in Nederland gespeeld. In augustus 1944 bliezen de Duitsers het gebouw op; op de grond kwam later het gemeentelijk sportpark.",
        latlon=(51.65143, 5.63294),
        building=False,
        more="https://nl.wikipedia.org/wiki/Missiehuis_(Uden)",
        photo=("Pensionaat Ursulinenklooster Uden (J David).jpg",
               "Leerlingen van pensionaat Nazareth rond 1896, Jules David, publiek domein"),
    ),
    dict(
        name="Kruisherenmonument",
        kind="Monument · 2005",
        text="Op 30 mei 1965 werden in Buta, in het toenmalige Congo, vijf Udense missionarissen van de orde der Kruisheren vermoord. Op 2 november 2005 werd op de centrale begraafplaats het Kruisherenmonument voor hen ingezegend.",
        latlon=(51.66531, 5.62626),
        building=False,
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
    ),

    # ---------- Kunst en cultuur ----------
    dict(
        name="Theater Markant",
        kind="Theater · 1996",
        text="Herman Hertzberger ontwierp dit theater aan de Markt, dat in 1996 openging. Met 685 plaatsen hoort het bij de grotere theaters van Nederland. Tegenwoordig heet het Markant Theater Maashorst.",
        address="Markt 32",
        latlon=(51.65716, 5.61742),
        building=True,
        more="https://ahh.nl/index.php/en/projects2/13-cultuur/117-markant-theatre-uden",
        photo=("NL-Uden-Theater Markant.jpg",
               "Theater Markant in 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
    ),
    dict(
        name="De Pul",
        kind="Poppodium · 1968",
        text="De Pul begon in 1968 als soos en is een van de oudste poppodia van Nederland, met een zaal voor 650 bezoekers. Onder anderen Spinvis, De Dijk, Rowwen Hèze en Wishbone Ash stonden er op het podium.",
        address="Kapelstraat 13",
        latlon=(51.66324, 5.61030),
        building=True,
        web="https://www.livepul.com/",
        more="https://nl.wikipedia.org/wiki/De_Pul",
    ),
    dict(
        name="Naat Piek",
        kind="Beeld · 1984",
        text="Naat Piek is de hoofdpersoon uit het boek Het lustige leven van Naat Piek van H.J.M. van den Heuvel, dat zich deels in Uden afspeelt. Ger van Iperen-Schenkels maakte dit beeld in 1984.",
        address="Mondriaanplein",
        latlon=(51.65862, 5.61594),
        building=False,
        more="https://nl.wikipedia.org/wiki/Lijst_van_beelden_in_Uden",
        photo=("Uden Naat Piek (1984) Ger van Iperen-Schenkels Mondriaanplein.jpg",
               "Naat Piek van Ger van Iperen-Schenkels in 2025, WoodenSpoon, CC BY-SA 4.0"),
    ),
    dict(
        name="Varkens",
        kind="Beeld",
        text="Varkens van Hanneke Mols-van Gool, in een plaats die vroeger een biggen- en varkensmarkt had. Daar komt ook de carnavalsnaam vandaan: sinds 1965 heet Uden met carnaval Knoerissenrijk, en de inwoners Knoerissen en Mienekes.",
        address="Mondriaanplein",
        latlon=(51.65901, 5.61634),
        building=False,
        more="https://nl.wikipedia.org/wiki/Uden_(plaats)",
        photo=("Uden Varkens Hanneke Mols-van Gool Mondriaanplein.jpg",
               "Varkens van Hanneke Mols-van Gool in 2025, WoodenSpoon, CC BY-SA 4.0"),
    ),
    dict(
        name="Mondriaan in Uden",
        kind="Gedenkplaat · 1904",
        text="Piet Mondriaan woonde van januari 1904 tot februari 1905 aan de Sint-Janstraat 27, samen met zijn vriend Albert van den Briel. Een gedenkplaat herinnert aan zijn verblijf. Of zijn schilderij De molen van Uden de Molen van Jetten toont, is nooit helemaal uitgemaakt.",
        address="St. Janstraat 27",
        latlon=(51.65757, 5.61017),
        building=False,
        more="https://udeningeschriften.nl/wp-content/uploads/2017/07/24-Piet-Mondriaan-in-Uden.pdf",
    ),
    dict(
        name="Boom van troost en hoop",
        kind="Kunstwerk · 2024",
        text="In het Bevrijdingspark staat sinds 2024 deze cortenstalen boom, gemaakt door Juul Rameau samen met leerlingen van het Udens College.",
        latlon=(51.66053, 5.61908),
        building=False,
        more="https://nl.wikipedia.org/wiki/Lijst_van_beelden_in_Uden",
        photo=("Uden Boom van troost en hoop (2024) Juul Rameau Bevrijdingspark.jpg",
               "Boom van troost en hoop van Juul Rameau in 2025, WoodenSpoon, CC BY-SA 4.0"),
    ),
    dict(
        name="Theater Naat Piek",
        kind="Theater · gemeentelijk monument",
        text="Toneelvereniging Naat Piek, opgericht in de jaren zestig, kreeg eind dat decennium een openluchttheater aan het Slingerpad. In de jaren tachtig werd het oude PNEM-gebouw aan de Pnemstraat 1, een voormalig transformatorhuis, verbouwd tot vestzaktheater.",
        address="Pnemstraat 1",
        latlon=(51.68053, 5.64375),
        building=True,
        web="https://naatpiek.nl/",
        more="https://nl.wikipedia.org/wiki/Naat_Piek",
        photo=("Uden - Pnemstraat 1 Voormalig transformatorhuis.jpg",
               "Het voormalige transformatorhuis aan de Pnemstraat in 2010, John Scholte, CC BY-SA 3.0 NL"),
    ),

    # ---------- Sport en wijken ----------
    dict(
        name="UDI'19",
        kind="Voetbalclub · 1919",
        text="Uitspanning Door Inspanning, kortweg UDI'19, werd op 11 mei 1919 opgericht en speelt in rood, wit en blauw op sportpark Parkzicht. In 2025 werd de club kampioen van de Vierde Divisie.",
        address="Parklaan 4",
        latlon=(51.64999, 5.63053),
        building=False,
        web="https://www.udi19.nl/",
        more="https://nl.wikipedia.org/wiki/UDI%2719",
    ),
    dict(
        name="Uden-Zuid en Hoenderbos",
        kind="Woonwijk · 1996 tot 1999",
        text="Uden-Zuid, met de buurten van Hoenderbos, is tussen 1996 en 1999 gebouwd. De naam is ouder: in 1864 bouwde molenaar De Wert de molen van Hoenderbos. In 2007 riep de jury van de nationale groencompetitie Entente Florale Uden uit tot groenste stad van Nederland, en noemde Uden-Zuid een wijk waar huizen, straten en voortuinen in harmonie zijn. Een jaar later, op 19 september 2008, werd Uden in Split een van de groenste steden van Europa.",
        address="Hoenderbosplein",
        latlon=(51.64432, 5.61941),
        building=False,
        more="https://www.bhic.nl/ontdekken/verhalen/uden-in-jaartallen",
        photo=("NL-Uden-Zuid-Hoenderbos III.jpg",
               "Begin van Hoenderbos III in Uden-Zuid in 2007, Sebastián (Guadalajara), CC BY-SA 3.0"),
    ),
    dict(
        name="Mellepark",
        kind="Park",
        text="De wijken Raam en Melle zijn in 1971 en 1972 gebouwd. In het Mellepark ligt een speeleducatieplek waar kinderen leren over water en wijst, de natte grond op de Peelrandbreuk die bij Uden hoort.",
        latlon=(51.66491, 5.63412),
        building=False,
        more="https://www.omroepbrabant.nl/nieuws/6016056/speeleducatieplek-in-mellepark-uden-geopend",
    ),
    # ---------- Around MuzeRijk, from its own website (buurthuis-muzerijk.nl) and the research above ----------
    dict(
        name="Wintermarkt MuzeRijk",
        kind="Wintermarkt · december",
        text="In december houdt MuzeRijk een wintermarkt, met kramen, lekkers en muziek. Op de kaart staan de kramen dan op het gras voor de ingang aan de Klarinetstraat, met een kerstboom bij de deur. Zet de avond aan (het maantje) en de lampjes gaan branden.",
        address="Klarinetstraat 4",
        latlon=(51.67061, 5.61676),
        building=False,
        web="https://buurthuis-muzerijk.nl/agenda/",
        more="https://buurthuis-muzerijk.nl/diverse-activiteiten-bij-muzerijk-uden/",
    ),
    dict(
        name="Beachvolleybalveld",
        kind="Sport",
        text="Het zandveld naast MuzeRijk hoort bij de buitenruimte van de MFA, samen met de speelplaats. Volleybal heeft hier een lange geschiedenis: pater Simon Buis bracht het spel in 1925 mee uit Amerika naar het missiehuis aan de Volkelseweg, waar het voor het eerst in Nederland werd gespeeld. En leden van volleybalclub Saturnus bouwden in 1996 de oude Heilige Geestkerk op deze plek eigenhandig om tot sporthal De Ring.",
        latlon=(51.67073, 5.61581),
        building=False,
        more="https://nl.wikipedia.org/wiki/Missiehuis_(Uden)",
    ),
]

# A tour stop about the same place, by tour title (scripts/build_history.py): the card links to it.
STOP_OF = {
    "MuzeRijk": "Van sporthalkerk tot MuzeRijk",
    "De muziekbuurt": "Een wijk vol instrumenten",
    "Buurtschap Bitswijk": "De buurtschap Bitswijk",
    "Sint-Petruskerk": "De kerk brandt af",
    "Kruisherenkapel en -klooster": "Onze Lieve Vrouw ter Linde",
    "Abdij Maria Refugie": "Kasteel en klooster aan de Vorstenburg",
    "Markt en het Prilleke": "Het Prilleke op de Biggenmarkt",
    "Oude Raadhuis": "Een raadhuis aan de Markt",
    "Molen van Jetten": "De standerdmolen",
    "Station Uden": "Het Duits Lijntje",
    "Uden War Cemetery": "Bevrijding en de erebegraafplaats",
    "Struikelstenen Sint-Janstraat": "Weggevoerd uit de Sint-Janstraat",
    "Missiehuis Sint-Willibrord": "Volleybal in het missiehuis",
    "Varkens": "Knoerissenrijk",
}


def _entry(p):
    e = {k: v for k, v in p.items() if k not in ("building",)}
    if p["name"] in STOP_OF:
        e["stop"] = STOP_OF[p["name"]]
    return e


BUILDINGS = [_entry(p) for p in PLACES if p.get("building")]
POINTS = [_entry(p) for p in PLACES if not p.get("building")]

# Series in the viewer's panel: a walk past these places, starting with the one nearest MuzeRijk.
SERIES = [
    dict(nl="Bitswijk", en="Bitswijk",
         members=["MuzeRijk", "De muziekbuurt", "Winkelcentrum Muziekplein", "Buurtschap Bitswijk",
                  "Ziekenhuis Bernhoven", "FC Uden", "Piusplein: toren en Mariakapel"]),
    dict(nl="Historisch Uden", en="Historic Uden",
         members=["Sint-Petruskerk", "Kruisherenkapel en -klooster", "College van de Kruisheren",
                  "Abdij Maria Refugie", "Museum Krona", "Markt en het Prilleke", "Oude Raadhuis",
                  "Gemeentehuis", "Molen van Jetten", "Retraitehuis", "Station Uden"]),
    dict(nl="Oorlog en herinnering", en="War and remembrance",
         members=["Uden War Cemetery", "Struikelstenen Sint-Janstraat", "Missiehuis Sint-Willibrord",
                  "Kruisherenmonument"]),
    dict(nl="Kunst en cultuur", en="Arts and culture",
         members=["Theater Markant", "De Pul", "Naat Piek", "Varkens", "Mondriaan in Uden",
                  "Boom van troost en hoop", "Theater Naat Piek"]),
    dict(nl="Sport en wijken", en="Sport and neighbourhoods",
         members=["UDI'19", "FC Uden", "Missiehuis Sint-Willibrord", "MuzeRijk",
                  "Uden-Zuid en Hoenderbos", "Mellepark"]),
]
SERIES[0]["members"].insert(1, "Wintermarkt MuzeRijk")
SERIES[0]["members"].insert(2, "Beachvolleybalveld")
_KEYS = {"Bitswijk": "bitswijk", "Historisch Uden": "historisch", "Oorlog en herinnering": "oorlog", "Kunst en cultuur": "kunst", "Sport en wijken": "sport"}
CATEGORIES = [(_KEYS[c["nl"]], c["nl"], c["members"]) for c in SERIES]

# What the viewer shows when a place is clicked; the rest of an entry is for the render.
INFO = ("note", "kind", "text", "address", "web", "more", "photo", "stop")

# Steel lattice masts to draw (position, height, base and tip width in m).
MASTS = []


def point_in_ring(x, y, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, np.roll(ring, -1, axis=0)):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


ADDRESSES = None


def address_xy(name):
    """RD position of a BAG address such as "Geldersestraat 3" (data/raw/addresses.json, from scripts/fetch.py)."""
    global ADDRESSES
    if ADDRESSES is None:
        ADDRESSES = {label.replace(", Uden", "").split(", ")[0]: (x, y) for x, y, label in json.loads((RAW / "addresses.json").read_text())}
    return ADDRESSES[name]


def building_at(rings, x, y):
    for rid, ring, a in rings:
        if point_in_ring(x, y, ring):
            return rid, a
    return None, None


def main():
    feats = [json.loads(line) for line in open(RAW / "3dbag.jsonl")]
    rings = []
    for f in feats:
        t = f["transform"]
        V = np.array(f["vertices"], dtype=np.float64) * t["scale"] + t["translate"]
        co = f["CityObjects"][f["id"]]
        rings.append((f["id"], V[co["geometry"][0]["boundaries"][0][0]][:, :2], co["attributes"]))

    out = {"buildings": {}, "places": [], "masts": [], "hotspots": [], "categories": []}
    for b in BUILDINGS:
        if "addrs" in b:
            pts = [address_xy(a) for a in b["addrs"]]
            pids = [building_at(rings, *pt)[0] for pt in pts]
            assert all(pids), f"{b['name']}: no building at {b['addrs']}"
            x, y = np.mean(pts, axis=0)
            out["places"].append({"name": b["name"], "note": b.get("note"), "x": x, "y": y, "h": 4.0})
            out["hotspots"].append({"name": b["name"], "pids": pids, "x": x, "y": y, **{k: b[k] for k in INFO if k in b}})
            print(f"{b['name']}: {', '.join(pids)}")
            continue
        x, y = b["at"] if "at" in b else wgs_to_rd(*b["latlon"])
        if "at" not in b and b.get("address"):
            try:
                x, y = address_xy(b["address"])
            except KeyError:
                pass
        pid, attrs = None, None
        for rid, ring, a in rings:
            if point_in_ring(x, y, ring):
                pid, attrs = rid, a
                break
        if pid is None:
            d = [(np.hypot(*(ring.mean(0) - (x, y))), rid, a) for rid, ring, a in rings]
            dist, pid, attrs = min(d, key=lambda t: t[0])
            if dist > 20:
                pid = None
        height = ((attrs or {}).get("b3_h_dak_max") or 0) - ((attrs or {}).get("b3_h_maaiveld") or 0)
        if "tower" in b:
            height = b["tower"]["top"]
        elif "turret" in b:
            height = b["turret"]["top"]
        out["places"].append({"name": b["name"], "note": b.get("note"), "x": x, "y": y, "h": round(height, 1)})
        if pid and "style" in b:
            out["buildings"][pid] = {k: v for k, v in b.items() if k not in ("at", "latlon", *INFO)}
        if pid:
            out["hotspots"].append({"name": b["name"], "pid": pid, "x": x, "y": y, **{k: b[k] for k in INFO if k in b}})
        print(f"{b['name']}: {pid or 'no building'}")
    for p in POINTS:
        x, y = p["at"] if "at" in p else address_xy(p["addr"]) if "addr" in p else wgs_to_rd(*p["latlon"])
        out["places"].append({"name": p["name"], "note": p.get("note"), "x": x, "y": y, "h": 2.0})
        out["hotspots"].append({"name": p["name"], "x": x, "y": y, **{k: p[k] for k in INFO if k in p}})
    for m in MASTS:
        x, y = wgs_to_rd(*m["latlon"])
        out["masts"].append({**{k: v for k, v in m.items() if k != "latlon"}, "x": x, "y": y})
    names = {h["name"] for h in out["hotspots"]}
    for key, label, members in CATEGORIES:
        missing = [n for n in members if n not in names]
        assert not missing, f"{label}: no hotspot for {missing}"
        out["categories"].append({"key": key, "label": label, "names": members})
    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / "landmarks.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
