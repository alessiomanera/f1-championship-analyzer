# Data Provenance and Licence

## Source and Provenance

Formula 1 race data in `data/raw/` comes from the **[Jolpica-F1](https://github.com/jolpica/jolpica-f1)** CSV database dump (free tier).

| Item | Value |
| --- | --- |
| Download page | <https://api.jolpi.ca/data/dumps/download/> |
| File downloaded | <https://api.jolpi.ca/data/dumps/download/delayed/?dump_type=csv> |
| Dump uploaded by Jolpica | 2026-11-02 20:02 UTC |
| Downloaded | 2026-11-20 |
| Zip SHA-256 | `36e2099ca949e7438f3898f49cbf66ff0f93c752e067b18020affa5dd6e19925` |

## Licence and Attribution

The Jolpica data is © Jolpica-F1 contributors, licensed under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-nc-sa/4.0/) ([terms](https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md)). It is used here for a non-commercial university project.

**Changes:** `data/raw/` keeps an unmodified subset of 14 tables from the dump; `data/cleaned/` contains derived tables generated from `data/raw/` and `data/manual/` by `scripts/clean_data.py` under the same CC BY-NC-SA 4.0 licence. Source code in this repository is licensed under GPL-3.0 (see [LICENSE](../LICENSE)).

## Checksums (`data/raw/`)

| File | Rows | SHA-256 |
| --- | --- | --- |
| `formula_one_championshipadjustment.csv` | 3 | `035bd369d5799081bf89cbe68db7015e454b383caf63cc9b4e3b20be0713b96f` |
| `formula_one_championshipsystem.csv` | 11 | `d41e396699a8d45c85a020da4642434b6a16754326a5723d240b8478af676a9c` |
| `formula_one_circuit.csv` | 78 | `df17d7c6dac3c00dbba3f0cbe6942e9f939feb9d1f37e691d40cef85776f821a` |
| `formula_one_driver.csv` | 884 | `5ad0a9ca7dddc563e11d01e8b3725d3cd7803bdd6e3a3a6d1c96c11abbdead72` |
| `formula_one_driverchampionship.csv` | 36965 | `54a8663120645c150e416750a21c4286c1f8ab66b1b5ea75300d99ac2976fe28` |
| `formula_one_pointsystem.csv` | 24 | `cccae2ec71f73d91e45a1da87bad9c6fb220fc67744e7d1ee40a06412100c89d` |
| `formula_one_round.csv` | 1173 | `1a843144e851e61ef01f9164129f0ec48dd5802092ac74404107560e353c6154` |
| `formula_one_roundentry.csv` | 27740 | `dd151049f97fdfb0e90c17f9414ff3f2c7c416dad2c0975e11dc7268c31b2f0f` |
| `formula_one_season.csv` | 77 | `8105785c76e4e8bc87198b22ba7210de56a05dc633ce0f754ba6c2a67b594c12` |
| `formula_one_session.csv` | 5130 | `82ec374f200d093e881553d58f61f2de216c05315b1eeee0b338392fe1e6015` |
| `formula_one_sessionentry.csv` | 52121 | `86ef541430d94420eb3b1315da6fe8f8d802c712b50783bed8b2293f6768bcf3` |
| `formula_one_team.csv` | 214 | `1ba1e7a567d6f326d249a07d15b861ecc15a0b0ad465d9790b47959adc7c1b9a` |
| `formula_one_teamchampionship.csv` | 14623 | `cb25f9136c20571566a8a672a5bf7a5a08cb2245d076e1c2514d598d9f08c827` |
| `formula_one_teamdriver.csv` | 3633 | `e6d5741421de2c24f2738400ad6033eb876087c327a870936efccf592102e1a9` |

`data/manual/` holds team-authored lookup tables (`country_codes.csv` and `driver_birthdates.csv`, added in PR #23).
