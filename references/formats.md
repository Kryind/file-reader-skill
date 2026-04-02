# File Formats Reference

Complete specifications of all supported file formats with extraction methods and limitations.

## Document Formats

### DOCX (.docx)
**Description**: Microsoft Word Open XML Document
**Extraction Method**: python-docx library
**Features**:
- Full text extraction with formatting
- Paragraph and section detection
- Table extraction
- Header/footer separation
**Limitations**:
- Complex formatting may be simplified
- Embedded objects not extracted

### PDF (.pdf)
**Description**: Portable Document Format
**Extraction Methods**:
1. **Text-based PDFs**: PyPDF2 for direct text extraction
2. **Scanned PDFs**: pdfplumber + OCR (Tesseract)
**Features**:
- Page-by-page extraction
- Text position preservation
- Table detection (pdfplumber)
- OCR for image-based content
**Limitations**:
- OCR accuracy depends on image quality
- Complex layouts may not be preserved

### Markdown (.md, .markdown)
**Description**: Lightweight markup language
**Extraction Method**: Direct file reading
**Features**:
- Preserves markdown syntax
- Structure detection (headings, lists, code blocks)
- Link and image reference extraction
**Limitations**: None

### Plain Text (.txt, .text)
**Description**: Unformatted text files
**Extraction Method**: Encoding-aware reading
**Supported Encodings**:
- UTF-8 (with/without BOM)
- GBK/GB2312 (Chinese)
- ISO-8859-1 through 15
- Windows-1252
- ASCII
**Features**:
- Automatic encoding detection
- Line ending normalization
- BOM handling

### HTML (.html, .htm)
**Description**: HyperText Markup Language
**Extraction Method**: BeautifulSoup4
**Features**:
- Clean text extraction (removes scripts/styles)
- Structure preservation
- Link extraction
- Title and meta data extraction
**Limitations**:
- JavaScript-rendered content not extracted

## Data Formats

### Excel/CSV (.xlsx, .xls, .csv)
**Description**: Spreadsheet and tabular data
**Extraction Method**: pandas/openpyxl
**Features**:
- Sheet-by-sheet extraction
- Table structure preservation
- Data type detection
- Header row identification
**Output Formats**:
- Markdown tables
- CSV output
- JSON arrays
**Limitations**:
- Very large files may be memory-intensive

### JSON (.json)
**Description**: JavaScript Object Notation
**Extraction Method**: json.load()
**Features**:
- Full structure preservation
- Pretty-printing option
- Schema validation
- Path-based extraction
**Limitations**: Must be valid JSON

### YAML (.yaml, .yml)
**Description**: YAML Ain't Markup Language
**Extraction Method**: PyYAML
**Features**:
- Full structure preservation
- Comments preservation (when possible)
- Multi-document support
**Limitations**: Complex anchors/aliases may be simplified

### XML (.xml)
**Description**: Extensible Markup Language
**Extraction Method**: xml.etree.ElementTree
**Features**:
- Tree structure preservation
- XPath query support
- Namespace handling
**Limitations**: DTDs and schemas not processed

## Presentation & Code

### PowerPoint (.pptx, .ppt)
**Description**: Presentation files
**Extraction Method**: python-pptx
**Features**:
- Slide-by-slide extraction
- Text from shapes and textboxes
- Notes extraction
- Slide titles
**Limitations**:
- Images and media not extracted
- Complex animations not captured

### Code Files (.py, .js, .java, .cpp, etc.)
**Description**: Source code files
**Extraction Method**: Direct reading with syntax awareness
**Features**:
- Syntax highlighting in output
- Function/method detection
- Comment extraction
- Import/require statements
**Supported Languages**: 50+ common programming languages

### Configuration Files (.ini, .cfg, .conf, .properties)
**Description**: Application configuration files
**Extraction Methods**:
- **INI**: configparser
- **Properties**: custom parser
- **Conf**: line-based parsing
**Features**:
- Section detection
- Key-value pair extraction
- Comment preservation

## Multimedia & Archives

### Images (.jpg, .png, .bmp, .gif, .tiff)
**Description**: Image files with potential text content
**Extraction Method**: Tesseract OCR
**Features**:
- Multi-language OCR
- Layout analysis
- Confidence scoring
- Pre-processing (deskew, binarization)
**Supported Languages**: 100+ languages
**Limitations**:
- Requires clear text in images
- Handwriting recognition limited

### Archives (.zip, .tar, .gz, .bz2, .7z)
**Description**: Compressed file containers
**Extraction Method**: Appropriate archive library
**Features**:
- File listing
- Selective file extraction
- Nested archive support
- Compression ratio reporting
**Supported Formats**:
- ZIP (with encryption support)
- TAR (plain, gzipped, bzipped)
- 7Z (via py7zr)

## Format Detection Logic

The skill uses multiple methods for format detection:

1. **File extension** - Primary method
2. **Magic bytes** - For ambiguous extensions
3. **Content analysis** - For extensionless files
4. **MIME type** - When available

### Detection Priority
```
Extension → Magic Bytes → Content Analysis → MIME Type
```

### Common Ambiguities
- `.dat` - Could be binary, text, or structured data
- `.bin` - Generic binary
- No extension - Content analysis required

## Performance Characteristics

| Format | Speed | Memory | Accuracy |
|--------|-------|--------|----------|
| TXT | Fast | Low | High |
| MD | Fast | Low | High |
| JSON | Fast | Medium | High |
| CSV | Medium | Medium | High |
| DOCX | Medium | Medium | High |
| PDF (text) | Medium | Medium | High |
| PDF (OCR) | Slow | High | Medium |
| XLSX | Slow | High | High |
| Images | Slow | High | Medium |

## Size Limitations

| Format | Recommended Max | Hard Limit |
|--------|----------------|------------|
| Text files | 100MB | 1GB |
| PDFs | 50MB | 500MB |
| Images | 20MB | 100MB |
| Archives | 100MB | 2GB |
| Excel | 50MB | 200MB |

Files exceeding hard limits will trigger an error.