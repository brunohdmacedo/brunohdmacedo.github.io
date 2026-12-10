@echo off
REM Compila o BrUMaRe para Windows nesta maquina (Python 3.10+), igual ao GitHub Actions (.github\workflows\windows.yml).
REM Resultado: dist\BrUMaRe\BrUMaRe.exe (janela), dist\brumare-cli\brumare-cli.exe (linha de comando)
REM e, se o Inno Setup 6 estiver instalado, dist\BrUMaRe-Setup-<versao>.exe.
cd /d "%~dp0\..\.."
python -m pip install --upgrade pip
python -m pip install numpy matplotlib pillow scipy scikit-image moyopy imagecodecs "pywebview>=5" pythonnet pyinstaller
python tools\montar_app.py
python brumare_gui.py --autoteste || (echo Autoteste falhou: veja acima & pause & exit /b 1)
set COMUM=--noconfirm --clean --onedir --icon assets\brumare.ico --collect-submodules skimage.measure --collect-data skimage --collect-data lazy_loader --collect-all moyopy --collect-all imagecodecs --exclude-module pandas --exclude-module IPython --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide2 --exclude-module PySide6 --exclude-module notebook --exclude-module sympy
python -m PyInstaller %COMUM% --windowed --name BrUMaRe --add-data "brumare_app\web;brumare_app\web" --add-data "assets;assets" --collect-all webview --collect-all clr_loader --hidden-import clr brumare_gui.py
python -m PyInstaller %COMUM% --console --name brumare-cli brumare.py
dist\BrUMaRe\BrUMaRe.exe --autoteste
for /f "tokens=2 delims==" %%v in ('findstr /b /c:"VERSAO = " brumare.py') do set VER=%%~v
set VER=%VER: =%
set VER=%VER:"=%
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
  "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" /DAppVersion=%VER% packaging\windows\brumare.iss
) else (
  echo Inno Setup 6 nao encontrado: os executaveis estao em dist\, sem instalador.
)
pause
