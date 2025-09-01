# Test-EsWinSearch.ps1
param(
    [string]$TestDir = "ps_test_dir",
    [string]$SearchTerm = "budget"
)

Write-Host "Testing es_winsearch.py with PowerShell" -ForegroundColor Green
Write-Host "=" * 45

# Create test structure
if (Test-Path $TestDir) {
    Remove-Item $TestDir -Recurse -Force
}

New-Item -Path $TestDir -ItemType Directory | Out-Null
New-Item -Path "$TestDir\${SearchTerm}_folder" -ItemType Directory | Out-Null
New-Item -Path "$TestDir\normal_folder" -ItemType Directory | Out-Null

# Create test files
@"
Regular file content without search terms
"@ | Out-File "$TestDir\regular_file.txt"

@"
This file has $SearchTerm in content but not filename
"@ | Out-File "$TestDir\normal_folder\content_match.txt"

@"
Regular content
"@ | Out-File "$TestDir\${SearchTerm}_folder\innocent1.txt"

@"
More regular content
"@ | Out-File "$TestDir\${SearchTerm}_folder\innocent2.doc"

Write-Host "Test structure created in: $((Get-Item $TestDir).FullName)"

# Test the search
Write-Host "`nRunning search for '$SearchTerm'..."
$results = python es_winsearch.py -path $TestDir $SearchTerm 2>$null

Write-Host "Results:"
$results | ForEach-Object { Write-Host "  $_" }

# Analyze results
$totalCount = ($results | Where-Object { $_.Trim() -ne "" }).Count
$folderMatches = ($results | Where-Object { $_ -like "*${SearchTerm}_folder*" }).Count

Write-Host "`nAnalysis:" -ForegroundColor Yellow
Write-Host "Total results: $totalCount"
Write-Host "Results from '${SearchTerm}_folder': $folderMatches"

if ($folderMatches -gt 0) {
    Write-Host "ISSUE CONFIRMED: Files from folders with search term in path are included!" -ForegroundColor Red
    Write-Host "These files probably don't contain '$SearchTerm' in their content or filename."
}
else {
    Write-Host "No issue detected with this search term." -ForegroundColor Green
}

# Test with different search terms
$testTerms = @("txt", "content", "regular")
foreach ($term in $testTerms) {
    Write-Host "`nTesting with '$term':"
    $count = python es_winsearch.py -path $TestDir -get-result-count $term 2>$null
    Write-Host "  Results for '$term': $count"
}

Write-Host "`nTest completed. Inspect $TestDir manually if needed."
