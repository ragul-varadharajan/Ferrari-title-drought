"""Writes the Power BI project (PBIP): semantic model (TMDL) and two report pages."""
import json, pathlib, shutil
root = pathlib.Path(__file__).resolve().parents[1] / "powerbi"
N = "FerrariDrought"
RAW = "https://raw.githubusercontent.com/ragul-varadharajan/ferrari-title-drought/main/data/clean/"
S = "https://developer.microsoft.com/json-schemas/fabric/"
def w(path, content):
    p = root / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content if isinstance(content, str) else json.dumps(content, indent=2))
shutil.rmtree(root, ignore_errors=True)

w(f"{N}.pbip", {"$schema": S+"pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                "artifacts": [{"report": {"path": f"{N}.Report"}}], "settings": {"enableAutoRecovery": True}})
m, r = f"{N}.SemanticModel", f"{N}.Report"
w(f"{m}/definition.pbism", {"version": "4.2", "settings": {}})
w(f"{m}/definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
w(f"{m}/definition/model.tmdl", "model Model\n\tculture: en-GB\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n")

TYPES = {"d": ("dateTime", "type date"), "s": ("string", "type text"), "n": ("double", "type number")}
def table(name, cols, measures):
    out = [f"table {name}\n"]
    for mname, dax, fmt in measures:
        out.append(f"\tmeasure '{mname}' = {dax}\n\t\tformatString: {fmt}\n")
    for c, t in cols:
        out.append(f"\tcolumn {c}\n\t\tdataType: {TYPES[t][0]}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n")
    types = ", ".join(f'{{"{c}", {TYPES[t][1]}}}' for c, t in cols)
    out.append(f"""\tpartition {name} = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(Web.Contents("{RAW}{name}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    Headers = Table.PromoteHeaders(Source),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US")
\t\t\t\tin
\t\t\t\t    Typed
""")
    w(f"{m}/definition/tables/{name}.tmdl", "\n".join(out))

table("season_team", [("year","n"),("team","s"),("position","n"),("points","n"),("gap_to_champion","n"),("champion","n"),("wins","n"),("podiums","n"),("poles","n"),("wins_from_pole","n"),("dnf_pct","n"),("places_gained","n")],
 [("Total points", "SUM(season_team[points])", "#,0"), ("Gap to champion", "SUM(season_team[gap_to_champion])", "#,0"), ("Total wins", "SUM(season_team[wins])", "0"), ("Total poles", "SUM(season_team[poles])", "0"), ("DNF %", "AVERAGE(season_team[dnf_pct])", "0.0"), ("Pole conversion %", "DIVIDE(SUM(season_team[wins_from_pole]), SUM(season_team[poles])) * 100", "0")])
def col(t, c): return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "queryRef": f"{t}.{c}"}
def mea(t, c): return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "queryRef": f"{t}.{c}"}
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def visual(page, name, kind, x, y, wd, ht, title, roles):
    w(f"{r}/definition/pages/{page}/visuals/{name}/visual.json", {
        "$schema": S+"item/report/definition/visualContainer/1.0.0/schema.json", "name": name,
        "position": {"x": x, "y": y, "width": wd, "height": ht, "z": 0, "tabOrder": 0},
        "visual": {"visualType": kind,
                   "query": {"queryState": {k: {"projections": v} for k, v in roles.items()}},
                   "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontColor": {"solid": {"color": lit("'#333333'")}}}}]}}})

w(f"{r}/definition.pbir", {"$schema": S+"item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                           "datasetReference": {"byPath": {"path": f"../{m}"}}})
w(f"{r}/definition/version.json", {"$schema": S+"item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(f"{r}/definition/report.json", {"$schema": S+"item/report/definition/report/1.0.0/schema.json", "themeCollection": {}, "layoutOptimization": "None"})
pages = [('overview', 'Ferrari by season'), ('compare', 'Team comparison')]
w(f"{r}/definition/pages/pages.json", {"$schema": S+"item/report/definition/pagesMetadata/1.0.0/schema.json",
                                       "pageOrder": [p for p, _ in pages], "activePageName": pages[0][0]})
for p, title in pages:
    w(f"{r}/definition/pages/{p}/page.json", {"$schema": S+"item/report/definition/page/1.0.0/schema.json",
        "name": p, "displayName": title, "displayOption": "FitToPage", "width": 1280, "height": 720})

s="season_team"
visual("overview","gap","clusteredColumnChart",20,20,620,340,"Points behind the champion (select a team)",{"Category":[col(s,"year")],"Y":[mea(s,"Gap to champion")]})
visual("overview","wins","lineChart",660,20,600,340,"Wins and poles",{"Category":[col(s,"year")],"Y":[mea(s,"Total wins"),mea(s,"Total poles")]})
visual("overview","team","slicer",20,380,240,320,"Team",{"Values":[col(s,"team")]})
visual("overview","dnf","lineChart",280,380,480,320,"Did not finish %",{"Category":[col(s,"year")],"Y":[mea(s,"DNF %")]})
visual("overview","conv","lineChart",780,380,480,320,"Pole to win %",{"Category":[col(s,"year")],"Y":[mea(s,"Pole conversion %")]})
visual("compare","table","tableEx",20,20,1240,680,"All teams",{"Values":[col(s,"team"),mea(s,"Total points"),mea(s,"Total wins"),mea(s,"Total poles"),mea(s,"Pole conversion %"),mea(s,"DNF %")]})
