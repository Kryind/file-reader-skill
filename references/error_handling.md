# Error Handling Reference

Complete error code reference and handling guidelines for the file-reader skill.

## Error Philosophy

**Direct error reporting without automatic fixes** - When an error occurs, report it clearly and stop processing. Do not attempt to automatically fix or work around errors unless explicitly instructed.

## Error Categories

### 1. File System Errors
Errors related to file access, permissions, and existence.

#### E001: File Not Found
**Code**: `E001`
**Message**: "File not found at: {path}"
**Cause**: The specified file does not exist
**Check**: 
- Verify file path is correct
- Check for typos in filename
- Ensure file hasn't been moved or deleted

#### E002: Permission Denied
**Code**: `E002`
**Message**: "Permission denied accessing: {path}"
**Cause**: Insufficient permissions to read the file
**Check**:
- File permissions (read access)
- Directory permissions
- File locking (being used by another process)
- Antivirus/security software blocking

#### E003: Path is Directory
**Code**: `E003`
**Message**: "Path is a directory, not a file: {path}"
**Cause**: Provided path points to a directory
**Check**:
- Specify a file within the directory
- Use directory listing instead of file reading

#### E004: File Too Large
**Code**: `E004`
**Message**: "File exceeds size limit: {size} > {limit}"
**Cause**: File exceeds configured size limits
**Limits**:
- Text files: 1GB hard limit
- PDFs: 500MB hard limit
- Images: 100MB hard limit
- Archives: 2GB hard limit

#### E005: Invalid Path
**Code**: `E005`
**Message**: "Invalid file path: {path}"
**Cause**: Malformed or illegal path characters
**Check**:
- Remove invalid characters: `<>:"|?*`
- Check for null bytes
- Validate path syntax

### 2. Format-Specific Errors
Errors related to specific file formats.

#### E101: Unsupported Format
**Code**: `E101`
**Message**: "Unsupported file format: .{extension}"
**Cause**: File format not in supported formats list
**Check**:
- Verify file extension
- Check if format needs to be added to skill
- Consider converting to supported format

#### E102: Corrupted File
**Code**: `E102`
**Message**: "File appears to be corrupted: {path}"
**Cause**: File structure is invalid or damaged
**Indicators**:
- Invalid header/magic bytes
- Truncated content
- CRC checksum failure
- Parsing errors

#### E103: Password Protected
**Code**: `E103`
**Message**: "File is password protected: {path}"
**Cause**: File requires a password for access
**Common formats**:
- PDF with encryption
- ZIP with password
- DOCX with password protection

#### E104: Format Detection Failed
**Code**: `E104`
**Message**: "Cannot determine file format: {path}"
**Cause**: Automatic format detection failed
**Possible reasons**:
- No file extension
- Unknown magic bytes
- Ambiguous content

### 3. Content Extraction Errors
Errors during content reading and parsing.

#### E201: Encoding Detection Failed
**Code**: `E201`
**Message**: "Cannot detect text encoding: {path}"
**Cause**: Unable to determine correct character encoding
**Next steps**:
- Try specifying encoding manually
- Use binary mode if text extraction fails
- Check if file is actually binary

#### E202: Decoding Error
**Code**: `E202`
**Message**: "Failed to decode file with {encoding} encoding"
**Cause**: Invalid byte sequences for claimed encoding
**Common scenarios**:
- Wrong encoding specified
- Mixed encoding in file
- Binary data in text file

#### E203: Parsing Error
**Code**: `E203`
**Message**: "Failed to parse {format} file: {error}"
**Cause**: File doesn't conform to format specification
**Examples**:
- Invalid JSON syntax
- Malformed XML
- Corrupted DOCX structure

#### E204: OCR Failure
**Code**: `E204`
**Message**: "OCR failed for image file: {path}"
**Cause**: Text extraction from image failed
**Possible reasons**:
- No text in image
- Poor image quality
- Unsupported language
- OCR engine not installed

### 4. Resource Errors
Errors related to system resources and dependencies.

#### E301: Memory Limit Exceeded
**Code**: `E301`
**Message**: "Memory limit exceeded processing {path}"
**Cause**: File processing requires more memory than available
**Mitigation**:
- Process file in chunks
- Use streaming processing
- Increase memory limits if possible

#### E302: Dependency Missing
**Code**: `E302`
**Message**: "Required library missing: {library}"
**Cause**: Python package required for format not installed
**Common dependencies**:
- `python-docx` for DOCX files
- `PyPDF2`/`pdfplumber` for PDFs
- `pandas` for Excel files
- `Pillow` for images
- `pytesseract` for OCR

#### E303: External Tool Missing
**Code**: `E303`
**Message**: "Required external tool not found: {tool}"
**Cause**: System tool required for processing not installed
**Common tools**:
- `tesseract` for OCR
- `unzip`/`tar` for archives
- `file` command for detection

#### E304: Timeout
**Code**: `E304`
**Message**: "Processing timeout for {path}"
**Cause**: Operation took too long
**Default timeouts**:
- Small files: 30 seconds
- Medium files: 2 minutes
- Large files: 5 minutes
- OCR operations: 10 minutes

### 5. Output Errors
Errors during output generation.

#### E401: Output Format Not Supported
**Code**: `E401`
**Message**: "Requested output format not supported: {format}"
**Cause**: Cannot convert to requested output format
**Supported output formats**:
- Plain text
- Markdown
- JSON
- HTML (limited)
- CSV (for tabular data)

#### E402: Output Generation Failed
**Code**: `E402`
**Message**: "Failed to generate {format} output"
**Cause**: Error during output formatting
**Common issues**:
- Encoding issues in output
- Structure too complex for format
- Memory issues during formatting

## Error Reporting Format

All errors follow this format:
```
ERROR [CODE]: Message
Details: Additional information
File: /path/to/file
Timestamp: YYYY-MM-DD HH:MM:SS
```

### Example Error Report
```
ERROR [E001]: File not found at: /path/to/missing.docx
Details: No such file or directory
File: /path/to/missing.docx
Timestamp: 2026-04-01 23:45:12
```

## Error Recovery Guidelines

### Do NOT Attempt Automatic Recovery
- Do not try alternative encodings without asking
- Do not attempt to repair corrupted files
- Do not skip problematic sections
- Do not fall back to partial extraction

### Do Report Clearly
- Include error code for reference
- Provide specific error message
- Include file path
- Add timestamp for debugging

### Do Suggest Next Steps
- For missing dependencies: "Install python-docx with: pip install python-docx"
- For permission issues: "Check file permissions or try running as administrator"
- For unsupported formats: "Convert to supported format or request format addition"

## Error Severity Levels

### Critical (Stop Processing)
- File not found
- Permission denied
- Corrupted file
- Missing critical dependency

### Warning (May Continue with Limitations)
- Encoding detection uncertain
- Partial OCR failure
- Minor parsing issues
- Performance warnings

### Informational (Continue Normally)
- Format detection note
- Size warnings
- Processing time estimates

## Debugging Information

When reporting errors, include:

### Basic Information
- File path and size
- File extension and detected format
- Operating system
- Python version

### Processing Context
- Processing step where error occurred
- Memory usage at time of error
- Processing time before error
- Any warnings preceding error

### Environment Details
- Installed Python packages
- Available system tools
- System encoding settings
- Locale configuration

## Common Error Scenarios and Solutions

### Scenario 1: "File not found" but file exists
**Possible causes**:
- Path contains spaces or special characters
- Relative path confusion
- Network drive not connected
- File in use by another process

**Solutions**:
- Use absolute paths
- Quote paths with spaces
- Check current working directory
- Verify file isn't locked

### Scenario 2: "Permission denied" on accessible file
**Possible causes**:
- Antivirus software blocking
- File system permissions issue
- Running in restricted environment
- Symbolic link permissions

**Solutions**:
- Run with elevated privileges
- Check antivirus exclusions
- Verify effective permissions
- Copy file to accessible location

### Scenario 3: "Unsupported format" for known format
**Possible causes**:
- File extension doesn't match content
- Custom or proprietary format
- Version mismatch
- Detection logic bug

**Solutions**:
- Rename with correct extension
- Use `--format` option to force format
- Report as bug for format support

### Scenario 4: "Encoding detection failed" for text file
**Possible causes**:
- Binary file mislabeled as text
- Unusual or custom encoding
- Mixed encoding in single file
- Detection sample too small

**Solutions**:
- Specify encoding manually
- Treat as binary file
- Increase detection sample size
- Use hex view to analyze

## Error Logging

### Log File Location
Errors are logged to:
- Console output (immediate feedback)
- Application log file (if configured)
- System event log (Windows)
- syslog (Unix/Linux)

### Log Format
```json
{
  "timestamp": "2026-04-01T23:45:12Z",
  "level": "ERROR",
  "code": "E001",
  "message": "File not found at: /path/to/file",
  "file": "/path/to/file",
  "context": {
    "operation": "file_open",
    "user": "administrator",
    "process_id": 1234
  }
}
```

## Testing Error Conditions

### Test Files for Error Conditions
Create test files to verify error handling:

1. **Permission test**: File with no read permissions
2. **Corruption test**: Truncated or modified valid files
3. **Encoding test**: Files with unusual encodings
4. **Size test**: Files at size limits
5. **Format test**: Files with wrong extensions

### Error Injection Testing
Test error handling by:
- Removing required dependencies
- Changing file permissions during access
- Simulating network failures
- Injecting corrupted data

## Performance Considerations

### Error Detection Overhead
- Format detection: < 1ms per file
- Encoding detection: 1-10ms depending on size
- Basic validation: < 5ms
- Full parsing: varies by format and size

### Memory Usage During Errors
- Error context storage: < 1KB
- Stack trace: 5-50KB
- Diagnostic information: 1-10KB
- Total error overhead: < 100KB typically

## Security Considerations

### Error Message Information Disclosure
**Do NOT include in error messages**:
- Full system paths in shared environments
- User credentials or tokens
- Internal IP addresses or hostnames
- Stack traces in production (log instead)

### Safe Error Messages
```python
# UNSAFE
f"Error reading {full_path}: {detailed_internal_error}"

# SAFE
f"Error reading file: {os.path.basename(full_path)} [E201]"
```

## Compliance and Standards

### Error Code Standards
- Codes follow pattern: `E` + 3 digits
- First digit: Category (0-4)
- Last two digits: Specific error
- Reserved ranges for future expansion

### Internationalization
- Error messages in English (primary)
- Localized messages based on system locale
- Unicode support for all messages

### Accessibility
- Clear, concise error messages
- Machine-readable error codes
- Consistent formatting for screen readers
- No reliance on color coding alone