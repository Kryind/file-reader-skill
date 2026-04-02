#!/usr/bin/env python3
"""
Text file reader with encoding detection and support for various text formats.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)

# Try to import encoding detection libraries
try:
    import chardet
    HAS_CHARDET = True
except ImportError:
    HAS_CHARDET = False
    logger.warning("chardet not available, encoding detection limited")

try:
    from charset_normalizer import from_bytes
    HAS_CHARSET_NORMALIZER = True
except ImportError:
    HAS_CHARSET_NORMALIZER = False
    logger.warning("charset-normalizer not available")


def read_text(filepath: str, **kwargs) -> Dict[str, Any]:
    """
    Read a text file with automatic encoding detection.
    
    Args:
        filepath: Path to the text file
        **kwargs: Options including:
            - encoding: Specify encoding (auto-detected if not provided)
            - errors: How to handle decoding errors ('strict', 'ignore', 'replace')
            - lines: Read specific line numbers (e.g., '1-10,20-30')
            - max_lines: Maximum number of lines to read
            - output_format: 'text', 'markdown', 'json', 'html'
            
    Returns:
        Dictionary with content and metadata
    """
    filepath = Path(filepath).resolve()
    
    # Validate file
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    if not filepath.is_file():
        raise ValueError(f"Path is not a file: {filepath}")
    
    # Get file size
    file_size = filepath.stat().st_size
    
    # Determine encoding
    encoding = kwargs.get('encoding')
    if not encoding or encoding == 'auto':
        encoding_info = detect_text_encoding(filepath)
        encoding = encoding_info.get('encoding', 'utf-8')
        encoding_confidence = encoding_info.get('confidence', 0.0)
    else:
        encoding_confidence = 1.0
    
    # Get error handling strategy
    errors = kwargs.get('errors', 'replace')
    
    # Read the file
    content, line_count = _read_file_content(
        filepath, encoding, errors, kwargs
    )
    
    # Process content based on file type
    file_ext = filepath.suffix.lower().lstrip('.')
    processed_content = _process_content_by_type(
        content, file_ext, kwargs
    )
    
    # Prepare result
    result = {
        'content': processed_content,
        'raw_content': content,
        'metadata': {
            'filepath': str(filepath),
            'size': file_size,
            'encoding': encoding,
            'encoding_confidence': encoding_confidence,
            'line_count': line_count,
            'file_type': file_ext,
            'errors_handled_with': errors
        }
    }
    
    # Add format-specific metadata
    if file_ext in ['json', 'yaml', 'yml', 'xml']:
        result['metadata']['is_structured'] = True
        result['metadata']['structure_valid'] = _validate_structure(
            content, file_ext
        )
    
    return result


def detect_text_encoding(filepath: Path) -> Dict[str, Any]:
    """
    Detect text file encoding using multiple methods.
    
    Args:
        filepath: Path to the text file
        
    Returns:
        Dictionary with encoding information
    """
    result = {
        'filepath': str(filepath),
        'methods_used': [],
        'confidence': 0.0
    }
    
    try:
        # Read sample of file
        with open(filepath, 'rb') as f:
            sample = f.read(10000)  # 10KB sample
        
        if not sample:
            result['encoding'] = 'utf-8'
            result['confidence'] = 1.0
            result['methods_used'].append('empty_file')
            return result
        
        # Method 1: Check for BOM
        bom_encoding = _detect_bom(sample)
        if bom_encoding:
            result['encoding'] = bom_encoding
            result['confidence'] = 1.0
            result['methods_used'].append('bom')
            result['has_bom'] = True
            return result
        
        # Method 2: charset-normalizer (preferred)
        if HAS_CHARSET_NORMALIZER:
            try:
                detection = from_bytes(sample).best()
                if detection:
                    result['encoding'] = detection.encoding
                    result['confidence'] = detection.coherence
                    result['methods_used'].append('charset_normalizer')
                    result['language'] = detection.language
                    return result
            except Exception as e:
                logger.debug(f"charset-normalizer failed: {e}")
        
        # Method 3: chardet
        if HAS_CHARDET:
            try:
                detection = chardet.detect(sample)
                if detection['confidence'] > 0.5:
                    result['encoding'] = detection['encoding']
                    result['confidence'] = detection['confidence']
                    result['methods_used'].append('chardet')
                    result['language'] = detection.get('language')
                    return result
            except Exception as e:
                logger.debug(f"chardet failed: {e}")
        
        # Method 4: Try common encodings
        common_encodings = [
            'utf-8',
            'gbk',
            'gb2312',
            'big5',
            'shift_jis',
            'euc-jp',
            'euc-kr',
            'windows-1252',
            'iso-8859-1',
            'iso-8859-2',
            'iso-8859-5',
            'iso-8859-7',
            'iso-8859-8',
            'iso-8859-9',
            'iso-8859-15',
        ]
        
        for encoding in common_encodings:
            try:
                sample.decode(encoding)
                result['encoding'] = encoding
                result['confidence'] = 0.7  # Lower confidence for trial method
                result['methods_used'].append('trial')
                return result
            except UnicodeDecodeError:
                continue
        
        # Method 5: Fallback to latin-1 (never fails)
        result['encoding'] = 'latin-1'
        result['confidence'] = 0.3
        result['methods_used'].append('fallback')
        result['warning'] = 'Using latin-1 fallback, may have decoding errors'
        
    except Exception as e:
        logger.error(f"Encoding detection failed: {e}")
        result['encoding'] = 'utf-8'
        result['confidence'] = 0.0
        result['error'] = str(e)
        result['methods_used'].append('error')
    
    return result


def _detect_bom(data: bytes) -> Optional[str]:
    """Detect Byte Order Mark in data."""
    bom_map = {
        b'\xef\xbb\xbf': 'utf-8-sig',
        b'\xff\xfe': 'utf-16-le',
        b'\xfe\xff': 'utf-16-be',
        b'\xff\xfe\x00\x00': 'utf-32-le',
        b'\x00\x00\xfe\xff': 'utf-32-be',
    }
    
    for bom, encoding in bom_map.items():
        if data.startswith(bom):
            return encoding
    
    return None


def _read_file_content(
    filepath: Path,
    encoding: str,
    errors: str,
    kwargs: Dict[str, Any]
) -> tuple[str, int]:
    """Read file content with specified options."""
    lines_to_read = kwargs.get('lines')
    max_lines = kwargs.get('max_lines')
    
    # If no line restrictions, read entire file
    if not lines_to_read and not max_lines:
        try:
            with open(filepath, 'r', encoding=encoding, errors=errors) as f:
                content = f.read()
                line_count = content.count('\n') + (1 if content else 0)
                return content, line_count
        except UnicodeDecodeError as e:
            logger.error(f"Decoding error with {encoding}: {e}")
            # Try with errors='replace' as fallback
            if errors != 'replace':
                with open(filepath, 'r', encoding=encoding, errors='replace') as f:
                    content = f.read()
                    line_count = content.count('\n') + (1 if content else 0)
                    return content, line_count
            raise
    
    # Read line by line for line restrictions
    content_lines = []
    line_count = 0
    
    # Parse line ranges
    line_ranges = _parse_line_ranges(lines_to_read) if lines_to_read else None
    
    with open(filepath, 'r', encoding=encoding, errors=errors) as f:
        for i, line in enumerate(f, start=1):
            line_count += 1
            
            # Check if we should include this line
            include_line = True
            if line_ranges:
                include_line = any(start <= i <= end for start, end in line_ranges)
            
            if include_line:
                content_lines.append(line)
            
            # Check max lines limit
            if max_lines and len(content_lines) >= max_lines:
                break
    
    content = ''.join(content_lines)
    return content, line_count


def _parse_line_ranges(line_spec: str) -> List[tuple[int, int]]:
    """Parse line range specification like '1-10,20-30'."""
    ranges = []
    
    for part in line_spec.split(','):
        part = part.strip()
        if '-' in part:
            start_str, end_str = part.split('-', 1)
            try:
                start = int(start_str.strip())
                end = int(end_str.strip())
                ranges.append((start, end))
            except ValueError:
                logger.warning(f"Invalid line range: {part}")
        else:
            try:
                line_num = int(part.strip())
                ranges.append((line_num, line_num))
            except ValueError:
                logger.warning(f"Invalid line number: {part}")
    
    return ranges


def _process_content_by_type(
    content: str,
    file_ext: str,
    kwargs: Dict[str, Any]
) -> str:
    """Process content based on file type."""
    output_format = kwargs.get('output_format', 'text')
    
    # If output format is specified, use it
    if output_format != 'text':
        return _format_content(content, output_format, file_ext)
    
    # Otherwise, enhance based on file type
    if file_ext == 'md':
        # Markdown - keep as is
        return content
    
    elif file_ext == 'json':
        # JSON - pretty print if needed
        try:
            import json
            parsed = json.loads(content)
            return json.dumps(parsed, indent=2, ensure_ascii=False)
        except:
            return content
    
    elif file_ext in ['yaml', 'yml']:
        # YAML - keep as is or pretty print
        return content
    
    elif file_ext == 'xml':
        # XML - pretty print if needed
        try:
            from xml.dom import minidom
            parsed = minidom.parseString(content)
            return parsed.toprettyxml(indent="  ")
        except:
            return content
    
    elif file_ext == 'html':
        # HTML - clean up if requested
        if kwargs.get('clean_html', False):
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(content, 'html.parser')
                # Get text with basic formatting
                return soup.get_text(separator='\n', strip=True)
            except ImportError:
                return content
        return content
    
    elif file_ext in ['py', 'js', 'java', 'cpp', 'c', 'php', 'rb', 'go', 'rs', 'ts']:
        # Code files - add syntax highlighting markers if requested
        if kwargs.get('syntax_highlight', False):
            return f"```{file_ext}\n{content}\n```"
        return content
    
    else:
        # Plain text - normalize line endings
        return content.replace('\r\n', '\n').replace('\r', '\n')


def _format_content(content: str, format_type: str, file_ext: str) -> str:
    """Format content for specific output format."""
    if format_type == 'markdown':
        return _to_markdown(content, file_ext)
    
    elif format_type == 'json':
        return _to_json(content, file_ext)
    
    elif format_type == 'html':
        return _to_html(content, file_ext)
    
    else:  # 'text'
        return content


def _to_markdown(content: str, file_ext: str) -> str:
    """Convert content to markdown format."""
    lines = []
    
    # Add file type info
    lines.append(f"# File Content (.{file_ext})")
    lines.append("")
    
    # Add content in appropriate format
    if file_ext in ['py', 'js', 'java', 'cpp', 'c', 'php', 'rb', 'go', 'rs', 'ts']:
        lines.append(f"```{file_ext}")
        lines.append(content)
        lines.append("```")
    elif file_ext == 'json':
        lines.append("```json")
        lines.append(content)
        lines.append("```")
    elif file_ext in ['yaml', 'yml']:
        lines.append("```yaml")
        lines.append(content)
        lines.append("```")
    elif file_ext == 'xml':
        lines.append("```xml")
        lines.append(content)
        lines.append("```")
    elif file_ext == 'html':
        lines.append("```html")
        lines.append(content)
        lines.append("```")
    else:
        lines.append(content)
    
    return '\n'.join(lines)


def _to_json(content: str, file_ext: str) -> str:
    """Convert content to JSON format."""
    import json
    
    result = {
        'content': content,
        'metadata': {
            'file_type': file_ext,
            'length': len(content),
            'line_count': content.count('\n') + 1
        }
    }
    
    # Try to parse structured content
    if file_ext == 'json':
        try:
            result['parsed'] = json.loads(content)
        except:
            pass
    elif file_ext in ['yaml', 'yml']:
        try:
            import yaml
            result['parsed'] = yaml.safe_load(content)
        except:
            pass
    elif file_ext == 'xml':
        try:
            from xml.etree import ElementTree
            root = ElementTree.fromstring(content)
            result['parsed'] = _xml_to_dict(root)
        except:
            pass
    
    return json.dumps(result, indent=2, ensure_ascii=False)


def _xml_to_dict(element):
    """Convert XML element to dictionary."""
    result = {}
    
    # Add attributes
    if element.attrib:
        result['@attributes'] = element.attrib
    
    # Add text content
    if element.text and element.text.strip():
        result['#text'] = element.text.strip()
    
    # Add children
    for child in element:
        child_dict = _xml_to_dict(child)
        child_tag = child.tag
        
        # Handle multiple children with same tag
        if child_tag in result:
            if not isinstance(result[child_tag], list):
                result[child_tag] = [result[child_tag]]
            result[child_tag].append(child_dict)
        else:
            result[child_tag] = child_dict
    
    # If no attributes, text, or children, return empty dict
    if not result and len(element) == 0:
        return None
    
    return result


def _to_html(content: str, file_ext: str) -> str:
    """Convert content to HTML format."""
    html = [
        '<!DOCTYPE html>',
        '<html>',
        '<head>',
        '<meta charset="UTF-8">',
        f'<title>File Content (.{file_ext})</title>',
        '<style>',
        'body { font-family: Arial, sans-serif; margin: 20px; }',
        'pre { background: #f5f5f5; padding: 15px; border-radius: 5px; overflow: auto; }',
        '.file-info { color: #666; margin-bottom: 20px; }',
        '</style>',
        '</head>',
        '<body>',
        f'<h1>File Content (.{file_ext})</h1>',
        f'<div class="file-info">Length: {len(content)} characters, Lines: {content.count(chr(10)) + 1}</div>',
        '<pre>'
    ]
    
    # Escape HTML special characters
    escaped_content = (
        content.replace('&', '&amp;')
               .replace('<', '&lt;')
               .replace('>', '&gt;')
               .replace('"', '&quot;')
               .replace("'", '&#39;')
    )
    
    html.append(escaped_content)
    html.append('</pre>')
    html.append('</body>')
    html.append('</html>')
    
    return '\n'.join(html)


def _validate_structure(content: str, file_ext: str) -> bool:
    """Validate structured file content."""
    try:
        if file_ext == 'json':
            import json
            json.loads(content)
            return True
        
        elif file_ext in ['yaml', 'yml']:
            import yaml
            yaml.safe_load(content)
            return True
        
        elif file_ext == 'xml':
            from xml.etree import ElementTree
            ElementTree.fromstring(content)
            return True
        
    except Exception:
        return False
    
    return False


def main():
    """Command-line interface."""
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(
        description='Read text files with encoding detection'
    )
    parser.add_argument(
        'filepath',
        help='Path to the text file'
    )
    parser.add_argument(
        '--encoding',
        help='Specify encoding (auto-detected if not provided)'
    )
    parser.add_argument(
        '--output-format',
        choices=['text', 'markdown', 'json', 'html'],
        default='text',
        help='Output format'
    )
    parser.add_argument(
        '--lines',
        help='Line range (e.g., "1-10,20-30")'
    )
    parser.add_argument(
        '--max-lines',
        type=int,
        help='Maximum number of lines to read'
    )
    parser.add_argument(
        '--detect-encoding-only',
        action='store_true',
        help='Only detect encoding, don\'t read content'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    
    try:
        if args.detect_encoding_only:
            result = detect_text_encoding(Path(args.filepath))
            print("Encoding Detection Result:")
            for key, value in result.items():
                print(f"  {key}: {value}")
        else:
            result = read_text(
                args.filepath,
                encoding=args.encoding,
                output_format=args.output_format,
                lines=args.lines,
                max_lines=args.max_lines
            )
            
            print(result['content'])
            
            if args.verbose:
                print("\nMetadata:", file=sys.stderr)
                for key, value in result['metadata'].items():
                    print(f"  {key}: {value}", file=sys.stderr)
                
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()