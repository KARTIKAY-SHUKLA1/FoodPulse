import os
import sys
import json
from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient


def notebook():
    book = nb.v4.new_notebook()

    def section(title, code):
        book.cells.extend([nb.v4.new_markdown_cell(title), nb.v4.new_code_cell(code)])

    section(
        """# FoodPulse | Demand and the purchase journey
Run after ETL. The first panel studies a selected customer sample in Mexico. All subsequent commercial and operational numbers are simulated in INR.""",
        """from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display, Image
root = Path('..') if Path.cwd().name=='notebooks' else Path('.')
def read(name, folder='processed'):
    return pd.read_csv(root/'data'/folder/(name+'.csv'))
def plot(name,title,x,y,source='Simulation'):
    ax=plt.gca()
    ax.set(title=source+'  |  '+title,xlabel=x,ylabel=y)
    sns.despine()
    path=root/'reports'/'figures'/(name+'.png')
    plt.tight_layout()
    plt.savefig(path,dpi=190)
    plt.close()
    display(Image(filename=str(path),width=720))
sns.set_theme(style='whitegrid',palette=['#087F80','#E77645','#283E61'],rc={'figure.figsize':(9,4)})
real=read('observed')
display(real.describe(), read('RealPartners').head())
m=read('RealTrend')
plt.plot(pd.to_datetime(m.month),m.volume,marker='.')
plt.xticks(rotation=25)
plot('observed','Orders from the top 100 customers','Month','Orders','Encalientes')""",
    )
    section(
        """## Coverage and quality
Subtotal cells were removed before counting. Missing durations correspond to cancelled orders. Order amounts include cancelled baskets, while gross excludes them.""",
        """o=read('orders','synthetic')
display(pd.read_csv(root/'reports/quality.csv'),o.describe(),o.status.value_counts())
done=o.dropna(subset=['minutes'])
sns.histplot(done.gross,bins=24)
plot('basket','Completed basket distribution','Before discounts (INR)','Orders')
d=read('Daily')
plt.plot(pd.to_datetime(d.day),d.placed,label='Placed')
plt.plot(pd.to_datetime(d.day),d.completed,label='Completed')
plt.legend()
plt.xticks(rotation=25)
plot('volume','Daily demand','Session date','Orders')""",
    )
    section(
        """## Where does service slow down?
Compare completion and cancellation rates alongside volume. The 45 minute cutoff is an analytical threshold.""",
        """display(read('Restaurants').sort_values('mean_minutes',ascending=False).head(), read('Zones'),read('Hours'))
sns.histplot(done,x='minutes',hue='zone',multiple='stack',binwidth=3)
plt.axvline(45,color='#A32331',linestyle='--')
plot('delivery','Time from placement to delivery','Minutes','Orders')
h=read('Hours').sort_values('hour_of_day')
plt.bar(h.hour_of_day,h.cancellation*100)
plot('cancel','Cancellations by placement hour','Local hour','Cancelled (%)')
display(done[['amount','discount','hour_of_day','minutes']].corr().round(3))""",
    )
    section(
        """## Which step loses the most sessions?
Rates use the preceding step. Compare conditional rates with total counts before choosing an experiment.""",
        """f=read('Funnel')
display(f,read('Abandonment'))
for key in ['segment','channel','month']:
    display(read('By_'+key))
bars=plt.barh(f.stage,f.reached,color=['#203952','#226178','#087F80','#4DA891','#EB814E'])
plt.bar_label(bars,padding=5)
plt.xlim(0,27000)
plt.gca().invert_yaxis()
plot('funnel','From search to completed order','Sessions','')""",
    )
    section(
        """## Does high conversion imply low acquisition cost?
Compare paid search with affiliates. Media cost per click differs by design. Attributed basket value excludes discounts and is not profit.""",
        """display(read('Ads_campaign'),read('Ads_channel'),read('Offers'))
a=read('Acquisition')
plt.plot(pd.to_datetime(a.day),a.cumulative)
plt.xticks(rotation=25)
plot('buyers','Cumulative first purchases','Session date','Buyers')""",
    )
    book.cells.append(
        nb.v4.new_markdown_cell(
            "## Decision\nTest menu clarity first. Investigate West dispatch separately. These patterns reflect the generator, so validate hypotheses on instrumented traffic before reallocating spend."
        )
    )
    kernel = Path(".venv/foodpulse/kernels/foodpulse").resolve()
    kernel.mkdir(parents=True, exist_ok=True)
    (kernel / "kernel.json").write_text(
        json.dumps(
            dict(
                argv=[
                    sys.executable,
                    "-m",
                    "ipykernel_launcher",
                    "-f",
                    "{connection_file}",
                ],
                display_name="FoodPulse",
                language="python",
            )
        )
    )
    os.environ["JUPYTER_PATH"] = str(kernel.parents[1])
    os.environ["MPLBACKEND"] = "Agg"
    for key in [
        "IPYTHONDIR",
        "JUPYTER_RUNTIME_DIR",
        "JUPYTER_CONFIG_DIR",
        "MPLCONFIGDIR",
    ]:
        os.environ[key] = str(kernel.parents[1] / key)
    NotebookClient(book, kernel_name="foodpulse", timeout=120).execute()
    nb.write(book, "notebooks/FoodPulse.ipynb")
