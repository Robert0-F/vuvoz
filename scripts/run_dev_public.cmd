@echo off
REM Expose local Vite+Django for access by public IP (needs router port-forward) or ngrok.
setlocal
cd /d "%~dp0.."

echo.
echo === Vuvoz: access from Internet ===
echo.
echo Your public IP right now (check https://api.ipify.org ):
powershell -NoProfile -Command "try { (Invoke-RestMethod https://api.ipify.org -TimeoutSec 5) } catch { 'unknown' }"
echo.
echo LAN IP of this PC (router should forward TO this):
powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -match 'Ethernet|Wi-Fi' -and $_.IPAddress -like '192.168.*' } | Select-Object -First 1 -ExpandProperty IPAddress)"
echo.
echo 1) Open Windows Firewall as Administrator once:
echo    netsh advfirewall firewall add rule name="Vuvoz Vite 5173" dir=in action=allow protocol=TCP localport=5173
echo    netsh advfirewall firewall add rule name="Vuvoz Django 8000" dir=in action=allow protocol=TCP localport=8000
echo.
echo 2) On the router: Port Forwarding
echo    External TCP 5173  -^>  PC LAN IP : 5173
echo    External TCP 8000  -^>  PC LAN IP : 8000   (optional if only using Vite)
echo.
echo 3) Open from Internet:  http://YOUR_PUBLIC_IP:5173/
echo.
echo Starting Django on 0.0.0.0:8000 ...
start "vuvoz-django" cmd /k "cd /d "%CD%" && .venv\Scripts\activate && python manage.py runserver 0.0.0.0:8000"

timeout /t 2 /nobreak >nul

echo Starting Vite on 0.0.0.0:5173 ...
start "vuvoz-vite" cmd /k "cd /d "%CD%\frontend" && npm run dev -- --host 0.0.0.0 --port 5173"

echo.
echo Optional tunnel without router (gives https URL, not your IP):
echo   ngrok http 5173
echo.
pause
