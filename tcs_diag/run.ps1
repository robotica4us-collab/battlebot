
param([string]$Script,[string]$Step,[int]$TimeoutSec=300,[string]$Tag='run',[string]$Mat='')
$L='L:\steve-cam-0.4.3-windows-usb'; $T='C:\Users\justi\AppData\Local\Temp\bb_ssfix'
$pyHome="$L\python"
$env:PYTHONHOME=$pyHome; $env:PYTHONPATH="$L\src"; $env:PYTHONDONTWRITEBYTECODE='1'
$env:PATH="$pyHome;$pyHome\Scripts;$pyHome\Lib\site-packages\pywin32_system32;"+$env:PATH
$env:STEVE_CAM_HOME="$T\home\steve-cam"; $env:LOCALAPPDATA="$T\home"; $env:TEMP="$T\tmp"; $env:TMP="$T\tmp"
$env:BB_OUT="$T\out\$Tag.json"; $env:BB_STEP=$Step; $env:BB_DUMP='120'
if ($Mat) { $env:BB_MAT=$Mat }
$o="$T\out\$Tag.stdout.txt"; $e="$T\out\$Tag.stderr.txt"
$p=Start-Process -FilePath "$pyHome\python.exe" -ArgumentList @('-B',"$T\$Script") -RedirectStandardOutput $o -RedirectStandardError $e -PassThru -WindowStyle Hidden -WorkingDirectory $T
$sw=[Diagnostics.Stopwatch]::StartNew()
if (-not $p.WaitForExit($TimeoutSec*1000)) { Stop-Process -Id $p.Id -Force; "TIMEOUT after $TimeoutSec s (killed)" } else { "exit $($p.ExitCode) in $([int]$sw.Elapsed.TotalSeconds) s" }

