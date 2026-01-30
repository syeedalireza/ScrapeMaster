# Contributing to ScrapeMaster

Thank you for your interest in contributing to ScrapeMaster! This document provides guidelines and instructions for contributing.

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- Clear and descriptive title
- Steps to reproduce the behavior
- Expected vs. actual behavior
- Screenshots if applicable
- Environment details (OS, Docker version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. Include:

- Clear and descriptive title
- Detailed description of the proposed functionality
- Examples of how the enhancement would be used
- Why this enhancement would be useful

### Pull Requests

1. **Fork the repository** and create your branch from `develop`
2. **Make your changes** following our coding standards
3. **Add tests** for new functionality
4. **Ensure tests pass**: `pytest tests/`
5. **Update documentation** if needed
6. **Commit with clear messages** following our convention
7. **Push to your fork** and submit a pull request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/ScrapeMaster.git
cd ScrapeMaster

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/ScrapeMaster.git

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install dev dependencies
pip install pytest black flake8 mypy isort

# Run tests
pytest tests/
```

## Coding Standards

### Python

- Follow **PEP 8** style guide
- Use **type hints** for function parameters and return values
- Write **docstrings** for all public functions and classes
- Keep functions focused and under 50 lines when possible
- Use meaningful variable names

**Format code:**
```bash
black .
isort .
```

**Lint code:**
```bash
flake8 .
mypy .
```

### JavaScript/React

- Use **ES6+** syntax
- Follow **Airbnb React Style Guide**
- Use functional components with hooks
- Keep components small and focused
- Use PropTypes or TypeScript

### Git Commit Messages

Follow conventional commits format:

```
type(scope): subject

body

footer
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(scrapy): add support for custom middleware

Implemented custom retry middleware with exponential backoff
for better handling of rate-limited requests.

Closes #123
```

```
fix(api): resolve race condition in job cancellation

Added proper locking mechanism to prevent multiple
cancellation attempts on the same job.
```

## Testing

### Writing Tests

- Write tests for all new features
- Maintain >80% code coverage
- Use descriptive test names
- Group related tests in classes

**Test structure:**
```python
def test_function_name_expected_behavior():
    # Arrange
    test_data = {...}
    
    # Act
    result = function_under_test(test_data)
    
    # Assert
    assert result == expected_value
```

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/unit/test_proxy_manager.py

# Specific test
pytest tests/unit/test_proxy_manager.py::test_get_random_proxy
```

## Project Structure

```
ScrapeMaster/
├── api/               # FastAPI application
├── scrapers/          # Scraping engines
├── ml/               # ML components
├── pipeline/         # Data processing
├── frontend/         # React dashboard
├── tests/            # Test suites
├── docs/             # Documentation
└── config/           # Configuration files
```

## Branch Strategy

- `main`: Production-ready code
- `develop`: Integration branch for features
- `feature/*`: New features
- `fix/*`: Bug fixes
- `hotfix/*`: Urgent production fixes

**Workflow:**
```bash
# Create feature branch from develop
git checkout develop
git pull upstream develop
git checkout -b feature/my-feature

# Make changes and commit
git add .
git commit -m "feat(scope): description"

# Push to your fork
git push origin feature/my-feature

# Create pull request to upstream develop
```

## Documentation

- Update README.md for significant changes
- Add docstrings to all public APIs
- Update relevant docs/ files
- Include code examples where helpful

## Review Process

1. Automated checks must pass (tests, linting)
2. At least one maintainer approval required
3. All conversations must be resolved
4. Squash commits when merging

## Community

- **GitHub Discussions**: For questions and ideas
- **GitHub Issues**: For bugs and features
- **Pull Requests**: For code contributions

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation

Thank you for contributing to ScrapeMaster!
