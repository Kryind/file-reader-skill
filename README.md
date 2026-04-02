# File Reader Skill

Universal file reader supporting all common document formats with intelligent format detection and appropriate extraction methods.

## Quick Start

To use this skill, simply ask to read any file:
- "Read document.docx"
- "Extract text from report.pdf"
- "Read image.png with OCR"
- "Get content from data.xlsx"

## Features

### Supported Formats
- **Document formats**: DOCX, PDF, Markdown, TXT, HTML, RTF
- **Data formats**: XLSX, CSV, JSON, YAML, XML
- **Presentations**: PPTX (basic support)
- **Images**: JPG, PNG, GIF, BMP, TIFF (OCR text extraction)
- **Archives**: ZIP, TAR, GZ, BZ2, 7Z
- **Code files**: Python, JavaScript, Java, C++, etc.
- **Config files**: INI, CFG, Properties, TOML

### Key Capabilities
- Automatic format detection
- Intelligent encoding detection for text files
- OCR support for images and scanned PDFs
- Table extraction from spreadsheets and documents
- Metadata extraction
- Multiple output formats (text, markdown, JSON, HTML)

## Installation

This skill requires several Python packages. Install them with:

```bash
pip install python-docx PyPDF2 pdfplumber pandas openpyxl pillow pytesseract chardet charset-normalizer
```

For OCR functionality, also install Tesseract OCR:
- **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki
- **macOS**: `brew install tesseract`
- **Linux**: `sudo apt-get install tesseract-ocr`

## Usage Examples

### Basic File Reading
```bash
python scripts/main_reader.py document.pdf
python scripts/main_reader.py data.xlsx --output-format markdown
python scripts/main_reader.py image.jpg --ocr-language eng
```

### Format Detection
```bash
python scripts/detect_format.py unknown_file
python scripts/detect_format.py text_file.txt --encoding-only
```

### Text File Reading
```bash
python scripts/read_text.py document.txt --encoding gbk
python scripts/read_text.py logfile.txt --lines "1-100"
```

### DOCX File Reading
```bash
python scripts/read_docx.py report.docx --output-format html
python scripts/read_docx.py document.docx --extract-images --include-comments
```

## Scripts Overview

### Main Scripts
- `main_reader.py` - Universal file reader (main entry point)
- `detect_format.py` - File format and encoding detection
- `read_text.py` - Text file reader with encoding detection
- `read_docx.py` - DOCX document reader
- `read_pdf.py` - PDF reader (text extraction + OCR)
- `read_excel.py` - Excel/CSV reader
- `read_image.py` - Image OCR reader
- `read_archive.py` - Archive file reader

### Reference Documentation
- `references/formats.md` - Complete format specifications
- `references/encoding.md` - Character encoding guide
- `references/error_handling.md` - Error codes and handling
- `references/best_practices.md` - Usage guidelines

## Error Handling

The skill provides clear error messages without automatic fixes:
- File not found
- Permission denied
- Unsupported format
- Encoding detection failed
- Corrupted files
- Missing dependencies

## Output Formats

### Text
Plain text extraction, suitable for further processing.

### Markdown
Structured output with formatting, ideal for documentation.

### JSON
Structured data with metadata, perfect for programmatic use.

### HTML
Formatted output with styling, ready for web display.

## Configuration

### Environment Variables
- `TESSERACT_CMD` - Path to Tesseract executable
- `DEFAULT_ENCODING` - Default text encoding (default: utf-8)
- `MAX_FILE_SIZE` - Maximum file size in bytes (default: 1GB)

### Python Dependencies
See `requirements.txt` for complete list.

## Performance Tips

1. **Large files**: Use `--max-lines` or `--lines` options for text files
2. **OCR**: Specify language with `--ocr-language` for better accuracy
3. **Memory**: Large spreadsheets may require increased memory
4. **Batch processing**: Use directory mode for multiple files

## Troubleshooting

### Common Issues

#### "Library not found" errors
Install missing dependencies:
```bash
pip install missing-library-name
```

#### OCR not working
1. Install Tesseract OCR
2. Set `TESSERACT_CMD` environment variable
3. Check language packs are installed

#### Encoding issues
Specify encoding manually:
```bash
python scripts/read_text.py file.txt --encoding gbk
```

#### Large file errors
Use line limits or process in chunks.

### Debug Mode
Enable verbose output for debugging:
```bash
python scripts/main_reader.py file.pdf --verbose
```

## License

This skill is provided as-is. See individual script headers for license information.

## Contributing

To add support for new formats:
1. Create a new reader script in `scripts/`
2. Update `main_reader.py` READER_MAP
3. Add format documentation to `references/formats.md`
4. Test with sample files

## Support

For issues and feature requests, please check the documentation first. If problems persist, provide:
1. File format and size
2. Error message
3. Command used
4. Python version and installed packages