@echo off
setlocal
rem Requires JDK and Android SDK Build Tools with d8.
set BASE=%~dp0
set ROOT=%BASE%..\java
set D8=%1
if "%D8%"=="" (
  echo Usage: build_classes4.bat "PATH_TO_D8.BAT"
  exit /b 2
)
set OUT=%BASE%out
if exist "%OUT%" rmdir /s /q "%OUT%"
mkdir "%OUT%"
javac -source 8 -target 8 -d "%OUT%" "%ROOT%\stubs\net\fdgames\mod\ItemStatusManager.java" "%ROOT%\src\net\fdgames\mod\forge\ForgeUpgradeData.java" "%ROOT%\src\net\fdgames\mod\forge\ForgeItemManagerAdapter.java"
if errorlevel 1 exit /b 1
del "%OUT%\net\fdgames\mod\ItemStatusManager.class"
"%D8%" --min-api 21 --output "%OUT%\classes4.dex" "%OUT%\net\fdgames\mod\forge\ForgeUpgradeData.class" "%OUT%\net\fdgames\mod\forge\ForgeUpgradeData$ItemManagerAccess.class" "%OUT%\net\fdgames\mod\forge\ForgeItemManagerAdapter.class"
if errorlevel 1 exit /b 1
echo Created %OUT%\classes4.dex
