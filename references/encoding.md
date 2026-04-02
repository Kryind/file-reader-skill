# Character Encoding Guide

Comprehensive guide to character encoding detection and handling for text files.

## Supported Encodings

### Unicode Encodings
- **UTF-8** - Most common, variable-length
  - With BOM: `EF BB BF`
  - Without BOM: Standard
- **UTF-16** - Fixed 2-byte encoding
  - LE (Little Endian): `FF FE`
  - BE (Big Endian): `FE FF`
- **UTF-32** - Fixed 4-byte encoding
  - LE: `FF FE 00 00`
  - BE: `00 00 FE FF`

### Common Single-Byte Encodings
- **ASCII** - 7-bit, English only
- **ISO-8859-1** (Latin-1) - Western European
- **ISO-8859-2** - Central European
- **ISO-8859-5** - Cyrillic
- **ISO-8859-7** - Greek
- **ISO-8859-8** - Hebrew
- **ISO-8859-9** - Turkish
- **ISO-8859-15** - Latin-9 (Euro symbol)

### Windows Code Pages
- **Windows-1252** - Western European (Windows default)
- **Windows-1251** - Cyrillic
- **Windows-1253** - Greek
- **Windows-1255** - Hebrew
- **Windows-1256** - Arabic

### East Asian Encodings
- **GBK** - Simplified Chinese (PRC)
- **GB2312** - Simplified Chinese (older)
- **Big5** - Traditional Chinese (Taiwan)
- **Shift_JIS** - Japanese
- **EUC-JP** - Japanese (Unix)
- **EUC-KR** - Korean

## Detection Methods

### 1. BOM Detection
Check first 2-4 bytes for Byte Order Mark:
```python
def detect_bom(data):
    if data.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig'
    elif data.startswith(b'\xff\xfe'):
        return 'utf-16-le'
    elif data.startswith(b'\xfe\xff'):
        return 'utf-16-be'
    # ... more BOMs
```

### 2. Statistical Analysis
Use chardet or charset-normalizer for probabilistic detection:
```python
import chardet

def detect_encoding(data):
    result = chardet.detect(data)
    return result['encoding'], result['confidence']
```

### 3. Heuristic Methods
- Check for valid UTF-8 sequences
- Look for common language patterns
- Analyze character frequency

## Detection Priority

1. **BOM** - Most reliable if present
2. **Declared encoding** - From HTML/XML meta tags
3. **Statistical detection** - For unknown files
4. **Fallback encodings** - Based on file origin/language

## Language-Specific Encodings

### Chinese Text
**Primary**: GBK (Simplified), Big5 (Traditional)
**Fallback**: UTF-8, GB2312
**Detection hints**:
- Common characters: 的，一，是，在，了
- GBK uses 2-byte sequences
- Check for simplified vs traditional

### Japanese Text
**Primary**: Shift_JIS, UTF-8
**Fallback**: EUC-JP
**Detection hints**:
- Hiragana/Katakana patterns
- Common particles: は，が，の，を

### Korean Text
**Primary**: EUC-KR, UTF-8
**Fallback**: ISO-2022-KR
**Detection hints**:
- Hangul syllable blocks
- Common particles: 이，가，을，를

### European Languages
**Western**: Windows-1252, ISO-8859-1, UTF-8
**Central**: ISO-8859-2, Windows-1250
**Nordic**: ISO-8859-4, Windows-1257
**Detection hints**:
- Accented characters: é, ü, ñ, ç
- Language-specific diacritics

## Error Handling

### Decoding Errors
When encountering decoding errors:

1. **Replace errors**: Replace invalid bytes with replacement character
   ```python
   text = data.decode(encoding, errors='replace')
   ```

2. **Ignore errors**: Skip invalid bytes
   ```python
   text = data.decode(encoding, errors='ignore')
   ```

3. **Strict mode**: Raise UnicodeDecodeError
   ```python
   text = data.decode(encoding, errors='strict')
   ```

### Recommended Strategy
```python
def safe_decode(data, primary_encoding):
    try:
        # Try primary encoding strictly
        return data.decode(primary_encoding, errors='strict')
    except UnicodeDecodeError:
        try:
            # Try with error replacement
            return data.decode(primary_encoding, errors='replace')
        except:
            # Fallback to common encodings
            for encoding in ['utf-8', 'windows-1252', 'iso-8859-1']:
                try:
                    return data.decode(encoding, errors='replace')
                except:
                    continue
            # Last resort: latin-1 (never fails)
            return data.decode('latin-1')
```

## Best Practices

### 1. Preserve Original Encoding
When possible, keep track of the original encoding for round-trip operations.

### 2. Normalize to UTF-8
For internal processing, convert all text to UTF-8:
```python
def normalize_to_utf8(text, original_encoding):
    if original_encoding.lower() != 'utf-8':
        return text.encode(original_encoding).decode('utf-8', errors='replace')
    return text
```

### 3. Handle Mixed Encoding
Some files may contain mixed encoding (rare but possible):
- Process in chunks
- Detect encoding per segment
- Join with appropriate markers

### 4. Large File Considerations
For large files:
- Sample beginning, middle, and end for encoding detection
- Process in chunks with consistent encoding
- Monitor for encoding changes

## Common Issues and Solutions

### Mojibake (Garbled Text)
**Symptoms**: Characters like Ã© instead of é
**Cause**: Wrong encoding interpretation
**Solution**: 
1. Identify original encoding (often Windows-1252 interpreted as UTF-8)
2. Re-encode correctly:
   ```python
   # Fix common mojibake
   garbled = "CafÃ©"
   fixed = garbled.encode('windows-1252').decode('utf-8')
   # Result: "Café"
   ```

### Double Encoding
**Symptoms**: Multiple replacement characters
**Cause**: Multiple encoding/decoding cycles
**Solution**: Trace back through processing chain

### Null Bytes
**Symptoms**: Truncated text or errors
**Cause**: Binary data in text file
**Solution**: Filter or handle as binary

## Tools and Libraries

### Python Libraries
- **chardet** - Character encoding detection
- **charset-normalizer** - Modern alternative to chardet
- **cChardet** - Faster C-based chardet
- **iconv** - Encoding conversion (via subprocess)

### Command Line Tools
- `file -I` - MIME type and encoding detection (Unix)
- `uchardet` - Universal charset detector
- `iconv` - Convert between encodings

### Online Tools
- For testing and debugging encoding issues

## Testing Encodings

Create test files with known encodings:
```python
# Create test files
test_cases = [
    ('utf-8', 'Hello World 你好世界'),
    ('gbk', 'Hello World 你好世界'),
    ('shift_jis', 'Hello World こんにちは世界'),
    ('windows-1252', 'Café Résumé'),
]

for encoding, text in test_cases:
    with open(f'test_{encoding}.txt', 'wb') as f:
        f.write(text.encode(encoding))
```

## Performance Tips

1. **Cache detection results** for frequently accessed files
2. **Use sampling** for large files (first 1KB usually sufficient)
3. **Parallel detection** for batch processing
4. **Pre-compile regex patterns** for pattern matching

## Regional Defaults

| Region | Default Encoding | Common Alternatives |
|--------|------------------|---------------------|
| North America | UTF-8 | Windows-1252, ASCII |
| Western Europe | UTF-8 | Windows-1252, ISO-8859-1 |
| Eastern Europe | UTF-8 | Windows-1250, ISO-8859-2 |
| China | GBK | UTF-8, GB2312 |
| Taiwan | Big5 | UTF-8 |
| Japan | Shift_JIS | UTF-8, EUC-JP |
| Korea | EUC-KR | UTF-8 |
| Middle East | UTF-8 | Windows-1256, ISO-8859-6 |

When in doubt, UTF-8 is the safest assumption for modern files.