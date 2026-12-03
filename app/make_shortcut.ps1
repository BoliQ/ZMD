param([string]$Dest)
$ws = New-Object -ComObject WScript.Shell
$app = Join-Path $Dest "run.bat"
$uni = Join-Path $Dest "卸载.bat"
$studio = Join-Path $Dest "打开排轴器.bat"
$desk = [Environment]::GetFolderPath('Desktop')
$menu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"

function New-Lnk($path, $target, $desc, $wd) {
  $s = $ws.CreateShortcut($path)
  $s.TargetPath = $target
  $s.WorkingDirectory = $wd
  $s.Description = $desc
  $s.WindowStyle = 1
  $s.Save()
}

if (Test-Path $desk) { New-Lnk (Join-Path $desk "终末地技能轴.lnk") $app "终末地 技能轴悬浮条" $Dest }
if (Test-Path $menu) {
  New-Lnk (Join-Path $menu "终末地技能轴.lnk") $app "终末地 技能轴悬浮条" $Dest
  if (Test-Path $studio) { New-Lnk (Join-Path $menu "终末地排轴器.lnk") $studio "终末地 排轴器（网页版）" $Dest }
  if (Test-Path $uni) { New-Lnk (Join-Path $menu "卸载 终末地技能轴.lnk") $uni "卸载 终末地技能轴" $Dest }
}
