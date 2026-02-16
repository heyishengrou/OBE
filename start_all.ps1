param(
  [string]$BackendHost = "127.0.0.1",
  [int]$BackendPort = 8000,
  [int]$FrontendPort = 5173
)

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$pyCandidates = @(
  "$env:CONDA_PREFIX\\python.exe",
  "D:\\anaconda3\\python.exe",
  (Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source)
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -Unique

$python = $pyCandidates | Select-Object -First 1
if (-not $python) { $python = "python" }

Write-Host "Using Python: $python"

& $python -m pip install -r "$root\\requirements.txt" | Out-Host
& $python "$root\\manage.py" migrate | Out-Host
& $python "$root\\scripts\\seed_data.py" | Out-Host

Write-Host "Starting backend..."
Start-Process -WindowStyle Normal -WorkingDirectory $root -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "$python manage.py runserver $BackendHost`:$BackendPort"

Write-Host "Starting frontend..."
$frontend = Join-Path $root "frontend"
$installCmd = "if (!(Test-Path node_modules)) { npm install }"
$devCmd = "npm run dev -- --host 127.0.0.1 --port $FrontendPort"
Start-Process -WindowStyle Normal -WorkingDirectory $frontend -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "$installCmd; $devCmd"

Write-Host "Done. Backend: http://$BackendHost`:$BackendPort  Frontend: http://127.0.0.1:$FrontendPort"
