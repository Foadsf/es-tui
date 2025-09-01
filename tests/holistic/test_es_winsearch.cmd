@echo off
setlocal enabledelayedexpansion

echo Testing es_winsearch.py functionality...
echo ==========================================

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH
    exit /b 1
)

:: Check if pywin32 is installed
python -c "import win32com.client" >nul 2>&1
if errorlevel 1 (
    echo ERROR: pywin32 not installed. Run: pip install pywin32
    exit /b 1
)

:: Create test environment
call :setup_test_environment

:: Run tests
call :test_basic_functionality
call :test_path_vs_filename_search
call :test_scope_filtering
call :test_sorting_and_formatting
call :test_edge_cases

echo.
echo ==========================================
echo All tests completed. Check results above.
pause
goto :eof

:setup_test_environment
echo Setting up test environment...
if not exist "test_temp" mkdir "test_temp"
cd test_temp

:: Create test structure with specific patterns
if not exist "string_folder" mkdir "string_folder"
if not exist "normal_folder" mkdir "normal_folder"
if not exist "another_string_dir" mkdir "another_string_dir"

:: Create files with search terms in names
echo Content without search term > "string_in_name.txt"
echo Content without search term > "normal_folder\regular_file.txt"
echo Content without search term > "normal_folder\string_filename.doc"

:: Create files with search terms in content but not names
echo This file contains the word string in content > "normal_folder\hidden_content.txt"
echo Budget report with string mentioned > "budget_report.txt"

:: Create nested structure to test scope issues
echo Regular content > "string_folder\nested_file1.txt"
echo More content > "string_folder\nested_file2.pdf"
echo Deep content > "string_folder\subfolder\deep_file.txt"
if not exist "string_folder\subfolder" mkdir "string_folder\subfolder"

echo Test environment created in: %CD%
cd ..
goto :eof

:test_basic_functionality
echo.
echo TEST 1: Basic functionality
echo ----------------------------
python es_winsearch.py --help | findstr "Usage"
if errorlevel 1 (
    echo FAIL: Help not working
) else (
    echo PASS: Help working
)

:: Test basic search
python es_winsearch.py -get-result-count "string" > temp_count.txt
set /p result_count=<temp_count.txt
echo Basic search for 'string' returned: !result_count! results
del temp_count.txt
goto :eof

:test_path_vs_filename_search
echo.
echo TEST 2: Path vs Filename Search Issue
echo -------------------------------------
cd test_temp

echo Testing if search returns files from folders named 'string'...
python ../es_winsearch.py -path "." "string" > ..\path_results.txt
python ../es_winsearch.py -path "." -match-path "string" > ..\matchpath_results.txt

cd ..
echo Results for normal search:
type path_results.txt
echo.
echo Results for match-path search:
type matchpath_results.txt
echo.

:: Count results from string_folder
findstr /i "string_folder" path_results.txt > string_folder_results.txt 2>nul
for /f %%i in ('type string_folder_results.txt 2^>nul ^| find /c /v ""') do set folder_matches=%%i
echo Files from string_folder in results: !folder_matches!

if !folder_matches! gtr 0 (
    echo POTENTIAL ISSUE: Found !folder_matches! files from folders with 'string' in path
) else (
    echo GOOD: No unwanted folder content matches
)

del path_results.txt matchpath_results.txt string_folder_results.txt 2>nul
cd test_temp & cd ..
goto :eof

:test_scope_filtering
echo.
echo TEST 3: Scope Filtering
echo -----------------------
cd test_temp
echo Testing scope filtering...

:: Test with specific path
python ../es_winsearch.py -path "normal_folder" -get-result-count "string" > ..\scope_count.txt
set /p scope_count=<..\scope_count.txt
echo Results in normal_folder only: !scope_count!

:: Test without path restriction
python ../es_winsearch.py -get-result-count "string" > ..\global_count.txt
set /p global_count=<..\global_count.txt
echo Results globally: !global_count!

cd ..
echo Scope filtering appears to be working if normal_folder count is lower
del scope_count.txt global_count.txt 2>nul
goto :eof

:test_sorting_and_formatting
echo.
echo TEST 4: Sorting and Formatting
echo ------------------------------
cd test_temp

echo Testing CSV output:
python ../es_winsearch.py -csv -n 5 "txt" > ..\csv_test.txt
echo First few lines of CSV output:
head -n 3 ..\csv_test.txt 2>nul || (
    echo CSV output:
    type ..\csv_test.txt
)

echo.
echo Testing size sorting:
python ../es_winsearch.py -sort size -n 3 "txt" > ..\size_sort.txt
echo Size-sorted results:
type ..\size_sort.txt

cd ..
del csv_test.txt size_sort.txt 2>nul
goto :eof

:test_edge_cases
echo.
echo TEST 5: Edge Cases
echo ------------------
cd test_temp

echo Testing empty search:
python ../es_winsearch.py -get-result-count "" > ..\empty_count.txt 2>nul
set /p empty_count=<..\empty_count.txt
echo Empty search returned: !empty_count! results

echo Testing non-existent path:
python ../es_winsearch.py -path "non_existent_path" -get-result-count "anything" > ..\nonexist_count.txt 2>nul
set /p nonexist_count=<..\nonexist_count.txt
echo Non-existent path returned: !nonexist_count! results

echo Testing regex:
python ../es_winsearch.py -regex ".*\.txt$" -n 3 > ..\regex_test.txt 2>nul
echo Regex test results:
type ..\regex_test.txt

cd ..
del empty_count.txt nonexist_count.txt regex_test.txt 2>nul

:: Cleanup
rmdir /s /q test_temp 2>nul
goto :eof
