Add-Type -AssemblyName System.Drawing
$models=Get-ChildItem -LiteralPath .\FW\Guide\review -Filter '*_review_report.json'
$sheet=New-Object System.Drawing.Bitmap(1200,(200*$models.Count))
$g=[System.Drawing.Graphics]::FromImage($sheet)
$g.InterpolationMode='HighQualityBicubic'
$i=0
foreach($model in $models){
 $prefix=$model.Name.Replace('_review_report.json','')
 $doc=Get-Content -LiteralPath $model.FullName -Raw |ConvertFrom-Json
 $j=0
 foreach($view in 'isometric','front','top','right'){
  $img=[System.Drawing.Image]::FromFile((Resolve-Path "FW/Guide/review/${prefix}_${view}.bmp").Path)
  $g.DrawImage($img,300*$j,200*$i,300,200)
  $img.Dispose()
  $j++
 }
 $i++
 Write-Output "$prefix $($doc.evaluation.status) $($doc.evaluation.issues.code) $($doc.checks.rebuild_succeeded) $($doc.checks.previews_not_blank)"
}
$g.Dispose()
$sheet.Save((Join-Path $pwd 'check/guide.png'))
$sheet.Dispose()


