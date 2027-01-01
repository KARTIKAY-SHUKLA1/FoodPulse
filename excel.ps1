$ErrorActionPreference='Stop'
$path=(Resolve-Path 'dashboards/excel/FoodPulse.xlsx').Path
$excel=New-Object -ComObject Excel.Application
try {
 $excel.Visible=$false
 $excel.DisplayAlerts=$false
 $book=$excel.Workbooks.Open($path)
 $sheet=$book.Worksheets.Add()
 $sheet.Name='MediaPivot'
 $sheet.Range('A1').Value2='Simulation | Monthly paid media (INR)'
 $cache=$book.PivotCaches().Create(1,'FP_Ads_campaign')
 $pivot=$cache.CreatePivotTable($sheet.Range('A4'),'PaidMedia')
 $pivot.PivotFields('campaign').Orientation=1
 foreach($field in 'spend','acquired','completed','attributed'){
   $pivot.AddDataField($pivot.PivotFields($field),"Total $field",-4157).NumberFormat='#,##0'
 }
 $sheet.UsedRange.Columns.AutoFit() | Out-Null
 $book.Worksheets.Item('Overview').Activate()
 $excel.CalculateFull()
 $book.Save()
} finally {
 if($book){$book.Close($false)}
 $excel.Quit()
 [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
