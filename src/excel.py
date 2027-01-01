import pandas as pd
import xlsxwriter

FILE = "dashboards/excel/FoodPulse.xlsx"


def workbook(q):
    with xlsxwriter.Workbook(FILE) as b:
        title = b.add_format(
            dict(
                bg_color="#183551",
                font_color="white",
                bold=True,
                font_size=15,
                valign="vcenter",
            )
        )
        label = b.add_format(
            dict(bg_color="#D7F0EB", font_color="#124E55", bold=True, valign="vcenter")
        )
        formats = [
            b.add_format(
                dict(num_format=x, font_color="#145969", bold=True, font_size=14)
            )
            for x in ["#,##0", "#,##0.00", "0.00%"]
        ]

        def page(name, heading, last=7):
            w = b.add_worksheet(name)
            w.hide_gridlines(2)
            w.set_tab_color("#E88451" if name.startswith("Real") else "#14857F")
            w.set_column(0, last, 17)
            w.set_column(0, 0, 26)
            w.set_row(0, 36)
            w.merge_range(0, 0, 0, last, "FoodPulse    /    " + heading, title)
            w.freeze_panes(4, 1)
            w.set_landscape()
            w.fit_to_pages(1, 1)
            return w

        front = page("Overview", "Simulated commerce    /    Q1 2025    /    INR")
        a = q["Summary"].iloc[0]
        f = q["Funnel"].reached
        m = q["Ads_campaign"].sum(numeric_only=True)
        metrics = [
            ("Placed", "SUM(Daily!B5:B94)", a.placed, 0),
            ("Completed", "SUM(Daily!C5:C94)", a.completed, 0),
            ("Gross value", "SUM(Daily!D5:D94)", a.gross, 0),
            ("Gross AOV", "D5/C5", a.aov, 1),
            ("Completion", "C5/B5", a.completed / a.placed, 2),
            ("Cancellation", "1-F5", a.cancellation, 2),
            ("Search to order", "Funnel!B9/Funnel!B5", f.iloc[-1] / f.iloc[0], 2),
            ("Cart loss", "1-Funnel!B9/Funnel!B7", q["Abandonment"].cart[0], 2),
            ("Checkout loss", "1-Funnel!B9/Funnel!B8", q["Abandonment"].checkout[0], 2),
            ("Media spend", "SUM(Ads_campaign!D5:D13)", m.spend, 0),
            ("CAC", "E9/SUM(Ads_campaign!E5:E13)", m.spend / m.acquired, 1),
            ("ROAS (x)", "SUM(Ads_campaign!G5:G13)/E9", m.attributed / m.spend, 1),
        ]
        for i, (name, formula, value, fmt) in enumerate(metrics):
            r, c = 3 + i // 6 * 4, 1 + i % 6
            front.set_row(r, 27)
            front.set_row(r + 1, 28)
            front.write(r, c, name, label)
            front.write_formula(r + 1, c, "=" + formula, formats[fmt], value)
        front.merge_range(
            "A2:H2",
            "Use RealTrend and RealPartners for observed demand only. Filters on detail tabs do not change these totals.",
            label,
        )

        def chart(w, name, col, n, caption, cell, kind):
            ch = b.add_chart({"type": kind})
            ch.add_series(
                dict(
                    categories=[name, 4, 0, n + 3, 0],
                    values=[name, 4, col, n + 3, col],
                    fill={"color": "#16877D"},
                    line={"color": "#196379"},
                )
            )
            ch.set_title({"name": caption})
            ch.set_legend({"none": True})
            ch.set_size({"width": 510, "height": 290})
            w.insert_chart(cell, ch)

        chart(front, "Daily", 2, 90, "Completed orders by day", "A12", "line")
        chart(front, "Funnel", 1, 5, "Sessions reaching each step", "E12", "bar")
        for key in [
            "RealTrend",
            "RealPartners",
            "Daily",
            "Funnel",
            "By_channel",
            "Ads_campaign",
            "Ads_channel",
            "Restaurants",
            "Hours",
            "Zones",
            "Summary",
        ]:
            d = q[key].copy()
            w = page(
                key,
                (
                    "Observed sample    /    "
                    if key.startswith("Real")
                    else "Simulation    /    "
                )
                + key.replace("_", " "),
                max(7, len(d.columns) - 1),
            )
            w.merge_range(
                "A2:H2",
                (
                    "Encalientes  |  Sanchez et al. 2023  |  CC BY 4.0  |  DOI 10.17632/2h5v92w5hm.1"
                    if key.startswith("Real")
                    else "Q1 2025    /    Money in INR    /    Delay above 45 minutes    /    ROAS in multiples"
                ),
                label,
            )
            cols = []
            for col in d:
                fmt = (
                    "0.00%"
                    if col
                    in "ctr conversion loss_rate growth cancellation delay_rate utilization".split()
                    else "#,##0.00" if d[col].dtype.kind == "f" else "#,##0"
                )
                cols.append(dict(header=col, format=b.add_format({"num_format": fmt})))
            w.add_table(
                3,
                0,
                len(d) + 3,
                len(cols) - 1,
                dict(
                    columns=cols,
                    data=d.astype(object).where(d.notna(), None).values.tolist(),
                    style="Table Style Medium 2",
                    name="FP_" + key,
                ),
            )
            w.conditional_format(
                4, 1, len(d) + 3, 1, {"type": "data_bar", "bar_color": "#8BCEC3"}
            )
            if key == "RealTrend":
                chart(
                    w, key, 1, len(d), "Monthly orders in selected sample", "F5", "line"
                )
        w = page("Actions", "Decisions to test")
        for i, line in enumerate(
            [
                "Observed   |   Check reach beyond the top 100 before offering partner incentives.",
                "Simulation   |   Test clearer menu prices. Track menu to cart and completed AOV.",
                "Simulation   |   Pilot affiliate expansion. Track marginal CAC and repeat buyers.",
                "Simulation   |   Test West dispatch coverage. Monitor delay share and cancellations.",
            ]
        ):
            w.merge_range(3 + i * 2, 0, 3 + i * 2, 7, line, label)


def strip_save_path():
    """Remove the local directory and editor account without rewriting PivotTables."""
    from pathlib import Path
    import re
    from zipfile import ZipFile

    path = Path(FILE)
    temp = path.with_suffix(".tmp.xlsx")
    with ZipFile(path) as source:
        xml = source.read("xl/workbook.xml")
        clean = re.sub(
            rb'<mc:AlternateContent[^>]*>\s*<mc:Choice Requires="x15">\s*'
            rb'<x15ac:absPath [^>]*/>\s*</mc:Choice>\s*</mc:AlternateContent>',
            b"", xml,
        )
        properties = source.read("docProps/core.xml")
        public = re.sub(
            rb"<cp:lastModifiedBy>[^<]*</cp:lastModifiedBy>", b"", properties
        )
        if clean == xml and public == properties:
            return
        replacements = {"xl/workbook.xml": clean, "docProps/core.xml": public}
        with ZipFile(temp, "w") as target:
            for item in source.infolist():
                content = replacements.get(item.filename)
                target.writestr(item, source.read(item) if content is None else content)
    temp.replace(path)
