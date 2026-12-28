# House Floor Attempt Pilot

The registered sample contains 20 development bills. This report records the selection
and two checks on the original labels. Review of the individual attempts is in progress.

[Sample with source records](house-floor-attempt-pilot-sample.csv) · [Study protocol](../papers/empirical-validation/house-floor-attempt-study-protocol.md)

## First recorded dates

The original committee-to-floor statistic counts bills observed at both stages. The
first recorded dates establish the order when they differ. A floor visit before committee
advancement can coexist with a later floor visit. The counts below concern first dates.

| Congress | Both stages | Advancement first | Floor first | Same day, unresolved | Missing date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 116th–117th | 1176 | 1043 | 97 | 36 | 0 |
| 118th | 600 | 584 | 15 | 1 | 0 |

## Suspension evidence in the original mixed-route category

A direct start requires a House floor action explicitly saying the bill was considered
under suspension. Rule descriptions that mention suspension do not meet that criterion.
The extract covers selected Floor actions. A missing direct start leaves other
procedural evidence to review, including motions on Senate amendments recorded under
Resolving Differences. The counts are a source diagnostic and do not recode the panel.

| Cohort | Originally mixed | Direct House suspension start |
| --- | ---: | ---: |
| Development, 116th | 17 | 1 |
| Development, 117th | 21 | 5 |
| Pilot, 116th | 6 | 0 |
| Pilot, 117th | 6 | 1 |

Sources are the [frozen bill panel](../data/validation/raw/house_agenda_control.csv)
and [House procedure action extract](../data/validation/raw/house_procedure_audit_actions.csv).

Run `make house-floor-attempt-pilot` to regenerate both files from committed inputs.
