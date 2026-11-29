# Brief vydání 24.11.2026

ISO: `2026-11-24` · Schůze: `2025-s37`

Cursor: přečti `.cursor/prompts/edition-draft.md` a doplň `facts/`.


## Doporučená témata (max 3 články)

### 1. `novela-z-energeticky-zakon` — Novela z. - energetický zákon
- skóre: 39, steno_slov: 13088, proti_max: 0, proslo: True

  1. [2025_37_00093] (energetický zákon)
  2. [2025_37_00093] (V sále je hluk.) A kolegy a kolegyně prosím, protože už jsme začali jednací den, je otevřený bod, aby se s diskusemi př
  3. [2025_37_00093] 2 Upozorňuji, že je navrženo, abychom s návrhem zákona vyslovili souhlas již v prvém čtení.

## Stats dne

```json
{
  "pocet_hlas_zakon": 1,
  "proslo_vote": 1,
  "zamitnuto_vote": 0,
  "spor_o_porad": true,
  "calendar_isos": [
    "2026-11-24",
    "2026-11-25"
  ]
}
```

## Úkoly pro agenta

1. `facts/by_topic/<slug>.json`: nadpis, lead, pointa, mean, citace_text, publikovat
2. `facts/by_day/`: dnesni_ucet (2 řádky), zaver (že …), topic_slugs, steno_zdroje
3. `./run-svejk.sh edition link-phrases --schuze N --den D`
4. `./run-svejk.sh edition preview --schuze N --den D`
