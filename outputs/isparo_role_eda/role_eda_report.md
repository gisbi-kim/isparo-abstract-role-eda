# iSpaRo Abstract Role EDA

Source: https://gisbi-kim.github.io/isparo-taxonomy-explorer/

Snapshot analyzed from the embedded `atlas-data` JSON in the public page.

## Dataset

- Papers in explorer: 154
- Papers with at least one English role-tagged abstract sentence: 149
- Tagged English abstract sentences: 1076
- Mean sentences per tagged paper: 7.22
- DOI entries in `abstractRoles.papers`: 154

## Main Patterns

1. The dominant roles are `evaluation`, `method`, and `result`. Together they account for 56.9% of all tagged sentences.
2. Method/evidence roles are the center of gravity: `method`, `key_idea`, `evaluation`, and `result` account for 61.9% of all tagged sentences.
3. Closing roles are concentrated near the end: `result`, `implication`, `future_work`, and `limitation` have 46.2% of their sentences in the final quintile.
4. First sentences are not purely background; the most common first-sentence role is `evaluation` at 27.5% of tagged papers.
5. Last sentences are most often `evaluation`, suggesting abstracts frequently close with contribution meaning, validation, or next-step framing rather than only raw results.

## Role Frequency

| role | sentences | sentence_share | papers | paper_share | mean_relative_position | median_relative_position |
| --- | --- | --- | --- | --- | --- | --- |
| evaluation | 241 | 22.4% | 108 | 72.5% | 0.48 | 0.50 |
| method | 214 | 19.9% | 114 | 76.5% | 0.49 | 0.50 |
| result | 157 | 14.6% | 106 | 71.1% | 0.68 | 0.75 |
| background | 83 | 7.7% | 60 | 40.3% | 0.14 | 0.14 |
| gap | 71 | 6.6% | 64 | 43.0% | 0.30 | 0.25 |
| problem | 64 | 5.9% | 54 | 36.2% | 0.43 | 0.29 |
| limitation | 60 | 5.6% | 43 | 28.9% | 0.43 | 0.33 |
| implication | 55 | 5.1% | 50 | 33.6% | 0.89 | 0.88 |
| key_idea | 54 | 5.0% | 45 | 30.2% | 0.41 | 0.40 |
| comparison | 44 | 4.1% | 36 | 24.2% | 0.70 | 0.76 |
| objective | 15 | 1.4% | 15 | 10.1% | 0.38 | 0.29 |
| resource | 11 | 1.0% | 11 | 7.4% | 0.92 | 1.00 |
| future_work | 7 | 0.7% | 7 | 4.7% | 0.73 | 1.00 |

## First Sentence Roles

| role | first_sentence_papers | share |
| --- | --- | --- |
| evaluation | 41 | 27.5% |
| background | 29 | 19.5% |
| method | 18 | 12.1% |
| key_idea | 16 | 10.7% |
| gap | 14 | 9.4% |
| problem | 12 | 8.1% |
| result | 8 | 5.4% |
| limitation | 7 | 4.7% |
| objective | 3 | 2.0% |
| future_work | 1 | 0.7% |

## Last Sentence Roles

| role | last_sentence_papers | share |
| --- | --- | --- |
| evaluation | 36 | 24.2% |
| result | 35 | 23.5% |
| implication | 19 | 12.8% |
| method | 14 | 9.4% |
| problem | 11 | 7.4% |
| comparison | 9 | 6.0% |
| resource | 8 | 5.4% |
| future_work | 5 | 3.4% |
| key_idea | 5 | 3.4% |
| limitation | 4 | 2.7% |
| gap | 2 | 1.3% |
| background | 1 | 0.7% |

## Top Role Transitions

| from_role | to_role | count |
| --- | --- | --- |
| evaluation | evaluation | 61 |
| method | method | 55 |
| method | evaluation | 39 |
| evaluation | method | 38 |
| method | result | 32 |
| evaluation | result | 28 |
| result | result | 25 |
| result | method | 22 |
| result | evaluation | 20 |
| evaluation | gap | 18 |
| gap | evaluation | 17 |
| background | method | 17 |
| background | background | 17 |
| gap | method | 16 |
| method | comparison | 15 |

## Output Files

- `abstract_sentence_roles.csv`: one row per tagged sentence.
- `atlas_payload_2026-05-09.json`: raw embedded explorer payload snapshot.
- `role_frequency.csv`: role-level frequency and mean position.
- `role_position_quintiles_pct.csv`: role distribution over abstract position quintiles.
- `role_transitions.csv`: adjacent role-pair counts.
- `role_by_technical_phylum.csv`: role mix by technical taxonomy branch.
- `role_by_year_share.csv`: role shares by publication year.
- `role_frequency.png`: role-frequency chart.
- `role_position_heatmap.png`: role-by-position heatmap.
- `role_transition_heatmap.png`: adjacent role transition heatmap.
