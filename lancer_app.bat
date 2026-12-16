@echo off
rem Lance l'application Streamlit du projet (Windows + Anaconda)
cd /d "%~dp0"
set "PY=%USERPROFILE%\anaconda3\python.exe"
if not exist "%PY%" set "PY=python"
echo Installation des dependances de l'application (premiere fois seulement)...
"%PY%" -m pip install -q -r app\requirements-app.txt
echo Lancement de l'application sur http://localhost:8501 ...
"%PY%" -m streamlit run app\app.py --server.headless false
pause
