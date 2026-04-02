#!/usr/bin/env python3
"""
Install dependencies for the file-reader skill.
"""

import sys
import subprocess
import platform
import os
from pathlib import Path

def check_python_version():
    """Check Python version."""
    if sys.version_info < (3, 7):
        print("ERROR: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    return True

def check_pip():
    """Check if pip is available."""
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        print("ERROR: pip not available")
        return False

def install_packages(packages):
    """Install Python packages."""
    print(f"Installing {len(packages)} packages...")
    
    for package in packages:
        print(f"  Installing {package}...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", package],
                          check=True, capture_output=True)
            print(f"    ✓ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"    ✗ Failed to install {package}")
            print(f"      Error: {e.stderr.decode() if e.stderr else 'Unknown error'}")
            return False
    
    return True

def check_tesseract():
    """Check if Tesseract OCR is installed."""
    system = platform.system().lower()
    
    if system == 'windows':
        # Check common installation paths on Windows
        paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]
        for path in paths:
            if os.path.exists(path):
                print(f"✓ Tesseract found at: {path}")
                os.environ['TESSERACT_CMD'] = path
                return True
    
    # Try to run tesseract command
    try:
        result = subprocess.run(['tesseract', '--version'],
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Tesseract is installed")
            # Extract version
            for line in result.stdout.split('\n'):
                if 'tesseract' in line.lower():
                    print(f"  Version: {line.strip()}")
                    break
            return True
    except FileNotFoundError:
        pass
    
    print("⚠ Tesseract OCR not found")
    print("  OCR functionality will be limited")
    print("  Install Tesseract for full image/PDF text extraction:")
    print("  - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
    print("  - macOS: brew install tesseract")
    print("  - Linux: sudo apt-get install tesseract-ocr")
    
    return False

def main():
    """Main installation function."""
    print("=" * 60)
    print("File Reader Skill - Dependency Installation")
    print("=" * 60)
    
    # Check prerequisites
    print("\n1. Checking prerequisites...")
    if not check_python_version():
        return 1
    if not check_pip():
        return 2
    
    # Define packages to install
    packages = [
        "python-docx",      # DOCX files
        "PyPDF2",           # PDF files (basic)
        "pdfplumber",       # PDF files (advanced)
        "pandas",           # Excel/CSV files
        "openpyxl",         # Excel files
        "pillow",           # Image processing
        "pytesseract",      # OCR
        "chardet",          # Encoding detection
        "charset-normalizer", # Modern encoding detection
        "beautifulsoup4",   # HTML parsing
        "lxml",             # XML/HTML parsing
        "pyyaml",           # YAML parsing
    ]
    
    print(f"\n2. Installing {len(packages)} Python packages...")
    if not install_packages(packages):
        print("\n⚠ Some packages failed to install")
        print("  You can install them manually:")
        print(f"  {sys.executable} -m pip install {' '.join(packages)}")
    
    print("\n3. Checking Tesseract OCR...")
    check_tesseract()
    
    print("\n4. Installation complete!")
    print("\nOptional packages you might want:")
    print("  pip install pdf2image    # PDF to image conversion")
    print("  pip install py7zr        # 7z archive support")
    print("  pip install cchardet     # Faster encoding detection")
    
    print("\nUsage examples:")
    print("  python scripts/main_reader.py path/to/file")
    print("  python scripts/detect_format.py path/to/file")
    print("  python scripts/read_text.py path/to/textfile.txt")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())