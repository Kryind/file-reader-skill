#!/usr/bin/env python3
"""
File format detection module.
"""

import os
import mimetypes
import magic
from pathlib import Path
from typing import Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

# Initialize mimetypes
mimetypes.init()

# Magic number signatures for common formats
MAGIC_SIGNATURES = {
    # Document formats
    b'%PDF': 'pdf',
    b'PK\x03\x04': 'zip',  # Also DOCX, XLSX, PPTX are ZIP-based
    b'\xD0\xCF\x11\xE0': 'ole',  # Old Office formats (DOC, XLS, PPT)
    
    # Text formats
    b'\xEF\xBB\xBF': 'utf-8-bom',
    b'\xFF\xFE': 'utf-16-le',
    b'\xFE\xFF': 'utf-16-be',
    
    # Images
    b'\xFF\xD8\xFF': 'jpg',
    b'\x89PNG\r\n\x1A\n': 'png',
    b'GIF87a': 'gif',
    b'GIF89a': 'gif',
    b'BM': 'bmp',
    b'II*\x00': 'tiff-le',
    b'MM\x00*': 'tiff-be',
    
    # Archives
    b'\x1F\x8B': 'gzip',
    b'BZh': 'bzip2',
    b'\xFD7zXZ\x00': 'xz',
    b'7z\xBC\xAF\x27\x1C': '7z',
    b'Rar!\x1A\x07\x00': 'rar',
    b'Rar!\x1A\x07\x01\x00': 'rar5',
    
    # Audio/Video (for completeness)
    b'ID3': 'mp3',
    b'\x00\x00\x00 ftyp': 'mp4',
    b'\x1A\x45\xDF\xA3': 'mkv',
    
    # Executables
    b'MZ': 'exe',
    b'\x7FELF': 'elf',
}


def detect_file_format(filepath: str) -> Dict[str, str]:
    """
    Detect file format using multiple methods.
    
    Args:
        filepath: Path to the file
        
    Returns:
        Dictionary with format information
        
    Raises:
        FileNotFoundError: If file doesn't exist
        PermissionError: If cannot read file
    """
    filepath = Path(filepath).resolve()
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    if not filepath.is_file():
        raise ValueError(f"Path is not a file: {filepath}")
    
    result = {
        'filepath': str(filepath),
        'size': filepath.stat().st_size,
        'methods_used': []
    }
    
    # Method 1: File extension
    ext_result = _detect_by_extension(filepath)
    if ext_result:
        result.update(ext_result)
        result['methods_used'].append('extension')
    
    # Method 2: Magic bytes (if file has content)
    if filepath.stat().st_size > 0:
        try:
            magic_result = _detect_by_magic_bytes(filepath)
            if magic_result:
                result.update(magic_result)
                result['methods_used'].append('magic_bytes')
        except Exception as e:
            logger.debug(f"Magic bytes detection failed: {e}")
    
    # Method 3: Python-magic library (if available)
    try:
        magic_lib_result = _detect_with_python_magic(filepath)
        if magic_lib_result:
            result.update(magic_lib_result)
            result['methods_used'].append('python_magic')
    except ImportError:
        logger.debug("python-magic library not available")
    except Exception as e:
        logger.debug(f"Python-magic detection failed: {e}")
    
    # Method 4: MIME type
    mime_result = _detect_mime_type(filepath)
    if mime_result:
        result.update(mime_result)
        result['methods_used'].append('mime_type')
    
    # Determine final format
    result['format'] = _determine_final_format(result)
    
    # Add confidence score
    result['confidence'] = _calculate_confidence(result)
    
    return result


def _detect_by_extension(filepath: Path) -> Optional[Dict[str, str]]:
    """Detect format by file extension."""
    ext = filepath.suffix.lower().lstrip('.')
    if not ext:
        return None
    
    # Map extensions to formats
    extension_map = {
        # Document formats
        'docx': 'docx',
        'doc': 'doc',
        'pdf': 'pdf',
        'md': 'md',
        'markdown': 'md',
        'txt': 'txt',
        'text': 'txt',
        'rtf': 'rtf',
        'odt': 'odt',
        
        # HTML/XML
        'html': 'html',
        'htm': 'html',
        'xml': 'xml',
        'xhtml': 'xhtml',
        
        # Spreadsheets
        'xlsx': 'xlsx',
        'xls': 'xls',
        'csv': 'csv',
        'ods': 'ods',
        
        # Presentations
        'pptx': 'pptx',
        'ppt': 'ppt',
        'odp': 'odp',
        
        # Data formats
        'json': 'json',
        'yaml': 'yaml',
        'yml': 'yaml',
        
        # Images
        'jpg': 'jpg',
        'jpeg': 'jpg',
        'png': 'png',
        'gif': 'gif',
        'bmp': 'bmp',
        'tiff': 'tiff',
        'tif': 'tiff',
        'webp': 'webp',
        'svg': 'svg',
        
        # Archives
        'zip': 'zip',
        'tar': 'tar',
        'gz': 'gzip',
        'tgz': 'gzip',
        'bz2': 'bzip2',
        'tbz2': 'bzip2',
        '7z': '7z',
        'rar': 'rar',
        
        # Code files
        'py': 'python',
        'js': 'javascript',
        'java': 'java',
        'cpp': 'cpp',
        'c': 'c',
        'h': 'c_header',
        'cs': 'csharp',
        'php': 'php',
        'rb': 'ruby',
        'go': 'go',
        'rs': 'rust',
        'ts': 'typescript',
        'swift': 'swift',
        'kt': 'kotlin',
        
        # Config files
        'ini': 'ini',
        'cfg': 'cfg',
        'conf': 'conf',
        'properties': 'properties',
        'toml': 'toml',
        
        # Other
        'log': 'log',
        'ini': 'ini',
    }
    
    format_name = extension_map.get(ext, ext)
    return {
        'extension': ext,
        'format_by_extension': format_name
    }


def _detect_by_magic_bytes(filepath: Path) -> Optional[Dict[str, str]]:
    """Detect format by magic bytes (file signatures)."""
    try:
        with open(filepath, 'rb') as f:
            # Read first 32 bytes (enough for most signatures)
            header = f.read(32)
            
            if not header:
                return None
            
            # Check against known signatures
            for signature, format_name in MAGIC_SIGNATURES.items():
                if header.startswith(signature):
                    return {
                        'magic_signature': signature.hex(),
                        'format_by_magic': format_name
                    }
            
            # Special handling for ZIP-based formats
            if header.startswith(b'PK\x03\x04'):
                # Check for Office Open XML formats
                try:
                    # These are ZIP files with specific internal structure
                    import zipfile
                    with zipfile.ZipFile(filepath, 'r') as zf:
                        namelist = zf.namelist()
                        
                        if '[Content_Types].xml' in namelist:
                            # It's an Office Open XML file
                            if 'word/' in str(namelist):
                                return {
                                    'magic_signature': 'PK0304',
                                    'format_by_magic': 'docx',
                                    'is_zip_based': True
                                }
                            elif 'xl/' in str(namelist):
                                return {
                                    'magic_signature': 'PK0304',
                                    'format_by_magic': 'xlsx',
                                    'is_zip_based': True
                                }
                            elif 'ppt/' in str(namelist):
                                return {
                                    'magic_signature': 'PK0304',
                                    'format_by_magic': 'pptx',
                                    'is_zip_based': True
                                }
                        
                        # Regular ZIP file
                        return {
                            'magic_signature': 'PK0304',
                            'format_by_magic': 'zip',
                            'is_zip_based': True
                        }
                except:
                    pass
            
            # Check for text files
            try:
                # Try to decode as UTF-8
                header.decode('utf-8')
                # If it decodes without error, likely a text file
                return {
                    'magic_signature': 'text',
                    'format_by_magic': 'text'
                }
            except UnicodeDecodeError:
                pass
            
    except Exception as e:
        logger.debug(f"Error reading magic bytes: {e}")
    
    return None


def _detect_with_python_magic(filepath: Path) -> Optional[Dict[str, str]]:
    """Detect format using python-magic library."""
    try:
        import magic as magic_lib
        
        # Try libmagic first
        try:
            mime = magic_lib.from_file(str(filepath), mime=True)
            desc = magic_lib.from_file(str(filepath))
        except:
            # Fallback to file content
            with open(filepath, 'rb') as f:
                content = f.read(2048)
                mime = magic_lib.from_buffer(content, mime=True)
                desc = magic_lib.from_buffer(content)
        
        return {
            'mime_type': mime,
            'description': desc,
            'format_by_magic_lib': _mime_to_format(mime)
        }
        
    except ImportError:
        raise
    except Exception as e:
        logger.debug(f"python-magic error: {e}")
        return None


def _mime_to_format(mime_type: str) -> str:
    """Convert MIME type to format name."""
    mime_to_format = {
        # Document formats
        'application/pdf': 'pdf',
        'application/msword': 'doc',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
        'text/plain': 'txt',
        'text/markdown': 'md',
        'text/html': 'html',
        'text/xml': 'xml',
        'application/rtf': 'rtf',
        
        # Spreadsheets
        'application/vnd.ms-excel': 'xls',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'xlsx',
        'text/csv': 'csv',
        
        # Presentations
        'application/vnd.ms-powerpoint': 'ppt',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'pptx',
        
        # Images
        'image/jpeg': 'jpg',
        'image/png': 'png',
        'image/gif': 'gif',
        'image/bmp': 'bmp',
        'image/tiff': 'tiff',
        'image/webp': 'webp',
        'image/svg+xml': 'svg',
        
        # Archives
        'application/zip': 'zip',
        'application/x-tar': 'tar',
        'application/gzip': 'gzip',
        'application/x-bzip2': 'bzip2',
        'application/x-7z-compressed': '7z',
        'application/x-rar': 'rar',
        
        # JSON
        'application/json': 'json',
        
        # Binary
        'application/octet-stream': 'binary',
    }
    
    return mime_to_format.get(mime_type, mime_type.split('/')[-1])


def _detect_mime_type(filepath: Path) -> Optional[Dict[str, str]]:
    """Detect MIME type using Python's mimetypes."""
    mime_type, encoding = mimetypes.guess_type(str(filepath))
    
    if mime_type:
        return {
            'mime_type_guessed': mime_type,
            'encoding_guessed': encoding,
            'format_by_mime': _mime_to_format(mime_type)
        }
    
    return None


def _determine_final_format(detection_result: Dict) -> str:
    """Determine the final format based on all detection methods."""
    # Priority: python-magic > magic bytes > MIME > extension
    formats = []
    
    if 'format_by_magic_lib' in detection_result:
        formats.append(detection_result['format_by_magic_lib'])
    
    if 'format_by_magic' in detection_result:
        formats.append(detection_result['format_by_magic'])
    
    if 'format_by_mime' in detection_result:
        formats.append(detection_result['format_by_mime'])
    
    if 'format_by_extension' in detection_result:
        formats.append(detection_result['format_by_extension'])
    
    # Return the first non-None format, or 'unknown'
    for fmt in formats:
        if fmt and fmt != 'unknown':
            return fmt
    
    return 'unknown'


def _calculate_confidence(detection_result: Dict) -> float:
    """Calculate confidence score for format detection."""
    methods_used = detection_result.get('methods_used', [])
    confidence = 0.0
    
    # Base confidence based on methods used
    method_weights = {
        'python_magic': 0.4,
        'magic_bytes': 0.3,
        'mime_type': 0.2,
        'extension': 0.1
    }
    
    for method in methods_used:
        confidence += method_weights.get(method, 0)
    
    # Boost confidence if multiple methods agree
    formats = []
    if 'format_by_magic_lib' in detection_result:
        formats.append(detection_result['format_by_magic_lib'])
    if 'format_by_magic' in detection_result:
        formats.append(detection_result['format_by_magic'])
    if 'format_by_mime' in detection_result:
        formats.append(detection_result['format_by_mime'])
    if 'format_by_extension' in detection_result:
        formats.append(detection_result['format_by_extension'])
    
    # Remove None/unknown and check consistency
    formats = [f for f in formats if f and f != 'unknown']
    if len(formats) > 1:
        # Check if all formats are consistent
        unique_formats = set(formats)
        if len(unique_formats) == 1:
            confidence += 0.2  # All methods agree
        else:
            confidence -= 0.1  # Methods disagree
    
    # Cap confidence between 0 and 1
    confidence = max(0.0, min(1.0, confidence))
    
    return round(confidence, 2)


def detect_encoding(filepath: str) -> Dict[str, str]:
    """
    Detect text file encoding.
    
    Args:
        filepath: Path to the text file
        
    Returns:
        Dictionary with encoding information
    """
    filepath = Path(filepath).resolve()
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    result = {
        'filepath': str(filepath),
        'methods_used': []
    }
    
    try:
        # Method 1: BOM detection
        bom_result = _detect_bom(filepath)
        if bom_result:
            result.update(bom_result)
            result['methods_used'].append('bom')
            return result  # BOM is definitive
        
        # Method 2: chardet library
        try:
            import chardet
            with open(filepath, 'rb') as f:
                raw_data = f.read(10000)  # Sample first 10KB
                detection = chardet.detect(raw_data)
                
                if detection['confidence'] > 0.7:
                    result.update({
                        'encoding': detection['encoding'],
                        'confidence': detection['confidence'],
                        'method': 'chardet'
                    })
                    result['methods_used'].append('chardet')
                    return result
        except ImportError:
            logger.debug("chardet library not available")
        
        # Method 3: Try common encodings
        common_encodings = ['utf-8', 'gbk', 'windows-1252', 'iso-8859-1']
        
        with open(filepath, 'rb') as f:
            content = f.read(4096)
            
            for encoding in common_encodings:
                try:
                    content.decode(encoding)
                    result.update({
                        'encoding': encoding,
                        'confidence': 0.5,
                        'method': 'trial'
                    })
                    result['methods_used'].append('trial')
                    return result
                except UnicodeDecodeError:
                    continue
        
        # Method 4: Fallback
        result.update({
            'encoding': 'unknown',
            'confidence': 0.0,
            'method': 'fallback'
        })
        result['methods_used'].append('fallback')
        
    except Exception as e:
        logger.error(f"Encoding detection failed: {e}")
        result.update({
            'encoding': 'error',
            'error': str(e),
            'confidence': 0.0
        })
    
    return result


def _detect_bom(filepath: Path) -> Optional[Dict[str, str]]:
    """Detect Byte Order Mark (BOM)."""
    bom_map = {
        b'\xef\xbb\xbf': 'utf-8-sig',
        b'\xff\xfe': 'utf-16-le',
        b'\xfe\xff': 'utf-16-be',
        b'\xff\xfe\x00\x00': 'utf-32-le',
        b'\x00\x00\xfe\xff': 'utf-32-be',
    }
    
    try:
        with open(filepath, 'rb') as f:
            header = f.read(4)
            
            for bom, encoding in bom_map.items():
                if header.startswith(bom):
                    return {
                        'encoding': encoding,
                        'bom': bom.hex(),
                        'confidence': 1.0,
                        'method': 'bom'
                    }
    except Exception as e:
        logger.debug(f"BOM detection error: {e}")
    
    return None


def main():
    """Command-line interface for format detection."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Detect file format and encoding'
    )
    parser.add_argument(
        'filepath',
        help='Path to the file'
    )
    parser.add_argument(
        '--encoding-only',
        action='store_true',
        help='Only detect encoding (for text files)'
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
        if args.encoding_only:
            result = detect_encoding(args.filepath)
            print("Encoding Detection Result:")
        else:
            result = detect_file_format(args.filepath)
            print("Format Detection Result:")
        
        for key, value in result.items():
            print(f"  {key}: {value}")
            
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    import sys
    main()