"""Generate the tracked template or an ignored, machine-specific Desktop copy."""

import csv
import json
import sys
from pathlib import Path

base = Path("dashboards/powerbi")
local = "--local" in sys.argv
root = base / ("local" if local else "project")
report = root / "FoodPulse.Report"
model = root / "FoodPulse.SemanticModel"
definition = report / "definition"
schema = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"


def save(path, obj, url=None):
    path.parent.mkdir(exist_ok=True, parents=True)
    if url:
        obj = {"$schema": schema + url + "/schema.json", **obj}
    path.write_text(
        json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )


save(
    root / "FoodPulse.pbip",
    dict(
        version="1.0",
        artifacts=[dict(report=dict(path=report.name))],
        settings=dict(enableAutoRecovery=True),
    ),
)
save(
    report / "definition.pbir",
    dict(version="4.0", datasetReference=dict(byPath=dict(path="../" + model.name))),
)
save(model / "definition.pbism", dict(version="1.0", settings={}))
measures = []
for line in (base / "Measures.dax").read_text(encoding="utf-8-sig").splitlines():
    n, e = line.split(" = ", 1)
    fmt = "#,0"
    if n.endswith(("Rate", "Share", "Loss", "Conversion", "Usage")) or n == "CTR":
        fmt = "0.00%"
    if n.endswith("INR") or n in ["AOV", "Net Basket", "CAC", "CPO"]:
        fmt = "₹#,0.00"
    if n.endswith("Minutes"):
        fmt = "0.00"
    if n == "ROAS":
        fmt = '0.00"x"'
    measures.append(dict(name=n, expression=e, formatString=fmt))
tables = []
for t in ["Observed", "Campaigns", "Sessions", "Orders", "Events"]:
    folder = "processed" if t == "Observed" else "synthetic"
    with (Path("data") / folder / (t.lower() + ".csv")).open() as f:
        headers = next(csv.reader(f))
    cols = []
    for h in headers:
        typ = (
            "string"
            if h in "campaign month channel status zone segment stage".split()
            else (
                "dateTime"
                if h in "stamp placed delivered started day".split()
                else "double" if h == "minutes" else "int64"
            )
        )
        col = dict(name=h, dataType=typ, sourceColumn=h, summarizeBy="none")
        if h == "stage":
            col["sortByColumn"] = "step"
        if h == "day":
            col["formatString"] = "dd MMM"
        cols.append(col)
    m = (
        (base / "ReadTable.pq")
        .read_text(encoding="utf-8-sig")
        .split("=>", 1)[1]
        .strip()
        .replace("let\n", f'let\n    folder="{folder}", name="{t.lower()}",\n', 1)
    )
    tab = dict(
        name=t,
        columns=cols,
        partitions=[
            dict(
                name=t, mode="import", source=dict(type="m", expression=m.splitlines())
            )
        ],
    )
    if t == "Sessions":
        tab["measures"] = measures
    tables.append(tab)
rels = [
    dict(
        name=a + "To" + b,
        fromTable=a,
        fromColumn=k,
        toTable=b,
        toColumn=k,
        crossFilteringBehavior="oneDirection",
    )
    for a, b, k in [
        ("Sessions", "Campaigns", "campaign"),
        ("Events", "Sessions", "sid"),
        ("Orders", "Sessions", "sid"),
    ]
]
folder = str(Path.cwd()).replace('"', '""') if local else "SET_PROJECT_ROOT"
save(
    model / "model.bim",
    dict(
        compatibilityLevel=1601,
        model=dict(
            culture="en-US",
            tables=tables,
            relationships=rels,
            defaultPowerBIDataSourceVersion="powerBI_V3",
            expressions=[
                dict(
                    name="Root",
                    kind="m",
                    expression=f'"{folder}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
                )
            ],
        ),
    ),
)
save(definition / "version.json", dict(version="2.0.0"), "versionMetadata/1.0.0")
save(
    definition / "report.json",
    dict(
        themeCollection=dict(
            baseTheme=dict(
                name="CY24SU06", reportVersionAtImport="5.55", type="SharedResources"
            )
        ),
        settings=dict(
            useStylableVisualContainerHeader=True, exportDataMode="AllowSummarized"
        ),
    ),
    "report/2.0.0",
)
pages = [
    "Executive Business Overview",
    "Product and Conversion Analytics",
    "Growth and Campaign Analytics",
    "Delivery and Operations Analytics",
]
ids = [f"{i+1:020}" for i in range(4)]
save(
    definition / "pages/pages.json",
    dict(pageOrder=ids, activePageName=ids[0]),
    "pagesMetadata/1.0.0",
)


def lit(v):
    return dict(expr=dict(Literal=dict(Value=v)))


def string(s):
    return lit("'" + s + "'")


def color(s):
    return dict(solid=dict(color=string(s)))


def obj(**properties):
    return [dict(properties=properties)]


def field(s):
    t, h = s.split(".") if "." in s else ("Sessions", s)
    typ = "Column" if "." in s else "Measure"
    return {typ: dict(Expression=dict(SourceRef=dict(Entity=t)), Property=h)}


def visual(kind, title, box, sort=None, **roles):
    global index
    index += 1
    vid = f"{i+1:02}{index:018}"
    x, y, w, h = box
    query = {}
    for role, fields in roles.items():
        query[role] = dict(
            projections=[
                dict(
                    field=field(s),
                    queryRef=s if "." in s else "Sessions." + s,
                    nativeQueryRef=s.split(".")[-1],
                )
                for s in fields.split("|")
            ]
        )
    q = dict(queryState=query)
    if sort:
        q["sortDefinition"] = dict(
            sort=[
                dict(
                    field=field(sort),
                    direction="Ascending" if "." in sort else "Descending",
                )
            ]
        )
    objects = {}
    container = dict(
        title=obj(
            show=lit("true"),
            text=string(title),
            fontSize=lit("12D"),
            fontColor=color("#173450"),
            bold=lit("true"),
        ),
        background=obj(
            show=lit("true"), color=color("#FFFFFF"), transparency=lit("0D")
        ),
        border=obj(show=lit("true"), color=color("#D6E3EA"), radius=lit("9D")),
    )
    if kind == "card":
        objects = dict(
            labels=obj(
                fontSize=lit("23D"), color=color("#096E71"), labelDisplayUnits=lit("1D")
            ),
            categoryLabels=obj(show=lit("false")),
        )
    if kind == "slicer":
        objects = dict(data=obj(mode=string("Dropdown")), header=obj(show=lit("false")))
    if kind in ["lineChart", "clusteredBarChart", "clusteredColumnChart"]:
        objects = dict(
            dataPoint=obj(defaultColor=color("#117D80")),
            categoryAxis=obj(showAxisTitle=lit("false")),
            valueAxis=obj(showAxisTitle=lit("false")),
        )
    if kind == "pivotTable":
        objects = dict(
            subTotals=obj(rowSubtotals=lit("false"), columnSubtotals=lit("false"))
        )
    if kind == "textbox":
        container = dict(
            background=obj(
                show=lit("true"), color=color("#16334C"), transparency=lit("0D")
            )
        )
        objects = dict(
            general=obj(
                paragraphs=[
                    dict(
                        textRuns=[
                            dict(
                                value=title,
                                textStyle=dict(
                                    fontSize="17pt",
                                    fontFamily="Segoe UI Semibold",
                                    color="#FFFFFF",
                                ),
                            )
                        ]
                    )
                ]
            )
        )
    v = dict(visualType=kind, objects=objects, visualContainerObjects=container)
    if roles:
        v["query"] = q
    save(
        page / f"visuals/{vid}/visual.json",
        dict(
            name=vid,
            position=dict(x=x, y=y, width=w, height=h, z=index, tabOrder=index),
            visual=v,
        ),
        "visualContainer/2.1.0",
    )


for i, name in enumerate(pages):
    index = 0
    page = definition / "pages" / ids[i]
    save(
        page / "page.json",
        dict(
            name=ids[i],
            displayName=name,
            displayOption="FitToPage",
            height=760,
            width=1360,
            objects=dict(
                background=obj(color=color("#EDF3F6"), transparency=lit("0D"))
            ),
        ),
        "page/2.0.0",
    )
    visual(
        "textbox",
        f"  FoodPulse   /   0{i+1}    {name}    ·    Simulation",
        (16, 12, 874, 66),
    )
    for j, s in enumerate(
        [
            "Campaigns.month",
            [
                "Campaigns.channel",
                "Sessions.segment",
                "Campaigns.channel",
                "Orders.zone",
            ][i],
        ]
    ):
        visual(
            "slicer", s.split(".")[1].title(), (902 + j * 226, 10, 216, 72), Values=s
        )
    cards = [
        ["Gross INR", "Placed Orders", "AOV", "Completion Rate"],
        ["Searches", "Conversion", "Cart Loss", "Checkout Loss"],
        ["Spend INR", "First Buyers", "CAC", "ROAS"],
        ["Mean Minutes", "Median Minutes", "Late Share", "Cancellation Rate"],
    ][i]
    for j, m in enumerate(cards):
        visual("card", m, (16 + j * 335, 94, 323, 92), Values=m)
    left = (16, 200, 658, 260)
    right = (686, 200, 658, 260)
    bottom = (16, 474, 1328, 272)
    if i == 0:
        visual(
            "lineChart",
            "Daily gross order value   /   INR",
            left,
            "Sessions.day",
            Category="Sessions.day",
            Y="Gross INR",
            Tooltips="Completed Orders|Discount INR",
        )
        visual(
            "clusteredBarChart",
            "Demand by delivery zone",
            right,
            "Placed Orders",
            Category="Orders.zone",
            Y="Placed Orders",
            Tooltips="Gross INR|Completion Rate",
        )
        visual(
            "lineChart",
            "OBSERVED   /   Encalientes · top 100 customers · independent of simulation filters",
            bottom,
            "Observed.month",
            Category="Observed.month",
            Y="Observed Orders",
            Tooltips="Observed Buyers",
        )
    if i == 1:
        visual(
            "funnel",
            "Sessions by last step reached or exceeded",
            left,
            "Reached",
            Category="Events.stage",
            Y="Reached",
        )
        visual(
            "clusteredBarChart",
            "Search to delivery by channel",
            right,
            "Conversion",
            Category="Campaigns.channel",
            Y="Conversion",
        )
        visual(
            "tableEx",
            "Losses from the preceding step",
            bottom,
            "Events.stage",
            Values="Events.stage|Reached|Prior Sessions|Lost Sessions|Drop Rate",
        )
    if i == 2:
        visual(
            "clusteredColumnChart",
            "First and repeat orders",
            left,
            "Campaigns.month",
            Category="Campaigns.month",
            Y="First Buyers|Repeat Orders",
            Tooltips="Returning Buyers",
        )
        visual(
            "clusteredBarChart",
            "Attributed net basket per rupee spent",
            right,
            "ROAS",
            Category="Campaigns.channel",
            Y="ROAS",
            Tooltips="CAC|Spend INR",
        )
        visual(
            "tableEx",
            "Paid campaigns   /   same-session attribution",
            bottom,
            "Spend INR",
            Values="Campaigns.campaign|Spend INR|CTR|Click Conversion|First Buyers|Net Basket|CAC|CPO|ROAS|Discount Usage",
        )
    if i == 3:
        visual(
            "clusteredColumnChart",
            "Placements by local hour",
            left,
            "Orders.hour_of_day",
            Category="Orders.hour_of_day",
            Y="Placed Orders",
            Tooltips="Cancellation Rate",
        )
        visual(
            "clusteredBarChart",
            "Share above 45 minutes",
            right,
            "Late Share",
            Category="Orders.zone",
            Y="Late Share",
            Tooltips="Mean Minutes",
        )
        visual(
            "tableEx",
            "Restaurant review   /   longest average delivery first",
            bottom,
            "Mean Minutes",
            Values="Orders.rid|Placed Orders|Completed Orders|Completion Rate|Cancellation Rate|Mean Minutes|Late Share",
        )
