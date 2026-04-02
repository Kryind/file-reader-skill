# Contributing to File Reader Skill

Thank you for considering contributing to the File Reader Skill! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and considerate of others when contributing to this project.

## How Can I Contribute?

### Reporting Bugs
- Check if the bug has already been reported in Issues
- Use the bug report template
- Include steps to reproduce, expected behavior, and actual behavior
- Include file samples if possible (sanitized of sensitive data)

### Suggesting Enhancements
- Check if the enhancement has already been suggested
- Use the feature request template
- Explain why this enhancement would be useful
- Provide examples of how it would be used

### Adding New Format Support
1. Check if the format is already supported
2. Create a new reader script in `scripts/`
3. Update `main_reader.py` READER_MAP
4. Add format documentation to `references/formats.md`
5. Add test files to `assets/test_files/`
6. Update `README.md` with new format information

### Improving Documentation
- Fix typos or unclear explanations
- Add examples for complex features
- Translate documentation to other languages
- Improve code comments

## Development Setup

### Prerequisites
- Python 3.7+
- pip
- Git

### Setup Steps
1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/file-reader-skill.git
   cd file-reader-skill
   ```
3. Install dependencies:
   ```bash
   python scripts/install_dependencies.py
   ```
4. Create a branch for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Coding Standards

### Python Code
- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings to all functions and classes
- Keep functions focused and small (< 50 lines)
- Use meaningful variable names

### Documentation
- Use Markdown for documentation
- Include examples for all features
- Keep documentation up to date with code changes
- Use clear, concise language

### Testing
- Write tests for new features
- Ensure existing tests pass
- Test edge cases and error conditions
- Include sample files for format tests

## Pull Request Process

1. Update the README.md with details of changes if needed
2. Update SKILL.md if the skill behavior changes
3. Add or update tests as needed
4. Ensure all tests pass
5. Create a pull request with a clear title and description
6. Reference any related issues
7. Wait for review and address any feedback

## Commit Messages

Use conventional commit messages:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `style:` for formatting changes
- `refactor:` for code refactoring
- `test:` for test changes
- `chore:` for maintenance tasks

Example:
```
feat: add support for ODT file format
fix: handle encoding detection for empty files
docs: update installation instructions
```

## Adding New Dependencies

If your contribution requires new dependencies:
1. Add to `requirements.txt`
2. Update `scripts/install_dependencies.py`
3. Document why the dependency is needed
4. Consider if it's essential or optional

## Testing Your Changes

Run the existing tests:
```bash
# Run basic tests
python -m pytest tests/ -v

# Test specific format
python scripts/main_reader.py assets/sample.txt
python scripts/read_text.py assets/sample.txt --encoding utf-8
```

## Release Process

Releases are managed by maintainers. When a release is ready:
1. Update version in relevant files
2. Update CHANGELOG.md
3. Create a release tag
4. Build and test the release
5. Publish release notes

## Questions?

If you have questions about contributing:
- Check existing documentation
- Open an issue for discussion
- Contact maintainers

Thank you for contributing to make file reading better for everyone!