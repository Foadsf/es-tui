#!/usr/bin/env python3
import os
import sys
import subprocess
import tempfile
from pathlib import Path


def run_es_command(args, cwd=None):
    """Run es_winsearch.py and return detailed results"""
    cmd = [sys.executable, "es_winsearch.py"] + args
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=cwd, timeout=30
        )
        return {
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "returncode": result.returncode,
            "command": " ".join(cmd),
        }
    except Exception as e:
        return {
            "stdout": "",
            "stderr": str(e),
            "returncode": 1,
            "command": " ".join(cmd),
        }


def create_comprehensive_test():
    """Create a comprehensive test structure"""
    test_dir = Path("comprehensive_test")
    if test_dir.exists():
        import shutil

        shutil.rmtree(test_dir)

    test_dir.mkdir()

    # Test scenario 1: Files with search term in filename
    (test_dir / "report_file.txt").write_text(
        "Regular content without search term in content"
    )
    (test_dir / "budget_report.docx").write_text(
        "Regular content without search term in content"
    )

    # Test scenario 2: Folders with search term in name
    (test_dir / "report_folder").mkdir()
    (test_dir / "report_folder" / "innocent_file.txt").write_text(
        "No search terms here at all"
    )
    (test_dir / "report_folder" / "another_file.pdf").write_text("Just regular content")

    # Test scenario 3: Files with search term in content only
    (test_dir / "content_test.txt").write_text(
        "This file contains the word report in its content"
    )
    (test_dir / "hidden_match.log").write_text(
        "Budget analysis and report generation completed"
    )

    # Test scenario 4: Mixed scenarios
    (test_dir / "mixed_folder").mkdir()
    (test_dir / "mixed_folder" / "report_named.txt").write_text(
        "Content without the search term"
    )
    (test_dir / "mixed_folder" / "unnamed.txt").write_text("This has report in content")

    # Test scenario 5: Deep nesting
    (test_dir / "deep" / "nested" / "report_dir").mkdir(parents=True)
    (test_dir / "deep" / "nested" / "report_dir" / "file1.txt").write_text(
        "Deep content"
    )
    (test_dir / "deep" / "nested" / "report_dir" / "file2.txt").write_text(
        "More deep content"
    )

    return test_dir


def analyze_match_path_behavior():
    """Specifically test the -match-path behavior"""
    print("🔍 ANALYZING -match-path BEHAVIOR")
    print("=" * 50)

    test_dir = create_comprehensive_test()
    print(f"Test directory: {test_dir.absolute()}")

    test_cases = [
        ("Basic search", ["-path", str(test_dir), "report"]),
        ("Match-path search", ["-path", str(test_dir), "-match-path", "report"]),
        ("Debug SQL basic", ["-path", str(test_dir), "-debug-sql", "report"]),
        (
            "Debug SQL match-path",
            ["-path", str(test_dir), "-match-path", "-debug-sql", "report"],
        ),
    ]

    results = {}
    for name, args in test_cases:
        print(f"\n📋 {name}")
        print("-" * 30)
        result = run_es_command(args)
        results[name] = result

        if result["stderr"]:
            print(f"STDERR: {result['stderr']}")

        if result["returncode"] != 0:
            print(f"ERROR (code {result['returncode']})")
            continue

        lines = [l for l in result["stdout"].split("\n") if l.strip()]
        print(f"Results ({len(lines)} items):")
        for line in lines:
            print(f"  {line}")

    # Analysis
    basic_results = results.get("Basic search", {}).get("stdout", "").split("\n")
    match_path_results = (
        results.get("Match-path search", {}).get("stdout", "").split("\n")
    )

    basic_count = len([l for l in basic_results if l.strip()])
    match_path_count = len([l for l in match_path_results if l.strip()])

    print(f"\n📊 ANALYSIS")
    print("=" * 30)
    print(f"Basic search results: {basic_count}")
    print(f"Match-path results: {match_path_count}")

    if match_path_count > basic_count:
        print("⚠️  ISSUE CONFIRMED: -match-path returns more results")

        # Find the extra results
        basic_set = set(l.strip() for l in basic_results if l.strip())
        match_path_set = set(l.strip() for l in match_path_results if l.strip())
        extra_results = match_path_set - basic_set

        if extra_results:
            print("🚨 Extra results in -match-path:")
            for extra in extra_results:
                print(f"  + {extra}")
                # Check if this is a path contamination issue
                if "report_folder" in extra or "report_dir" in extra:
                    print(f"    ^^^ This appears to be from a folder named 'report_*'")
    else:
        print("✅ No obvious issues detected")

    return test_dir


def test_windows_search_vs_fallback():
    """Test Windows Search vs filesystem fallback behavior"""
    print("\n🔍 TESTING WINDOWS SEARCH VS FALLBACK")
    print("=" * 50)

    test_dir = Path("fallback_test")
    if test_dir.exists():
        import shutil

        shutil.rmtree(test_dir)

    test_dir.mkdir()

    # Create files that might not be indexed yet
    (test_dir / "newfile_test.txt").write_text(
        "This is a new test file with unique content"
    )
    (test_dir / "another_test.log").write_text("Another test file")

    print(f"Created fresh test directory: {test_dir.absolute()}")

    # Test immediately (might hit fallback due to indexing delay)
    result = run_es_command(["-path", str(test_dir), "-debug-sql", "test"])

    print("Results with fresh directory:")
    if result["stderr"]:
        print(f"Debug output:\n{result['stderr']}")

    lines = [l for l in result["stdout"].split("\n") if l.strip()]
    print(f"Found {len(lines)} results:")
    for line in lines:
        print(f"  {line}")

    return test_dir


def main():
    print("🔬 COMPREHENSIVE es_winsearch.py DIAGNOSIS")
    print("=" * 60)

    # Test 1: Match-path behavior
    test_dir1 = analyze_match_path_behavior()

    # Test 2: Windows Search vs fallback
    test_dir2 = test_windows_search_vs_fallback()

    print(f"\n✅ DIAGNOSIS COMPLETE")
    print("=" * 30)
    print("Test directories created:")
    print(f"  - {test_dir1.absolute()}")
    print(f"  - {test_dir2.absolute()}")
    print("\nYou can manually inspect these directories and re-run individual tests.")


if __name__ == "__main__":
    main()
