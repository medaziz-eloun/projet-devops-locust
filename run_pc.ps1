$ErrorActionPreference = 'Continue'
$P = Split-Path -Parent $MyInvocation.MyCommand.Path
$R = "$P\resultats_pc"
New-Item -ItemType Directory -Force $R | Out-Null
$LOG = "$R\00_log.txt"
Set-Content $LOG "Debut $(Get-Date)" -Encoding UTF8
function Log($t) { Add-Content $LOG $t -Encoding UTF8; Write-Host $t }
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONUTF8 = '1'
$env:PIP_DEFAULT_TIMEOUT = '300'

$py = $null
try { $v = & py -3 --version 2>&1; if ("$v" -match 'Python 3') { $py = 'py' } } catch {}
if (-not $py) { try { $v = & python --version 2>&1; if ("$v" -match 'Python 3') { $py = 'python' } } catch {} }
Log "Python : $py $v"
$VENV = "$P\.venv"
if (-not (Test-Path "$VENV\Scripts\python.exe")) {
  if ($py -eq 'py') { & py -3 -m venv $VENV 2>&1 | % { Log "$_" } } else { & python -m venv $VENV 2>&1 | % { Log "$_" } }
}
$vpy = "$VENV\Scripts\python.exe"
& $vpy -m pip install --retries 10 -r "$P\app\requirements.txt" -r "$P\locust\requirements.txt" 2>&1 | Select-String 'Successfully|ERROR|already' | % { Log "$_" }

$cpu = Get-CimInstance Win32_Processor
$os = Get-CimInstance Win32_OperatingSystem
$info = @(
  "Machine : $env:COMPUTERNAME",
  "Systeme : $($os.Caption) $($os.Version)",
  "Processeur : $($cpu.Name)",
  "Coeurs : $($cpu.NumberOfCores) | Processeurs logiques : $($cpu.NumberOfLogicalProcessors)",
  "Memoire : $([math]::Round($os.TotalVisibleMemorySize/1MB,1)) Go",
  (& $vpy --version 2>&1 | Out-String).Trim(),
  (& $vpy -m locust --version 2>&1 | Out-String).Trim()
)
Set-Content "$R\00_machine.txt" ($info -join "`n") -Encoding UTF8
$info | % { Log $_ }

Push-Location "$P\app"
& $vpy -m pytest -v 2>&1 | Out-File "$R\pytest.txt" -Encoding UTF8
Pop-Location
Log "pytest : $((Get-Content "$R\pytest.txt" | Select-Object -Last 1))"

function Api($workers) {
  $p = Start-Process -FilePath $vpy -ArgumentList '-m','uvicorn','main:app','--host','127.0.0.1','--port','8000','--workers',"$workers" -WorkingDirectory "$P\app" -PassThru -WindowStyle Hidden
  Start-Sleep 8
  return $p
}
function Stop-Api($p) {
  & taskkill /PID $p.Id /T /F 2>&1 | Out-Null
  Start-Sleep 3
}
function Locust($largs, $out) {
  $p = Start-Process -FilePath $vpy -ArgumentList (@('-m','locust') + $largs) -WorkingDirectory "$P\locust" -NoNewWindow -Wait -PassThru -RedirectStandardOutput "$out.out" -RedirectStandardError "$out.err"
  Get-Content "$out.err","$out.out" -Encoding UTF8 | Set-Content $out -Encoding UTF8
  Remove-Item "$out.out","$out.err"
  return $p.ExitCode
}
function Scenario($s, $out) {
  $d = "$R\$out"
  New-Item -ItemType Directory -Force $d | Out-Null
  Log "Debut $out $(Get-Date -Format HH:mm:ss)"
  Push-Location "$P\locust"
  $code = Locust @('-f',"scenarios\$s.py",'--headless','-H','http://127.0.0.1:8000','--html',"$d\rapport.html",'--csv',"$d\$s",'--csv-full-history','--only-summary') "$d\console.txt"
  Pop-Location
  Add-Content "$d\console.txt" "code de sortie : $code" -Encoding UTF8
  Log "Fin $out $(Get-Date -Format HH:mm:ss) code $code"
}

$api = Api 1
Scenario 'charge' 'charge'
Scenario 'stress' 'stress'
Scenario 'pic' 'pic'
$env:SEUIL_P95_MS = '2'
New-Item -ItemType Directory -Force "$R\seuil_depasse" | Out-Null
Push-Location "$P\locust"
$code = Locust @('-f','locustfile.py','--headless','-u','20','-r','10','-t','20s','-H','http://127.0.0.1:8000','--only-summary') "$R\seuil_depasse\console.txt"
Add-Content "$R\seuil_depasse\console.txt" "code de sortie : $code" -Encoding UTF8
Pop-Location
Remove-Item Env:SEUIL_P95_MS
Stop-Api $api
$api = Api 2
Scenario 'stress' 'stress_2workers'
Stop-Api $api
Log "FINI $(Get-Date)"
