#!/usr/bin/env python3
"""
Basic test script for file-reader skill.
"""

import os
import sys
from pathlib import Path

def test_format_detection():
    """Test format detection."""
    print("Testing format detection...")
    
    sample_file = Path("assets/sample.txt")
    if not sample_file.exists():
        print("❌ Sample file not found")
        return False
    
    try:
        # Import and test
        sys.path.insert(0, str(Path(__file__).parent))
        from detect_format import detect_file_format
        
        result = detect_file_format(str(sample_file))
        
        print(f"  File: {result.get('filepath')}")
        print(f"  Format: {result.get('format')}")
        print(f"  Confidence: {result.get('confidence')}")
        print(f"  Methods: {', '.join(result.get('methods_used', []))}")
        
        if result.get('format') == 'txt':
            print("✅ Format detection passed")
            return True
        else:
            print(f"❌ Expected 'txt', got '{result.get('format')}'")
            return False
            
    except Exception as e:
        print(f"❌ Format detection failed: {e}")
        return False

def test_text_reading():
    """Test text file reading."""
    print("\nTesting text file reading...")
    
    sample_file = Path("assets/sample.txt")
    if not sample_file.exists():
        print("❌ Sample file not found")
        return False
    
    try:
        # Import and test
        sys.path.insert(0, str(Path(__file__).parent))
        from read_text import read_text
        
        result = read_text(str(sample_file), output_format='text')
        
        print(f"  Content length: {len(result.get('content', ''))} chars")
        print(f"  Encoding: {result.get('metadata', {}).get('encoding')}")
        print(f"  Line count: {result.get('metadata', {}).get('line_count')}")
        
        content = result.get('content', '')
        if content and 'Sample Text File' in content:
            print("✅ Text reading passed")
            return True
        else:
            print("❌ Content not as expected")
            return False
            
    except Exception as e:
        print(f"❌ Text reading failed: {e}")
        return False

def test_encoding_detection():
    """Test encoding detection."""
    print("\nTesting encoding detection...")
    
    sample_file = Path("assets/sample.txt")
    if not sample_file.exists():
        print("❌ Sample file not found")
        return False
    
    try:
        # Import and test
        sys.path.insert(0, str(Path(__file__).parent))
        from read_text import detect_text_encoding
        
        result = detect_text_encoding(sample_file)
        
        print(f"  Encoding: {result.get('encoding')}")
        print(f"  Confidence: {result.get('confidence')}")
        print(f"  Methods: {', '.join(result.get('methods_used', []))}")
        
        if result.get('encoding') in ['utf-8', 'utf-8-sig']:
            print("✅ Encoding detection passed")
            return True
        else:
            print(f"❌ Expected UTF-8, got '{result.get('encoding')}'")
            return False
            
    except Exception as e:
        print(f"❌ Encoding detection failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("File Reader Skill - Basic Tests")
    print("=" * 60)
    
    # Change to skill directory
    skill_dir = Path(__file__).parent.parent
    os.chdir(skill_dir)
    
    tests = [
        test_format_detection,
        test_text_reading,
        test_encoding_detection,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test crashed: {e}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("✅ All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())