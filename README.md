# CIS 5370 Final Project

Analyzing Healthcare Ransomware Disruption and Recovery.

## Programmer 1 — incident selection

Download `incidents.csv` from [The Ransomware Decade v1.0.0, Sarabi et al.](https://zenodo.org/records/15571866). Save it in the repository directory. From that directory run the following with Python 3.8 or later. The script uses the standard library and checks the input against the release checksum.

```sh
python select_incidents.py incidents.csv --review eligibility_review.csv
```

Running without `--review` generates the candidate ranking alone. Each year has a separate ascending SHA-256 ordering of the UTF-8 UUID text. Candidate counts for 2020 through 2023 are 124, 187, 136 and 223. The script walks each ranked list until it reaches six included incidents. A gap in the reviewed prefix stops selection.

| File | Use |
| --- | --- |
| outputs/ranked_candidates.csv | Year, rank, UUID, dataset victim and date, digest and original source list |
| eligibility_review.csv | Editable decisions keyed by UUID, source URLs and evidence summaries |
| outputs/selected_incidents.csv | The 24 selected IDs with the evidence used to include each |
| outputs/exclusion_log.csv | Skipped candidates with the rationale for each replacement |

### Eligibility decisions

Use the release date field to form the initial pool. During review, check the actual event year when the source identifies a different year or describes later litigation. Count a health system and its affected facilities once per attack. An incident confined to a service provider is outside the sample, even when it affected a hospital's patients. An operating care organization's own legacy systems qualify. Sparse reporting about care effects is compatible with inclusion.

Evidence summaries come from public reporting archived in the release's incidents.zip, with supplemental sources identified in the review. Selection accepts public reporting of ransomware operations involving data extortion when supported by a documented demand or corroborating reporting. Encryption, interruption of care and patient harm each require their own evidence. The SERV attribution is circumstantial. The Brookside exclusion records an unresolved date and identity discrepancy. Revisit these judgments if stronger evidence emerges, then review the next ranked candidate or trim unused decisions and regenerate all outputs.

This is an eligibility review. The service-specific evidence sheet and the independent coding of six cases are separate project tasks.
