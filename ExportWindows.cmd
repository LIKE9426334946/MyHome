@echo off
setlocal
pushd "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "tools\Project.ps1" -Task Export %*
set "RESULT=%ERRORLEVEL%"
popd
if not "%RESULT%"=="0" (
  echo MyHome command failed, exit code %RESULT%.
  if not defined MYHOME_NONINTERACTIVE pause
)
exit /b %RESULT%
