# Best Practices Guide

Comprehensive guidelines for effective use of the file-reader skill.

## General Principles

### 1. Be Specific with Requests
**Instead of**: "Read this file"
**Use**: "Read document.pdf and extract text as markdown"
**Better**: "Read report.docx pages 1-3 and summarize key points"

### 2. Specify Output Format
Always specify desired output format when possible:
- "Output as plain text"
- "Format as markdown with headings"
- "Extract as JSON structure"
- "Create a table from the data"

### 3. Provide Context
Help the skill understand your needs:
- "I need to analyze this CSV file for sales data"
- "Extract contact information from this document"
- "Read this configuration file to understand the settings"

## Format-Specific Best Practices

### Text Files (.txt, .md)
**For plain text**:
- Specify encoding if known: "Read with GBK encoding"
- Request line numbering: "Show with line numbers"
- Ask for specific sections: "Read lines 100-200"

**For markdown**:
- Preserve structure: "Keep markdown formatting"
- Extract links: "List all URLs in the document"
- Get headings: "Extract table of contents"

### PDF Files
**For text-based PDFs**:
- Specify pages: "Read pages 5-10 only"
- Extract tables: "Get table data from page 3"
- Preserve layout: "Maintain original formatting"

**For scanned PDFs (OCR)**:
- Specify language: "Use Chinese OCR"
- Set confidence: "Only include text with >90% confidence"
- Handle images: "Extract text from figures"

### Word Documents (.docx)
**Content extraction**:
- By section: "Read introduction section"
- Style-based: "Extract all headings"
- With formatting: "Preserve bold/italic formatting"

**Advanced features**:
- Comments: "Extract reviewer comments"
- Track changes: "Show revision history"
- Metadata: "Get document properties"

### Excel/CSV Files
**Data extraction**:
- By sheet: "Read 'Sales' worksheet"
- Range-based: "Get cells A1:D50"
- Filtered: "Only rows where Status='Active'"

**Output formatting**:
- As table: "Format as markdown table"
- As JSON: "Convert to JSON array"
- Summary: "Provide statistics on numeric columns"

### Images (OCR)
**Optimal conditions**:
- Clear text: Use high-contrast images
- Language hint: "Text is in Japanese"
- Layout preservation: "Maintain column structure"

**Post-processing**:
- Spell check: "Correct OCR errors"
- Format cleanup: "Remove extra spaces"
- Validation: "Check extracted dates/numbers"

## Performance Optimization

### Large Files
**For files > 100MB**:
- Read in chunks: "Process 10MB at a time"
- Sample first: "Read first/last 1000 lines"
- Summary only: "Provide overview, not full content"

**Memory management**:
- Stream processing for text files
- Page-by-page for PDFs
- Chunked reading for binary files

### Batch Processing
**Multiple files**:
- Consistent output: "Same format for all files"
- Summary report: "Create combined summary"
- Error handling: "Skip files with errors, list them"

**Directory processing**:
- Filter by type: "Read all .txt files"
- Recursive: "Include subdirectories"
- Sorted: "Process by modification date"

## Error Prevention

### Before Reading
1. **Verify file existence**: Check if file exists and is accessible
2. **Check file size**: Ensure within reasonable limits
3. **Confirm format**: Verify file extension matches content
4. **Backup important files**: Especially when testing new formats

### During Reading
1. **Monitor progress**: For large files, show progress indicators
2. **Validate early**: Check file headers and structure immediately
3. **Handle interrupts**: Allow cancellation during long operations

### Common Pitfalls to Avoid

#### 1. Assuming File Format
**Problem**: Trusting file extension without verification
**Solution**: Always validate with magic bytes or content analysis
**Example**: A .txt file might actually be a PDF with wrong extension

#### 2. Ignoring Encoding
**Problem**: Assuming UTF-8 for all text files
**Solution**: Detect encoding or allow manual specification
**Example**: Chinese GBK files interpreted as UTF-8 produce garbled text

#### 3. Memory Overload
**Problem**: Loading entire large file into memory
**Solution**: Use streaming or chunked reading
**Example**: 2GB text file crashes with out-of-memory error

#### 4. Missing Dependencies
**Problem**: Assuming all libraries are installed
**Solution**: Check dependencies before processing
**Example**: PDF reading fails because PyPDF2 not installed

## Output Formatting Guidelines

### Plain Text Output
**Use when**:
- Simple text extraction needed
- Further processing by other tools
- Minimal formatting required

**Best practices**:
- Preserve line endings
- Normalize whitespace
- Include encoding information

### Markdown Output
**Use when**:
- Document structure important
- Publishing to web or docs
- Need headings, lists, links

**Best practices**:
- Use proper heading hierarchy
- Format lists correctly
- Preserve code blocks
- Convert tables appropriately

### JSON Output
**Use when**:
- Structured data extraction
- Programmatic consumption
- Need metadata with content

**Best practices**:
- Include schema information
- Add extraction metadata
- Handle nested structures
- Pretty-print for readability

### HTML Output
**Use when**:
- Web display needed
- Rich formatting required
- Embedding in web pages

**Best practices**:
- Use semantic HTML
- Include CSS for basic styling
- Ensure accessibility
- Validate HTML output

## Advanced Techniques

### Pattern Extraction
Extract specific information using patterns:
- Email addresses: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`
- Phone numbers: Various international formats
- Dates: Multiple date format recognition
- URLs: Web and file URLs

### Content Analysis
Beyond simple extraction:
- Sentiment analysis of text
- Keyword extraction and frequency
- Document similarity comparison
- Language detection

### Integration with Other Skills
Combine with other skills:
1. **With summarization**: "Read and summarize"
2. **With translation**: "Read and translate to English"
3. **With analysis**: "Read and analyze trends"
4. **With formatting**: "Read and reformat as report"

## Security Considerations

### File Safety
1. **Validate file sources**: Don't read untrusted files automatically
2. **Check file signatures**: Verify file type matches content
3. **Limit system access**: Restrict to specific directories when possible
4. **Handle malicious content**: Be aware of zip bombs, decompression bombs

### Data Privacy
1. **Redact sensitive information**: When sharing outputs
2. **Anonymize data**: Remove personally identifiable information
3. **Secure storage**: Encrypt outputs containing sensitive data
4. **Access control**: Limit who can read certain files

### Compliance
1. **GDPR**: Handle personal data appropriately
2. **HIPAA**: Protect health information
3. **PCI DSS**: Secure payment information
4. **Industry regulations**: Follow relevant guidelines

## Testing and Validation

### Test Files
Maintain a set of test files:
- Various formats and sizes
- Different encodings
- Edge cases (empty files, corrupted files)
- Performance test files

### Validation Methods
1. **Round-trip testing**: Read → Process → Verify
2. **Comparison testing**: Compare with known good tools
3. **Performance testing**: Measure speed and memory usage
4. **Error testing**: Verify error handling works correctly

### Quality Metrics
Track and improve:
- **Accuracy**: Content extraction correctness
- **Completeness**: Percentage of content extracted
- **Performance**: Time and resource usage
- **Reliability**: Success rate across file types

## Troubleshooting Guide

### Common Issues and Solutions

#### Issue: Garbled Text
**Symptoms**: Strange characters instead of expected text
**Causes**: Wrong encoding detection
**Solutions**:
1. Specify encoding manually
2. Try common encodings (UTF-8, GBK, Windows-1252)
3. Use hex view to analyze actual bytes

#### Issue: Missing Content
**Symptoms**: Parts of document not extracted
**Causes**: Format-specific extraction limitations
**Solutions**:
1. Try alternative extraction method
2. Use format-specific options
3. Combine multiple extraction approaches

#### Issue: Slow Performance
**Symptoms**: Long processing times
**Causes**: Large files or complex processing
**Solutions**:
1. Process in chunks
2. Disable unnecessary features
3. Use faster algorithms or libraries

#### Issue: Memory Errors
**Symptoms**: Out of memory or crashes
**Causes**: Files too large for available memory
**Solutions**:
1. Use streaming processing
2. Increase memory limits
3. Process on system with more RAM

### Diagnostic Steps
When encountering issues:

1. **Isolate the problem**: Test with simpler files
2. **Check dependencies**: Verify all required libraries installed
3. **Review logs**: Look for error messages or warnings
4. **Test alternatives**: Try different tools or methods
5. **Seek help**: Consult documentation or community

## Maintenance and Updates

### Regular Updates
1. **Library updates**: Keep dependencies current
2. **Format support**: Add new formats as needed
3. **Bug fixes**: Address reported issues
4. **Performance improvements**: Optimize based on usage

### Version Management
- Track skill version
- Maintain changelog
- Support backward compatibility
- Provide migration guides

### User Feedback
- Collect usage statistics
- Gather user suggestions
- Monitor error reports
- Conduct user testing

## Training and Documentation

### User Training
1. **Basic usage**: How to read common file types
2. **Advanced features**: OCR, batch processing, etc.
3. **Troubleshooting**: Common problems and solutions
4. **Best practices**: Optimal usage patterns

### Documentation
- Keep documentation up to date
- Include examples for all features
- Provide troubleshooting guides
- Maintain API reference if applicable

### Community Support
- Answer user questions
- Share tips and tricks
- Contribute improvements
- Report bugs and issues

## Future Enhancements

### Planned Features
1. **More formats**: Additional file type support
2. **Better OCR**: Improved accuracy and speed
3. **Cloud integration**: Read from cloud storage
4. **Advanced analysis**: Content insights and analytics

### Technology Updates
1. **New libraries**: Adopt better extraction tools
2. **Performance**: Faster processing algorithms
3. **Accuracy**: Improved content extraction
4. **Usability**: Better user experience

### Integration Opportunities
1. **Workflow automation**: Combine with other automation tools
2. **Data pipelines**: Integrate with data processing systems
3. **Content management**: Connect with CMS platforms
4. **Collaboration tools**: Work with team collaboration software