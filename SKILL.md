---
name: file-reader
description: Universal file reader supporting all common formats including docx, pdf, md, txt, html, csv, json, yaml, pptx, xlsx, image files (OCR), code files, config files, and archives. Use when: (1) user asks to read, extract, or view content from any file, (2) user needs to process multiple file formats, (3) OCR text extraction from images/PDFs is needed, (4) encoding detection for text files is required, (5) file format conversion or content extraction is requested. Always ask for output format preference if not specified. Direct error reporting without automatic fixes. Keywords: read file, extract text, open document, read pdf, read docx, read image text, OCR, encoding detection, file format.
---

# File Reader Skill

Universal file reader supporting all common document formats with intelligent format detection and appropriate extraction methods.

## Quick Start

To read any file, simply provide the file path. The skill will:
1. Automatically detect the file format
2. Use the appropriate extraction method
3. Return content in the requested format (or ask if not specified)

## Supported Formats

### Document Formats
- **DOCX** (.docx) - Microsoft Word documents
- **PDF** (.pdf) - Portable Document Format (with OCR support for scanned PDFs)
- **Markdown** (.md, .markdown) - Lightweight markup
- **Plain Text** (.txt, .text) - Various encodings supported (UTF-8, GBK, etc.)
- **HTML** (.html, .htm) - Web pages

### Data Formats
- **Excel/CSV** (.xlsx, .xls, .csv) - Spreadsheets and tabular data
- **JSON** (.json) - JavaScript Object Notation
- **YAML** (.yaml, .yml) - YAML Ain't Markup Language
- **XML** (.xml) - Extensible Markup Language

### Presentation & Code
- **PowerPoint** (.pptx, .ppt) - Presentation files
- **Code Files** (.py, .js, .java, .cpp, etc.) - Source code files
- **Configuration** (.ini, .cfg, .conf, .properties) - Config files

### Multimedia & Archives
- **Images** (.jpg, .png, .bmp, .gif) - OCR text extraction
- **Archives** (.zip, .tar, .gz) - Read files within archives

## Usage Examples

### Basic Reading
```
Read the content of document.docx
Read report.pdf and summarize it
Extract text from image.png
```

### Format-Specific Requests
```
Read only pages 1-3 from the PDF
Extract tables from the Excel file
Get the configuration from settings.json
Read the Python script and explain it
```

### Output Format Requests
```
Read the file and output as markdown
Extract as plain text
Read and format as JSON
```

## Error Handling

The skill will report errors directly without attempting automatic fixes:

- **Unsupported format**: "Error: .xyz format is not supported"
- **File not found**: "Error: File not found at path/to/file"
- **Permission denied**: "Error: Permission denied accessing file"
- **Corrupted file**: "Error: File appears to be corrupted"
- **Encoding issues**: "Error: Cannot decode file with available encodings"

## Output Format Guidance

When output format is not specified, the skill will ask:
- "How would you like the output formatted? (plain text, markdown, JSON, etc.)"

Common output formats:
- **Plain Text**: Raw extracted text
- **Markdown**: Structured text with formatting
- **JSON**: Structured data representation
- **Table**: Tabular data from spreadsheets
- **Code**: Syntax-highlighted code blocks

## Advanced Features

### Encoding Detection
Automatic detection of file encoding including:
- UTF-8 (with/without BOM)
- GBK/GB2312 (Chinese)
- ISO-8859 series
- Windows-1252

### Large File Handling
- Progressive reading for large files
- Memory-efficient processing
- Option to read specific sections only

### OCR Support
- Text extraction from images
- Scanned PDF processing
- Multi-language OCR support

## References

For detailed information on specific formats, see:
- [Formats Reference](references/formats.md) - Complete format specifications
- [Encoding Guide](references/encoding.md) - Character encoding details
- [Error Codes](references/error_handling.md) - Error reference
- [Best Practices](references/best_practices.md) - Usage guidelines

## Scripts

The skill includes specialized scripts for each format:
- `scripts/main_reader.py` - Main entry point
- `scripts/detect_format.py` - Format detection
- `scripts/read_docx.py` - DOCX reader
- `scripts/read_pdf.py` - PDF reader (with OCR)
- `scripts/read_text.py` - Text file reader
- `scripts/read_excel.py` - Excel/CSV reader
- `scripts/read_image.py` - Image OCR
- `scripts/read_archive.py` - Archive file reader

To use a specific script directly:
```bash
python scripts/main_reader.py path/to/file --output-format markdown
```