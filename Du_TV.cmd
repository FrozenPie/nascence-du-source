@echo off
rem The TV window (docs\staged\launcher_tv.md). Closing the window never stops Du.
cd /d "%~dp0"
where pythonw >nul 2>&1 && (start "" pythonw scripts\du_tv\app.py) || (start "" /min python scripts\du_tv\app.py)
