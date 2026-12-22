# Brief vydání 03.12.2026

ISO: `2026-12-03` · Schůze: `2025-s38`

Cursor: přečti `.cursor/prompts/edition-draft.md` a doplň `facts/`.


## Doporučená témata (max 3 články)

### 1. `novela-z-o-dani-z-pridane-hodnoty` — Novela z. o dani z přidané hodnoty
- skóre: 69, steno_slov: 5984, proti_max: 19, proslo: True

  1. [2025_38_00089] Náš pozměňovací návrh je poměrně jednoduchý: navrhujeme prodloužit do konce roku 2030 současný zvláštní režim výpočtu po
  2. [2025_38_00089] Jedná se o to, že vláda chce tím citovaným návrhem zrušit televizní a rozhlasové poplatky a nahradit je příspěvky ze stá
  3. [2025_38_00089] ledna 2028 by se tak bez další legislativní změny na Českou televizi a Český rozhlas začala plně vztahovat obecná pravid

### 2. `novela-z-o-mezinarodni-spolupraci-pri-sprave-dan` — Novela z. o mezinárodní spolupráci při správě daní
- skóre: 69, steno_slov: 7895, proti_max: 15, proslo: True

  1. [2025_38_00123] Tam došlo v roce 2024 ke zneužití, kdy ta zaměstnankyně zneužila svůj oprávněný přístup k citlivým údajům v databázi, ve
  2. [2025_38_00123] Další bezpečnostní incident se stal v lednu letošního roku, kdy došlo k úniku údajů přibližně 50 000 uživatelů francouzs
  3. [2025_38_00123] Tím dochází i k částečnému řekněme degold platingu, kde vlastně bez tohoto, tak by ty údaje tam byly 10 let, což je zase

### 3. `vl-n-z-o-uhlikovem-vyrovnani` — Vl.n.z. o uhlíkovém vyrovnání
- skóre: 69, steno_slov: 16346, proti_max: 15, proslo: True

  1. [2025_38_00026] (zdůrazňuje)
  2. [2025_38_00026] Tedy vážený pane předsedající, vážené kolegyně a kolegové, vážení členové vlády, předstupuji před vás u příležitosti pro
  3. [2025_38_00026] Proto jsem tedy v parlamentním systému podal pozměňovací návrh, který je evidován jako sněmovní dokument 2646, který tyt

## Zvažovaná, ale vyřazená

- `novela-z-o-civilnim-letectvi` — mimo top 3 pro den (skóre 54)
- `novela-z-o-elektronizaci-zdravotnictvi` — mimo top 3 pro den (skóre 54)
- `novela-z-o-ochrane-verejneho-zdravi` — mimo top 3 pro den (skóre 54)
- `novela-z-o-technickych-pozadavcich-na-vyrobky` — mimo top 3 pro den (skóre 54)
- `novela-z-obcansky-zakonik` — mimo top 3 pro den (skóre 54)
- `novela-z-o-ucetnictvi` — mimo top 3 pro den (skóre 22)

## Stats dne

```json
{
  "pocet_hlas_zakon": 9,
  "proslo_vote": 9,
  "zamitnuto_vote": 0,
  "spor_o_porad": false,
  "calendar_isos": [
    "2026-12-03",
    "2026-12-04"
  ]
}
```

## Úkoly pro agenta

1. `facts/by_topic/<slug>.json`: nadpis, lead, pointa, mean, citace_text, publikovat
2. `facts/by_day/`: dnesni_ucet (2 řádky), zaver (že …), topic_slugs, steno_zdroje
3. `./run-svejk.sh edition link-phrases --schuze N --den D`
4. `./run-svejk.sh edition preview --schuze N --den D`
