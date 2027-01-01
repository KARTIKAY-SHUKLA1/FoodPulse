param([Parameter(Mandatory=$true)][int]$Port, [switch]$Refresh)
$ErrorActionPreference="Stop"
$bin="$env:ProgramFiles\Microsoft Power BI Desktop\bin"
[void][Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.Tabular.dll")
$server=New-Object Microsoft.AnalysisServices.Tabular.Server

$server.Connect("Data Source=localhost:$port")
$db=$server.Databases[0]
$m=$db.Model

if (($m.Tables.Name -join ',') -ne 'Observed,Campaigns,Sessions,Orders,Events' -or
    $m.Relationships.Count -ne 3 -or $m.Tables['Sessions'].Measures.Count -ne 35 -or
    $m.Expressions["Root"].Expression -notlike ('"'+(Get-Location).Path+'"*')) {
    throw "Open the generated local FoodPulse project from this repository"
}
function Read-FoodPulse([string]$dax){
 $res=$null
 $reader=$server.ExecuteReader(("<Statement>"+[Security.SecurityElement]::Escape($dax)+"</Statement>"),[ref]$res,@{Catalog=$db.Name},$true)
 if(!$reader){throw $res.Messages.Description}
 try {while($reader.Read()){
 $row=[ordered]@{}
 for($i=0;$i -lt $reader.FieldCount;$i++){$row[$reader.GetName($i)]=$reader.GetValue($i)}
 [pscustomobject]$row
 }}finally{$reader.Close()}
}

if ($Refresh) {
    $m.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full)
    [void]$m.SaveChanges()
}
foreach ($table in $m.Tables) {
    if ($table.Partitions[0].State -ne 'Ready') {throw $table.Name}
}
function Confirm-Value($Actual,$Expected,$Label){
    if ($null -eq $Actual -or $Actual -is [DBNull] -or [math]::Abs([double]$Actual-[double]$Expected) -gt 0.000001){
        throw "$Label differs. Engine $Actual / reference $Expected"
    }
}
$expected=[ordered]@{
 'Observed Orders'=18991; 'Observed Buyers'=100; 'Placed Orders'=6947; 'Completed Orders'=6495
 'Gross INR'=3468623; 'Net Basket'=3336663; 'Discount INR'=131960; AOV=(3468623/6495)
 'Completion Rate'=(6495/6947); 'Cancellation Rate'=(452/6947)
 'Mean Minutes'=36.054195535; 'Median Minutes'=36; 'Late Share'=0.1753656659
 Searches=24000; Menus=20677; Carts=11240; Checkouts=8472; Purchases=6495
 Conversion=(6495/24000); 'Cart Loss'=(1-6495/11240); 'Checkout Loss'=(1-6495/8472)
 'First Buyers'=4333; 'Repeat Orders'=2162; 'Spend INR'=271268; CTR=(24000/905207)
 'Click Conversion'=(6495/24000); CAC=(271268/4333); CPO=(271268/6495)
 ROAS=(3336663/271268); 'Discount Usage'=(2645/6495)
}
$expected['Returning Buyers']=(Import-Csv data/synthetic/sessions.csv | Where-Object {$_.segment -eq 'Returning' -and $_.purchase -eq '1'} | Select-Object -ExpandProperty buyer -Unique).Count
$terms=foreach($key in $expected.Keys){'"'+$key+'",['+$key+']'}
$row=Read-FoodPulse ('EVALUATE ROW('+($terms -join ',')+')')
foreach($key in $expected.Keys){Confirm-Value $row.("[$key]") $expected[$key] $key}
$row | Format-List
$steps=Read-FoodPulse 'EVALUATE SUMMARIZECOLUMNS(Events[stage],Events[step],"n",[Reached],"prior",[Prior Sessions],"lost",[Lost Sessions],"rate",[Drop Rate]) ORDER BY Events[step]'
$funnel=Import-Csv data/processed/Funnel.csv
Confirm-Value $steps.Count 5 "stages"
for($j=0;$j -lt 5;$j++){
    Confirm-Value $steps[$j].'[n]' $funnel[$j].reached "Stage $j"
    if($j){
        Confirm-Value $steps[$j].'[prior]' $funnel[$j-1].reached prior
        Confirm-Value $steps[$j].'[lost]' $funnel[$j].lost lost
        Confirm-Value $steps[$j].'[rate]' $funnel[$j].loss_rate rate
    }
}
foreach($dim in 'month','channel','campaign'){
    $rows=Read-FoodPulse ('EVALUATE SUMMARIZECOLUMNS(Campaigns['+$dim+'],"cac",[CAC],"roas",[ROAS],"conversion",[Conversion],"acquired",[First Buyers],"independent",[Observed Orders])')
    $ref=Import-Csv "data/processed/Ads_$dim.csv"
    Confirm-Value $rows.Count $ref.Count $dim
    foreach ($item in $rows) {
        $key=$item.("Campaigns[$dim]")
        $match=$ref | Where-Object {$_.$dim -eq $key}
        foreach($metric in 'cac','roas','conversion','acquired'){
            Confirm-Value $item.("[$metric]") $match.$metric "$key $metric"
        }
        Confirm-Value $item.'[independent]' 18991 observed
    }
}
$zones=Read-FoodPulse 'EVALUATE SUMMARIZECOLUMNS(Orders[zone],"late",[Late Share],"placed",[Placed Orders])'
foreach($z in (Import-Csv data/processed/Zones.csv)){
    $item=$zones | Where-Object {$_.'Orders[zone]' -eq $z.zone}
    Confirm-Value $item.'[late]' $z.delay_rate delay
    Confirm-Value $item.'[placed]' $z.placed volume
}
$server.Disconnect()
Write-Output '35 measures, 5 stages, 15 campaign groupings and 3 zones matched.'

