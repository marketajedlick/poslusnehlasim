"""Sněmovní pojmy: krátká vysvětlení pro tooltipy v HTML.

Pořadí: delší fráze nahoře, aby se neshodily s kratšími prefixy.
"""

from __future__ import annotations

import re
import unicodedata

GLOSSARY: tuple[tuple[str, str], ...] = (
    # --- vyznamenání 4. 6. 2026 (s20) ---
    (
        "Třiadvacet návrhů ale spadlo pod stůl",
        "Tyto návrhy na vyznamenání 4. 6. 2026 neprošly: Luboš Dobrovský, Karel I., Michael Žantovský, "
        "Radim Passer, Naděžda Vlašín Johanisová, Lucie Bášová, Kristýna Cejnarová, Daniel Herman, "
        "Libuše Jarcovjáková, Milan Kňažko, Martin Kroupa, Mikuláš Kroupa, Miroslav Kundrata, "
        "Eva Lehotská, Ladislav Miko, Jesica Miňovská, Václav Moravec, Ondřej Novotný, Martin Ondráček, "
        "Zdislava Pokorná, Jiří Šlégr, Daniel Vávra a Vojtěch Filsák.",
    ),
    (
        "Luboš Dobrovský",
        "Novinář; návrh na vyznamenání 4. 6. 2026 neprošel (91:13), chyběly tři hlasy na většinu přítomných.",
    ),
    (
        "Vojtěch Filsák",
        "Návrh na vyznamenání 4. 6. 2026 neprošel (92:16); chyběl jediný hlas na většinu přítomných.",
    ),
    (
        "Václav Moravec",
        "Moderátor a novinář; návrh na vyznamenání 4. 6. 2026 neprošel (82:67).",
    ),
    (
        "Daniel Vávra",
        "Herní vývojář; návrh na vyznamenání 4. 6. 2026 neprošel (85:33).",
    ),
    # --- Rada ČT 5. 6. 2026 (s20) ---
    (
        "jeho vlastní výroky o novinářkách",
        "Talíř (STAN) 5. 6. 2026 v debatě citoval soudem nařízenou omluvu Luboše Xavera Veselého "
        "za výrok na adresu novinářky Johany Hovorkové: „je to zrůda, svině, hnát svinským krokem.“",
    ),
    (
        "výroky o novinářkách",
        "Soudem nařízená omluva za výrok Veselého o novinářce Johany Hovorkové: "
        "„je to zrůda, svině, hnát svinským krokem.“ Opozice to 5. 6. 2026 před volbou do Rady ČT předčítala.",
    ),
    # --- kontext konkrétních schůzí (delší fráze první) ---
    (
        "koaliční změna stavebního zákona",
        "Poslanecký návrh (tisk 67) od Babiše, Havlíčka a koalice: má zrychlit a zjednodušit "
        "povolování domů, hal a silnic. Měl nahradit novelu Fialovy vlády z roku 2021, "
        "koalice ho chtěla projít zkráceně.",
    ),
    (
        "rychlost nesmí ztratit právní jistotu",
        "Kučera (TOP 09): zrychlení staveb je správný cíl, ale nesmí rozbít "
        "pravidla tak, aby stavebník ani úřad nevěděli, co platí.",
    ),
    (
        "Bartošovu digitalizaci",
        "Mrázová (ANO) kritizovala digitalizaci stavebního řízení za ministra Bartoše (Piráti): "
        "úřady podle ní neměly funkční systém a povolování se nezrychlilo.",
    ),
    (
        "deset hlasování o usneseních ke jmenování ministrů",
        "16. 1. 2026: nejdřív se hlasovalo o pořadí, pak o devíti usneseních. Prošlo jen usnesení "
        "Šťastného (Motoristé), že prezident ať jmenuje ministry. Osm ostatních padlo: Jakob "
        "(rozpočtová odpovědnost), Zuna (dvakrát vůči ministrům), Langšádlová (klima a Ukrajina), "
        "Dvořák (nový ministr životního prostředí), Jurečka (proti Turkovi), Pospíšil "
        "(kompetenční žaloba).",
    ),
    (
        "deset hlasování o obsazení vlády",
        "16. 1. 2026: nejdřív se hlasovalo o pořadí, pak o devíti usneseních. Prošlo jen usnesení "
        "Šťastného (Motoristé), že prezident ať jmenuje ministry. Osm ostatních padlo: Jakob "
        "(rozpočtová odpovědnost), Zuna (dvakrát vůči ministrům), Langšádlová (klima a Ukrajina), "
        "Dvořák (nový ministr životního prostředí), Jurečka (proti Turkovi), Pospíšil "
        "(kompetenční žaloba).",
    ),
    (
        "koalice obsazování postů pustila dál",
        "16. 1. 2026: osm opozičních usnesení chtělo zbrzdit jmenování ministrů, většinou padlo "
        "101:82 až 101:83. Koalice schválila jen návrh Šťastného (Motoristé), že prezident má "
        "jmenovat ministry, a personální kolotoč pokračoval k odpoledním volbám do orgánů sněmovny.",
    ),
    (
        "rozdíl zisků VZP a ostatních pojišťoven",
        "Vojtěch 28. 1. 2026: navrhovaných 7,9 miliardy prý odpovídá rozdílu zisků za zaměstnance. "
        "VZP zhruba 10,5 miliardy, zaměstnanecké pojišťovny asi 2,6. Opozice to vnímá jako neférový "
        "přesun ve prospěch konkurence.",
    ),
    (
        "ubere z důchodu tisíc šest set padesát dva korun",
        "Jurečkův protiargument z debaty 16. 1. 2026: nižší zálohy na sociálním pojištění "
        "znamenají nižší odvody na důchod. Koalice mluví o úspoře 715 Kč měsíčně u záloh; "
        "Jurečka počítá, že v penzi by OSVČ přišla zhruba o 1 652 Kč měsíčně. Schillerová "
        "v projevu tuto cenu nezmínila.",
    ),
    (
        "nechal počkat, až v sále sedí víc ministrů",
        "Pirát Václav Pláteník měl 14. 1. po obědě domluvit projev proti vládě, který "
        "před polední pauzou přerušili uprostřed věty. Předsedající Barták (Motoristé) "
        "ho před pokračováním nechal chvíli počkat, až v sále sedí víc ministrů. "
        "Šlo o spor, jestli má vláda sedět v sále při debatě o důvěře. Richterová "
        "chtěla pauzu, dokud se nevrátí Babiš; Králíček (Motoristé) to označil za "
        "pirátskou obstrukci.",
    ),
    (
        "azbestu v Milovicích",
        "Kauza z vojenského areálu Milovice a Mladá: při demolicích a sanaci údajně skončil "
        "eternit rozdrcený ve stavební sutí v lese místo na bezpečné skládce. Policie "
        "obvinila mj. středočeského radního za ANO Bezděka z úmyslného zamoření lesů "
        "azbestem. Znalec spočítal škodu na životním prostředí 2,2 miliardy Kč; na "
        "zhruba 22 hektarech našli 88 tun kontaminované suti. Richterová to 14. 1. "
        "v debatě o důvěře připomněla jako příklad kauz hnutí ANO.",
    ),
    (
        "kauzách",
        "Ve středeční debatě o důvěře 14. 1. opozice (hlavně Richterová) vyjmenovávala "
        "konkrétní skandály kolem lidí z ANO: hejtman Krkoška (odsouzený za organizovanou "
        "zločineckou skupinu), primátor Charvát (vazba kvůli zakázkám města), kauza "
        "Stoka v Brně (exradní Švachula 9,5 roku), Faltýnkův diář se zakázkami, vazby "
        "senátorky Mračkové na Dozimetr a azbest v Milovicích. Nešlo o hlasování, "
        "šlo o útok na důvěryhodnost kabinetu, který o důvěru žádal.",
    ),
    (
        "dva opoziční návrhy ho chtěly shodit",
        "Před závěrečným hlasováním (č. 8) padly dva návrhy. Havránek (ODS) chtěl "
        "schválit základní parametry rozpočtu a poslat kapitoly do výborů (67:105). "
        "Svobodová (Piráti) chtěla doplnit 14 miliard na dostupné bydlení (39:35, "
        "80 zdrželých). Pak prošlo usnesení rozpočtového výboru 105:64.",
    ),
    (
        "stokrát opakovanou lží",
        "Stanjura 26. 11. při rozpočtu 2026: ANO celé dopoledne tvrdilo, že země "
        "není v kondici. On to označil za opakovanou lež a chtěl ukázat srovnání "
        "z hodnocení všech členských států Evropské komise (17. 11. 2025). "
        "Schillerová předtím útočila na rozpočet Fialovy vlády a srovnávala schodek "
        "376 miliard z roku 2021 s dnešními čísly.",
    ),
    (
        "ze čtvrté třídy",
        "Richterová Kolovratníkovi: „Doufám, že jsme se nedostali do čtvrté třídy "
        "základní školy, aby se tady běžně komolila lidem jména. To doufám, že byl "
        "opravdu omyl.“",
    ),
    (
        "oslovil Hřibkem",
        "Kolovratník záměrně řekl Hřibek místo Hřib, jako by mluvil o někom "
        "méně vážně, pak se s úsměvem opravil. Ve stenoprotokolu je u toho "
        "poznámka (Se smíchem.), šlo o vědomou demisi, ne o překlep.",
    ),
    (
        "Hřibkem",
        "Zdrobnělina, ne překlep. Kolovratník ji použil úmyslně, jako by mluvil "
        "o někom méně vážně, pak se s úsměvem opravil na správné jméno. Ve "
        "stenoprotokolu je u toho poznámka (Se smíchem.).",
    ),
    (
        "Hřibek",
        "Zdrobnělina, ne překlep. Kolovratník ji použil úmyslně, jako by mluvil o "
        "někom méně vážně, pak se s úsměvem „opravil“ na správné jméno. Ve "
        "stenoprotokolu je u toho poznámka (Se smíchem.), šlo o vědomou demisi, "
        "ne o omyl.",
    ),
    (
        "kde je férovost",
        "Kolovratník připomněl minulé období: Piráti 4 poslanci, přesto "
        "Richterová místopředsedkyně Sněmovny; SPD 20 poslanců a ve vedení "
        "Sněmovny nebylo. Ptá se, kde je férovost. Jenže mluvil o vedení "
        "Sněmovny, zatímco debata šla o výborech.",
    ),
    (
        "čtyři poslance a místopředsedkyni",
        "Totéž číslo jinak: Kolovratník připomněl, že Piráti měli jen 4 "
        "poslance, ale Richterová seděla ve vedení Sněmovny. SPD mělo 20 "
        "poslanců a ve vedení Sněmovny nebylo.",
    ),
    (
        "deset ku deseti",
        "Jediný výbor, kde koalice a opozice měly na papíře stejný počet míst "
        "(10+10). Richterová v tom viděla výjimku, koalice to přepsala na "
        "22 členů a získala většinu.",
    ),
    (
        "dvě různé volby",
        "Hřib: místopředsedkyně Sněmovny volí celé plénum podle koaliční "
        "dohody (Piráti se STAN měli 800 000 voličů). Předsedu výboru volí "
        "členové výboru. Kolovratník podle něj plete obě věci dohromady.",
    ),
    (
        "dvě různé funkce",
        "Totéž: vedení Sněmovny a vedení výboru jsou dvě různé volby. "
        "Místopředsedkyni volí plénum, předsedu výboru volí členové výboru.",
    ),
    (
        "vedení výborů",
        "Richterová: třicet let platilo, že strany vedou výbory podle počtu "
        "poslanců z voleb. Předseda svolává jednání a navrhuje program, "
        "proto na tom záleží.",
    ),
    # --- volby a vedení sněmovny ---
    (
        "mandátový a imunitní výbor",
        "Sněmovní rozhodčí: řeší střety zájmů, disciplinární prohřešky nebo vydání poslance policii.",
    ),
    (
        "tajné hlasování",
        "Poslanci hlasují anonymně na papírových lístcích v urně, ne tlačítkem na kartě.",
    ),
    (
        "tajnou volbu",
        "Poslanci hlasují anonymně na papírových lístcích v urně, ne tlačítkem na kartě.",
    ),
    (
        "tajné volby",
        "Poslanci hlasují anonymně na papírových lístcích v urně, ne tlačítkem na kartě.",
    ),
    (
        "tajná volba",
        "Poslanci hlasují anonymně na papírových lístcích v urně, ne tlačítkem na kartě.",
    ),
    (
        "volební komise",
        "Skupina poslanců, která organizuje a kontroluje všechny volby uvnitř Sněmovny.",
    ),
    (
        "volební komisi",
        "Skupina poslanců, která organizuje a kontroluje všechny volby uvnitř Sněmovny.",
    ),
    (
        "místopředsedkyně sněmovny",
        "Zástupce předsedy. Řídí schůze, když předseda není přítomen.",
    ),
    (
        "místopředsedou sněmovny",
        "Zástupce předsedy. Řídí schůze, když předseda není přítomen.",
    ),
    (
        "místopředseda sněmovny",
        "Zástupce předsedy. Řídí schůze, když předseda není přítomen.",
    ),
    (
        "místopředsedů",
        "Zastupují předsedu sněmovny při řízení schůze.",
    ),
    (
        "místopředsedové",
        "Zastupují předsedu sněmovny při řízení schůze.",
    ),
    (
        "místopředsedkyně",
        "Zastupuje předsedu sněmovny při řízení schůze.",
    ),
    (
        "místopředsedy",
        "Zastupují předsedu sněmovny při řízení schůze.",
    ),
    (
        "místopředseda",
        "Zastupuje předsedu sněmovny při řízení schůze.",
    ),
    (
        "ustavující schůze",
        "První schůze po volbách: volí se vedení, výbory a termíny. Zákony se zatím neprojednávají.",
    ),
    (
        "ověřovatelé",
        "Poslanečtí „kontroloři zápisu“. Hlídají, že schůze proběhla podle pravidel.",
    ),
    (
        "ověřovatelů",
        "Poslanečtí „kontroloři zápisu“. Hlídají, že schůze proběhla podle pravidel.",
    ),
    (
        "ověřovatelkami",
        "Poslanečtí „kontroloři zápisu“. Hlídají, že schůze proběhla podle pravidel.",
    ),
    (
        "ověřovatele",
        "Poslanečtí „kontroloři zápisu“. Hlídají, že schůze proběhla podle pravidel.",
    ),
    (
        "ověřovatel",
        "Poslanečtí „kontroloři zápisu“. Hlídají, že schůze proběhla podle pravidel.",
    ),
    # --- projednávání zákonů ---
    (
        "stanovisko vlády",
        "Oficiální názor kabinetu k návrhu zákona. Poslanci ho dostanou jako samostatný "
        "sněmovní tisk, obvykle s číslem /1.",
    ),
    (
        "vládní návrh",
        "Zákon, který do sněmovny posílá vláda (ne poslanci ani Senát). Má prioritu v pořadu "
        "a často jde rychleji než opoziční návrhy.",
    ),
    (
        "senátní návrh",
        "Zákon, který do sněmovny posílá Senát. Sněmovna ho může schválit, upravit nebo zamítnout.",
    ),
    (
        "zpravodajky",
        "Poslanci z výboru, kteří sněmovně vysvětlují návrh zákona a doporučují, jak hlasovat.",
    ),
    (
        "zpravodajka",
        "Poslanec z výboru, který sněmovně vysvětluje návrh zákona a doporučuje, jak hlasovat.",
    ),
    (
        "zpravodajce",
        "Poslanec z výboru, který sněmovně vysvětluje návrh zákona a doporučuje, jak hlasovat.",
    ),
    (
        "zpravodajů",
        "Poslanci u stolu u pultu: vysvětlují návrh zákona a odpovídají na dotazy před hlasováním.",
    ),
    (
        "zpravodaj",
        "Poslanec z výboru, který sněmovně vysvětluje návrh zákona a doporučuje, jak hlasovat.",
    ),
    (
        "zpravodajem",
        "Poslanec z výboru, který sněmovně vysvětluje návrh zákona a doporučuje, jak hlasovat.",
    ),
    (
        "obecnou rozpravu",
        "Fáze debaty, kdy poslanci mluví k celému návrhu obecně, ne k jednotlivým paragrafům.",
    ),
    (
        "obecné rozpravě",
        "Fáze debaty, kdy poslanci mluví k celému návrhu obecně, ne k jednotlivým paragrafům.",
    ),
    (
        "obecné rozpravy",
        "Fáze debaty, kdy poslanci mluví k celému návrhu obecně, ne k jednotlivým paragrafům.",
    ),
    (
        "obecná rozprava",
        "Fáze debaty, kdy poslanci mluví k celému návrhu obecně, ne k jednotlivým paragrafům.",
    ),
    (
        "podrobnou rozpravu",
        "Fáze debaty, kdy se čtou a projednávají konkrétní paragrafy zákona nebo usnesení.",
    ),
    (
        "podrobné rozpravě",
        "Fáze debaty, kdy se čtou a projednávají konkrétní paragrafy zákona nebo usnesení.",
    ),
    (
        "podrobné rozpravy",
        "Fáze debaty, kdy se čtou a projednávají konkrétní paragrafy zákona nebo usnesení.",
    ),
    (
        "podrobná rozprava",
        "Fáze debaty, kdy se čtou a projednávají konkrétní paragrafy zákona nebo usnesení.",
    ),
    (
        "nominační zákon",
        "Zákon o tom, kdo může sedět ve statutárních orgánech firem se státním podílem "
        "(353/2019 Sb.). Vláda jmenovala lidi do dozorů a rad státních podniků.",
    ),
    (
        "kuponovou debabišizaci",
        "Návrh prodat akcie Agrofertu občanům přes poukázky, aby premiér neměl firmu ve střetu zájmů.",
    ),
    (
        "zagongoval",
        "Předsedající zazvonil gongem a svolává poslance k hlasování (nebo ukončuje rozpravu).",
    ),
    (
        "zrychlené projednávání",
        "Mimořádný režim, kdy se zákon projednává rychleji než obvykle, kratší lhůty na připomínky "
        "a méně času pro opozici.",
    ),
    (
        "zkrácené řízení",
        "Mimořádný režim, kdy se zákon projednává rychleji než obvykle.",
    ),
    (
        "zkráceném režimu",
        "Zákon projde rychleji: kratší lhůty na připomínky a méně času pro opozici.",
    ),
    (
        "zkráceném jednání",
        "Zákon projde rychleji: kratší lhůty na připomínky a méně času pro opozici.",
    ),
    (
        "zkrácené jednání",
        "Zákon projde rychleji: kratší lhůty na připomínky a méně času pro opozici.",
    ),
    (
        "zkrácené projednávání",
        "Zákon projde rychleji: kratší lhůty na připomínky a méně času pro opozici.",
    ),
    (
        "legislativní nouze",
        "Zrychlený režim pro spěšné zákony. Vyhlašuje ho předseda Sněmovny na návrh vlády, jen za mimořádných okolností. Zákon pak může projít velmi rychle.",
    ),
    (
        "legislativní nouzi",
        "Zrychlený režim pro spěšné zákony. Vyhlašuje ho předseda Sněmovny na návrh vlády, jen za mimořádných okolností. Zákon pak může projít velmi rychle.",
    ),
    (
        "zkrácení lhůty",
        "Poslanci si zkrátí čas na přípravu dalšího kola, zákon jde dál rychleji.",
    ),
    (
        "zkrácení lhůt",
        "Poslanci si zkrátí čas na přípravu dalšího kola, zákon jde dál rychleji.",
    ),
    (
        "garanční výbor",
        "Výbor, který má zákon na starosti a připraví ho na další hlasování.",
    ),
    (
        "garančního výboru",
        "Výbor, který má zákon na starosti a připraví ho na další hlasování.",
    ),
    (
        "veto",
        "Když Senát nebo prezident zákon vrátí, aby si ho poslanci ještě jednou rozmysleli.",
    ),
    (
        "pozměňovací návrhy",
        "Pokus poslanců přepsat kus zákona, než se o něm definitivně hlasuje.",
    ),
    (
        "pozměňovací návrh",
        "Pokus poslance přepsat kus zákona, než se o něm definitivně hlasuje.",
    ),
    (
        "procedurálními návrhy",
        "Hlasuje se o tom, kdy, jak a jestli se vůbec bude jednat. Ne o obsahu zákona.",
    ),
    (
        "procedurální návrhy",
        "Hlasuje se o tom, kdy, jak a jestli se vůbec bude jednat. Ne o obsahu zákona.",
    ),
    (
        "procedurálním návrhem",
        "Hlasuje se o tom, kdy, jak a jestli se vůbec bude jednat. Ne o obsahu zákona.",
    ),
    (
        "procedurální návrh",
        "Hlasuje se o tom, kdy, jak a jestli se vůbec bude jednat. Ne o obsahu zákona.",
    ),
    (
        "přerušení schůze",
        "Poslanci si dali pauzu a slíbili, že se k tomu jednou vrátí.",
    ),
    (
        "přerušení jednání",
        "Poslanci si dali pauzu a slíbili, že se k tomu jednou vrátí.",
    ),
    (
        "přerušení bodu",
        "Poslanci si dali pauzu u konkrétního bodu programu a slíbili, že se k němu vrátí.",
    ),
    (
        "schůze přerušena",
        "Poslanci si dali pauzu a slíbili, že se k tomu jednou vrátí.",
    ),
    (
        "vrácen senátem",
        "Senátoři si zákon přečetli a poslali ho zpátky s poznámkou „zkuste to ještě jednou“.",
    ),
    (
        "senátem vrácen",
        "Senátoři si zákon přečetli a poslali ho zpátky s poznámkou „zkuste to ještě jednou“.",
    ),
    (
        "vrátil senát",
        "Senátoři si zákon přečetli a poslali ho zpátky s poznámkou „zkuste to ještě jednou“.",
    ),
    (
        "třetím čtení",
        "Závěrečné hlasování o zákonu ve Sněmovně. Pak jde zákon do Senátu a potom k prezidentovi.",
    ),
    (
        "třetí čtení",
        "Závěrečné hlasování o zákonu ve Sněmovně. Pak jde zákon do Senátu a potom k prezidentovi.",
    ),
    (
        "druhém čtení",
        "Poslanci navrhují změny a úpravy zákona, hlasuje se o konkrétních paragrafech.",
    ),
    (
        "druhé čtení",
        "Poslanci navrhují změny a úpravy zákona, hlasuje se o konkrétních paragrafech.",
    ),
    (
        "prvém čtení",
        "Ještě zákon neschválí. Jen rozhodne, jestli se jím Sněmovna bude dál zabývat.",
    ),
    (
        "prvé čtení",
        "Ještě zákon neschválí. Jen rozhodne, jestli se jím Sněmovna bude dál zabývat.",
    ),
    (
        "prvním čtení",
        "Ještě zákon neschválí. Jen rozhodne, jestli se jím Sněmovna bude dál zabývat.",
    ),
    (
        "první čtení",
        "Ještě zákon neschválí. Jen rozhodne, jestli se jím Sněmovna bude dál zabývat.",
    ),
    (
        "sněmovního tisku",
        "Oficiální číslo návrhu zákona ve sněmovně. Každý tisk má svůj program projednávání.",
    ),
    (
        "sněmovní tisku",
        "Oficiální číslo návrhu zákona ve sněmovně. Každý tisk má svůj program projednávání.",
    ),
    (
        "sněmovní tisk",
        "Oficiální číslo návrhu zákona ve sněmovně. Každý tisk má svůj program projednávání.",
    ),
    (
        "kuponová debabišizace",
        "Návrh prodat akcie Agrofertu občanům přes poukázky, aby premiér neměl firmu ve střetu zájmů.",
    ),
    (
        "online zákonodárství",
        "Projekt digitalizace zákonů. Cílem je, aby se připravovaly a zveřejňovaly elektronicky.",
    ),
    (
        "eLegislativa",
        "Elektronický systém pro tvorbu a projednávání zákonů. Má sjednotit práci úřadů a sněmovny.",
    ),
    # --- kola hlasování (rozpočet, volby) ---
    (
        "druhém kole",
        "Druhé projednání ve sněmovně: u zákonu fáze konkrétních úprav, u rozpočtu další fáze, "
        "u voleb funkcí druhý pokus.",
    ),
    (
        "druhé kolo",
        "Druhé projednání ve sněmovně: u zákonu fáze konkrétních úprav, u rozpočtu další fáze, "
        "u voleb funkcí druhý pokus.",
    ),
    (
        "prvním kole",
        "První projednání ve sněmovně: u zákonu rozhoduje, jestli se návrhem budou dál zabývat, "
        "u rozpočtu schvalují obrysy, u voleb první pokus.",
    ),
    (
        "první kolo",
        "První projednání ve sněmovně: u zákonu rozhoduje, jestli se návrhem budou dál zabývat, "
        "u rozpočtu schvalují obrysy, u voleb první pokus.",
    ),
    (
        "závěrečné hlasování",
        "Poslední hlasování o zákonu ve Sněmovně (třetí čtení). Pak jde zákon do Senátu a potom k prezidentovi.",
    ),
    (
        "finální hlasování",
        "Poslední hlasování o zákonu ve Sněmovně (třetí čtení). Pak jde zákon do Senátu a potom k prezidentovi.",
    ),
    # --- politické instituce a procedury ---
    (
        "vyšetřovací komise",
        "Sněmovní tým, který má prošetřit konkrétní kauzu; poslanci v něm mají zvláštní pravomoci.",
    ),
    (
        "Nejvyšší kontrolní úřad",
        "Nezávislý kontrolor státu: zjišťuje, jak úřady a firmy nakládají s veřejnými penězi.",
    ),
    (
        "mimořádnou schůzi",
        "Schůze mimo pravidelný kalendář, svolaná kvůli konkrétnímu tématu, třeba střetu zájmů premiéra.",
    ),
    (
        "mimořádné schůze",
        "Schůze mimo pravidelný kalendář, svolaná kvůli konkrétnímu tématu, třeba střetu zájmů premiéra.",
    ),
    (
        "mimořádná schůze",
        "Schůze mimo pravidelný kalendář, svolaná kvůli konkrétnímu tématu, třeba střetu zájmů premiéra.",
    ),
    (
        "státní závěrečný účet",
        "Roční bilance státu: kolik utratil, jak sedí s rozpočtem a jestli účetnictví souhlasí.",
    ),
    (
        "závěrečný účet",
        "Roční bilance státu: kolik utratil a jestli čísla sedí s rozpočtem.",
    ),
    (
        "poměrným zastoupením",
        "Počet míst ve výborech podle toho, kolik poslanců (a voličů) každá strana ve volbách získala.",
    ),
    (
        "poměrného zastoupení",
        "Počet míst ve výborech podle toho, kolik poslanců (a voličů) každá strana ve volbách získala.",
    ),
    (
        "poměrné zastoupení",
        "Počet míst ve výborech podle toho, kolik poslanců (a voličů) každá strana ve volbách získala.",
    ),
    (
        "imunitní výbor",
        "Sněmovní rozhodčí: řeší střety zájmů, disciplinární prohřešky nebo vydání poslance policii.",
    ),
    (
        "mandátový výbor",
        "Sněmovní rozhodčí: řeší střety zájmů, disciplinární prohřešky nebo vydání poslance policii.",
    ),
    (
        "Všeobecná pojišťovna",
        "Největší zdravotní pojišťovna v Česku. Stát v ní hraje roli, politici řeší její řízení a finance.",
    ),
    (
        "existenční minimum",
        "Nejnižší hranice příjmu pro výpočet některých sociálních dávek.",
    ),
    (
        "životní minimum",
        "Základní částka pro výpočet dávek, tedy kolik stát považuje za minimum k životu.",
    ),
    (
        "pořadu schůze",
        "Seznam bodů, o kterých se daný den ve sněmovně mluví a hlasuje.",
    ),
    (
        "pořad schůze",
        "Seznam bodů, o kterých se daný den ve sněmovně mluví a hlasuje.",
    ),
    (
        "střetu zájmů",
        "Situace, kdy politik rozhoduje o věcech, které se ho nebo jeho firmu osobně týkají.",
    ),
    (
        "střet zájmů",
        "Politik rozhoduje o věcech, které se ho nebo jeho firmu osobně týkají; zákon vyžaduje vyloučení nebo vysvětlení.",
    ),
    (
        "interpelacím",
        "Čas vyhrazený na otázky poslanců ministrům a premiérovi.",
    ),
    (
        "interpelací",
        "Čas vyhrazený na otázky poslanců ministrům a premiérovi.",
    ),
    (
        "interpelacemi",
        "Čas vyhrazený na otázky poslanců ministrům a premiérovi.",
    ),
    (
        "interpelacích",
        "Čas vyhrazený na otázky poslanců ministrům a premiérovi.",
    ),
    (
        "interpelaci",
        "Část jednání, kdy poslanci pokládají otázky členům vlády.",
    ),
    (
        "interpelace",
        "Část jednání, kdy poslanci pokládají otázky členům vlády.",
    ),
    (
        "oprávněný zájem",
        "Důvod, který musíte prokázat, když chcete nahlédnout do údajů, které už nejsou veřejné.",
    ),
    (
        "skutečný majitel",
        "Člověk, který firmu opravdu ovládá, i když na papíře stojí někdo jiný nebo další firma.",
    ),
    (
        "ústavní zákon",
        "Zákon na nejvyšší úrovni; ke schválení potřebuje většinu poslanců a souhlas Senátu.",
    ),
    (
        "polistopadový kartel",
        "Babišův termín pro zavedené strany a elity po roce 1989, které podle něj koordinovaně proti němu stojí.",
    ),
    (
        "polistopadovým kartelem",
        "Babišův termín pro zavedené strany a elity po roce 1989, které podle něj koordinovaně proti němu stojí.",
    ),
    (
        "tři tisíce šest set toastů",
        "Babiš tvrdil, že Agrofert dodal 3600 toastů uprchlíkům z Ukrajiny na hlavním nádraží v roce 2022.",
    ),
    (
        "Okamurův novoroční projev",
        "Video předsedy sněmovny ze 1. ledna 2026: odmítl posílat zbraně Ukrajině a řekl, že za peníze důchodců nelze kupovat zbraně „k udržování nesmyslné války“.",
    ),
    (
        "videa se Zunou",
        "Bartoš připomněl klipy z minulé sněmovny: předseda klubu SPD Fiala s generálem Zunou točil ponižující videa poté, co Zuna řekl, že pomoc Ukrajině je nutná a Rusko je agresor. Ministr Šťastný (SPD) pak musel na tiskovce mlčet.",
    ),
    (
        "sudetoněmecký landsmanšaft",
        "Organizace sdružující část sudetských Němců a jejich potomků po poválečném vysídlení.",
    ),
    (
        "Sudetoněmeckého landsmanšaftu",
        "Organizace sdružující část sudetských Němců a jejich potomků po poválečném vysídlení.",
    ),
    (
        "Sudetoněmecký landsmanšaft",
        "Organizace sdružující část sudetských Němců a jejich potomků po poválečném vysídlení.",
    ),
    (
        "landsmanšaft",
        "Organizace sdružující část sudetských Němců a jejich potomků po poválečném vysídlení.",
    ),
    (
        "landsmanšaftu",
        "Organizace sdružující část sudetských Němců a jejich potomků po poválečném vysídlení.",
    ),
    (
        "Benešových dekretů",
        "Poválečné dekrety prezidenta Beneše, které mimo jiné řešily majetek a postavení Němců "
        "a Maďarů po válce.",
    ),
    (
        "Benešovy dekrety",
        "Poválečné dekrety prezidenta Beneše, které mimo jiné řešily majetek a postavení Němců "
        "a Maďarů po válce.",
    ),
    (
        "koncesionářských poplatků",
        "Roční poplatek za televizi a rozhlas. Vláda a sněmovna o něm často debatují při rozpočtu "
        "a při volbách do rady České televize.",
    ),
    (
        "koncesionářské poplatky",
        "Roční poplatek za televizi a rozhlas. Vláda a sněmovna o něm často debatují při rozpočtu "
        "a při volbách do rady České televize.",
    ),
    (
        "volbě rady ČT",
        "Hlasování o tom, kdo bude sedět v radě České televize a dohlížet na její fungování.",
    ),
    (
        "volba rady ČT",
        "Hlasování o tom, kdo bude sedět v radě České televize a dohlížet na její fungování.",
    ),
    (
        "Rada ČT",
        "Skupina lidí, která dohlíží na Českou televizi a vybírá její vedení.",
    ),
    (
        "rady ČT",
        "Skupina lidí, která dohlíží na Českou televizi a vybírá její vedení.",
    ),
    (
        "přebytků VZP",
        "Peníze, které VZP vydělala navíc. Politici je často chtějí přerozdělit mezi zdravotní "
        "pojišťovny nebo použít na jiné účely.",
    ),
    (
        "rezervy VZP",
        "Peníze, které VZP naspořila navíc. Politici o nich často debatují při přerozdělování "
        "mezi pojišťovnami.",
    ),
    (
        "důchodový třetí pilíř",
        "Dobrovolné penzijní spoření, do kterého si lidé ukládají peníze na důchod vedle státního.",
    ),
    (
        "třetí pilíř",
        "Dobrovolné penzijní spoření, do kterého si lidé ukládají peníze na důchod.",
    ),
    (
        "digitalizace dávek",
        "Převod žádostí a administrativy sociálních dávek do online systému.",
    ),
    (
        "digitalizaci dávek",
        "Převod žádostí a administrativy sociálních dávek do online systému.",
    ),
    (
        "minimální sociální záloha",
        "Nejnižší povinná částka, kterou OSVČ odvádí na sociální pojištění.",
    ),
    (
        "minimální sociální zálohy",
        "Nejnižší povinná částka, kterou OSVČ odvádí na sociální pojištění.",
    ),
    (
        "veřejnoprávních médií",
        "Česká televize a Český rozhlas.",
    ),
    (
        "veřejnoprávní média",
        "Česká televize a Český rozhlas.",
    ),
    (
        "Úřadu práce",
        "Úřad, který vyplácí dávky v nezaměstnanosti, příspěvky na bydlení a další sociální pomoc.",
    ),
    (
        "Úřad práce",
        "Úřad, který vyplácí dávky v nezaměstnanosti, příspěvky na bydlení a další sociální pomoc.",
    ),
    (
        "superdávka",
        "Jedna sociální dávka, která od října 2025 spojila čtyři dřívější dávky do jedné žádosti. "
        "Nejde o dávku navíc, ale o sjednocení těch starých.",
    ),
    (
        "superdávky",
        "Jedna sociální dávka, která od října 2025 spojila čtyři dřívější dávky do jedné žádosti. "
        "Nejde o dávku navíc, ale o sjednocení těch starých.",
    ),
    (
        "Čapí hnízdo",
        "Dlouholetá kauza kolem evropské dotace na farmu spojenou s Andrejem Babišem. "
        "Soud řeší, zda byly splněny podmínky pro získání dotace.",
    ),
    (
        "obstrukcemi",
        "Zdržování jednání dlouhými projevy nebo procedurálními návrhy.",
    ),
    (
        "obstrukce",
        "Zdržování jednání dlouhými projevy nebo procedurálními návrhy.",
    ),
    (
        "obstrukcí",
        "Zdržování jednání dlouhými projevy nebo procedurálními návrhy.",
    ),
    (
        "obstrukci",
        "Zdržování jednání dlouhými projevy nebo procedurálními návrhy.",
    ),
    (
        "jednacího řádu",
        "Pravidla hry pro poslance. Určuje, kdo, kdy a jak dlouho smí mluvit.",
    ),
    (
        "jednacím řádem",
        "Pravidla hry pro poslance. Určuje, kdo, kdy a jak dlouho smí mluvit.",
    ),
    (
        "jednacím řádu",
        "Pravidla hry pro poslance. Určuje, kdo, kdy a jak dlouho smí mluvit.",
    ),
    (
        "jednací řád",
        "Pravidla hry pro poslance. Určuje, kdo, kdy a jak dlouho smí mluvit.",
    ),
    (
        "transpozicí",
        "Převedení evropských pravidel do českých zákonů.",
    ),
    (
        "transpozice",
        "Převedení evropských pravidel do českých zákonů.",
    ),
    (
        "transpozici",
        "Převedení evropských pravidel do českých zákonů.",
    ),
    (
        "schodku",
        "Rozdíl mezi tím, co stát vybral, a tím, co utratil navíc.",
    ),
    (
        "schodek",
        "Rozdíl mezi tím, co stát vybral, a tím, co utratil navíc.",
    ),
    (
        "schodkem",
        "Rozdíl mezi tím, co stát vybral, a tím, co utratil navíc.",
    ),
    (
        "fiskálními pravidly",
        "Pravidla, která mají státu připomínat, že kreditka není bezedná.",
    ),
    (
        "fiskální pravidla",
        "Pravidla, která mají státu připomínat, že kreditka není bezedná.",
    ),
    (
        "fiskálních pravidel",
        "Pravidla, která mají státu připomínat, že kreditka není bezedná.",
    ),
    (
        "fiskální limity",
        "Pravidla, která mají státu připomínat, že kreditka není bezedná.",
    ),
    (
        "rozpočtových brzdách",
        "Zákon, který říká: když stát utrácí moc rychle, měl by aspoň občas šlápnout na brzdu.",
    ),
    (
        "rozpočtové brzdy",
        "Zákon, který říká: když stát utrácí moc rychle, měl by aspoň občas šlápnout na brzdu.",
    ),
    (
        "rozpočtových brzd",
        "Zákon, který říká: když stát utrácí moc rychle, měl by aspoň občas šlápnout na brzdu.",
    ),
    (
        "rozpočtového pravidla",
        "Zákon určující, jak může stát plánovat a utrácet peníze.",
    ),
    (
        "rozpočtové pravidlo",
        "Zákon určující, jak může stát plánovat a utrácet peníze.",
    ),
    (
        "harmonizací s evropským právem",
        "Přepisování českých pravidel tak, aby si v Bruselu nemuseli dělat poznámky.",
    ),
    (
        "harmonizace s evropským",
        "Přepisování českých pravidel tak, aby si v Bruselu nemuseli dělat poznámky.",
    ),
    (
        "poslaneckých klubů",
        "Skupiny poslanců jedné strany ve sněmovně.",
    ),
    (
        "poslanecký klub",
        "Skupina poslanců jedné strany ve sněmovně.",
    ),
    (
        "poslanecké kluby",
        "Skupiny poslanců jedné strany ve sněmovně.",
    ),
    (
        "ve výborech",
        "Menší pracovní skupiny poslanců, kde se zákony řeší podrobněji než v hlavním sále.",
    ),
    (
        "do výborů",
        "Zákony se posílají do menších pracovních skupin poslanců, kde se řeší podrobněji než v sále.",
    ),
    (
        "výborů",
        "Menší pracovní skupiny poslanců, kde se zákony řeší podrobněji než v hlavním sále.",
    ),
    (
        "výbory",
        "Menší pracovní skupiny poslanců, kde se zákony řeší podrobněji než v hlavním sále.",
    ),
    (
        "výborem",
        "Menší pracovní skupina poslanců, kde se zákony řeší podrobněji než v hlavním sále.",
    ),
    (
        "výboru",
        "Menší pracovní skupina poslanců, kde se zákony řeší podrobněji než v hlavním sále.",
    ),
    (
        "výbor",
        "Menší pracovní skupina poslanců, kde se zákony řeší podrobněji než v hlavním sále.",
    ),
    (
        "kvorum",
        "Minimální počet poslanců v sále, bez kterého se oficiálně hlasovat nemůže.",
    ),
    (
        "imunitu poslance",
        "Ochrana poslance před trestním stíháním bez souhlasu sněmovny.",
    ),
    (
        "imunita poslance",
        "Ochrana poslance před trestním stíháním bez souhlasu sněmovny.",
    ),
    (
        "imunitu",
        "Ochrana poslance před trestním stíháním bez souhlasu sněmovny.",
    ),
    (
        "imunita",
        "Ochrana poslance před trestním stíháním bez souhlasu sněmovny.",
    ),
    (
        "nařízení Evropské unie",
        "Pravidlo, které platí přímo ve všech členských státech Evropské unie.",
    ),
    (
        "nařízení EU",
        "Pravidlo, které platí přímo ve všech členských státech Evropské unie.",
    ),
    (
        "v demisi",
        "Vláda po pádu nebo po volbách jen spravuje stát a nemá plné pravomoci, dokud nová nesloží slib.",
    ),
    (
        "nedůvěře",
        "Poslanci mohou vyslovit nedůvěru vládě. Projde-li návrh, kabinet musí odstoupit.",
    ),
    (
        "nedůvěru",
        "Poslanci hlasují o tom, zda vláda ztratila důvěru. Projde-li návrh, kabinet padá.",
    ),
    (
        "nedůvěra",
        "Hlasování, při kterém poslanci rozhodnou, zda vláda ztratila důvěru a má odstoupit.",
    ),
    (
        "usneseních",
        "Politická rozhodnutí sněmovny: doporučení, výzvy nebo schválení postupu. Nejde o zákony.",
    ),
    (
        "usnesením",
        "Politické rozhodnutí sněmovny: doporučení, výzva nebo schválení postupu. Není to zákon.",
    ),
    (
        "usnesení",
        "Politické rozhodnutí sněmovny: doporučení, výzva nebo schválení postupu. Není to zákon.",
    ),
    (
        "ratifikací",
        "Konečné potvrzení mezinárodní smlouvy prezidentem. U důležitých smluv k tomu potřebuje souhlas Sněmovny i Senátu.",
    ),
    (
        "ratifikace",
        "Konečné potvrzení mezinárodní smlouvy prezidentem. U důležitých smluv k tomu potřebuje souhlas Sněmovny i Senátu.",
    ),
    (
        "transparenty",
        "Plakáty v jednacím sále. Poslanci jimi vyjadřují názor; nesmí zakrývat řečníka u pultu.",
    ),
    (
        "transparentem",
        "Plakát v jednacím sále. Poslanci jím vyjadřují názor; nesmí zakrývat řečníka u pultu.",
    ),
    (
        "transparent",
        "Plakát v jednacím sále. Poslanci jím vyjadřují názor; nesmí zakrývat řečníka u pultu.",
    ),
    (
        "gongem",
        "Zvukovým znamením, kterým předsedající ukončí rozpravu a svolá poslance k hlasování.",
    ),
    (
        "gongu",
        "Zvukové znamení, kterým předsedající ukončí rozpravu a svolá poslance k hlasování.",
    ),
    (
        "gong",
        "Zvukové znamení, kterým předsedající ukončí rozpravu a svolá poslance k hlasování.",
    ),
    (
        "Dozimetr",
        "Korupční kauza v pražském dopravním podniku. Policie ji odhalila v roce 2022, od roku 2025 ji řeší soud.",
    ),
    (
        "dozimetr",
        "Korupční kauza v pražském dopravním podniku. Policie ji odhalila v roce 2022, od roku 2025 ji řeší soud.",
    ),
    (
        "Agrofertu",
        "Jeden z největších českých holdingů. Babiš ho převedl do svěřenských fondů; spor je, zda na něj má stále vliv.",
    ),
    (
        "agrofertu",
        "Jeden z největších českých holdingů. Babiš ho převedl do svěřenských fondů; spor je, zda na něj má stále vliv.",
    ),
    (
        "Agrofert",
        "Jeden z největších českých holdingů. Babiš ho převedl do svěřenských fondů; spor je, zda na něj má stále vliv.",
    ),
    (
        "svěřenských fondů",
        "Právní schránka, kam Babiš převedl Agrofert. Spor je, zda na firmu pořád reálně vliv má.",
    ),
    (
        "svěřenské fondy",
        "Právní schránka, kam Babiš převedl Agrofert. Spor je, zda na firmu pořád reálně vliv má.",
    ),
    (
        "babišismu",
        "Kupkovo označení pro styl vládnutí: stát slouží tomu, kdo sedí u moci, místo občanům.",
    ),
    (
        "babišismus",
        "Kupkovo označení pro styl vládnutí: stát slouží tomu, kdo sedí u moci, místo občanům.",
    ),
    (
        "nález Ústavního soudu",
        "Rozhodnutí nejvyššího soudního orgánu pro ústavu. V únoru 2020 řešil mimo jiné střet zájmů Andreje Babiše.",
    ),
    (
        "Ústavního soudu",
        "Nejvyšší soudní autorita pro ústavu. V roce 2020 řešil mimo jiné otázky střetu zájmů Andreje Babiše.",
    ),
    (
        "Ústavní soud",
        "Nejvyšší soudní autorita pro ústavu. V roce 2020 řešil mimo jiné otázky střetu zájmů Andreje Babiše.",
    ),
    (
        "kupónovou privatizaci",
        "Privatizace státního majetku v 90. letech pomocí kupónových knížek.",
    ),
    (
        "kupónová privatizace",
        "Privatizace státního majetku v 90. letech pomocí kupónových knížek.",
    ),
    (
        "správní rady VZP",
        "Skupina lidí, která rozhoduje o fungování VZP.",
    ),
    (
        "správní rada VZP",
        "Skupina lidí, která rozhoduje o fungování VZP.",
    ),
    (
        "elektronická sbírka zákonů",
        "Oficiální místo, kde se zveřejňují schválené zákony. Má být plně digitální, systém ale pořád není hotový.",
    ),
    (
        "sbírce zákonů",
        "Oficiální místo, kde se zveřejňují schválené zákony.",
    ),
    (
        "Sbírka zákonů",
        "Oficiální místo, kde se zveřejňují schválené zákony.",
    ),
    (
        "legislativní proces",
        "Cesta zákona od návrhu až po podpis prezidenta.",
    ),
    (
        "služební zákon",
        "Pravidla pro fungování státních úředníků.",
    ),
    (
        "stenoprotokolu",
        "Doslovný přepis všeho, co ve Sněmovně zazní.",
    ),
    (
        "stenoprotokol",
        "Doslovný přepis všeho, co ve Sněmovně zazní.",
    ),
    (
        "organizační výbor",
        "Skupina, která plánuje program schůzí.",
    ),
    (
        "EET",
        "Elektronická evidence tržeb: podnikatelé hlásí státu, kolik utržili. Původní EET běžela v letech 2016 až 2020, nová verze platí od ledna 2027.",
    ),
    (
        "elektronická evidence tržeb",
        "Systém, kterým podnikatelé hlásí státu své tržby. Původní EET běžela v letech 2016 až 2020, nová verze platí od ledna 2027.",
    ),
    (
        "šedá ekonomika",
        "Peníze a podnikání, které stát oficiálně nevidí, hlavně kvůli nehlášeným tržbám.",
    ),
    (
        "šedou ekonomiku",
        "Peníze a podnikání, které stát oficiálně nevidí, hlavně kvůli nehlášeným tržbám.",
    ),
    (
        "stavebního zákona",
        "Pravidla pro povolování staveb. Koalice ho chce zrychlit, opozice varuje před oslabením obcí a úřadů.",
    ),
    (
        "stavební zákon",
        "Pravidla pro povolování staveb. Koalice ho chce zrychlit, opozice varuje před oslabením obcí a úřadů.",
    ),
    (
        "stavební řízení",
        "Úřední koloběh kolem povolení stavby. Debata je o tom, jak ho zkrátit, aniž se rozbije právní jistota.",
    ),
    (
        "stavebních úřadů",
        "Obecní nebo krajské úřady, které rozhodují o stavebních povoleních. Zákon je chce sloučit a zdigitalizovat.",
    ),
    (
        "stavební úřad",
        "Obecní nebo krajský úřad, který rozhoduje o stavebním povolení. Zákon je chce sloučit a zdigitalizovat.",
    ),
    (
        "digitalizaci stavebního řízení",
        "Přesun stavebního úřadu do online systému. Koalice slibuje rychlejší povolení, kritici pochybují, že to funguje.",
    ),
    (
        "digitalizace stavebního řízení",
        "Přesun stavebního úřadu do online systému. Koalice slibuje rychlejší povolení, kritici pochybují, že to funguje.",
    ),
    (
        "městských architektů",
        "Úředníci obcí, kteří dohlížejí na vzhled a soulad staveb s územním plánem.",
    ),
    (
        "městský architekt",
        "Úředník obce, který dohlíží na vzhled a soulad staveb s územním plánem.",
    ),
    (
        "územního plánu",
        "Dokument obce, který určuje, kde a co se smí stavět.",
    ),
    (
        "územní plán",
        "Dokument obce, který určuje, kde a co se smí stavět.",
    ),
    (
        "lex developer",
        "Přezdívka kritiků stavebního zákona: podle nich nahrává velkým developerům.",
    ),
    (
        "lex developerem",
        "Přezdívka kritiků stavebního zákona: podle nich nahrává velkým developerům.",
    ),
    (
        "lex developerovi",
        "Přezdívka kritiků stavebního zákona: podle nich nahrává velkým developerům.",
    ),
    (
        "příspěvku na mobilitu",
        "Peníze pro lidi se zdravotním omezením na dopravu a cestování.",
    ),
    (
        "příspěvek na mobilitu",
        "Peníze pro lidi se zdravotním omezením na dopravu a cestování.",
    ),
    (
        "sociálním pojištění",
        "Odchozí peníze zaměstnanců a živnostníků na důchody, nemocenskou a podporu v nezaměstnanosti.",
    ),
    (
        "sociální pojištění",
        "Odchozí peníze zaměstnanců a živnostníků na důchody, nemocenskou a podporu v nezaměstnanosti.",
    ),
    (
        "minimální záloha",
        "Nejmenší měsíční částka, kterou musí živnostník odvést na sociální pojištění.",
    ),
    (
        "penzijního spoření",
        "Dobrovolné odkládání peněz na důchod vedle státní penze.",
    ),
    (
        "penzijní spoření",
        "Dobrovolné odkládání peněz na důchod vedle státní penze.",
    ),
    (
        "investičních fond",
        "Společnosti, které spravují peníze investorů, třeba z penzijního spoření.",
    ),
    (
        "investiční fondy",
        "Společnosti, které spravují peníze investorů, třeba z penzijního spoření.",
    ),
    (
        "investiční společnost",
        "Firma, která spravuje peníze investorů podle pravidel zákona.",
    ),
    (
        "státní vyznamenání",
        "Medaile a vyznamenání, která uděluje prezident nebo sněmovna za mimořádné zásluhy.",
    ),
    (
        "kontaktní místo obce",
        "Obecní úřad nebo pobočka, kam občan chodí vyřizovat formalitky místo na radnici.",
    ),
    (
        "podpoře bydlení",
        "Státní pomoc s nájmem nebo hypotékou pro lidi, kteří si sami nemohou bydlení dovolit.",
    ),
    (
        "podpora bydlení",
        "Státní pomoc s nájmem nebo hypotékou pro lidi, kteří si sami nemohou bydlení dovolit.",
    ),
    (
        "osob se zdravotním postižením",
        "Lidé s dlouhodobým zdravotním omezením; v zákoně se často zkracuje na OZP.",
    ),
    (
        "OZP",
        "Osoba se zdravotním postižením.",
    ),
    (
        "(KDU-ČSL)",
        "Křesťanská a demokratická unie, Československá lidová strana.",
    ),
    (
        "(TOP 09)",
        "TOP 09, strana, která se profiluje jako liberálně konzervativní.",
    ),
    (
        "(Piráti)",
        "Česká pirátská strana.",
    ),
    (
        "Motoristů",
        "Motoristé sobě, strana Petra Macinky, která se profiluje jako hnutí za práva řidičů.",
    ),
    (
        "Motoristé",
        "Motoristé sobě, strana Petra Macinky, která se profiluje jako hnutí za práva řidičů.",
    ),
    (
        "(Motoristé)",
        "Motoristé sobě, strana Petra Macinky, která se profiluje jako hnutí za práva řidičů.",
    ),
    (
        "(SPD)",
        "Svoboda a přímá demokracie, strana Tomia Okamury.",
    ),
    (
        "(STAN)",
        "Starostové a nezávislí.",
    ),
    (
        "(ODS)",
        "Občanská demokratická strana.",
    ),
    (
        "(ANO)",
        "Hnutí ANO 2011, strana Andreje Babiše.",
    ),
    (
        "hnutí STAN",
        "Starostové a nezávislí.",
    ),
    (
        "NKÚ",
        "Nejvyšší kontrolní úřad. Kontroluje, jak stát hospodaří s veřejnými penězi.",
    ),
    (
        "VZP",
        "Největší česká zdravotní pojišťovna.",
    ),
    (
        "SFŽP",
        "Státní fond životního prostředí. Platí například čistírny, zateplování nebo projekty proti suchu.",
    ),
    # --- zkratky a specifické pojmy ---
    (
        "SZIF",
        "Státní zemědělský intervenční fond. Vyplácí dotace farmářům a zemědělcům.",
    ),
    (
        "návrh z grémia",
        "Návrh pořadu schůze, na kterém se předem domluvili předsedové poslaneckých klubů.",
    ),
    (
        "dohody grémia",
        "Dohoda předsedů klubů o pořadu, přestávce nebo průběhu schůze.",
    ),
    (
        "dohoda z grémia",
        "Dohoda předsedů klubů o pořadu, přestávce nebo průběhu schůze.",
    ),
    (
        "z grémia",
        "Podle dohody předsedů poslaneckých klubů na jejich společném jednání.",
    ),
    (
        "grémia",
        "Jednání předsedů poslaneckých klubů, kde se domlouvají pořad schůze a procedura.",
    ),
    (
        "grémiu",
        "Jednání předsedů poslaneckých klubů, kde se domlouvají pořad schůze a procedura.",
    ),
    (
        "grémium",
        "Jednání předsedů poslaneckých klubů, kde se domlouvají pořad schůze, přestávky a hlasování.",
    ),
    (
        "kuloáru",
        "Chodba vedle jednacího sálu, kam poslanci chodí domlouvat se mimo mikrofon.",
    ),
    (
        "kuloár",
        "Chodba vedle jednacího sálu, kam poslanci chodí domlouvat se mimo mikrofon.",
    ),
    (
        "QR kódy",
        "Čtvercový kód na volebním lístku: nevidomý volič ho načte telefonem a pozná, komu hlasuje.",
    ),
    (
        "QR kódů",
        "Čtvercový kód na volebním lístku: nevidomý volič ho načte telefonem a pozná, komu hlasuje.",
    ),
    (
        "QR kódem",
        "Čtvercový kód na volebním lístku: nevidomý volič ho načte telefonem a pozná, komu hlasuje.",
    ),
    (
        "QR kód",
        "Čtvercový kód na volebním lístku: nevidomý volič ho načte telefonem a pozná, komu hlasuje.",
    ),
    (
        "OSVČ",
        "Osoba samostatně výdělečně činná, tedy živnostník nebo freelancer. Sociální a zdravotní pojištění si platí sám.",
    ),
    (
        "DPP",
        "Dopravní podnik hlavního města Prahy, pražská městská doprava. V kauze Dozimetr jde o jeho zakázky.",
    ),
    (
        "Senátu",
        "Horní komora parlamentu. Může zákon vrátit k přepracování nebo ho zamítnout.",
    ),
    (
        "Senátem",
        "Horní komora parlamentu. Může zákon vrátit k přepracování nebo ho zamítnout.",
    ),
    (
        "senátu",
        "Horní komora parlamentu. Může zákon vrátit k přepracování nebo ho zamítnout.",
    ),
    (
        "Senát",
        "Horní komora parlamentu. Může zákon vrátit k přepracování nebo ho zamítnout.",
    ),
    (
        "senát",
        "Horní komora parlamentu. Může zákon vrátit k přepracování nebo ho zamítnout.",
    ),
    (
        "plénu",
        "Plná sněmovna, tedy všech 200 poslanců v jednacím sále, ne jen výbor.",
    ),
    (
        "plénum",
        "Plná sněmovna, tedy všech 200 poslanců v jednacím sále, ne jen výbor.",
    ),
    (
        "ústava",
        "Základní zákon státu. Změny vyžadují vysokou politickou shodu ve sněmovně i senátu.",
    ),
    (
        "Ústava",
        "Základní zákon státu. Změny vyžadují vysokou politickou shodu ve sněmovně i senátu.",
    ),
)

# Švejkův slovník: box pod článkem (kanonický název, klíč pro vyhledání v textu).
SLOVNIK_BOX: tuple[tuple[str, str], ...] = (
    ("Rozpočtové brzdy", "rozpočtových brzd"),
    ("Fiskální pravidla", "fiskální pravidl"),
    ("Schodek", "schodek"),
    ("Pozměňovací návrh", "pozměňovací návrh"),
    ("První čtení", "první čtení"),
    ("Druhé čtení", "druhé čtení"),
    ("Třetí čtení", "třetí čtení"),
    ("Procedurální návrh", "procedurální návrh"),
    ("Přerušení schůze", "přerušení"),
    ("Senát vrátil zákon", "vrácen senátem"),
    ("Usnesení", "usnesení"),
    ("Ratifikace", "ratifikac"),
    ("Kvorum", "kvorum"),
    ("Výbor", "výbor"),
    ("EET", "EET"),
    ("Lex developer", "lex developer"),
    ("Švarcsystém", "švarcsystém"),
    ("Závislá práce", "závislá práce"),
    ("Rada ČT", "Rada ČT"),
    ("Landsmanšaft", "landsmanšaft"),
    ("Harmonizace s EU", "harmonizac"),
    ("Příspěvek na mobilitu", "příspěvek na mobilitu"),
    ("OZP", "OZP"),
    ("Minimální záloha", "minimální záloha"),
    ("Penzijní spoření", "penzijní spoření"),
    ("Investiční fondy", "investiční fond"),
    ("Podpora bydlení", "podpoře bydlení"),
    ("Státní vyznamenání", "státní vyznamenání"),
    ("Úřad práce", "Úřad práce"),
    ("Mimořádná schůze", "mimořádn"),
)

def slovnicek_display_term(label: str) -> str:
    """Zobrazitelný pojem bez úvodního „Co je …“ a koncového „?“."""
    text = label.strip()
    for prefix in ("Co jsou ", "Co je ", "Co je to "):
        if text.startswith(prefix):
            text = text[len(prefix) :]
            break
    return text.rstrip("?").strip()


_ABBREV_PAREN = re.compile(r"^\([^)]+\)$")


def _is_acronym_token(token: str) -> bool:
    """Zkratka typu EET, NKÚ, ČT (všechna písmena velká)."""
    letters = [c for c in token if c.isalpha()]
    return len(letters) >= 2 and all(c.isupper() for c in letters)


def slovnicek_term_label(term: str) -> str:
    """Popisek ve Švejkově slovníčku: zkratky beze změny, ostatní malými."""
    text = term.strip()
    if not text or _ABBREV_PAREN.match(text):
        return text
    return " ".join(
        part if _is_acronym_token(part) else part.lower() for part in text.split()
    )


def slovnicek_anchor(question: str) -> str:
    """URL kotva z pojmu ve slovníčku (např. „obstrukce“ → obstrukce)."""
    text = slovnicek_display_term(question).lower()
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(c for c in normalized if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")


def slovnicek_term_slug(term: str) -> str:
    """Slug pro `/slovnicek/{slug}/` — jako `slovnicek_anchor`, aliasy míří na kanonickou stránku."""
    return slovnicek_canonical_slug(slovnicek_anchor(term))


# Švejkův slovníček: panel vpravo na webu (pojem → vysvětlení).
SLOVNIČEK: tuple[tuple[str, str], ...] = (
    ("pozměňovací návrh", "Chvíle, kdy někdo řekne: „Já bych to napsal trochu jinak.“"),
    ("první čtení", "Rozhoduje se, jestli má zákon pokračovat dál, nebo skončit dřív, než začne."),
    ("druhé čtení", "Začíná vrtání v detailech a přepisování jednotlivých částí zákona."),
    (
        "třetí čtení",
        "Třetí čtení je závěrečné hlasování o zákonu ve Sněmovně. Nové změny už navrhovat nejde, "
        "poslanci hlasují o pozměňovacích návrzích z druhého čtení a pak o celém zákonu. "
        "Když projde, míří do Senátu a potom k prezidentovi.",
    ),
    ("procedurální návrh", "Neřeší se zákon, ale způsob, jak se o něm bude mluvit."),
    (
        "obstrukce",
        "Obstrukce znamená zdržování jednání, nejčastěji dlouhými projevy nebo opakovanými "
        "procedurálními návrhy. Cílem je oddálit hlasování, ne vyhrát debatu argumentem. "
        "Ve Sněmovně se o ní mluví, když opozice chce zpomalit zákon.",
    ),
    ("přerušení schůze", "Poslanci si dali pauzu a slíbili, že se k tomu vrátí."),
    (
        "legislativní nouze",
        "Legislativní nouze je zvláštní režim pro opravdu spěšné zákony. Vyhlašuje ji předseda "
        "Sněmovny na návrh vlády, a jen za mimořádných okolností, třeba když hrozí velké škody "
        "nebo je ohrožena bezpečnost. Zákon pak přeskočí první čtení a třetí může přijít hned po druhém.",
    ),
    ("zkrácení lhůty", "Poslanci si zkrátí čas na přípravu dalšího kola, zákon jde dál rychleji."),
    (
        "rafinérská marže",
        "Rozdíl mezi cenou ropy, kterou rafinérie koupí, a cenou paliva, které prodá. Když palivo zdraží víc než ropa, marže roste.",
    ),
    (
        "firemní dluhopis",
        "Půjčka firmě. Koupíte papír, firma slíbí vrátit peníze i s úrokem. Když nesplatí, můžete o peníze přijít, klidně o všechny.",
    ),
    ("garanční výbor", "Výbor, který má zákon na starosti a připraví ho na další hlasování."),
    ("veto", "Když Senát nebo prezident zákon vrátí, aby si ho poslanci ještě jednou rozmysleli."),
    ("mimořádná schůze", "Schůze svolaná mimo běžný program, když něco spěchá nebo se někdo hodně rozčílí."),
    (
        "interpelace",
        "Interpelace je část jednání, kdy poslanci kladou otázky ministrům a premiérovi. "
        "Vláda má odpovídat, i když odpověď někdy míjí položenou otázku. "
        "Lidsky řečeno: čas na veřejné vysvětlování.",
    ),
    (
        "oprávněný zájem",
        "Důvod, který musíte prokázat, když chcete nahlédnout do údajů, které už nejsou veřejné. "
        "Nestačí zvědavost, potřebujete věcný důvod.",
    ),
    (
        "skutečný majitel",
        "Člověk, který firmu ve skutečnosti vlastní nebo ovládá, i když na papíře stojí někdo jiný nebo další firma.",
    ),
    ("důvěra vládě", "Hlasování, jestli má vláda podporu většiny poslanců."),
    ("nedůvěra vládě", "Pokus vládu poslat do politického důchodu dřív, než odejde sama."),
    ("koalice", "Strany, které spolu vládnou a snaží se najít společnou řeč."),
    ("opozice", "Strany, které nevládnou a hlídají, jestli vláda nevaří z cizích peněz příliš odvážně."),
    ("Senát", "Druhá komora Parlamentu. Kontroluje zákony, které schválila Sněmovna."),
    (
        "veto Senátu",
        "Senát zákon zamítne, nebo ho vrátí se změnami. U běžných zákonů ho poslanci můžou "
        "přehlasovat 101 hlasy, u ústavních ne.",
    ),
    ("veto prezidenta", "Když prezident zákon vrátí poslancům s tím, aby si ho ještě jednou rozmysleli."),
    ("rozpočtové brzdy", "Pravidla v zákoně o rozpočtové odpovědnosti, která státu připomínají šlápnout na brzdu, když se moc zadlužuje."),
    ("fiskální pravidla", "Pravidla, která mají státu připomínat, že kreditka není bezedná."),
    ("schodek", "Když stát utratí víc, než vybere. Něco jako když hospoda jede na sekeru."),
    ("EET", "Elektronická evidence tržeb: podnikatelé hlásí státu, kolik utržili. Původní EET běžela v letech 2016 až 2020, nová verze platí od ledna 2027."),
    ("elektronická evidence tržeb", "Systém, kterým podnikatelé hlásí státu své tržby. Původní EET běžela v letech 2016 až 2020, nová verze platí od ledna 2027."),
    ("šedá ekonomika", "Peníze a podnikání, které stát oficiálně nevidí, hlavně kvůli nehlášeným tržbám."),
    (
        "švarcsystém",
        "Když člověk dělá práci jako zaměstnanec, ale na papíře je živnostník. Firma šetří na odvodech, člověk přijde o jistoty.",
    ),
    (
        "závislá práce",
        "Práce, která vypadá jako zaměstnání: někdo řídí, kontroluje a určuje, co a kdy se dělá. Od toho se odvíjí, jestli jste zaměstnanec.",
    ),
    ("závěrečné hlasování", "Poslední hlasování o zákonu ve Sněmovně. Pak jde zákon do Senátu a potom k prezidentovi."),
    ("usnesení", "Stanovisko nebo rozhodnutí sněmovny. Nejde o zákon."),
    (
        "ratifikace",
        "Ratifikace je konečné potvrzení mezinárodní smlouvy prezidentem. U důležitých smluv "
        "k tomu potřebuje souhlas Sněmovny i Senátu, bez něj ji ratifikovat nesmí. Poslanci "
        "o souhlasu hlasují podobně jako o zákonu, jen bez pozměňovacích návrhů.",
    ),
    ("Dozimetr", "Korupční kauza v pražském dopravním podniku. Policie ji odhalila v roce 2022, od roku 2025 ji řeší soud."),
    ("superdávka", "Jedna sociální dávka, která spojila čtyři dřívější dávky pro lidi s nízkými příjmy. Platí od října 2025."),
    ("NKÚ", "Nejvyšší kontrolní úřad. Kontroluje, jak stát hospodaří s veřejnými penězi."),
    ("VZP", "Největší česká zdravotní pojišťovna."),
    (
        "OZP",
        "OZP znamená osoba se zdravotním postižením. Ve Sněmovně se zkratka objevuje u dávek, "
        "průkazů a příspěvků na péči nebo mobilitu. Nejde o Oborovou zdravotní pojišťovnu, "
        "to je něco jiného.",
    ),
    ("landsmanšaft", "Organizace sdružující část sudetských Němců a jejich potomků po poválečném vysídlení."),
    ("Rada ČT", "Skupina, která dohlíží na Českou televizi a vybírá její vedení."),
)


# Švejkův překladač z poslanečtiny: pro rubriky a sociální sítě.
POSLANECINY_PREKLAD: tuple[tuple[str, str], ...] = (
    ("První čtení", "Ještě se nic nerozhodlo"),
    ("Druhé čtení", "Teď se vrtá v paragrafech"),
    ("Třetí čtení", "Poslední šance, pak ano nebo ne"),
    ("Procedurální návrh", "Hádka o tom, jak se budou hádat"),
    ("Přerušení schůze", "Pauza"),
    ("Senát vrátil zákon", "Senát řekl: zkuste to ještě jednou"),
    ("Usnesení", "Vzkaz"),
    ("Interpelace", "Vysvětlování ministrů"),
    ("Výbor", "Menší sněmovna"),
    ("Střet zájmů", "Když politik řeší vlastní byznys"),
    ("Rozpočtové brzdy", "Brzda na státní kreditku"),
    ("Fiskální pravidla", "Pravidla, že kreditka není bezedná"),
    ("Schodek", "Utratili víc, než vybrali"),
    ("Kvorum", "Málo poslanců v sále, hlasovat nejde"),
    ("Lex developer", "Zákon pro velké stavitele"),
    ("EET", "Účtenka hlásí státu každou korunu"),
    ("Odročení", "Dneska už ne"),
)


def slovnicek_box() -> tuple[tuple[str, str], ...]:
    return SLOVNIK_BOX


def slovnicek_entries() -> tuple[tuple[str, str], ...]:
    return SLOVNIČEK


def poslaneciny_entries() -> tuple[tuple[str, str], ...]:
    return POSLANECINY_PREKLAD


def glossary_entries() -> tuple[tuple[str, str], ...]:
    return GLOSSARY


# ---------------------------------------------------------------------------
# Stránky pojmů /slovnicek/{slug}/ — SEO rozšíření
# ---------------------------------------------------------------------------

# Pojmy, které sdílí jednu stránku: alias slug → kanonický slug.
# Alias zůstává v SLOVNIČEK kvůli značkování textů, ale vlastní stránku nemá
# (na staré URL se exportuje přesměrování).
SLOVNICEK_SLUG_ALIASES: dict[str, str] = {
    "elektronicka-evidence-trzeb": "eet",
}


# Rozšířený obsah pro nejhledanější pojmy (podle Google Search Console, 11/2026).
# Klíč = kanonický slug (meta description je zvlášť v SLOVNICEK_META). Pole:
#   title    – volitelný vlastní <title> (bez „| Poslušně hlásím“)
#   sections – (nadpis-otázka, odstavec); jdou i do FAQ JSON-LD
#   related  – pojmy ze SLOVNIČEK pro „Souvisí s tím“
SLOVNICEK_DETAIL: dict[str, dict] = {
    "ozp": {
        "title": "OZP: co znamená zkratka, průkaz TP, ZTP a ZTP/P",
        "sections": (
            (
                "Co znamená zkratka OZP?",
                "OZP je osoba se zdravotním postižením. Zkratku uvidíte v inzerátech práce, "
                "na úřadech, u dávek i ve sněmovních tiscích. Stejnou zkratku používá i Oborová "
                "zdravotní pojišťovna, ale ve Sněmovně a v pracovních inzerátech jde skoro vždy "
                "o osobu se zdravotním postižením.",
            ),
            (
                "Jaký je rozdíl mezi TP, ZTP a ZTP/P?",
                "Jsou to tři stupně průkazu osoby se zdravotním postižením, který vydává Úřad práce. "
                "TP je pro těžce postižené, ZTP pro zvlášť těžce postižené a ZTP/P pro zvlášť těžce "
                "postižené, kteří potřebují průvodce. Podle stupně má držitel nárok například na "
                "vyhrazené místo k sezení (už od TP), MHD zdarma a slevu na jízdném (od ZTP). "
                "Parkovací průkaz nevydává Úřad práce, ale obec, a jen držitelům ZTP a ZTP/P.",
            ),
            (
                "Co znamená „vhodné pro OZP“ v inzerátu?",
                "Že práci zvládne i člověk se zdravotním omezením. Pro zaměstnání se za OZP považují "
                "lidé uznaní invalidními (v kterémkoli ze tří stupňů) a lidé, které úřad uznal za "
                "zdravotně znevýhodněné. Firmy s více než 25 zaměstnanci musí zaměstnávat aspoň 4 % "
                "lidí se zdravotním postižením, nebo místo toho odebírat výrobky a služby od firem, "
                "kde lidé se zdravotním postižením tvoří většinu zaměstnanců, případně zaplatit "
                "odvod státu. Způsoby jde kombinovat.",
            ),
            (
                "Jaké dávky se OZP týkají?",
                "Nejčastěji příspěvek na mobilitu, příspěvek na zvláštní pomůcku a příspěvek na péči. "
                "O jejich výši a podmínkách rozhoduje zákon, takže se k nim Sněmovna pravidelně vrací, "
                "typicky při valorizaci nebo při změnách sociálních dávek.",
            ),
        ),
        "related": ("superdávka",),
    },
    "interpelace": {
        "title": "Interpelace: co to je a co znamená interpelovat",
        "sections": (
            (
                "Co znamená interpelovat?",
                "Interpelovat znamená veřejně se zeptat člena vlády na něco, co spadá do jeho "
                "práce. Právo interpelovat má podle Ústavy každý poslanec a ministr musí odpovědět. "
                "Je to jeden z hlavních nástrojů, kterými Sněmovna kontroluje vládu.",
            ),
            (
                "Jak probíhají ústní interpelace?",
                "Ve Sněmovně mají vyhrazený čas, ve čtvrtek odpoledne. Nejdřív přijdou na řadu "
                "otázky na premiéra, potom na ostatní ministry. Pořadí poslanců se losuje, takže se často stane, "
                "že na dotaz nedojde, nebo že ministr zrovna chybí a odpoví písemně.",
            ),
            (
                "Co je písemná interpelace?",
                "Poslanec pošle otázku ministrovi písemně a ten má na odpověď 30 dní. Když poslance "
                "odpověď neuspokojí, může ji dát Sněmovně k projednání a ta může s odpovědí vyslovit "
                "nesouhlas. Ministr pak musí do 30 dní napsat novou odpověď. Jiný trest nehrozí, "
                "ale je to veřejná výtka.",
            ),
        ),
        "related": ("opozice", "koalice", "nedůvěra vládě"),
    },
    "ratifikace": {
        "title": "Ratifikace: co to je a co znamená ratifikovat smlouvu",
        "sections": (
            (
                "Co znamená ratifikovat?",
                "Ratifikovat znamená definitivně potvrdit mezinárodní smlouvu, kterou vláda "
                "vyjednala a podepsala. Teprve po ratifikaci je pro Česko závazná. Samotný podpis "
                "ministra je jen slib, že se o smlouvě bude doma rozhodovat.",
            ),
            (
                "Kdo smlouvu ratifikuje?",
                "Prezident. U důležitých smluv, třeba když upravují práva a povinnosti lidí, jde "
                "o spojenectví nebo mír, o členství v mezinárodní organizaci, o obecná hospodářská "
                "pravidla nebo o věci, které jinak musí řešit zákon, ale smí ratifikovat jen se "
                "souhlasem obou komor Parlamentu. Proto o nich hlasuje Sněmovna i Senát.",
            ),
            (
                "Jak o ratifikaci hlasuje Sněmovna?",
                "Poslanci smlouvu nemůžou přepsat, protože ji vyjednaly dva nebo víc států. Můžou jen "
                "souhlasit, nesouhlasit nebo rozhodnutí odložit. Obvykle stačí většina přítomných "
                "poslanců. Smlouvy, které přenášejí pravomoci na mezinárodní organizaci, potřebují "
                "tři pětiny všech poslanců, tedy 120, a tři pětiny přítomných senátorů.",
            ),
        ),
        "related": ("Senát", "usnesení"),
    },
    "prvni-cteni": {
        "sections": (
            (
                "Co se v prvním čtení děje?",
                "Navrhovatel zákon představí a poslanci debatují o jeho smyslu, ne o detailech. "
                "Pozměňovací návrhy se v prvním čtení podávat nedají. Na konci Sněmovna hlasuje, "
                "jestli zákon zamítne, vrátí k dopracování, nebo ho přikáže výborům.",
            ),
            (
                "Co následuje po prvním čtení?",
                "Zákon jde do garančního výboru, případně i do dalších výborů. Ty mají na jeho "
                "projednání obvykle 60 dní a mohou navrhnout změny. Pak přichází druhé čtení.",
            ),
            (
                "Může zákon projít už v prvním čtení?",
                "Ano. Když spěchá nebo je jednoduchý, může Sněmovna souhlasit s tím, že ho schválí "
                "hned v prvním čtení. Stačí ale, aby proti tomu do konce obecné rozpravy vznesly "
                "námitku dva poslanecké kluby nebo 50 poslanců. U ústavních zákonů a státního "
                "rozpočtu tahle zkratka vůbec nejde.",
            ),
        ),
        "related": ("druhé čtení", "třetí čtení", "garanční výbor", "zkrácení lhůty"),
    },
    "druhe-cteni": {
        "sections": (
            (
                "Co se ve druhém čtení děje?",
                "Navrhovatel zákon znovu představí a zpravodaj řekne, jaké změny doporučil výbor. "
                "Pak proběhne obecná rozprava a podrobná, ve které můžou poslanci podávat další "
                "pozměňovací návrhy. Ve druhém čtení se o nich ještě nehlasuje, jen se sbírají.",
            ),
            (
                "Proč druhé čtení trvá dlouho?",
                "Protože do podrobné rozpravy se může přihlásit kdokoli a návrhů může být desítky. "
                "Opozice tu často zdržuje, aby se zákon nedostal ke hlasování. Druhé čtení je proto "
                "jedním z oblíbených míst obstrukce.",
            ),
            (
                "Co následuje po druhém čtení?",
                "Garanční výbor posoudí všechny pozměňovací návrhy a doporučí, jak o nich hlasovat. "
                "Třetí čtení může začít obvykle nejdřív 14 dní poté, co poslanci návrhy dostanou.",
            ),
        ),
        "related": ("první čtení", "třetí čtení", "pozměňovací návrh", "obstrukce"),
    },
    "treti-cteni": {
        "sections": (
            (
                "Co se ve třetím čtení ještě smí měnit?",
                "Skoro nic. Jde jen opravit chyby, posunout datum účinnosti, sladit text s už "
                "podanými pozměňovacími návrhy, nebo navrhnout, ať se druhé čtení zopakuje. Hlasuje "
                "se o pozměňovacích návrzích z druhého čtení a nakonec o zákonu jako celku.",
            ),
            (
                "Kolik hlasů zákon potřebuje?",
                "Běžný zákon potřebuje většinu přítomných poslanců. Ústavní zákon potřebuje tři "
                "pětiny všech poslanců, tedy aspoň 120 hlasů.",
            ),
            (
                "Kam jde zákon po třetím čtení?",
                "Do Senátu, který má 30 dní. Senát ho může schválit, zamítnout, vrátit s úpravami, "
                "nebo se nevyjádřit (pak platí, že souhlasí). Potom zákon podepisuje prezident, "
                "který ho může vetovat.",
            ),
        ),
        "related": ("druhé čtení", "závěrečné hlasování", "Senát", "veto"),
    },
    "obstrukce": {
        "title": "Obstrukce: co to je a co znamená obstruovat",
        "sections": (
            (
                "Co znamená obstruovat?",
                "Obstruovat znamená zdržovat. Ve Sněmovně jde o to, aby se o zákonu nehlasovalo, "
                "nebo aby se hlasovalo co nejpozději. Je to legální nástroj, hlavně opozice, který "
                "nepotřebuje většinu. Stačí čas a vytrvalost.",
            ),
            (
                "Jak obstrukce vypadá?",
                "Nejčastěji jsou to dlouhé projevy. Přednostní právo mají hlavně ministři, předsedové "
                "klubů a vedení Sněmovny. Od září 2026 ale předsedové klubů můžou mimo rozpravu mluvit "
                "nanejvýš 30 minut a jen jednou za bod, bez limitu zůstali jen členové vlády. Dalšími "
                "prostředky jsou opakované procedurální návrhy, žádosti o přestávku na poradu klubu "
                "nebo spory o program schůze.",
            ),
            (
                "Jak se dá obstrukce ukončit?",
                "Většina může omezit délku a počet vystoupení, pevně zařadit bod na konkrétní čas "
                "nebo jednat déle do noci (třetí čtení ale ani tak ne po 21. hodině). Od září 2026 "
                "může výjimečně určit i čas hlasování, rozprava pak skončí, i když jsou přihlášení "
                "další řečníci. Každý takový krok se ale musí odhlasovat, a to zase stojí čas.",
            ),
        ),
        "related": ("procedurální návrh", "legislativní nouze", "opozice", "druhé čtení"),
    },
    "veto": {
        "title": "Veto: co to je a co znamená vetovat zákon",
        "sections": (
            (
                "Co znamená vetovat zákon?",
                "Vetovat znamená odmítnout podepsat nebo schválit zákon a vrátit ho zpět. "
                "U běžných zákonů je veto jen odkladné. Zákon tím nekončí, jen se o něm musí ve Sněmovně "
                "hlasovat znovu. Výjimkou jsou ústavní a volební zákony, ty bez souhlasu Senátu "
                "neprojdou.",
            ),
            (
                "Kolik hlasů je potřeba k přehlasování veta?",
                "Nadpoloviční většina všech poslanců, tedy aspoň 101 hlasů. Nezáleží na tom, kolik "
                "poslanců je zrovna v sále. Proto je přehlasování veta pro vládu těžší než běžné "
                "schválení zákona.",
            ),
            (
                "Jak se liší veto Senátu a veto prezidenta?",
                "Senát může zákon zamítnout, nebo ho vrátit s pozměňovacími návrhy. Ty může "
                "Sněmovna přijmout běžnou většinou. Prezident může zákon vrátit do 15 dnů od "
                "doručení, ale ústavní zákony vetovat nesmí.",
            ),
        ),
        "related": ("veto Senátu", "veto prezidenta", "Senát", "třetí čtení"),
    },
    "superdavka": {
        "title": "Superdávka: co to je, které dávky slučuje a jaký je zákon",
        "sections": (
            (
                "Které dávky superdávka slučuje?",
                "Příspěvek na živobytí, doplatek na bydlení, příspěvek na bydlení a přídavek na "
                "dítě. Místo čtyř různých žádostí a čtyř výpočtů je jedna žádost a jeden výpočet "
                "podle příjmů a nákladů celé domácnosti. Vyplácí ji Úřad práce.",
            ),
            (
                "Jak se superdávka úředně jmenuje?",
                "Dávka státní sociální pomoci, podle zákona č. 151/2025 Sb. „Superdávka“ je "
                "novinářská přezdívka, kterou dnes používají i politici.",
            ),
            (
                "Jaký je stav zákona o superdávce?",
                "Zákon schválila ještě Fialova vláda a platí od října 2025. Přechod lidí, kteří "
                "dostávali staré dávky, se odložil na červenec 2026. Podoba superdávky se ale mění "
                "podle toho, kdo vládne, a další úpravy, o kterých Sněmovna jedná, sledujeme ve "
                "vydáních níže.",
            ),
        ),
        "related": ("OZP", "schodek", "fiskální pravidla"),
    },
    "eet": {
        "title": "EET 2.0: co to je, od kdy platí a koho se týká",
        "sections": (
            (
                "Od kdy platí EET 2.0?",
                "Od 1. ledna 2027, pro všechny obory najednou (zákon č. 180/2026 Sb.). Leden je "
                "podle Finanční správy pilotní, evidovat se ale má už od prvního dne.",
            ),
            (
                "Koho se EET týká?",
                "Živnostníků i firem, kterým zákazník platí osobně nebo v provozovně: hotově, "
                "kartou, QR kódem nebo třeba poukázkou. Nerozhoduje obor, ale způsob placení. "
                "Převody a faktury placené na dálku se neevidují. Povinná papírová účtenka se "
                "nevrací.",
            ),
            (
                "Kdo EET mít nemusí?",
                "Živnostníci v prvním pásmu paušální daně, kteří měli za rok 2026 příjmy nejvýš "
                "1 milion korun, se můžou z evidence vyvázat. Říká se tomu EET OFF, stojí 1 400 "
                "korun měsíčně navíc a pro rok 2027 se jde přihlásit jen do 11. ledna. Zákon "
                "vyjímá i některé tržby, třeba z prodejních automatů nebo z předvánočního "
                "prodeje kaprů.",
            ),
            (
                "Jak fungovala první EET?",
                "Od prosince 2016 se týkala restaurací a hotelů, od března 2017 obchodů. Pokladna "
                "poslala údaje o tržbě finanční správě a na účtenku se vytiskl kód, kterým šlo "
                "účtenku ověřit. Další vlny pro řemeslníky, stánkaře a ostatní podnikatele se "
                "odkládaly, nejdřív kvůli Ústavnímu soudu, pak kvůli covidu. V roce 2020 byla "
                "evidence pozastavena a od roku 2023 zrušena.",
            ),
        ),
        "related": ("šedá ekonomika", "švarcsystém"),
    },
    "pozmenovaci-navrh": {
        "title": "Pozměňovací návrh: co to je a jak se o něm hlasuje",
        "sections": (
            (
                "Co je pozměňovací návrh?",
                "Je to konkrétní úprava projednávaného zákona. Může z něj něco vypustit, něco "
                "přidat nebo něco přepsat. Nejde o obecné přání, ale o přesné znění: který "
                "paragraf se mění a jak má nově vypadat. Dokud o něm Sněmovna nehlasuje, je to "
                "jen návrh, ne platná změna.",
            ),
            (
                "Kdo může pozměňovací návrh podat a kdy?",
                "Kterýkoli poslanec, hlavně ve druhém čtení v podrobné rozpravě. Text obvykle "
                "předem zveřejní v elektronické podobě a v rozpravě se k němu přihlásí. Změny "
                "může navrhnout i výbor, který zákon projednává, a poslanci můžou své návrhy "
                "podávat už tam. V prvním čtení se pozměňovací návrhy podávat nedají a ve třetím "
                "jde jen o opravy chyb a úpravy, které z podaných návrhů vyplývají.",
            ),
            (
                "Jak se o pozměňovacích návrzích hlasuje?",
                "Až ve třetím čtení. Garanční výbor předtím ke každému návrhu řekne, jestli ho "
                "doporučuje, a navrhne pořadí hlasování. Sněmovna nejdřív hlasuje o návrzích "
                "na zamítnutí zákona, pak o jednotlivých pozměňovacích návrzích a nakonec "
                "o zákonu jako celku. K přijetí návrhu obvykle stačí většina přítomných poslanců.",
            ),
            (
                "Co je přílepek?",
                "Pozměňovací návrh, který s projednávaným zákonem věcně nesouvisí, třeba změna "
                "daní schovaná v zákoně o myslivosti. Ústavní soud v roce 2007 rozhodl, že "
                "takový postup odporuje Ústavě, protože obchází řádné projednání ve třech "
                "čteních. Poslanci se o přílepky přesto občas pokoušejí.",
            ),
        ),
        "related": ("druhé čtení", "třetí čtení", "garanční výbor", "závěrečné hlasování"),
    },
    "garancni-vybor": {
        "title": "Garanční výbor: co to je a co dělá se zákonem",
        "sections": (
            (
                "Co je garanční výbor?",
                "Sněmovní výbor, který má konkrétní zákon na starosti od prvního do třetího "
                "čtení. Určuje ho Sněmovna na konci prvního čtení, obvykle podle tématu: "
                "státní rozpočet jde do rozpočtového výboru, trestní zákony do ústavně-právního. "
                "Zákon můžou dostat i další výbory, garanční je ale vždy jen jeden.",
            ),
            (
                "Co garanční výbor se zákonem dělá?",
                "Po prvním čtení ho projedná, obvykle do 60 dní, a doporučí Sněmovně, jestli ho "
                "schválit a s jakými změnami. Po druhém čtení se k zákonu vrací: ke každému "
                "podanému pozměňovacímu návrhu řekne, jestli ho doporučuje, a navrhne pořadí "
                "hlasování. Ve třetím čtení pak zpravodaj výboru u každého hlasování připomíná, "
                "jak se k návrhu výbor postavil.",
            ),
            (
                "Musí garanční výbor zákon vždycky projednat?",
                "Zpravidla ano, ale jsou výjimky. Ve druhém čtení může padnout návrh, aby se "
                "výbor zákonem po druhém čtení už nezabýval, a Sněmovna pak jde rovnou do třetího "
                "čtení. Zablokovat to může námitka dvou poslaneckých klubů nebo 20 poslanců. "
                "Menšina aspoň pětiny členů výboru může navíc sepsat vlastní oponentní zprávu.",
            ),
        ),
        "related": ("první čtení", "druhé čtení", "pozměňovací návrh", "zkrácení lhůty"),
    },
    "schodek": {
        "title": "Schodek rozpočtu: co to je a jak ho stát financuje",
        "sections": (
            (
                "Co je schodek státního rozpočtu?",
                "Schodek, odborně deficit, je rozdíl mezi tím, co stát za rok utratí, a tím, "
                "co vybere na daních a dalších příjmech. Když jsou výdaje vyšší, chybějící "
                "peníze si stát musí půjčit. Opakem schodku je přebytek.",
            ),
            (
                "Jak se schodek financuje?",
                "Stát vydá státní dluhopisy a půjčí si od bank, fondů i lidí. Schodek se tak "
                "přičte ke státnímu dluhu a z dluhu se platí úroky, které jsou výdajem dalších "
                "rozpočtů. Rozpočet na rok 2027 počítá s výdaji na státní dluh skoro 130 miliard "
                "korun.",
            ),
            (
                "Kdo o schodku rozhoduje?",
                "Návrh rozpočtu podává vláda a schvaluje ho jen Poslanecká sněmovna, Senát o něm "
                "nehlasuje. Příjmy, výdaje a schodek Sněmovna schvaluje už v prvním čtení a "
                "potom je měnit nesmí, pozměňovací návrhy jen přesouvají peníze mezi kapitolami. "
                "Rozpočet na rok 2027 se schodkem 386 miliard korun Sněmovna schválila 2. 12. 2026.",
            ),
            (
                "Jaký je rozdíl mezi schodkem rozpočtu a schodkem veřejných financí?",
                "Schodek státního rozpočtu se týká jen státní pokladny. Schodek veřejných financí "
                "zahrnuje i obce, kraje, zdravotní pojišťovny a další veřejné instituce a sleduje "
                "ho Evropská unie. Podle evropských pravidel by neměl přesáhnout 3 % HDP.",
            ),
        ),
        "related": ("fiskální pravidla", "rozpočtové brzdy", "první čtení", "pozměňovací návrh"),
    },
    "zaverecne-hlasovani": {
        "title": "Závěrečné hlasování: jak Sněmovna schvaluje zákon",
        "sections": (
            (
                "Co je závěrečné hlasování?",
                "Poslední hlasování o zákonu ve Sněmovně, kterým končí třetí čtení. Předsedající "
                "se ptá, jestli Sněmovna vyslovuje souhlas s návrhem zákona ve znění přijatých "
                "pozměňovacích návrhů. Předtím se hlasuje o případných návrzích na zamítnutí "
                "a o jednotlivých pozměňovacích návrzích.",
            ),
            (
                "Kolik hlasů zákon v závěrečném hlasování potřebuje?",
                "Sněmovna se může usnášet, když je v sále aspoň třetina poslanců, tedy 67. "
                "Běžný zákon potřebuje souhlas většiny přítomných, při plném sále tedy 101 hlasů, "
                "při poloprázdném méně. Ústavní zákon potřebuje aspoň 120 hlasů bez ohledu na "
                "počet přítomných. Každý poslanec může hned po hlasování vznést námitku, třeba "
                "kvůli chybě hlasovacího zařízení, a Sněmovna pak může hlasování zopakovat.",
            ),
            (
                "Co se děje po závěrečném hlasování?",
                "Schválený zákon jde do Senátu, který na něj má 30 dní, a potom k prezidentovi. "
                "Výjimkou je státní rozpočet, ten Senát neprojednává. Platit začne zákon až "
                "vyhlášením ve Sbírce zákonů a účinný je od data, které v něm stojí.",
            ),
        ),
        "related": ("třetí čtení", "pozměňovací návrh", "Senát", "veto prezidenta"),
    },
    "veto-prezidenta": {
        "title": "Veto prezidenta: kdy prezident vrací zákon a co dál",
        "sections": (
            (
                "Co je veto prezidenta?",
                "Prezident může zákon, který prošel Sněmovnou a Senátem, místo podpisu vrátit "
                "Sněmovně. Musí to udělat do 15 dnů od chvíle, kdy mu byl zákon postoupen, "
                "a připojit odůvodnění. Ústavní zákony vetovat nesmí.",
            ),
            (
                "Jak Sněmovna veto prezidenta přehlasuje?",
                "O vráceném zákonu hlasuje Sněmovna znovu, nejdřív 10 dní po jeho doručení "
                "poslancům. Pozměňovací návrhy už nejsou přípustné a Senát znovu nehlasuje. "
                "Když pro zákon zvedne ruku aspoň 101 poslanců, tedy nadpoloviční většina všech, "
                "zákon se vyhlásí, jinak přijat nebyl. Takhle Sněmovna v roce 2026 přehlasovala "
                "například veto prezidenta Petra Pavla k volnějším rozpočtovým pravidlům.",
            ),
            (
                "Co když prezident zákon nevrátí ani nepodepíše?",
                "Zákon se po uplynutí 15 dnů vyhlásí i bez jeho podpisu. Prezident ho tedy "
                "nemůže zastavit tím, že ho nechá ležet. Veto je jen odkladné: zákon zdrží a vrátí "
                "do debaty, ale když za ním stojí 101 poslanců, platit začne.",
            ),
        ),
        "related": ("veto", "veto Senátu", "závěrečné hlasování", "Senát"),
    },
    "veto-senatu": {
        "title": "Veto Senátu: zamítnutí, vrácení a přehlasování zákona",
        "sections": (
            (
                "Co může Senát se zákonem udělat?",
                "Na zákon schválený Sněmovnou má Senát 30 dní. Může ho schválit, zamítnout, nebo "
                "vrátit Sněmovně s pozměňovacími návrhy. Když se do 30 dní nevyjádří, nebo "
                "usnesením řekne, že se jím nechce zabývat, platí, že je zákon přijat. Vetem "
                "Senátu se běžně myslí zamítnutí nebo vrácení.",
            ),
            (
                "Jak Sněmovna přehlasuje zamítnutí v Senátu?",
                "Zamítnutý zákon dostane Sněmovna znovu, nejdřív 10 dní po doručení poslancům. "
                "Projde, když pro něj hlasuje nadpoloviční většina všech poslanců, tedy aspoň 101. "
                "Měnit ho už nemůže, hlasuje o stejném znění, které poslala Senátu.",
            ),
            (
                "Co když Senát vrátí zákon s pozměňovacími návrhy?",
                "Sněmovna nejdřív hlasuje o senátní verzi a ke schválení jí stačí většina "
                "přítomných poslanců. Když senátní verzi odmítne, hlasuje o své původní verzi "
                "a potřebuje aspoň 101 hlasů. Když neprojde ani jedna, zákon padá.",
            ),
            (
                "Kdy Senát přehlasovat nejde?",
                "U ústavních zákonů a u zákonů, které musí schválit obě komory, například "
                "volebních. Tam má Senát skutečné právo veta. O státním rozpočtu naopak Senát "
                "vůbec nehlasuje.",
            ),
        ),
        "related": ("Senát", "veto", "veto prezidenta", "třetí čtení"),
    },
    "senat": {
        "title": "Senát ČR: co dělá a jak se podílí na zákonech",
        "sections": (
            (
                "Co je Senát?",
                "Senát je horní komora Parlamentu České republiky. Má 81 senátorů volených na "
                "6 let v jednomandátových obvodech, každé 2 roky se volí třetina z nich. Senátorem "
                "může být občan, kterému je aspoň 40 let. Na rozdíl od Sněmovny Senát nejde rozpustit.",
            ),
            (
                "Jakou roli má Senát u zákonů?",
                "Zákon schválený Sněmovnou putuje do Senátu, který má 30 dní. Může ho schválit, "
                "zamítnout, vrátit se změnami, nebo nechat lhůtu uplynout. U běžných zákonů má "
                "poslední slovo Sněmovna, která ho může přehlasovat 101 hlasy, ústavní a volební "
                "zákony ale bez Senátu neprojdou. Státní rozpočet Senát neprojednává.",
            ),
            (
                "Co dalšího Senát dělá?",
                "Dává souhlas se jmenováním soudců Ústavního soudu, které navrhuje prezident, "
                "a schvaluje důležité mezinárodní smlouvy. Může sám navrhovat zákony. Když je "
                "Sněmovna rozpuštěná, může na návrh vlády přijímat zákonná opatření, která pak "
                "musí potvrdit nová Sněmovna. Vláda se ale Senátu nezodpovídá, důvěru jí "
                "vyslovuje jen Sněmovna.",
            ),
        ),
        "related": ("veto Senátu", "veto", "ratifikace", "Rada ČT"),
    },
    "zkraceni-lhuty": {
        "title": "Zkrácení lhůty: jak Sněmovna zrychlí projednání zákona",
        "sections": (
            (
                "Jaké lhůty se dají zkrátit?",
                "Hlavně dvě. Výbory mají po prvním čtení na projednání zákona 60 dní a Sněmovna "
                "jim tuhle lhůtu může zkrátit. Třetí čtení může začít nejdřív 14 dní poté, co "
                "poslanci dostanou souhrn pozměňovacích návrhů z druhého čtení, a i tuhle lhůtu "
                "jde zkrátit.",
            ),
            (
                "O kolik se lhůty dají zkrátit?",
                "Lhůtu pro výbory může Sněmovna zkrátit až o 30 dní. O víc jen tehdy, když proti "
                "tomu nevznesou námitku dva poslanecké kluby nebo 50 poslanců. Lhůtu před třetím "
                "čtením lze zkrátit nejvýš na 7 dní a návrh musí zaznít ve druhém čtení "
                "v podrobné rozpravě. Ještě rychlejší postup umožňuje jen legislativní nouze.",
            ),
            (
                "Proč se lhůty zkracují?",
                "Aby zákon stihl platit k určitému datu, typicky od 1. ledna, nebo aby Česko "
                "stihlo evropský termín. Opozice zkracování často kritizuje, protože ubírá čas na "
                "čtení návrhů a přípravu změn. Například u zákona o platformové práci zkrátila "
                "Sněmovna v listopadu 2026 lhůtu před třetím čtením na 7 dní.",
            ),
        ),
        "related": ("první čtení", "třetí čtení", "garanční výbor", "legislativní nouze"),
    },
    "legislativni-nouze": {
        "title": "Legislativní nouze: kdy se zákon schvaluje zrychleně",
        "sections": (
            (
                "Kdy se smí legislativní nouze vyhlásit?",
                "Jen za mimořádných okolností: když jsou zásadně ohrožena základní práva "
                "a svobody občanů nebo bezpečnost státu, nebo když státu hrozí značné hospodářské "
                "škody. Vyhlašuje ji předseda Sněmovny na návrh vlády, a to na určitou dobu. "
                "Sněmovna ji může zrušit nebo zkrátit a na každé schůzi posuzuje, jestli důvody "
                "trvají.",
            ),
            (
                "Jak se zákon v legislativní nouzi projednává?",
                "Vláda požádá, aby konkrétní vládní návrh šel do zkráceného jednání, a rozhodne "
                "o tom předseda Sněmovny. První čtení odpadá, výbor dostane pevnou lhůtu a "
                "Sněmovna může vynechat obecnou rozpravu a omezit projevy až na 5 minut. Třetí "
                "čtení může přijít hned po druhém a neplatí ani obvyklé desetidenní lhůty po "
                "vrácení zákona Senátem nebo prezidentem.",
            ),
            (
                "Může se legislativní nouze zneužít?",
                "Může, a proto ji hlídá Ústavní soud. V roce 2011 zrušil část úsporného balíčku, "
                "který Sněmovna schválila v legislativní nouzi bez skutečně mimořádných důvodů. "
                "Využila ji třeba při covidu nebo v roce 2022 u zákonů pro "
                "uprchlíky z Ukrajiny.",
            ),
        ),
        "related": ("zkrácení lhůty", "první čtení", "obstrukce", "Senát"),
    },
    "proceduralni-navrh": {
        "title": "Procedurální návrh: co to je a jak se o něm hlasuje",
        "sections": (
            (
                "Co je procedurální návrh?",
                "Návrh, který neřeší obsah zákona, ale postup jednání. Typicky jde o změnu "
                "pořadu schůze, přerušení bodu, sloučení rozpravy, omezení délky projevů nebo "
                "o to, aby se hlasovalo v určený čas. Poslanec ho může přednést i jako faktickou "
                "poznámku.",
            ),
            (
                "Jak se o procedurálním návrhu hlasuje?",
                "Většinou hned a bez rozpravy, aby se o postupu nedebatovalo déle než o věci "
                "samé. Stačí většina přítomných poslanců. Když je výsledek zjevný, nemusí se "
                "hlasy přesně sčítat, stačí ale jediný poslanec, který přesné sečtení chce.",
            ),
            (
                "Proč se kolem procedurálních návrhů vedou spory?",
                "Protože pořad a čas rozhodují, o čem se vůbec bude hlasovat. Opozice je používá "
                "ke zdržování, koalice k prosazení svých bodů nebo k omezení řečnické doby. Od "
                "září 2026 mají návrhy na změnu pořadu časový limit: na začátku schůze 5 minut, "
                "u poslanců s přednostním právem 30 minut, během schůze 2 a 10 minut.",
            ),
        ),
        "related": ("obstrukce", "přerušení schůze", "mimořádná schůze", "usnesení"),
    },
    "preruseni-schuze": {
        "sections": (
            (
                "Co znamená přerušení schůze?",
                "Schůze Sněmovny se zastaví a pokračuje později, klidně za několik týdnů. Body, "
                "které se nestihly, zůstávají na pořadu a jednání o nich naváže tam, kde skončilo. "
                "Proto se pod číslem jedné schůze někdy jedná i několik měsíců.",
            ),
            (
                "Kdo může přerušení schůze navrhnout?",
                "Předseda poslaneckého klubu nebo předsedající. Sněmovna o tom pak rozhodne "
                "hlasováním bez rozpravy. Přerušit projednávání jednoho bodu může navrhnout "
                "kterýkoli poslanec, třeba aby se k podanému návrhu nejdřív vyjádřil výbor.",
            ),
            (
                "Je přerušení schůze totéž co přestávka?",
                "Ne. Přestávka je krátká pauza během jednacího dne, třeba na poradu poslaneckého "
                "klubu. Přerušení znamená, že schůze pokračuje až jindy. Obojí se dá použít i ke "
                "zdržování jednání.",
            ),
        ),
        "related": ("procedurální návrh", "obstrukce", "mimořádná schůze"),
    },
    "mimoradna-schuze": {
        "sections": (
            (
                "Co je mimořádná schůze?",
                "Schůze Sněmovny, kterou si vyžádají sami poslanci mimo běžný harmonogram. Jednací "
                "řád jí neříká mimořádná, mluví o schůzi svolané na žádost poslanců. Žádost musí "
                "podepsat aspoň pětina všech poslanců, tedy 40, a musí v ní být navržený program.",
            ),
            (
                "Do kdy musí předseda Sněmovny schůzi svolat?",
                "Nejpozději do 10 dní od doručení žádosti, poslanci musí být vyrozuměni aspoň "
                "5 dní předem. Mimořádné schůze nejčastěji iniciuje opozice, aby dostala na "
                "program téma, které vláda řešit nechce. Umí to ale i koalice, například v květnu "
                "2026 kvůli sjezdu landsmanšaftu v Brně.",
            ),
            (
                "Proč mimořádné schůze často skončí hned na začátku?",
                "Program schůze svolané na žádost poslanců nejde měnit ani doplňovat, Sněmovna "
                "o něm jen hlasuje. Když ho většina neschválí, schůze končí, aniž by se o věci "
                "jednalo. Nic neprojde ani tehdy, když v sále není aspoň 67 poslanců, protože bez "
                "nich Sněmovna nemůže hlasovat.",
            ),
        ),
        "related": ("opozice", "procedurální návrh", "přerušení schůze", "usnesení"),
    },
    "opravneny-zajem": {
        "sections": (
            (
                "Co znamená oprávněný zájem?",
                "Věcný a doložitelný důvod, proč potřebujete přístup k nějakým údajům. Pouhá "
                "zvědavost nestačí. Úřad pak zvažuje, jestli váš důvod převáží ochranu soukromí "
                "lidí, o které jde. Pojem používá řada zákonů, od přístupu do rejstříků až po "
                "ochranu osobních údajů.",
            ),
            (
                "Kde se oprávněný zájem řeší ve Sněmovně?",
                "Hlavně u evidence skutečných majitelů firem. Soudní dvůr EU v roce 2022 rozhodl, "
                "že volný přístup kohokoli do ní příliš zasahuje do soukromí, a Česko veřejný "
                "náhled v prosinci 2025 zavřelo. Novela zákona z roku 2026 počítá s tím, že se "
                "k údajům dostane jen ten, kdo oprávněný zájem prokáže. Evropská pravidla mezi "
                "takové lidi počítají například novináře nebo organizace, které se zabývají bojem "
                "proti praní špinavých peněz.",
            ),
            (
                "Je to totéž co oprávněný zájem v GDPR?",
                "Slovo je stejné, situace jiná. V GDPR je oprávněný zájem jeden z důvodů, proč "
                "smí firma nebo úřad zpracovávat osobní údaje i bez souhlasu, třeba kamerou "
                "chránit svůj majetek. U rejstříků jde o opačnou stranu: vy musíte doložit, proč "
                "chcete údaje vidět.",
            ),
        ),
        "related": ("skutečný majitel",),
    },
    "skutecny-majitel": {
        "title": "Skutečný majitel: co to je a kdo vidí evidenci",
        "sections": (
            (
                "Kdo je skutečný majitel?",
                "Člověk, který firmu nebo jinou právnickou osobu skutečně ovládá nebo z ní má "
                "hlavní prospěch. Nemusí být zapsaný jako společník ani jednatel, často stojí "
                "za řetězem dalších firem nebo za svěřenským fondem. Zákon předpokládá, že "
                "skutečným majitelem je typicky ten, kdo má víc než 25 % hlasů nebo podílu na zisku.",
            ),
            (
                "Co je evidence skutečných majitelů?",
                "Rejstřík, kam firmy musí zapsat, kdo je skutečně ovládá. Vedou ho soudy "
                "a technicky ho spravuje Ministerstvo spravedlnosti. Slouží hlavně proti praní "
                "špinavých peněz, daňovým únikům a střetu zájmů. Kdo se nezapíše, riskuje pokutu "
                "a potíže u veřejných zakázek nebo dotací.",
            ),
            (
                "Proč se skutečný majitel řeší v politice?",
                "Protože ukazuje, kdo opravdu stojí za firmami, které dostávají veřejné peníze, "
                "včetně politiků. Evidence byla dřív z velké části veřejná, Soudní dvůr EU ale "
                "v roce 2022 rozhodl, že volný přístup kohokoli příliš zasahuje do soukromí. Česko "
                "veřejný náhled zavřelo v prosinci 2025 a kdo k údajům smí, řeší Sněmovna "
                "v novele zákona.",
            ),
        ),
        "related": ("oprávněný zájem",),
    },
    "duvera-vlade": {
        "title": "Důvěra vládě: kdy o ni vláda žádá a kolik hlasů potřebuje",
        "sections": (
            (
                "Kdy vláda žádá o důvěru?",
                "Každá nová vláda musí do 30 dnů od jmenování předstoupit před Sněmovnu "
                "a požádat o vyslovení důvěry. O důvěru může vláda požádat i později, když chce "
                "ukázat, že má většinu za sebou. Může ji dokonce spojit s vládním návrhem zákona "
                "a chtít, aby ho Sněmovna projednala do 3 měsíců.",
            ),
            (
                "Kolik hlasů vláda potřebuje?",
                "Stačí nadpoloviční většina přítomných poslanců. Hlasuje se podle jmen: "
                "předsedající čte jména poslanců a každý nahlas odpoví, jestli je pro, proti, "
                "nebo se zdržuje.",
            ),
            (
                "Co když vláda důvěru nezíská?",
                "Musí podat demisi a vládne dál v demisi, dokud nevznikne nová. Když neuspěje "
                "ani druhá vláda, jmenuje prezident premiéra na návrh předsedy Sněmovny, a když "
                "neuspěje ani ta třetí, může prezident Sněmovnu rozpustit. Důvěru nezískala "
                "například první vláda Andreje Babiše v lednu 2018.",
            ),
        ),
        "related": ("nedůvěra vládě", "koalice", "opozice"),
    },
    "neduvera-vlade": {
        "title": "Vyslovení nedůvěry vládě: kolik hlasů je potřeba",
        "sections": (
            (
                "Kdo může návrh na vyslovení nedůvěry podat?",
                "Písemně aspoň 50 poslanců. Předseda Sněmovny pak musí neprodleně svolat schůzi, "
                "na které se o návrhu jedná. Opozice tím často spíš vynutí dlouhou debatu "
                "o vládě, než že by čekala úspěch.",
            ),
            (
                "Kolik hlasů je k vyslovení nedůvěry potřeba?",
                "Nadpoloviční většina všech poslanců, tedy aspoň 101, bez ohledu na to, kolik "
                "jich je v sále. Hlasuje se podle jmen, takže je veřejně vidět, jak se kdo "
                "rozhodl. Pokud se nerozpadne vládní většina, nedůvěra neprojde.",
            ),
            (
                "Co se stane, když nedůvěra projde?",
                "Vláda musí podat demisi a prezident ji přijme. Do jmenování nové vlády vládne "
                "v demisi. V historii Česka uspěl návrh na nedůvěru jen jednou, v březnu 2009 "
                "proti vládě Mirka Topolánka, uprostřed českého předsednictví EU.",
            ),
        ),
        "related": ("důvěra vládě", "opozice", "koalice", "interpelace"),
    },
    "koalice": {
        "sections": (
            (
                "Co je vládní koalice?",
                "Spojení stran, které se dohodnou, že spolu sestaví vládu a budou ji ve Sněmovně "
                "podporovat. Potřebují k tomu většinu, tedy aspoň 101 poslanců z 200. Podmínky "
                "spolupráce si obvykle sepíšou v koaliční smlouvě a plány vlády v programovém "
                "prohlášení.",
            ),
            (
                "Kdo tvoří koalici v Poslanecké sněmovně?",
                "Po volbách v roce 2025 vládu Andreje Babiše tvoří ANO, SPD a Motoristé. "
                "Ve volbách získali dohromady 108 mandátů ze 200. V opozici jsou ODS, STAN, "
                "KDU-ČSL, TOP 09 a Piráti.",
            ),
            (
                "Proč koalice hlasuje společně?",
                "Většina zákonů a usnesení projde jen tehdy, když koaliční poslanci hlasují "
                "jednotně. Spory se proto řeší hlavně za zavřenými dveřmi, třeba na koaliční "
                "radě. Když koalice většinu ztratí, vládě hrozí vyslovení nedůvěry.",
            ),
        ),
        "related": ("opozice", "důvěra vládě", "nedůvěra vládě"),
    },
    "opozice": {
        "sections": (
            (
                "Co je opozice?",
                "Strany ve Sněmovně, které nejsou ve vládě ani ji nepodporují. Jejich úkolem je "
                "vládu kontrolovat, kritizovat a nabízet jiná řešení. Po volbách v roce 2025 jsou "
                "v opozici ODS, STAN, KDU-ČSL, TOP 09 a Piráti.",
            ),
            (
                "Jaké nástroje má opozice ve Sněmovně?",
                "Může klást otázky ministrům v interpelacích, svolat mimořádnou schůzi (stačí "
                "40 poslanců) nebo podat návrh na nedůvěru vládě (stačí 50). Dva poslanecké "
                "kluby nebo 50 poslanců můžou zablokovat některé zrychlené postupy, třeba "
                "schválení zákona už v prvním čtení. Pětina členů výboru může sepsat oponentní "
                "zprávu.",
            ),
            (
                "Proč opozice zdržuje?",
                "Protože nemá většinu, a hlasováním proto zákony zastavit nemůže. Zbývá jí čas: "
                "dlouhé projevy, procedurální návrhy a spory o program, kterým se říká obstrukce. "
                "Od září 2026 platí pro část vystoupení časové limity a většina může určit, kdy "
                "se bude hlasovat.",
            ),
        ),
        "related": ("koalice", "obstrukce", "interpelace", "nedůvěra vládě"),
    },
    "rozpoctove-brzdy": {
        "title": "Rozpočtové brzdy: dluhová brzda a výdajové rámce",
        "sections": (
            (
                "Co jsou rozpočtové brzdy?",
                "Pravidla ze zákona o pravidlech rozpočtové odpovědnosti z roku 2017, která mají "
                "bránit tomu, aby se stát zadlužoval bez omezení. Hlavní jsou dvě: dluhová brzda "
                "a výdajový rámec, tedy strop, kolik smí stát v daném roce utratit.",
            ),
            (
                "Jak funguje dluhová brzda?",
                "Hlídá poměr veřejného dluhu k HDP. Když dosáhne 55 %, musí vláda předložit "
                "rozpočet, který vede k udržitelným veřejným financím, a obce, kraje "
                "i zdravotní pojišťovny musí mít vyrovnané rozpočty. V nouzovém stavu, stavu "
                "ohrožení státu nebo válečném stavu se tato opatření neuplatní.",
            ),
            (
                "Kdo rozpočtové brzdy hlídá?",
                "Nezávislá Národní rozpočtová rada, která hodnotí, jestli vláda pravidla "
                "dodržuje, a podává o tom zprávu vládě i Sněmovně. Pravidla ale mění sami "
                "politici: novela z roku 2026 vyřadila z limitů část výdajů na obranu a na velké "
                "dopravní a energetické stavby.",
            ),
        ),
        "related": ("fiskální pravidla", "schodek"),
    },
    "fiskalni-pravidla": {
        "title": "Fiskální pravidla: co to je a proč je stát má",
        "sections": (
            (
                "Co jsou fiskální pravidla?",
                "Pravidla, která omezují, kolik smí stát utrácet a jak moc se smí zadlužit. "
                "Mají zabránit tomu, aby vlády rozdávaly na dluh a účet nechávaly dalším. Část "
                "pravidel je česká, část evropská.",
            ),
            (
                "Jaká fiskální pravidla platí v Česku?",
                "Česká stojí v zákoně o pravidlech rozpočtové odpovědnosti: dluhová brzda na "
                "55 % HDP a výdajový rámec, tedy strop výdajů státního rozpočtu a státních fondů. "
                "Evropská pravidla sledují hlavně schodek veřejných financí do 3 % HDP a dluh do "
                "60 % HDP. Podle nových evropských pravidel z roku 2024 se místo ročního schodku "
                "hlídá hlavně růst výdajů podle víceletého plánu.",
            ),
            (
                "Co když vláda fiskální pravidla poruší?",
                "Česká pravidla nemají pokuty, porušení hlavně veřejně pojmenuje Národní "
                "rozpočtová rada a politicky ho nese vláda. Evropská unie může proti zemi "
                "s příliš vysokým schodkem zahájit řízení o nadměrném schodku. Česko v něm bylo "
                "naposledy v letech 2009 až 2014.",
            ),
        ),
        "related": ("rozpočtové brzdy", "schodek"),
    },
    "seda-ekonomika": {
        "sections": (
            (
                "Co je šedá ekonomika?",
                "Činnost, která je sama o sobě legální, ale tají se před státem, aby se neplatily "
                "daně a odvody. Typicky jde o tržby bez účtenky, práci načerno, výplaty bokem "
                "nebo švarcsystém. Od černé ekonomiky, třeba obchodu s drogami, se liší tím, že "
                "samotné zboží nebo služba zakázané nejsou.",
            ),
            (
                "Jak velká šedá ekonomika je?",
                "Přesně to nikdo neví, protože ji z principu nikdo neeviduje. Statistici ji "
                "odhadují a část dopočítávají do HDP. Odhady se liší podle metody, a proto se "
                "politici o čísla často přou.",
            ),
            (
                "Jak stát šedou ekonomiku omezuje?",
                "Hlavně tím, že vidí víc plateb: kontrolním hlášením k DPH, limitem pro platby "
                "v hotovosti 270 000 Kč za den a evidencí tržeb, která se od ledna 2027 vrací jako "
                "EET 2.0. Dalším nástrojem jsou kontroly inspekce práce.",
            ),
        ),
        "related": ("EET", "švarcsystém", "závislá práce"),
    },
    "svarcsystem": {
        "title": "Švarcsystém: co to je a proč je nelegální",
        "sections": (
            (
                "Co je švarcsystém?",
                "Situace, kdy člověk pracuje jako zaměstnanec, ale firma s ním místo pracovní "
                "smlouvy uzavře obchodní vztah jako s živnostníkem. Firma ušetří na odvodech "
                "a nemusí dodržovat zákoník práce. Název má po jihlavském podnikateli Miroslavu "
                "Švarcovi, který tenhle model rozšířil na začátku 90. let.",
            ),
            (
                "Proč je švarcsystém nelegální?",
                "Závislá práce se podle zákona smí vykonávat jen v pracovním poměru nebo na "
                "dohodu. Když práce nese znaky zaměstnání, jde o nelegální práci, i když si to "
                "obě strany přejí. Pokutu od inspekce práce může dostat firma i pracovník, "
                "firma výrazně vyšší.",
            ),
            (
                "Co pro pracovníka švarcsystém znamená?",
                "Na první pohled víc peněz na ruku, protože živnostník platí nižší odvody. "
                "Zároveň ale nemá placenou dovolenou, náhradu mzdy při nemoci, výpovědní dobu "
                "ani odstupné, a nižší odvody znamenají i nižší důchod. U kurýrů a řidičů "
                "z aplikací mají nová pravidla pro platformovou práci počítat s tím, že jde "
                "o zaměstnance, dokud platforma nedokáže opak.",
            ),
        ),
        "related": ("závislá práce", "šedá ekonomika", "EET"),
    },
    "zavisla-prace": {
        "sections": (
            (
                "Co je závislá práce?",
                "Zákoník práce ji popisuje jako práci ve vztahu nadřízenosti a podřízenosti, "
                "kterou člověk vykonává jménem zaměstnavatele, podle jeho pokynů a osobně. Dělá se "
                "za mzdu nebo plat, na náklady a odpovědnost zaměstnavatele a v pracovní době "
                "na jeho pracovišti, případně jinde, kde se dohodnou.",
            ),
            (
                "Proč na tom záleží?",
                "Závislá práce se smí dělat jen v pracovním poměru nebo na dohodu o provedení "
                "práce či o pracovní činnosti. Kdo ji dělá na živnostenský list, je ve "
                "švarcsystému. Od toho se odvíjí nárok na dovolenou, minimální mzdu, ochranu "
                "před výpovědí i odvody.",
            ),
            (
                "Jak se to týká práce přes aplikace?",
                "Evropská směrnice o platformové práci zavádí domněnku: když práce přes aplikaci "
                "nese znaky závislé práce, považuje se pracovník za zaměstnance. Platforma, která "
                "to vidí jinak, musí dokázat, že jde o obchodní vztah. Česko tato pravidla "
                "přebírá zákonem, který Sněmovna projednávala na podzim 2026.",
            ),
        ),
        "related": ("švarcsystém", "šedá ekonomika"),
    },
    "usneseni": {
        "sections": (
            (
                "Co je usnesení Sněmovny?",
                "Formální rozhodnutí Sněmovny, které není zákonem. Usnesením Sněmovna schvaluje "
                "svůj program, volí členy různých rad, vyslovuje důvěru vládě, souhlasí "
                "s mezinárodními smlouvami nebo zřizuje vyšetřovací komise. Usnesením je i "
                "vyjádření postoje, třeba k události v zahraničí.",
            ),
            (
                "Je usnesení závazné?",
                "Záleží na typu. Usnesení o pořadu, o volbě nebo o nedůvěře vládě mají přímé "
                "důsledky. Politická usnesení, kterými Sněmovna něco odsuzuje nebo vládu k něčemu "
                "vyzývá, ale nikoho právně nezavazují a lidem nemění práva ani povinnosti.",
            ),
            (
                "Kolik hlasů usnesení potřebuje?",
                "Obvykle většinu přítomných poslanců, přičemž v sále jich musí být aspoň 67. "
                "Některá usnesení potřebují víc: nedůvěra vládě nebo souhlas s vysláním vojáků "
                "do zahraničí aspoň 101 hlasů, souhlas se smlouvou, která přenáší pravomoci na "
                "mezinárodní organizaci, 120 hlasů.",
            ),
        ),
        "related": ("ratifikace", "procedurální návrh", "nedůvěra vládě", "landsmanšaft"),
    },
    "dozimetr": {
        "title": "Kauza Dozimetr: o co jde a jak ji řeší Sněmovna",
        "sections": (
            (
                "O co v kauze Dozimetr jde?",
                "Je to korupční kauza kolem Dopravního podniku hlavního města Prahy a dalších "
                "městských firem. Policie ji odhalila v červnu 2022, podle vyšetřovatelů šlo "
                "o úplatky a ovlivňování zakázek. Politicky dopadla hlavně na hnutí STAN: ministr "
                "školství Petr Gazdík rezignoval kvůli kontaktům s jedním z obviněných.",
            ),
            (
                "V jaké fázi kauza je?",
                "Státní zastupitelství podalo obžalobu a od roku 2025 kauzu projednává soud. "
                "Dokud soud nerozhodne pravomocně, platí pro obžalované presumpce neviny.",
            ),
            (
                "Jak se Dozimetrem zabývá Sněmovna?",
                "V březnu 2026 zřídila vyšetřovací komisi, kterou navrhl Jindřich Rajchl (SPD), "
                "poměrem 89 hlasů ku 15. Komise nemůže nikoho odsoudit, o vině rozhoduje jen soud. "
                "Ve Sněmovně se kauza vrací i v politických sporech, třeba o únik informací "
                "z komise.",
            ),
        ),
        "related": ("usnesení", "opozice"),
    },
    "nku": {
        "title": "NKÚ: co je Nejvyšší kontrolní úřad a co kontroluje",
        "sections": (
            (
                "Co dělá Nejvyšší kontrolní úřad?",
                "NKÚ je nezávislý úřad zřízený Ústavou, který kontroluje hospodaření se státním "
                "majetkem a s penězi ze státního rozpočtu, včetně evropských dotací. Prověřuje "
                "ministerstva, úřady a další státní instituce. Prezidenta a viceprezidenta NKÚ "
                "jmenuje prezident republiky na návrh Sněmovny na 9 let.",
            ),
            (
                "Co se stane, když NKÚ najde chybu?",
                "NKÚ nemůže nikoho pokutovat ani trestat. Svá zjištění zveřejní v kontrolním "
                "závěru, který projednává vláda a ve Sněmovně kontrolní výbor. Když narazí na "
                "podezření z trestného činu, může podat trestní oznámení.",
            ),
            (
                "Koho NKÚ kontrolovat nesmí?",
                "Obce a kraje u jejich vlastních peněz ani firmy s účastí státu, pokud nejde "
                "o peníze ze státního rozpočtu. K rozšíření pravomocí je potřeba změnit Ústavu "
                "a dřívější pokusy neprošly Senátem. V roce 2026 Sněmovna projednává ústavní "
                "novelu, která by NKÚ dovolila kontrolovat Českou televizi a Český rozhlas.",
            ),
        ),
        "related": ("schodek", "Rada ČT"),
    },
    "vzp": {
        "title": "VZP: co je Všeobecná zdravotní pojišťovna",
        "sections": (
            (
                "Co je VZP?",
                "Všeobecná zdravotní pojišťovna České republiky je největší zdravotní "
                "pojišťovna v Česku, pojištěná je u ní víc než polovina obyvatel. Vybírá "
                "zdravotní pojištění a platí z něj nemocnicím, lékařům a lékárnám péči svých "
                "pojištěnců. Na rozdíl od ostatních, zaměstnaneckých pojišťoven má vlastní zákon.",
            ),
            (
                "Jak do VZP mluví Sněmovna?",
                "Zdravotně pojistný plán, účetní závěrku a výroční zprávu VZP schvaluje na návrh "
                "vlády Poslanecká sněmovna. Ve správní radě sedí 30 lidí: 20 volí Sněmovna podle "
                "síly stran a 10 jmenuje vláda. Správní rada jmenuje a odvolává ředitele.",
            ),
            (
                "Kdo platí zdravotní pojištění za děti a důchodce?",
                "Stát. Za takzvané státní pojištěnce, například děti, studenty, důchodce nebo "
                "rodiče na rodičovské, posílá pojišťovnám platbu ze státního rozpočtu. "
                "V rozpočtu na rok 2027 jde o 174,2 miliardy korun.",
            ),
        ),
        "related": ("schodek",),
    },
    "landsmansaft": {
        "sections": (
            (
                "Co je landsmanšaft?",
                "Slovo pochází z němčiny, Landsmannschaft znamená krajanské sdružení. V češtině "
                "se jím myslí hlavně Sudetoněmecké krajanské sdružení, organizace sudetských "
                "Němců vysídlených z Československa po druhé světové válce a jejich potomků. "
                "Sídlí v Mnichově a každý rok pořádá sjezd, takzvaný Sudetoněmecký den.",
            ),
            (
                "Proč landsmanšaft řeší Sněmovna?",
                "Vysídlení a Benešovy dekrety jsou v české politice dlouho citlivé téma. "
                "Landsmanšaft v roce 2015 vyškrtl ze stanov požadavek na navrácení majetku "
                "a vlasti, část politiků mu ale dál nedůvěřuje. V květnu 2026 Sněmovna přijala "
                "usnesení proti sjezdu landsmanšaftu v Brně.",
            ),
        ),
        "related": ("usnesení", "mimořádná schůze"),
    },
    "firemni-dluhopis": {
        "sections": (
            (
                "Jak firemní dluhopis funguje?",
                "Firma vydá dluhopisy a investoři jí za ně půjčí peníze. Firma pak pravidelně "
                "vyplácí úrok, kterému se říká kupón, a ke dni splatnosti vrátí půjčenou částku. "
                "Čím vyšší úrok nabízí, tím větší je obvykle riziko, že peníze nevrátí.",
            ),
            (
                "Jsou peníze ve firemních dluhopisech chráněné?",
                "Ne tak jako na bankovním účtu. Vklady v bance kryje pojištění, firemní dluhopisy "
                "ne, a když firma zkrachuje, investor často dostane zpátky jen zlomek nebo nic. "
                "Schválení prospektu Českou národní bankou neznamená, že ČNB prověřila, jestli "
                "firma dluh splatí, a novela zákona o podnikání na kapitálovém trhu z roku 2026 "
                "počítá s tím, že to u dluhopisů bude stát výslovně.",
            ),
        ),
        "related": ("schodek",),
    },
    "rafinerska-marze": {
        "sections": (
            (
                "Co je rafinérská marže?",
                "Rozdíl mezi tím, za kolik rafinérie prodá benzin, naftu a další výrobky z ropy, "
                "a tím, kolik ji stála ropa. Z marže rafinérie platí provoz, energie a mzdy, "
                "zbytek je zisk. Když paliva zdraží víc než ropa, marže roste.",
            ),
            (
                "Proč se o rafinérské marži mluví ve Sněmovně?",
                "Vláda Andreje Babiše navrhla mimořádnou daň ve výši 50 % z nárůstu marže proti "
                "roku 2025, a to za roky 2026 a 2027. Sněmovna ji schválila v listopadu 2026. "
                "Týkat se má prakticky jen ORLEN Unipetrolu, který provozuje rafinérie "
                "v Litvínově a Kralupech nad Vltavou.",
            ),
            (
                "Kolik má daň z rafinérské marže vynést?",
                "Ministerstvo financí odhaduje výnos za rok 2026 zhruba na 5,5 miliardy korun "
                "a samo upozorňuje, že jde o odhad. Peníze mají státu částečně vrátit výdaje na "
                "levnější naftu a strop cen pohonných hmot. Za rok 2026 se daň platí i zpětně, "
                "přestože zákon přichází až na jeho konci.",
            ),
        ),
        "related": ("schodek",),
    },
    "rada-ct": {
        "title": "Rada ČT: kdo ji volí a co dělá",
        "sections": (
            (
                "Co dělá Rada ČT?",
                "Rada České televize je orgán, kterým veřejnost kontroluje Českou televizi. "
                "Jmenuje a odvolává generálního ředitele, schvaluje rozpočet a dohlíží na "
                "hospodaření i na to, jestli ČT plní veřejnou službu. Do výroby a vysílání "
                "jednotlivých pořadů ale přímo zasahovat nesmí.",
            ),
            (
                "Kdo volí členy Rady ČT?",
                "Rada má 18 členů s šestiletým funkčním obdobím. Od novely z roku 2025 jich "
                "12 volí Poslanecká sněmovna a 6 Senát, dřív volila celou radu Sněmovna. "
                "Kandidáty navrhují organizace zastupující kulturní, regionální, sociální, "
                "vědecké a další zájmy, které existují aspoň 10 let.",
            ),
            (
                "Proč je volba Rady ČT politická?",
                "Členy vybírají poslanci a senátoři, takže složení rady ovlivňuje aktuální "
                "většina. Rada pak volí generálního ředitele, k jehož odvolání potřebuje aspoň "
                "12 hlasů. Poslanci proto o kandidátech často vedou ostré spory, jako v červnu "
                "2026, kdy Sněmovna obsazovala šest volných míst.",
            ),
        ),
        "related": ("NKÚ", "Senát"),
    },
}


# Meta description každé stránky pojmu (kanonický slug → text).
# Bing Site Scan chce 150–160 znaků: kratší hlásí jako „too short“, delší
# vyhledávač ořízne. Hlídá to test v tests/test_slovnicek_pages.py.
SLOVNICEK_META: dict[str, str] = {
    "pozmenovaci-navrh": (
        "Pozměňovací návrh je úprava zákona, se kterou poslanec nebo výbor přijde ve "
        "druhém čtení: „Já bych to napsal trochu jinak.“ A kdy to naposledy řešila "
        "Sněmovna."
    ),
    "prvni-cteni": (
        "První čtení je první kolo projednávání zákona ve Sněmovně. Poslanci rozhodnou, "
        "jestli zákon zamítnou, vrátí, nebo pošlou do výborů. Jak to probíhá a co je "
        "dál."
    ),
    "druhe-cteni": (
        "Druhé čtení je fáze, kdy poslanci zákon upravují pozměňovacími návrhy. Jak "
        "druhé čtení probíhá, proč se v něm často zdržuje a kdy může přijít třetí "
        "čtení."
    ),
    "treti-cteni": (
        "Třetí čtení je závěrečné hlasování o zákonu ve Sněmovně. Co se v něm ještě smí "
        "měnit, kolik hlasů zákon potřebuje a proč pak míří do Senátu a k prezidentovi."
    ),
    "proceduralni-navrh": (
        "Procedurální návrh neřeší obsah zákona, ale způsob, jak se o něm bude mluvit: "
        "pořadí bodů, přestávky, délku projevů. A kdy to naposledy řešila Sněmovna."
    ),
    "obstrukce": (
        "Obstrukce je záměrné zdržování jednání, aby se nehlasovalo. Jak poslanci "
        "obstruují, co znamená obstruovat a jak se s tím Sněmovna vypořádává od září "
        "2026."
    ),
    "preruseni-schuze": (
        "Přerušení schůze znamená, že si poslanci dali pauzu a slíbili, že se k "
        "rozjednaným bodům vrátí. Co to znamená pro zákony a kdy to naposledy řešila "
        "Sněmovna."
    ),
    "legislativni-nouze": (
        "Legislativní nouze je zvláštní režim pro spěšné zákony. Vyhlašuje ji předseda "
        "Sněmovny na návrh vlády a zákon přeskočí první čtení. Kdy se smí použít."
    ),
    "zkraceni-lhuty": (
        "Zkrácení lhůty: poslanci si zkrátí čas na přípravu dalšího kola projednávání a "
        "zákon jde dál rychleji. Proč se to dělá a kdy to naposledy řešila Sněmovna."
    ),
    "rafinerska-marze": (
        "Rafinérská marže je rozdíl mezi cenou ropy, kterou rafinérie koupí, a cenou "
        "paliva, které prodá. Když palivo zdraží víc než ropa, marže roste. A co "
        "Sněmovna."
    ),
    "firemni-dluhopis": (
        "Firemní dluhopis je půjčka firmě: koupíte papír a firma slíbí vrátit peníze i "
        "s úrokem. Když nesplatí, můžete přijít o všechno. A kdy to řešila Sněmovna."
    ),
    "garancni-vybor": (
        "Garanční výbor je sněmovní výbor, který má zákon na starosti: posoudí "
        "pozměňovací návrhy a připraví ho na další hlasování. Kdy ho naposledy řešila "
        "Sněmovna."
    ),
    "veto": (
        "Veto znamená, že Senát nebo prezident vrátí zákon Sněmovně. Co znamená "
        "vetovat, kolik hlasů je třeba k přehlasování veta a čím se liší veto Senátu a "
        "prezidenta."
    ),
    "mimoradna-schuze": (
        "Mimořádná schůze je schůze Sněmovny svolaná mimo běžný program, když něco "
        "spěchá nebo se někdo hodně rozčílí. Co to znamená a kdy ji poslanci naposledy "
        "měli."
    ),
    "interpelace": (
        "Interpelace je otázka poslance ministrovi nebo premiérovi, na kterou musí "
        "odpovědět. Jak probíhají ústní a písemné interpelace a co znamená "
        "interpelovat."
    ),
    "opravneny-zajem": (
        "Oprávněný zájem je důvod, který musíte prokázat, když chcete nahlédnout do "
        "údajů, které už nejsou veřejné. Zvědavost nestačí. A kdy to řešila Sněmovna."
    ),
    "skutecny-majitel": (
        "Skutečný majitel je člověk, který firmu ve skutečnosti vlastní nebo ovládá, i "
        "když na papíře stojí někdo jiný. Co to znamená a proč to řeší i Sněmovna."
    ),
    "duvera-vlade": (
        "Důvěra vládě: hlasování ve Sněmovně, jestli má vláda podporu většiny poslanců. "
        "Nová vláda o ni musí požádat do 30 dnů. Kdy to naposledy řešili poslanci."
    ),
    "neduvera-vlade": (
        "Vyslovení nedůvěry vládě je pokus poslat vládu do politického důchodu dřív, "
        "než odejde sama. Co to znamená a kdy o nedůvěře vládě naposledy jednala "
        "Sněmovna."
    ),
    "koalice": (
        "Koalice jsou strany, které spolu vládnou a snaží se najít společnou řeč. Proti "
        "nim stojí opozice. Co znamená vládní koalice a kdy to naposledy řešila "
        "Sněmovna."
    ),
    "opozice": (
        "Opozice jsou strany, které nevládnou a hlídají, jestli vláda nevaří z cizích "
        "peněz příliš odvážně. Co opozice ve Sněmovně dělá a kdy se o ní naposledy "
        "mluvilo."
    ),
    "senat": (
        "Senát je druhá komora Parlamentu ČR. Kontroluje zákony, které schválila "
        "Sněmovna, a může je vrátit nebo zamítnout. Co dělá a kdy ho naposledy řešili "
        "poslanci."
    ),
    "veto-senatu": (
        "Veto Senátu: Senát zákon zamítne, nebo ho vrátí se změnami. U běžných zákonů "
        "ho poslanci můžou přehlasovat 101 hlasy, u ústavních ne. Kdy to řešila "
        "Sněmovna."
    ),
    "veto-prezidenta": (
        "Veto prezidenta: prezident zákon vrátí poslancům, aby si ho ještě jednou "
        "rozmysleli. Sněmovna ho může přehlasovat 101 hlasy. Kdy to naposledy řešili "
        "poslanci."
    ),
    "rozpoctove-brzdy": (
        "Rozpočtové brzdy jsou pravidla v zákoně o rozpočtové odpovědnosti, která státu "
        "připomínají šlápnout na brzdu, když se moc zadlužuje. Co s nimi dělá Sněmovna."
    ),
    "fiskalni-pravidla": (
        "Fiskální pravidla mají státu připomínat, že kreditka není bezedná. Hlídají, "
        "kolik smí stát utratit a zadlužit se. Co znamenají a co s nimi dělá Sněmovna."
    ),
    "schodek": (
        "Schodek rozpočtu znamená, že stát utratí víc, než vybere. Něco jako když "
        "hospoda jede na sekeru. Proč na schodku záleží a kdy ho naposledy řešila "
        "Sněmovna."
    ),
    "eet": (
        "EET je elektronická evidence tržeb. Od 1. ledna 2027 platí EET 2.0: koho se týká, "
        "kdo evidovat nemusí, co je EET OFF a proč první evidence v roce 2020 skončila."
    ),
    "seda-ekonomika": (
        "Šedá ekonomika jsou peníze a podnikání, které stát oficiálně nevidí, hlavně "
        "kvůli nehlášeným tržbám. Jak s ní souvisí EET a kdy ji naposledy řešila "
        "Sněmovna."
    ),
    "svarcsystem": (
        "Švarcsystém: člověk dělá práci jako zaměstnanec, ale na papíře je živnostník. "
        "Firma šetří na odvodech, člověk přijde o jistoty. A kdy to řešila Sněmovna."
    ),
    "zavisla-prace": (
        "Závislá práce vypadá jako zaměstnání: někdo řídí, kontroluje a určuje, co a "
        "kdy se dělá. Od toho se odvíjí, jestli jste zaměstnanec. A co na to Sněmovna."
    ),
    "zaverecne-hlasovani": (
        "Závěrečné hlasování je poslední hlasování o zákonu ve Sněmovně, na konci "
        "třetího čtení. Pak jde zákon do Senátu a k prezidentovi. Kdy se naposledy "
        "hlasovalo."
    ),
    "usneseni": (
        "Usnesení je stanovisko nebo rozhodnutí Sněmovny. Nejde o zákon: poslanci jím "
        "něco vyjádří, uloží nebo schválí. Jaká usnesení Sněmovna přijímá a kdy "
        "naposledy."
    ),
    "ratifikace": (
        "Ratifikace je konečné potvrzení mezinárodní smlouvy. Kdo smlouvu ratifikuje, "
        "proč k tomu potřebuje souhlas Sněmovny a Senátu a kolik hlasů poslanců je "
        "potřeba."
    ),
    "dozimetr": (
        "Dozimetr je korupční kauza v pražském dopravním podniku. Policie ji odhalila v "
        "roce 2022, od roku 2025 ji řeší soud. A kdy ji naposledy řešila Sněmovna."
    ),
    "superdavka": (
        "Superdávka je jedna sociální dávka místo čtyř, platí od října 2025. Které "
        "dávky nahradila, jak se úředně jmenuje, jaký je zákon a co s ní teď dělá "
        "Sněmovna."
    ),
    "nku": (
        "NKÚ, Nejvyšší kontrolní úřad, kontroluje, jak stát hospodaří s veřejnými "
        "penězi. Co znamená zkratka NKÚ, co úřad dělá a kdy ho naposledy řešila "
        "Sněmovna."
    ),
    "vzp": (
        "VZP, Všeobecná zdravotní pojišťovna, je největší česká zdravotní pojišťovna. "
        "Co znamená zkratka VZP a kdy se o pojišťovně naposledy mluvilo ve Sněmovně."
    ),
    "ozp": (
        "OZP znamená osoba se zdravotním postižením. Co je průkaz TP, ZTP a ZTP/P, co "
        "znamená „vhodné pro OZP“ v inzerátu a jaké dávky a příspěvky k tomu řeší "
        "Sněmovna."
    ),
    "landsmansaft": (
        "Landsmanšaft je organizace sdružující část sudetských Němců a jejich potomků "
        "po poválečném vysídlení. Co to slovo znamená a kdy ho naposledy řešila "
        "Sněmovna."
    ),
    "rada-ct": (
        "Rada ČT dohlíží na Českou televizi a vybírá její vedení. Z 18 členů rady "
        "volí 12 Sněmovna a 6 Senát. Co Rada ČT dělá a kdy ji poslanci naposledy řešili."
    ),
}


def slovnicek_canonical_slug(slug: str) -> str:
    """Slug stránky, na které pojem skutečně žije (aliasy → kanonický slug)."""
    return SLOVNICEK_SLUG_ALIASES.get(slug, slug)


def slovnicek_pages() -> tuple[tuple[str, str], ...]:
    """Pojmy, které mají vlastní stránku: bez aliasů a bez duplicitních slugů."""
    seen: set[str] = set()
    out: list[tuple[str, str]] = []
    for term, answer in SLOVNIČEK:
        slug = slovnicek_anchor(term)
        if slug in SLOVNICEK_SLUG_ALIASES or slug in seen:
            continue
        seen.add(slug)
        out.append((term, answer))
    return tuple(out)


def slovnicek_detail(slug: str) -> dict:
    """Rozšířený obsah stránky pojmu (prázdný dict, když není)."""
    return SLOVNICEK_DETAIL.get(slovnicek_canonical_slug(slug), {})


def slovnicek_meta(slug: str) -> str:
    """Meta description stránky pojmu (prázdný řetězec, když chybí)."""
    return SLOVNICEK_META.get(slovnicek_canonical_slug(slug), "")
