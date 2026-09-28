@echo off
cd /d E:\RecruitAI
.venv\Scripts\python.exe -m flask --app recruitai db upgrade
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe run.py
