@echo off
REM Tops the photo set up to 12, then re-runs the notebook and rebuilds the Word document.
cd /d "%~dp0"
call "%USERPROFILE%\anaconda3\Scripts\activate.bat" "%USERPROFILE%\anaconda3"
call conda activate breakout
echo Downloading more images (slow on purpose, Wikimedia limits speed)... > run_log2.txt
python download_images.py >> run_log2.txt 2>&1
echo Running notebook (about 5-10 minutes)... >> run_log2.txt
jupyter nbconvert --to notebook --execute --inplace object_detection_comparison.ipynb --ExecutePreprocessor.timeout=1800 --ExecutePreprocessor.kernel_name=python3 >> run_log2.txt 2>&1
if errorlevel 1 (
  echo NOTEBOOK FAILED, tell Claude >> run_log2.txt
  echo NOTEBOOK FAILED. Tell Claude.
  pause
  exit /b 1
)
python make_word_doc.py >> run_log2.txt 2>&1
echo Done, tell Claude >> run_log2.txt
echo Done, tell Claude.
pause
