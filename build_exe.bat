@echo off
echo ========================================
echo Auto Operation Guide Generator
echo Building Executable...
echo ========================================
echo.

REM Clean previous builds
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Build the executable
pyinstaller --clean AutoGuideGenerator.spec

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo The executable is located at:
echo dist\AutoGuideGenerator.exe
echo.
echo You can distribute this file to other users.
echo No Python installation required!
echo.
pause
