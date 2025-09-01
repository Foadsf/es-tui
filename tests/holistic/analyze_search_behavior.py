#!/usr/bin/env python3
import os
import sys
import subprocess
import json
import tempfile
from pathlib import Path


def run_es_command(args, cwd=None):
    """Run es_winsearch.py with given arguments and return results"""
    cmd = [sys.executable, "es_winsearch.py"] + args
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=cwd, timeout=30
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except subprocess.TimeoutExpired:
        return "", "Command timed out", 1
    except Exception as e:
        return "", str(e), 1


def create_test_structure():
    """Create a controlled test directory structure"""
    test_dir = Path("search_behavior_test")
    if test_dir.exists():
        import shutil

        shutil.rmtree(test_dir)

    test_dir.mkdir()

    # Create folders with search terms in names
    (test_dir / "target_folder").mkdir()
    (test_dir / "normal_folder").mkdir()
    (test_dir / "target_nested" / "subfolder").mkdir(parents=True)

    # Create files with search terms in names
    (test_dir / "target_file.txt").write_text("Regular content without search term")
    (test_dir / "normal_file.txt").write_text("Regular content without search term")

    # Create files inside folders with search terms in folder names
    (test_dir / "target_folder" / "innocent_file1.txt").write_text(
        "Just regular content"
    )
    (test_dir / "target_folder" / "innocent_file2.doc").write_text(
        "More regular content"
    )
    (test_dir / "target_folder" / "innocent_file3.pdf").write_text("PDF content here")

    # Create files with search term in content but not filename
    (test_dir / "normal_folder" / "content_match.txt").write_text(
        "This contains target word"
    )
    (test_dir / "normal_folder" / "no_match.txt").write_text("This has no search term")

    # Deep nesting
    (test_dir / "target_nested" / "subfolder" / "deep_file.txt").write_text(
        "Deep content"
    )

    return test_dir


def analyze_results(results, test_dir, search_term="target"):
    """Analyze search results for the suspected issue"""
    analysis = {
        "total_results": 0,
        "filename_matches": [],
        "path_matches": [],
        "content_matches": [],
        "false_positives": [],
    }

    lines = results.split("\n")
    analysis["total_results"] = len([l for l in lines if l.strip()])

    for line in lines:
        if not line.strip():
            continue

        file_path = line.strip()
        if not os.path.exists(file_path):
            continue

        filename = os.path.basename(file_path)
        dirname = os.path.dirname(file_path)

        # Check if match is in filename
        if search_term.lower() in filename.lower():
            analysis["filename_matches"].append(file_path)
        # Check if match is in path
        elif search_term.lower() in dirname.lower():
            analysis["path_matches"].append(file_path)
            # This might be the issue - files in folders with search term in name
            if os.path.exists(file_path):
                try:
                    content = Path(file_path).read_text(errors="ignore")
                    if search_term.lower() not in content.lower():
                        analysis["false_positives"].append(file_path)
                except:
                    pass
        else:
            # Check if it's a content match
            try:
                content = Path(file_path).read_text(errors="ignore")
                if search_term.lower() in content.lower():
                    analysis["content_matches"].append(file_path)
            except:
                pass

    return analysis


def main():
    print("Analyzing es_winsearch.py search behavior")
    print("=" * 50)

    # Create test structure
    print("Creating test directory structure...")
    test_dir = create_test_structure()
    print(f"Test directory created: {test_dir.absolute()}")

    # Test 1: Basic search
    print("\n1. Testing basic search for 'target'...")
    results, errors, code = run_es_command(["-path", str(test_dir), "target"])

    if code != 0:
        print(f"Error running search: {errors}")
        return

    print("Raw results:")
    print(results)
    print(f"\nTotal lines returned: {len(results.splitlines())}")

    # Analyze results
    analysis = analyze_results(results, test_dir, "target")

    print("\nAnalysis:")
    print(f"Total results: {analysis['total_results']}")
    print(f"Filename matches: {len(analysis['filename_matches'])}")
    print(f"Path-only matches: {len(analysis['path_matches'])}")
    print(f"Content matches: {len(analysis['content_matches'])}")
    print(f"Potential false positives: {len(analysis['false_positives'])}")

    if analysis["false_positives"]:
        print("\nFALSE POSITIVES DETECTED:")
        for fp in analysis["false_positives"]:
            print(f"  - {fp}")
        print("\nThis confirms the suspected issue!")

    # Test 2: Compare with match-path option
    print("\n2. Testing with -match-path option...")
    results_mp, errors_mp, code_mp = run_es_command(
        ["-path", str(test_dir), "-match-path", "target"]
    )

    if code_mp == 0:
        print("Match-path results:")
        print(results_mp)
        print(f"Match-path result count: {len(results_mp.splitlines())}")

    # Test 3: Content-only search
    print("\n3. Testing search that should only match content...")
    results_content, _, _ = run_es_command(["-path", str(test_dir), "contains"])

    print("Content search results:")
    print(results_content)

    # Cleanup
    print(f"\nTest completed. You can manually inspect: {test_dir.absolute()}")
    print("Delete the test directory when done.")


if __name__ == "__main__":
    main()
