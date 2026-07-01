Set objShell = CreateObject("WScript.Shell")

' Start Flask backend
objShell.Run "cmd /k ""cd /d D:\RajYug\timesheet-management-system\backend && D:\RajYug\timesheet-management-system\venv\Scripts\python.exe app.py""", 1, False

' Wait 3 seconds
WScript.Sleep 3000

' Start frontend HTTP server
objShell.Run "cmd /k ""D:\RajYug\timesheet-management-system\venv\Scripts\python.exe -m http.server 8000 --directory D:\RajYug\timesheet-management-system\frontend""", 1, False

' Wait 2 seconds then open browser
WScript.Sleep 2000
objShell.Run "http://127.0.0.1:8000", 1, False
