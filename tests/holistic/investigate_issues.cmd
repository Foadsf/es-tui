@echo off
setlocal enabledelayedexpansion

echo Investigating specific es_winsearch.py issues...
echo ===============================================

:: Create a controlled test
if exist "issue_test" rmdir /s /q "issue_test"
mkdir "issue_test"
cd "issue_test"

:: Create the problematic scenario
mkdir "report_folder"
echo Regular content > "report_folder\innocent1.txt"
echo More content > "report_folder\innocent2.txt"
echo Content with word report here > "content_match.txt"
echo Regular content > "filename_report.txt"

cd ..

echo Test structure created. Now testing...
echo.

echo 1. Basic search (should be clean):
python es_winsearch.py -path "issue_test" "report"
echo.

echo 2. Match-path search (might show the issue):
python es_winsearch.py -path "issue_test" -match-path "report"
echo.

echo 3. Debug version to see SQL:
python es_winsearch.py -path "issue_test" -match-path -debug-sql "report"
echo.

echo 4. Testing with count only:
set /p basic_count=<nul
for /f %%i in ('python es_winsearch.py -path "issue_test" -get-result-count "report"') do set basic_count=%%i
for /f %%i in ('python es_winsearch.py -path "issue_test" -match-path -get-result-count "report"') do set match_count=%%i

echo Basic search count: !basic_count!
echo Match-path count: !match_count!

if !match_count! gtr !basic_count! (
    echo ISSUE CONFIRMED: Match-path returns more results than basic search
) else (
    echo No count discrepancy detected
)

echo.
echo Investigation complete. Check issue_test directory manually.
pause
