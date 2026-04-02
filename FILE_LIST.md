# File Reader Skill - File List

## Root Directory
- SKILL.md - Main skill definition and documentation
- README.md - User documentation and quick start guide
- requirements.txt - Python dependencies
- FILE_LIST.md - This file

## Scripts Directory (scripts/)
- main_reader.py - Universal file reader (main entry point)
- detect_format.py - File format and encoding detection
- read_text.py - Text file reader with encoding detection
- read_docx.py - DOCX document reader
- (Additional format readers to be implemented: read_pdf.py, read_excel.py, read_image.py, read_archive.py)

## References Directory (references/)
- formats.md - Complete format specifications
- encoding.md - Character encoding guide
- error_handling.md - Error codes and handling
- best_practices.md - Usage guidelines

## Assets Directory (assets/)
- placeholder.txt - Directory placeholder
- (Sample files and templates can be added here)

## Skill Structure Summary

```
file-reader/
├── SKILL.md                    # Main skill file
├── README.md                   # User documentation
├── requirements.txt            # Dependencies
├── FILE_LIST.md               # This file
├── scripts/                   # Reader scripts
│   ├── main_reader.py         # Main entry point
│   ├── detect_format.py       # Format detection
│   ├── read_text.py           # Text file reader
│   ├── read_docx.py           # DOCX reader
│   └── (other format readers)
├── references/                # Documentation
│   ├── formats.md            # Format specifications
│   ├── encoding.md           # Encoding guide
│   ├── error_handling.md     # Error handling
│   └── best_practices.md     # Usage guidelines
└── assets/                   # Sample files/templates
    └── placeholder.txt
```

## Implementation Status

### ✅ Completed
- Skill metadata and documentation
- Format detection system
- Text file reader with encoding detection
- DOCX file reader
- Comprehensive reference documentation
- Error handling framework

### 🔄 To Be Implemented
- PDF reader (text extraction + OCR)
- Excel/CSV reader
- Image OCR reader
- Archive file reader
- Additional format readers as needed

### 📋 Pending Tasks
1. Create remaining format-specific readers
2. Add sample files to assets directory
3. Create installation script
4. Add unit tests
5. Create usage examples

## Dependencies Required

### Python Packages
- python-docx (for DOCX files)
- PyPDF2 / pdfplumber (for PDF files)
- pandas / openpyxl (for Excel files)
- pillow / pytesseract (for image OCR)
- chardet / charset-normalizer (for encoding detection)

### System Tools
- Tesseract OCR (for text extraction from images)

## Usage

### Basic Usage
```bash
python scripts/main_reader.py path/to/file
```

### Format Detection
```bash
python scripts/detect_format.py path/to/file
```

### Text File Reading
```bash
python scripts/read_text.py path/to/textfile.txt --encoding utf-8
```

### DOCX File Reading
```bash
python scripts/read_docx.py path/to/document.docx --output-format markdown
```

## Notes

This skill follows the progressive disclosure principle:
1. SKILL.md contains essential information for triggering and basic usage
2. Reference files contain detailed information loaded only when needed
3. Scripts provide executable code for reliable operations

The skill is designed to be extensible - new format readers can be added by:
1. Creating a new reader script in scripts/
2. Updating the READER_MAP in main_reader.py
3. Adding format documentation to references/formats.md