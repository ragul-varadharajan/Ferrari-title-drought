import sys, pathlib, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(r / "scripts"))
import common
common.build(r, ['results','qualifying','constructor_standings'],['season_team','quali_gap','race_entry'])
d=pd.read_csv(r/"data/clean/season_team.csv"); d[d.team=="ferrari"].plot.bar(x="year",y="gap_to_champion",color="#c00000",legend=False,figsize=(11,5),title="Ferrari: points behind the champion team"); out="gap.png"
plt.tight_layout(); plt.savefig(r / "images" / out, dpi=140)
