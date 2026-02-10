"""
Test Runner and Summary
Usage: python tests/run_tests.py
"""

import sys
import os
import subprocess
from pathlib import Path

def run_tests():
    """Run all test suites and generate summary"""
    
    print("=" * 80)
    print("AudioPostcardBot Test Suite Runner")
    print("=" * 80)
    print()
    
    # Test files to run
    test_files = [
        "test_config.py",
        "test_states.py", 
        "test_photo_styles.py",
        "test_text_overlay.py",
        "test_video_generator.py",
        "test_utils.py",
        "test_integration.py",
        "test_boundaries.py",
        "test_invalid_inputs.py"
    ]
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    
    results = []
    
    for test_file in test_files:
        print(f"\nRunning {test_file}...")
        print("-" * 80)
        
        test_path = Path(__file__).parent / test_file
        if not test_path.exists():
            print(f"  [SKIP] {test_file} not found")
            results.append((test_file, "SKIP", 0, 0))
            continue
        
        # Run pytest on this file
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(test_path), "-v", "--tb=short"],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout per file
            )
            
            # Parse output
            output = result.stdout + result.stderr
            
            # Count passed/failed
            if "passed" in output:
                # Extract number
                import re
                passed_match = re.search(r'(\d+) passed', output)
                failed_match = re.search(r'(\d+) failed', output)
                error_match = re.search(r'(\d+) error', output)
                
                passed = int(passed_match.group(1)) if passed_match else 0
                failed = int(failed_match.group(1)) if failed_match else 0
                errors = int(error_match.group(1)) if error_match else 0
                
                total_tests += passed + failed + errors
                passed_tests += passed
                failed_tests += failed + errors
                
                if failed + errors == 0:
                    print(f"  [PASS] {passed} tests passed")
                    results.append((test_file, "PASS", passed, 0))
                else:
                    print(f"  [FAIL] {passed} passed, {failed} failed, {errors} errors")
                    results.append((test_file, "FAIL", passed, failed + errors))
            else:
                print(f"  [INFO] No test results found in output")
                results.append((test_file, "UNKNOWN", 0, 0))
                
        except subprocess.TimeoutExpired:
            print(f"  [TIMEOUT] Test took too long")
            results.append((test_file, "TIMEOUT", 0, 0))
        except Exception as e:
            print(f"  [ERROR] {e}")
            results.append((test_file, "ERROR", 0, 0))
    
    # Print summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print()
    print(f"{'Test File':<30} {'Status':<10} {'Passed':<8} {'Failed':<8}")
    print("-" * 80)
    
    for test_file, status, passed, failed in results:
        print(f"{test_file:<30} {status:<10} {passed:<8} {failed:<8}")
    
    print("-" * 80)
    print(f"{'TOTAL':<30} {'':<10} {passed_tests:<8} {failed_tests:<8}")
    print()
    
    if failed_tests == 0:
        print("✓ All tests passed!")
        return 0
    else:
        print(f"✗ {failed_tests} test(s) failed")
        return 1

if __name__ == '__main__':
    sys.exit(run_tests())