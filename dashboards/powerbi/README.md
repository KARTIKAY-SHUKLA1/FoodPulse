# FoodPulse Desktop project

The [PBIP](project/FoodPulse.pbip) links a native report to a five-table import model. The tracked Root parameter is a placeholder so the project can move between machines.

## Open with local data

Run the [pipeline](../../README.md) once if the CSVs are missing. From the repository root run these commands in PowerShell.

~~~powershell
.\.venv\Scripts\python.exe build_bi.py --local
Start-Process .\dashboards\powerbi\local\FoodPulse.pbip
~~~

Use Home → Refresh after opening. The local folder is ignored. Alternatively open the tracked PBIP, edit the Root text parameter to the absolute repository directory without a trailing slash, and apply changes. Keep machine paths out of commits. The generator without --local rewrites the tracked template. Close Desktop before regenerating either copy.

## Report map

Each 1360 × 760 page has two dropdown slicers, four cards and three analytical visuals. Simulation labels cover Q1 2025. Currency is INR.

|Page|Slicers|Decision|
|---|---|---|
|Executive|Month, channel|Compare daily gross and demand by zone. The separately labelled Encalientes panel tracks monthly observed counts independently.|
|Product|Month, segment|Compare stages, prior-step losses and conversion by paid channel.|
|Growth|Month, channel|Compare first and repeat orders, channel ROAS and campaign efficiency. Only campaign-level filters preserve spend grain.|
|Operations|Month, zone|Compare hourly loads, delays above 45 minutes and restaurant performance.|

Campaigns[campaign] filters Sessions[campaign]. Sessions[sid] filters Events[sid] and Orders[sid]. All three are single-direction one-to-many relationships. Observed remains disconnected. [Power Query](ReadTable.pq) supplies typed CSV partitions. [Measures](Measures.dax) are hosted on Sessions. The optional [theme](theme.json) can be imported separately.

## Repeat the engine checks

With only the local FoodPulse project open in Desktop, run from the repository root in Windows PowerShell. The check requires an exact Root match and validates the supplied seed.

~~~powershell
$app = @(Get-Process PBIDesktop | Where-Object MainWindowTitle -Like '*FoodPulse*')
if ($app.Count -ne 1) { throw 'Select one FoodPulse Desktop instance' }
$engine = Get-CimInstance Win32_Process -Filter "Name='msmdsrv.exe' AND ParentProcessId=$($app[0].Id)"
$port = (Get-NetTCPConnection -OwningProcess $engine.ProcessId -State Listen | Select-Object -First 1).LocalPort
powershell -NoProfile -ExecutionPolicy Bypass -File .\verify_bi.ps1 -Port $port -Refresh
~~~

The verifier checks results in the Desktop engine. It cannot inspect visual clipping or prove a mouse click works. See [validation](../../docs/validation.md).
