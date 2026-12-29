# Why hasn't Ferrari won a title since 2008?
SQL, Python and Power BI on Formula 1 results, 2009 to 2026.

![Gap](images/gap.png)

## Findings (Ferrari against each season's champion team, per-season averages)
| Measure | Ferrari | Champions |
|---|---|---|
| Wins | 2.3 | 12.8 |
| Poles | 2.8 | 12.8 |
| Poles turned into wins | 29% | 60% |
| Cars not classified | 11.5% | 6.5% |
| Average best qualifying position | 4.3 | 1.8 |

- Qualifying pace is the first gap: Ferrari took pole in 13% of races, champions in 63%.
- Even from pole, Ferrari converts about half as often.
- Cars fail to finish more often.
- The closest season was 2024, 14 points short.

**Reading:** pace, conversion and reliability all fall short. Results data cannot separate car design, strategy, driver error and management.

## Run
`python scripts/run.py`, then open `powerbi/FerrariDrought.pbip` in Power BI Desktop and click Refresh.

## Data
[F1DB](https://github.com/f1db/f1db), CC BY 4.0, filtered to 2009 onwards.

Built with AI assistance.
