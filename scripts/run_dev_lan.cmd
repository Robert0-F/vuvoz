@echo off
REM Start Django + Vite so the site is reachable by this PC's LAN / Hamachi IP.
setlocal
cd /d "%~dp0.."

echo.
echo === Vuvoz LAN / IP access ===
echo.

for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127.*' -and $_.InterfaceAlias -notmatch 'VMware|vEthernet|Loopback|Stealth' } | Sort-Object -Property @{Expression={ if ($_.InterfaceAlias -match 'Ethernet|Wi-Fi|Hamachi') { 0 } else { 1 } } } | Select-Object -First 3 -ExpandProperty IPAddress)"`) do (
  echo   Open:  http://%%i:5173/
)

echo.
echo Starting Django on 0.0.0.0:8000 ...
start "vuvoz-django" cmd /k "cd /d "%CD%" && .venv\Scripts\activate && python manage.py runserver 0.0.0.0:8000"

timeout /t 2 /nobreak >nul

echo Starting Vite on 0.0.0.0:5173 ...
start "vuvoz-vite" cmd /k "cd /d "%CD%\frontend" && npm run dev -- --host 0.0.0.0 --port 5173"

echo.
echo Firewall tip (run once as Administrator):
echo   netsh advfirewall firewall add rule name="Vuvoz Vite 5173" dir=in action=allow protocol=TCP localport=5173
echo   netsh advfirewall firewall add rule name="Vuvoz Django 8000" dir=in action=allow protocol=TCP localport=8000
echo.
echo From the same Wi-Fi / LAN use http://YOUR_PC_IP:5173/
echo True public Internet needs router port-forward or a tunnel (ngrok / cloudflared).
echo.
pause
