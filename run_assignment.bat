@echo off
REM One-click runner: installs the two extra libraries, downloads the photos,
REM runs the notebook (saving all printed outputs into it), then builds the Word document.
cd /d "%~dp0"
call "%USERPROFILE%\anaconda3\Scripts\activate.bat" "%USERPROFILE%\anaconda3"
call conda activate breakout
echo Installing ultralytics and python-docx... > run_log.txt
pip install ultralytics python-docx >> run_log.txt 2>&1
echo Downloading images... >> run_log.txt
python download_images.py >> run_log.txt 2>&1
echo Running notebook (about 5-10 minutes)... >> run_log.txt
jupyter nbconvert --to notebook --execute --inplace object_detection_comparison.ipynb --ExecutePreprocessor.timeout=1800 --ExecutePreprocessor.kernel_name=python3 >> run_log.txt 2>&1
if errorlevel 1 (
  echo NOTEBOOK FAILED, tell Claude >> run_log.txt
  echo NOTEBOOK FAILED. Tell Claude.
  pause
  exit /b 1
)
python make_word_doc.py >> run_log.txt 2>&1
echo Done, tell Claude >> run_log.txt
echo Done, tell Claude.
pause
