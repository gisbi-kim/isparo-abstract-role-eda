# iSpaRo Abstract Role EDA

Sentence-level discourse-role analysis for abstracts in the public
[iSpaRo Technical Taxonomy Explorer](https://gisbi-kim.github.io/isparo-taxonomy-explorer/).

The repository backs up the extracted abstract-role annotations and the first
EDA pass: role frequency, position within abstracts, role-to-role transitions,
and role mix by technical taxonomy branch.

## Snapshot

- Source page: <https://gisbi-kim.github.io/isparo-taxonomy-explorer/>
- Snapshot date: 2026-05-09
- Papers in explorer: 154
- Papers with at least one English role-tagged abstract sentence: 149
- Tagged English abstract sentences: 1,076

## Main Finding

The iSpaRo abstract set is strongly method/evidence oriented. The three most
common sentence roles are `evaluation`, `method`, and `result`, which together
cover 56.9% of all tagged sentences. Closing positions are dominated by
`result`, `comparison`, `implication`, and `resource`, while `background` and
`gap` are concentrated near the opening.

## Repository Contents

- `tools/analyze_isparo_roles.py` fetches the public explorer payload and
  regenerates all EDA outputs.
- `outputs/isparo_role_eda/atlas_payload_2026-05-09.json` is the raw embedded
  page payload saved for backup.
- `outputs/isparo_role_eda/abstract_sentence_roles.csv` is one row per tagged
  English abstract sentence.
- `outputs/isparo_role_eda/role_eda_report.md` is the generated summary report.
- `outputs/isparo_role_eda/role_frequency.csv` summarizes role counts and mean
  abstract positions.
- `outputs/isparo_role_eda/role_position_quintiles_pct.csv` summarizes where
  each role appears across normalized abstract positions.
- `outputs/isparo_role_eda/role_transitions.csv` counts adjacent role pairs.
- `outputs/isparo_role_eda/role_by_technical_phylum.csv` summarizes role mix by
  technical taxonomy branch.

## Figures

![Role frequency](outputs/isparo_role_eda/role_frequency.png)

![Role position heatmap](outputs/isparo_role_eda/role_position_heatmap.png)

![Role transition heatmap](outputs/isparo_role_eda/role_transition_heatmap.png)

## Reproduce

```powershell
pip install -r requirements.txt
python tools/analyze_isparo_roles.py
```

The script reads the current public explorer page. The checked-in
`atlas_payload_2026-05-09.json` preserves the snapshot used for this backup.
