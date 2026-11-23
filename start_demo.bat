@echo off
cd /d E:\RecruitAI
echo === RecruitAI - che do trinh bay demo ===
echo Dang kiem tra co so du lieu...
.venv\Scripts\python.exe -m flask --app recruitai db upgrade
if errorlevel 1 (
  echo Loi co so du lieu. Kiem tra file README.md.
  pause
  exit /b 1
)
echo Dang khoi dong server tai http://127.0.0.1:5000 ...
start "RecruitAI Browser" /min cmd /c "timeout /t 4 >nul & start "" http://127.0.0.1:5000/auth/login"
echo Cua so nay phai mo trong luc trinh bay. De dung: an Ctrl+C.
.venv\Scripts\python.exe run.py
