#!/usr/bin/env python3
"""
Main file reader script - Universal file reader supporting all common formats.
"""

import os
import sys
import argparse
import mimetypes
from pathlib import Path
from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import format-specific readers (will be implemented separately)
try:
    from .read_docx import read_docx
    from .read_pdf import read_pdf
    from .read_text import read_text
    from .read_excel import read_excel
    from .read_image import read_image
    from .read_archive import read_archive
    from .detect_format import detect_file_format, detect_encoding
except ImportError:
    # Define placeholder functions if modules not available
    def read_docx(filepath, **kwargs):
        raise NotImplementedError("DOCX reader not available")
    
    def read_pdf(filepath, **kwargs):
        raise NotImplementedError("PDF reader not available")
    
    def read_text(filepath, **kwargs):
        raise NotImplementedError("Text reader not available")
    
    def read_excel(filepath, **kwargs):
        raise NotImplementedError("Excel reader not available")
    
    def read_image(filepath, **kwargs):
        raise NotImplementedError("Image reader not available")
    
    def read_archive(filepath, **kwargs):
        raise NotImplementedError("Archive reader not available")
    
    def detect_file_format(filepath):
        return "unknown"
    
    def detect_encoding(filepath):
        return "utf-8"


class FileReader:
    """Universal file reader supporting multiple formats."""
    
    # Format to reader function mapping
    READER_MAP = {
        # Document formats
        'docx': read_docx,
        'pdf': read_pdf,
        'md': read_text,
        'txt': read_text,
        'html': read_text,
        'htm': read_text,
        
        # Data formats
        'xlsx': read_excel,
        'xls': read_excel,
        'csv': read_excel,
        'json': read_text,
        'yaml': read_text,
        'yml': read_text,
        'xml': read_text,
        
        # Presentation
        'pptx': read_docx,  # Placeholder - needs separate implementation
        'ppt': read_docx,   # Placeholder
        
        # Images
        'jpg': read_image,
        'jpeg': read_image,
        'png': read_image,
        'bmp': read_image,
        'gif': read_image,
        'tiff': read_image,
        'tif': read_image,
        
        # Archives
        'zip': read_archive,
        'tar': read_archive,
        'gz': read_archive,
        'bz2': read_archive,
        '7z': read_archive,
        
        # Code files (treated as text)
        'py': read_text,
        'js': read_text,
        'java': read_text,
        'cpp': read_text,
        'c': read_text,
        'h': read_text,
        'php': read_text,
        'rb': read_text,
        'go': read_text,
        'rs': read_text,
        'ts': read_text,
        
        # Config files
        'ini': read_text,
        'cfg': read_text,
        'conf': read_text,
        'properties': read_text,
        'toml': read_text,
    }
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        if verbose:
            logger.setLevel(logging.DEBUG)
    
    def read_file(self, filepath: str, **kwargs) -> Dict[str, Any]:
        """
        Read a file and return its content.
        
        Args:
            filepath: Path to the file
            **kwargs: Format-specific options
            
        Returns:
            Dictionary with content and metadata
            
        Raises:
            FileNotFoundError: If file doesn't exist
            PermissionError: If cannot read file
            ValueError: If format not supported or file corrupted
        """
        filepath = Path(filepath).resolve()
        
        # Basic file validation
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        if not filepath.is_file():
            raise ValueError(f"Path is not a file: {filepath}")
        
        # Check file size
        file_size = filepath.stat().st_size
        if file_size == 0:
            logger.warning(f"File is empty: {filepath}")
            return {
                'content': '',
                'metadata': {
                    'filepath': str(filepath),
                    'size': 0,
                    'format': 'empty',
                    'encoding': 'utf-8'
                }
            }
        
        # Detect file format
        format_info = detect_file_format(str(filepath))
        file_format = format_info.get('format', 'unknown')
        mime_type = format_info.get('mime_type', 'application/octet-stream')
        
        logger.debug(f"Detected format: {file_format}, MIME: {mime_type}")
        
        # Get appropriate reader
        reader = self._get_reader(file_format, str(filepath))
        
        # Prepare reader options
        reader_kwargs = self._prepare_reader_kwargs(kwargs, file_format)
        
        try:
            # Read the file
            result = reader(str(filepath), **reader_kwargs)
            
            # Add metadata
            if 'metadata' not in result:
                result['metadata'] = {}
            
            result['metadata'].update({
                'filepath': str(filepath),
                'size': file_size,
                'format': file_format,
                'mime_type': mime_type,
                'reader_used': reader.__name__ if hasattr(reader, '__name__') else str(reader)
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Error reading file {filepath}: {str(e)}")
            raise
    
    def _get_reader(self, file_format: str, filepath: str):
        """Get the appropriate reader function for the file format."""
        # Try exact match first
        if file_format in self.READER_MAP:
            return self.READER_MAP[file_format]
        
        # Try case-insensitive match
        file_format_lower = file_format.lower()
        if file_format_lower in self.READER_MAP:
            return self.READER_MAP[file_format_lower]
        
        # Try to extract from file extension
        ext = Path(filepath).suffix.lower().lstrip('.')
        if ext in self.READER_MAP:
            logger.warning(f"Using extension-based reader for .{ext} files")
            return self.READER_MAP[ext]
        
        # Fallback to text reader for unknown text files
        try:
            # Check if it might be a text file
            with open(filepath, 'rb') as f:
                sample = f.read(1024)
                # Simple heuristic: if mostly ASCII/UTF-8, treat as text
                try:
                    sample.decode('utf-8')
                    logger.warning(f"Treating unknown format as text: {file_format}")
                    return read_text
                except UnicodeDecodeError:
                    pass
        except:
            pass
        
        raise ValueError(f"Unsupported file format: {file_format}")
    
    def _prepare_reader_kwargs(self, kwargs: Dict, file_format: str) -> Dict:
        """Prepare reader-specific keyword arguments."""
        reader_kwargs = kwargs.copy()
        
        # Common options for all readers
        if 'output_format' not in reader_kwargs:
            reader_kwargs['output_format'] = 'text'
        
        # Format-specific default options
        if file_format in ['pdf', 'image']:
            reader_kwargs.setdefault('ocr', True)
            reader_kwargs.setdefault('ocr_language', 'eng')
        
        if file_format in ['xlsx', 'xls', 'csv']:
            reader_kwargs.setdefault('sheet_name', None)
            reader_kwargs.setdefault('header', 0)
        
        if file_format in ['docx', 'pptx']:
            reader_kwargs.setdefault('extract_tables', True)
            reader_kwargs.setdefault('extract_images', False)
        
        return reader_kwargs
    
    def format_output(self, result: Dict[str, Any], output_format: str = None) -> str:
        """Format the reading result for output."""
        if output_format is None:
            output_format = result.get('output_format', 'text')
        
        content = result.get('content', '')
        metadata = result.get('metadata', {})
        
        if output_format == 'text':
            return str(content)
        
        elif output_format == 'markdown':
            output = []
            
            # Add metadata as frontmatter
            if metadata:
                output.append('---')
                for key, value in metadata.items():
                    if key not in ['content', 'raw_content']:
                        output.append(f'{key}: {value}')
                output.append('---\n')
            
            # Add content
            output.append(str(content))
            return '\n'.join(output)
        
        elif output_format == 'json':
            import json
            return json.dumps(result, indent=2, default=str)
        
        elif output_format == 'html':
            html = ['<!DOCTYPE html>', '<html>', '<head>']
            html.append('<meta charset="UTF-8">')
            html.append('<title>File Content</title>')
            html.append('<style>body { font-family: Arial, sans-serif; margin: 20px; }</style>')
            html.append('</head>')
            html.append('<body>')
            
            # Add metadata
            if metadata:
                html.append('<h2>File Metadata</h2>')
                html.append('<table border="1" cellpadding="5">')
                for key, value in metadata.items():
                    if key not in ['content', 'raw_content']:
                        html.append(f'<tr><td><strong>{key}</strong></td><td>{value}</td></tr>')
                html.append('</table>')
                html.append('<hr>')
            
            # Add content
            html.append('<h2>Content</h2>')
            html.append(f'<pre>{content}</pre>')
            
            html.append('</body>')
            html.append('</html>')
            return '\n'.join(html)
        
        else:
            logger.warning(f"Unknown output format: {output_format}, using text")
            return str(content)


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description='Universal file reader supporting multiple formats'
    )
    parser.add_argument(
        'filepath',
        help='Path to the file to read'
    )
    parser.add_argument(
        '--output-format',
        choices=['text', 'markdown', 'json', 'html'],
        default='text',
        help='Output format (default: text)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--list-formats',
        action='store_true',
        help='List all supported formats'
    )
    
    # Format-specific options
    parser.add_argument(
        '--pages',
        help='PDF/DOCX: Page range (e.g., "1-3,5")'
    )
    parser.add_argument(
        '--sheet',
        help='Excel: Sheet name or index'
    )
    parser.add_argument(
        '--encoding',
        help='Text files: Specify encoding'
    )
    parser.add_argument(
        '--ocr-language',
        default='eng',
        help='Image/PDF OCR: Language code (default: eng)'
    )
    parser.add_argument(
        '--no-ocr',
        action='store_true',
        help='Disable OCR for images/PDFs'
    )
    
    args = parser.parse_args()
    
    # List formats if requested
    if args.list_formats:
        reader = FileReader()
        print("Supported formats:")
        for fmt in sorted(reader.READER_MAP.keys()):
            print(f"  .{fmt}")
        return
    
    # Read the file
    reader = FileReader(verbose=args.verbose)
    
    try:
        # Prepare reader options
        reader_kwargs = {}
        if args.pages:
            reader_kwargs['pages'] = args.pages
        if args.sheet:
            reader_kwargs['sheet_name'] = args.sheet
        if args.encoding:
            reader_kwargs['encoding'] = args.encoding
        if args.no_ocr:
            reader_kwargs['ocr'] = False
        if args.ocr_language:
            reader_kwargs['ocr_language'] = args.ocr_language
        
        # Read file
        result = reader.read_file(args.filepath, **reader_kwargs)
        
        # Format output
        output = reader.format_output(result, args.output_format)
        print(output)
        
        # Exit with success
        sys.exit(0)
        
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"ERROR: Permission denied - {e}", file=sys.stderr)
        sys.exit(2)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(3)
    except Exception as e:
        print(f"ERROR: Unexpected error - {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(99)


if __name__ == '__main__':
    main()