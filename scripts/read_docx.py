#!/usr/bin/env python3
"""
DOCX file reader using python-docx library.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

# Try to import python-docx
try:
    import docx
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False
    logger.warning("python-docx not available, DOCX reading disabled")


def read_docx(filepath: str, **kwargs) -> Dict[str, Any]:
    """
    Read a DOCX file and extract its content.
    
    Args:
        filepath: Path to the DOCX file
        **kwargs: Options including:
            - extract_tables: Whether to extract table content (default: True)
            - extract_images: Whether to extract image info (default: False)
            - include_comments: Whether to include comments (default: False)
            - include_metadata: Whether to include document metadata (default: True)
            - output_format: 'text', 'markdown', 'json', 'html'
            - pages: Page range (not fully supported in DOCX)
            
    Returns:
        Dictionary with content and metadata
    """
    if not HAS_DOCX:
        raise ImportError(
            "python-docx library not installed. "
            "Install with: pip install python-docx"
        )
    
    filepath = Path(filepath).resolve()
    
    # Validate file
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    if not filepath.is_file():
        raise ValueError(f"Path is not a file: {filepath}")
    
    # Check file extension
    if filepath.suffix.lower() not in ['.docx', '.doc']:
        logger.warning(f"File extension {filepath.suffix} may not be a DOCX file")
    
    # Get options
    extract_tables = kwargs.get('extract_tables', True)
    extract_images = kwargs.get('extract_images', False)
    include_comments = kwargs.get('include_comments', False)
    include_metadata = kwargs.get('include_metadata', True)
    output_format = kwargs.get('output_format', 'text')
    
    try:
        # Open the document
        doc = docx.Document(str(filepath))
        
        # Extract content
        content_parts = []
        metadata = {
            'filepath': str(filepath),
            'size': filepath.stat().st_size,
            'format': 'docx',
            'sections': len(doc.sections)
        }
        
        # Extract metadata if requested
        if include_metadata:
            doc_metadata = _extract_document_metadata(doc)
            metadata.update(doc_metadata)
        
        # Extract core content
        text_content = _extract_text_content(doc)
        content_parts.append(text_content)
        
        # Extract tables if requested
        if extract_tables:
            tables_content = _extract_tables(doc, output_format)
            if tables_content:
                content_parts.append(tables_content)
                metadata['table_count'] = len(doc.tables)
        
        # Extract images if requested
        if extract_images:
            images_info = _extract_images_info(doc)
            if images_info:
                metadata['image_count'] = len(images_info)
                metadata['images'] = images_info
        
        # Extract comments if requested
        if include_comments:
            comments_content = _extract_comments(doc)
            if comments_content:
                content_parts.append(comments_content)
                metadata['has_comments'] = True
        
        # Combine all content
        full_content = '\n\n'.join(filter(None, content_parts))
        
        # Format output
        formatted_content = _format_output(
            full_content, output_format, metadata
        )
        
        # Prepare result
        result = {
            'content': formatted_content,
            'raw_content': full_content,
            'metadata': metadata
        }
        
        # Add structured data if JSON output
        if output_format == 'json':
            result['structured'] = {
                'paragraphs': _extract_paragraphs_structured(doc),
                'tables': _extract_tables_structured(doc) if extract_tables else [],
                'sections': _extract_sections_info(doc)
            }
        
        return result
        
    except Exception as e:
        logger.error(f"Error reading DOCX file: {e}")
        raise


def _extract_document_metadata(doc) -> Dict[str, Any]:
    """Extract document metadata."""
    metadata = {}
    
    try:
        # Core properties
        core_props = doc.core_properties
        
        metadata['title'] = core_props.title
        metadata['author'] = core_props.author
        metadata['subject'] = core_props.subject
        metadata['keywords'] = core_props.keywords
        metadata['comments'] = core_props.comments
        metadata['category'] = core_props.category
        metadata['last_modified_by'] = core_props.last_modified_by
        
        # Dates
        if core_props.created:
            metadata['created'] = core_props.created.isoformat()
        if core_props.modified:
            metadata['modified'] = core_props.modified.isoformat()
        if core_props.last_printed:
            metadata['last_printed'] = core_props.last_printed.isoformat()
        
        # Revision and version
        metadata['revision'] = core_props.revision
        metadata['version'] = core_props.version
        
        # Document statistics
        metadata['paragraph_count'] = len(doc.paragraphs)
        metadata['table_count'] = len(doc.tables)
        
        # Count runs (formatting segments)
        run_count = sum(len(p.runs) for p in doc.paragraphs)
        metadata['run_count'] = run_count
        
    except Exception as e:
        logger.debug(f"Error extracting metadata: {e}")
        metadata['metadata_error'] = str(e)
    
    return metadata


def _extract_text_content(doc) -> str:
    """Extract text content from document."""
    paragraphs = []
    
    for para in doc.paragraphs:
        if para.text.strip():  # Skip empty paragraphs
            paragraphs.append(para.text)
    
    return '\n'.join(paragraphs)


def _extract_paragraphs_structured(doc) -> List[Dict[str, Any]]:
    """Extract paragraphs with structure information."""
    structured_paragraphs = []
    
    for i, para in enumerate(doc.paragraphs):
        para_info = {
            'index': i,
            'text': para.text,
            'style': para.style.name if para.style else None,
            'alignment': str(para.alignment) if para.alignment else None,
            'runs_count': len(para.runs)
        }
        
        # Extract run information
        runs = []
        for run in para.runs:
            run_info = {
                'text': run.text,
                'bold': run.bold,
                'italic': run.italic,
                'underline': run.underline,
                'font_name': run.font.name,
                'font_size': run.font.size.pt if run.font.size else None
            }
            runs.append(run_info)
        
        para_info['runs'] = runs
        structured_paragraphs.append(para_info)
    
    return structured_paragraphs


def _extract_tables(doc, output_format: str = 'text') -> Optional[str]:
    """Extract table content."""
    if not doc.tables:
        return None
    
    table_contents = []
    
    for table_idx, table in enumerate(doc.tables):
        table_data = []
        
        # Extract table data
        for row in table.rows:
            row_data = []
            for cell in row.cells:
                cell_text = cell.text.strip()
                row_data.append(cell_text)
            table_data.append(row_data)
        
        # Format table based on output format
        if output_format == 'markdown':
            table_formatted = _format_table_markdown(table_data, table_idx)
        elif output_format == 'html':
            table_formatted = _format_table_html(table_data, table_idx)
        else:  # text
            table_formatted = _format_table_text(table_data, table_idx)
        
        table_contents.append(table_formatted)
    
    separator = '\n\n' + '=' * 50 + '\n\n'
    return separator.join(table_contents)


def _extract_tables_structured(doc) -> List[List[List[str]]]:
    """Extract tables as structured data."""
    tables = []
    
    for table in doc.tables:
        table_data = []
        for row in table.rows:
            row_data = [cell.text.strip() for cell in row.cells]
            table_data.append(row_data)
        tables.append(table_data)
    
    return tables


def _format_table_text(table_data: List[List[str]], table_idx: int) -> str:
    """Format table as plain text."""
    if not table_data:
        return f"Table {table_idx + 1}: (empty)"
    
    # Calculate column widths
    col_widths = []
    for col_idx in range(len(table_data[0])):
        max_width = max(len(row[col_idx]) for row in table_data if col_idx < len(row))
        col_widths.append(max_width)
    
    # Create formatted table
    lines = [f"Table {table_idx + 1}:"]
    
    for row_idx, row in enumerate(table_data):
        row_parts = []
        for col_idx, cell in enumerate(row):
            if col_idx < len(col_widths):
                width = col_widths[col_idx]
                row_parts.append(cell.ljust(width))
        
        lines.append(' | '.join(row_parts))
        
        # Add header separator
        if row_idx == 0:
            separator = []
            for width in col_widths:
                separator.append('-' * width)
            lines.append('-+-'.join(separator))
    
    return '\n'.join(lines)


def _format_table_markdown(table_data: List[List[str]], table_idx: int) -> str:
    """Format table as markdown."""
    if not table_data:
        return f"### Table {table_idx + 1}\n\n(empty)"
    
    lines = [f"### Table {table_idx + 1}"]
    lines.append('')
    
    # Header row
    if table_data:
        lines.append('| ' + ' | '.join(table_data[0]) + ' |')
        
        # Separator row
        separator = '| ' + ' | '.join(['---'] * len(table_data[0])) + ' |'
        lines.append(separator)
        
        # Data rows
        for row in table_data[1:]:
            lines.append('| ' + ' | '.join(row) + ' |')
    
    lines.append('')
    return '\n'.join(lines)


def _format_table_html(table_data: List[List[str]], table_idx: int) -> str:
    """Format table as HTML."""
    if not table_data:
        return f'<h3>Table {table_idx + 1}</h3>\n<p>(empty)</p>'
    
    html = [f'<h3>Table {table_idx + 1}</h3>']
    html.append('<table border="1" cellpadding="5" cellspacing="0">')
    
    # Header row
    if table_data:
        html.append('<thead><tr>')
        for cell in table_data[0]:
            html.append(f'<th>{_escape_html(cell)}</th>')
        html.append('</tr></thead>')
        
        # Data rows
        html.append('<tbody>')
        for row in table_data[1:]:
            html.append('<tr>')
            for cell in row:
                html.append(f'<td>{_escape_html(cell)}</td>')
            html.append('</tr>')
        html.append('</tbody>')
    
    html.append('</table>')
    return '\n'.join(html)


def _extract_images_info(doc) -> List[Dict[str, Any]]:
    """Extract information about images in the document."""
    images = []
    
    # Note: python-docx has limited image extraction capabilities
    # This extracts basic information about inline shapes
    
    try:
        # Check each paragraph for inline shapes
        for para_idx, para in enumerate(doc.paragraphs):
            for run in para.runs:
                # Check for pictures in the run
                if run.element.xpath('.//pic:pic'):
                    image_info = {
                        'paragraph_index': para_idx,
                        'run_index': para.runs.index(run),
                        'text_context': para.text[:100] + '...' if para.text else '',
                        'type': 'inline_image'
                    }
                    images.append(image_info)
        
        # Also check for floating images (not common in simple DOCX)
        # python-docx doesn't provide direct access to image data
        
    except Exception as e:
        logger.debug(f"Error extracting image info: {e}")
    
    return images


def _extract_comments(doc) -> Optional[str]:
    """Extract comments from the document."""
    # Note: python-docx doesn't have built-in comment extraction
    # This would require parsing the XML directly
    return None


def _extract_sections_info(doc) -> List[Dict[str, Any]]:
    """Extract information about document sections."""
    sections_info = []
    
    for i, section in enumerate(doc.sections):
        section_info = {
            'index': i,
            'start_type': str(section.start_type),
            'orientation': str(section.orientation),
            'page_width': section.page_width.inches if section.page_width else None,
            'page_height': section.page_height.inches if section.page_height else None,
            'left_margin': section.left_margin.inches if section.left_margin else None,
            'right_margin': section.right_margin.inches if section.right_margin else None,
            'top_margin': section.top_margin.inches if section.top_margin else None,
            'bottom_margin': section.bottom_margin.inches if section.bottom_margin else None,
        }
        sections_info.append(section_info)
    
    return sections_info


def _format_output(content: str, output_format: str, metadata: Dict) -> str:
    """Format the output based on requested format."""
    if output_format == 'text':
        return content
    
    elif output_format == 'markdown':
        return _format_as_markdown(content, metadata)
    
    elif output_format == 'html':
        return _format_as_html(content, metadata)
    
    elif output_format == 'json':
        import json
        result = {
            'content': content,
            'metadata': metadata
        }
        return json.dumps(result, indent=2, default=str)
    
    else:
        return content


def _format_as_markdown(content: str, metadata: Dict) -> str:
    """Format as markdown with metadata."""
    lines = ['# Document Content']
    lines.append('')
    
    # Add metadata as frontmatter
    if metadata:
        lines.append('---')
        for key, value in metadata.items():
            if key not in ['content', 'raw_content'] and value:
                lines.append(f'{key}: {value}')
        lines.append('---')
        lines.append('')
    
    lines.append(content)
    return '\n'.join(lines)


def _format_as_html(content: str, metadata: Dict) -> str:
    """Format as HTML with metadata."""
    html = [
        '<!DOCTYPE html>',
        '<html>',
        '<head>',
        '<meta charset="UTF-8">',
        '<title>DOCX Document Content</title>',
        '<style>',
        'body { font-family: Arial, sans-serif; margin: 20px; }',
        'h1 { color: #333; }',
        '.metadata { background: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }',
        '.metadata table { width: 100%; border-collapse: collapse; }',
        '.metadata td { padding: 5px 10px; border-bottom: 1px solid #ddd; }',
        '.metadata td:first-child { font-weight: bold; width: 30%; }',
        'pre { background: #f9f9f9; padding: 15px; border-radius: 5px; overflow: auto; }',
        '</style>',
        '</head>',
        '<body>',
        '<h1>DOCX Document Content</h1>'
    ]
    
    # Add metadata table
    if metadata:
        html.append('<div class="metadata">')
        html.append('<h2>Document Metadata</h2>')
        html.append('<table>')
        
        for key, value in metadata.items():
            if key not in ['content', 'raw_content'] and value:
                html.append(f'<tr><td>{key}</td><td>{_escape_html(str(value))}</td></tr>')
        
        html.append('</table>')
        html.append('</div>')
    
    # Add content
    html.append('<h2>Content</h2>')
    html.append('<pre>')
    html.append(_escape_html(content))
    html.append('</pre>')
    
    html.append('</body>')
    html.append('</html>')
    
    return '\n'.join(html)


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (
        text.replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;')
    )


def main():
    """Command-line interface."""
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(
        description='Read DOCX files and extract content'
    )
    parser.add_argument(
        'filepath',
        help='Path to the DOCX file'
    )
    parser.add_argument(
        '--output-format',
        choices=['text', 'markdown', 'json', 'html'],
        default='text',
        help='Output format'
    )
    parser.add_argument(
        '--no-tables',
        action='store_true',
        help='Skip table extraction'
    )
    parser.add_argument(
        '--extract-images',
        action='store_true',
        help='Extract image information'
    )
    parser.add_argument(
        '--include-comments',
        action='store_true',
        help='Include comments in output'
    )
    parser.add_argument(
        '--no-metadata',
        action='store_true',
        help='Skip document metadata'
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
        result = read_docx(
            args.filepath,
            output_format=args.output_format,
            extract_tables=not args.no_tables,
            extract_images=args.extract_images,
            include_comments=args.include_comments,
            include_metadata=not args.no_metadata
        )
        
        print(result['content'])
        
        if args.verbose:
            print("\nMetadata:", file=sys.stderr)
            for key, value in result['metadata'].items():
                print(f"  {key}: {value}", file=sys.stderr)
                
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except ImportError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        print("Install python-docx with: pip install python-docx", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(3)


if __name__ == '__main__':
    main()