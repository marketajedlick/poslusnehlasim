# Brief vydání 01.12.2026

ISO: `2026-12-01` · Schůze: `2025-s37`

Cursor: přečti `.cursor/prompts/edition-draft.md` a doplň `facts/`.


## Doporučená témata (max 3 články)

### 1. `novela-z-o-navykovych-latkach-eu` — Novela z. o návykových látkách - EU
- skóre: 69, steno_slov: 24257, proti_max: 81, proslo: True

  1. [2025_37_01471] (Stále velmi silný hluk v sále.)
  2. [2025_37_01471] (Stále velmi silný hluk v sále.) Já bych poprosil poslance a poslankyně, abychom se vrátili k tomu klidu, který tady pan
  3. [2025_37_01471] 167/1998 Sb., o návykových látkách a o změně některých dalších zákonů, ve znění pozdějších předpisů, a některé další zák

### 2. `novela-z-trestni-zakonik-2` — Novela z. - trestní zákoník
- skóre: 39, steno_slov: 15017, proti_max: 0, proslo: True

  1. [2025_37_01396] 18.Návrh poslanců Taťány Malé, Andreje Babiše, Borise Šťastného a Tomia Okamury na vydání zákona, kterým se mění zákon č
  2. [2025_37_01396] 40/2009 Sb., trestní zákoník, ve znění pozdějších předpisů/sněmovní tisk 216/ – druhé čtení Opakovaně jsme to přerušili 
  3. [2025_37_01396] Připomínám, že návrh jsme v prvním čtení přikázali k projednání ústavně-právnímu výboru jako výboru garančnímu.

### 3. `novela-z-skolsky-zakon` — Novela z. - školský zákon
- skóre: 22, steno_slov: 0, proti_max: 58, proslo: True


## Stats dne

```json
{
  "pocet_hlas_zakon": 3,
  "proslo_vote": 3,
  "zamitnuto_vote": 0,
  "spor_o_porad": true,
  "calendar_isos": [
    "2026-12-01",
    "2026-12-02"
  ]
}
```

## Úkoly pro agenta

1. `facts/by_topic/<slug>.json`: nadpis, lead, pointa, mean, citace_text, publikovat
2. `facts/by_day/`: dnesni_ucet (2 řádky), zaver (že …), topic_slugs, steno_zdroje
3. `./run-svejk.sh edition link-phrases --schuze N --den D`
4. `./run-svejk.sh edition preview --schuze N --den D`
