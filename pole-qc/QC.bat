@echo off
rem Runs the QC tool:  QC.bat first VITAL.xlsx ANALYSIS.pdf   (QC.bat help for all commands)
set HERE=%~dp0
if exist "%HERE%.venv\Scripts\python.exe" (set PY="%HERE%.venv\Scripts\python.exe") else (set PY=python)
%PY% "%HERE%qc.py" %*
