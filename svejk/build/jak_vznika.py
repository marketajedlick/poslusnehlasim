"""Průvodce „Jak vzniká zákon“ (`/zakony/jak-vznika-zakon/`).

Statický výklad cesty zákona doplněný o to, které sledované zákony jsou v dané
fázi právě teď (z `processed/zakony/*.json`). Fakta o postupu: Ústava ČR
(čl. 39–51), jednací řád Sněmovny (zákon č. 90/1995 Sb.) a zákon o Sbírce
zákonů (č. 222/2016 Sb.).
"""

from __future__ import annotations

from typing import Any

TITLE = "Jak vzniká zákon"
SEO_TITLE = "Jak vzniká zákon v Česku: od návrhu přes tři čtení po podpis prezidenta"
META = (
    "Jak vzniká zákon v Česku krok po kroku: návrh, první, druhé a třetí čtení, "
    "pozměňovací návrhy, Senát, prezident a účinnost. Srozumitelně a s příklady "
    "zákonů, které jsou ve Sněmovně právě teď."
)
GLOSS = (
    "Cesta zákona od návrhu po Sbírku zákonů, srozumitelně. U každého kroku vidíte, "
    "které zákony v něm jsou právě teď."
)

# id = id fáze v processed/zakony/*.json; slovnicek = slugy pojmů pro odkazy.
KROKY: tuple[dict[str, Any], ...] = (
    {
        "id": "navrh",
        "nazev": "Návrh",
        "otazka": "Kdo může navrhnout zákon?",
        "text": (
            "Návrh zákona může podat vláda, poslanec nebo skupina poslanců, Senát a zastupitelstvo kraje. "
            "Většina zákonů, které nakonec projdou, je vládních. Když návrh nepodává vláda, "
            "pošle ho předseda Sněmovny nejdřív vládě a ta má 30 dní na své stanovisko. "
            "Státní rozpočet smí navrhnout jen vláda."
        ),
        "slovnicek": (),
    },
    {
        "id": "1-cteni",
        "nazev": "První čtení",
        "otazka": "Co se děje v prvním čtení?",
        "text": (
            "Poslanci debatují o smyslu zákona, ne o jednotlivých paragrafech. Pozměňovací návrhy se "
            "tu ještě nepodávají. Na konci Sněmovna rozhodne, jestli návrh zamítne, vrátí k dopracování, "
            "nebo ho pošle do výborů. Výjimečně ho může schválit rovnou, pokud proti tomu nevznesou námitku "
            "dva poslanecké kluby nebo 50 poslanců."
        ),
        "slovnicek": ("prvni-cteni",),
    },
    {
        "id": "vybor",
        "nazev": "Výbory",
        "otazka": "Co dělá s návrhem zákona výbor?",
        "text": (
            "Návrh dostane garanční výbor, který ho má na starosti, a případně další výbory. "
            "Obvykle na to mají 60 dní, Sněmovna může lhůtu zkrátit nebo prodloužit. Výbor projde "
            "text podrobně a navrhne změny. Jeho usnesení dostanou všichni poslanci."
        ),
        "slovnicek": ("garancni-vybor",),
    },
    {
        "id": "2-cteni",
        "nazev": "Druhé čtení",
        "otazka": "Co se děje ve druhém čtení?",
        "text": (
            "Teď se vrtá v detailech. V podrobné rozpravě může každý poslanec podat pozměňovací návrh, "
            "tedy navrhnout jiné znění části zákona. Ve druhém čtení se o návrzích jen mluví a sbírají se, "
            "hlasuje se o nich až ve třetím. Je to oblíbené místo pro obstrukce."
        ),
        "slovnicek": ("druhe-cteni", "pozmenovaci-navrh", "obstrukce"),
    },
    {
        "id": "3-cteni",
        "nazev": "Třetí čtení",
        "otazka": "Co se děje ve třetím čtení?",
        "text": (
            "Závěrečné hlasování. Začít může obvykle nejdřív 14 dní poté, co poslanci dostanou "
            "pozměňovací návrhy, pokud si lhůtu nezkrátí. Nové změny už navrhovat nejde, jen opravy chyb. "
            "Poslanci hlasují o pozměňovacích návrzích a nakonec o celém zákonu. Stačí většina "
            "přítomných, přítomna musí být aspoň třetina poslanců."
        ),
        "slovnicek": ("treti-cteni", "zaverecne-hlasovani", "zkraceni-lhuty"),
    },
    {
        "id": "senat",
        "nazev": "Senát",
        "otazka": "Co se zákonem dělá Senát?",
        "text": (
            "Senát má 30 dní. Zákon může schválit, zamítnout, nebo vrátit se svými změnami. Když se "
            "nevyjádří, zákon je přijatý. Vrácený zákon jde zpátky do Sněmovny: senátní verzi poslanci "
            "přijmou běžnou většinou, na své původní verzi trvat nebo zamítnutí přehlasovat můžou "
            "jen 101 hlasy."
        ),
        "slovnicek": ("senat", "veto-senatu"),
    },
    {
        "id": "prezident",
        "nazev": "Prezident",
        "otazka": "Může prezident zákon zastavit?",
        "text": (
            "Prezident má 15 dní. Zákon podepíše, nebo ho vrátí Sněmovně s odůvodněním. Veto přehlasuje "
            "101 poslanců. Když prezident zákon nepodepíše ani nevrátí, vyhlásí se i bez jeho podpisu. "
            "Ústavní zákony vetovat nemůže."
        ),
        "slovnicek": ("veto-prezidenta",),
    },
    {
        "id": "ucinnost",
        "nazev": "Vyhlášení a účinnost",
        "otazka": "Kdy zákon začne platit?",
        "text": (
            "Zákon platí, když vyjde ve Sbírce zákonů. Řídit se jím ale musíme až od účinnosti. "
            "Pokud zákon neříká jinak, nabývá účinnosti patnáctý den po vyhlášení. Často si určí "
            "pozdější datum, třeba 1. ledna, aby se úřady i lidé stihli připravit."
        ),
        "slovnicek": (),
    },
)

VYJIMKY: tuple[dict[str, Any], ...] = (
    {
        "nazev": "Státní rozpočet",
        "otazka": "Proč je státní rozpočet jiný?",
        "text": (
            "Navrhuje ho jen vláda a schvaluje jen Sněmovna, Senát o něm nehlasuje. V prvním čtení "
            "poslanci rovnou schválí příjmy, výdaje a schodek a ty už se pak nemění. Pozměňovací "
            "návrhy můžou jen přesouvat peníze mezi kapitolami."
        ),
        "zakon": "statni-rozpocet-2027",
        "zakon_label": "Rozpočet 2027 krok po kroku →",
        "slovnicek": ("schodek",),
    },
    {
        "nazev": "Ústavní zákon",
        "otazka": "Jak se mění Ústava?",
        "text": (
            "Ústavní zákon potřebuje tři pětiny všech poslanců, tedy 120 hlasů, a tři pětiny přítomných "
            "senátorů. Senát tu nejde přehlasovat a prezident nemá právo veta."
        ),
        "zakon": "ustava-nku",
        "zakon_label": "Ústava a NKÚ: příklad →",
        "slovnicek": (),
    },
    {
        "nazev": "Legislativní nouze",
        "otazka": "Co je legislativní nouze?",
        "text": (
            "Zrychlený režim pro opravdu spěšné zákony. Vyhlašuje ho předseda Sněmovny na návrh vlády "
            "jen za mimořádných okolností. Zákon pak může projít Sněmovnou během pár dní."
        ),
        "zakon": "",
        "slovnicek": ("legislativni-nouze",),
    },
)


def jak_vznika_faq() -> list[tuple[str, str]]:
    """(otázka, odpověď) pro FAQPage JSON-LD, ve stejném pořadí jako na stránce."""
    return [(k["otazka"], k["text"]) for k in (*KROKY, *VYJIMKY)]


def zakony_ve_fazi(zakony: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    """id fáze → zákony, které v ní právě jsou (stav `probiha`)."""
    out: dict[str, list[dict[str, str]]] = {k["id"]: [] for k in KROKY}
    for z in zakony:
        for f in z.get("faze") or []:
            fid = f.get("id", "")
            if f.get("stav") == "probiha" and fid in out:
                out[fid].append({"href": f"{z['href']}#faze-{fid}", "label": z.get("nazev", "")})
    return out
