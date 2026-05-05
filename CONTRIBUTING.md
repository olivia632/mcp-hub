# Contributing to MCPHub

Thank you for interest in contributing to MCPHub! This document provides guidelines and instructions.

## Code of Conduct

Be respectful and inclusive. We're building something great together.

## Getting Started

### 1. Fork the Repository
Click "Fork" on GitHub to create your own copy.

### 2. Clone Your Fork
```bash
git clone https://github.com/YOUR_USERNAME/mcp-hub.git
cd mcp-hub
```

### 3. Add Upstream Remote
```bash
git remote add upstream https://github.com/ORIGINAL_OWNER/mcp-hub.git
```

### 4. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

## Development Workflow

### 1. Create Feature Branch
```bash
git checkout -b feature/your-feature-name
```

Use descriptive names:
- `feature/add-slack-integration`
- `fix/rate-limit-token-bucket`
- `docs/oauth2-guide`

### 2. Make Changes
- Write code following existing style
- Add tests for new functionality
- Update docstrings and comments

### 3. Run Tests
```bash
# Run all tests
pytest

# Run specific test
pytest tests/unit/test_github.py

# With coverage
pytest --cov=mcp_hub --cov-report=html
```

### 4. Format and Lint
```bash
# Format code
black mcp_hub tests

# Lint
ruff check mcp_hub tests

# Type check
mypy mcp_hub
```

### 5. Commit Changes
```bash
git add .
git commit -m "Feature: Add Slack integration"
```

Commit message format:
- `Feature: Description of feature`
- `Fix: Description of fix`
- `Docs: Description of documentation`
- `Test: Description of test`
- `Refactor: Description of refactor`

### 6. Push to Fork
```bash
git push origin feature/your-feature-name
```

### 7. Create Pull Request
- Go to GitHub and click "New Pull Request"
- Write clear description of changes
- Reference related issues if any
- Wait for review

## Creating New Integrations

### Template for New Integration

```python
# mcp_hub/integrations/newservice.py

from typing import Any, Dict, List
from mcp_hub.core.base import BaseIntegration
from mcp_hub.core.oauth2 import OAuth2Handler

class NewServiceIntegration(BaseIntegration):
    """Integration with NewService API."""
    
    def __init__(self, oauth2_handler: OAuth2Handler, **kwargs):
        super().__init__(name="newservice", oauth2_handler=oauth2_handler, **kwargs)
        self.api_base_url = "https://api.newservice.com"
    
    async def authenticate(self, code: str) -> bool:
        """Authenticate using authorization code."""
        try:
            await self.oauth2_handler.exchange_code_for_token(code)
            return True
        except Exception:
            return False
    
    async def get_tools(self) -> List[Dict[str, Any]]:
        """Return available tools."""
        return [
            {
                "name": "example_tool",
                "description": "Does something useful",
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                },
            },
        ]
    
    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a tool."""
        if tool_name == "example_tool":
            return await self.example_tool(**kwargs)
        raise ValueError(f"Unknown tool: {tool_name}")
    
    async def example_tool(self) -> Dict[str, Any]:
        """Example tool implementation."""
        return await self._call_api("GET", f"{self.api_base_url}/example")
```

### Update MCPHubServer
```python
# In mcp_hub/core/server.py

from mcp_hub.integrations.newservice import NewServiceIntegration

# In _initialize_integrations():
newservice_oauth = OAuth2Handler(self.settings.get_newservice_oauth_config())
self.newservice = NewServiceIntegration(...)

# In get_tools():
if self.newservice and await self.newservice.is_authenticated():
    newservice_tools = await self.newservice.get_tools()
    tools.extend([{**tool, "integration": "newservice"} for tool in newservice_tools])
```

## Testing Guidelines

### Write Tests For:
- ✅ New features
- ✅ Bug fixes
- ✅ Edge cases
- ✅ Error conditions

### Test File Structure
```python
import pytest
from unittest.mock import AsyncMock

@pytest.mark.unit
class TestNewFeature:
    """Tests for new feature."""
    
    def test_property(self):
        """Test specific property."""
        assert something == expected
    
    @pytest.mark.asyncio
    async def test_async_method(self):
        """Test async method."""
        result = await function()
        assert result is not None
```

### Common Fixtures
- `mock_settings` - Mock configuration
- `mock_github_oauth_handler` - Authenticated GitHub handler
- `mock_gmail_oauth_handler` - Authenticated Gmail handler
- `mock_notion_oauth_handler` - Authenticated Notion handler
- `mock_rate_limiter` - Rate limiter instance
- `mock_retry_handler` - Retry handler instance
- `mock_token` - OAuth2 token

## Documentation

### Code Documentation
```python
def example_function(param1: str, param2: int) -> dict:
    """Brief description of function.
    
    Longer description explaining behavior, edge cases,
    and important details.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When something is invalid
    
    Example:
        >>> result = example_function("test", 42)
        >>> result['status']
        'success'
    """
    pass
```

### Comments
- Use comments for "why", not "what"
- Keep comments up-to-date
- Remove commented-out code

## Pull Request Guidelines

### Before Submitting PR:
- [ ] Tests added and passing
- [ ] Code formatted with Black
- [ ] Linting passes with Ruff
- [ ] Documentation updated
- [ ] No breaking changes
- [ ] Commit messages are clear

### PR Description Should Include:
- What problem does this solve?
- How does it solve it?
- Any breaking changes?
- How to test the changes?
- Related issues/discussions

## Issue Guidelines

### When Creating an Issue:
- Use clear, descriptive title
- Provide reproduction steps (bugs)
- Include expected vs actual behavior
- Attach error messages/logs
- Mention your environment (Python version, OS, etc.)

### Labels
- `bug` - Something isn't working
- `feature` - New feature request
- `documentation` - Documentation update
- `good first issue` - Good for newcomers
- `help wanted` - Need community help

## Code Style

### Python Style Guide
- Follow PEP 8
- Use type hints
- Max line length: 100 characters
- Use async/await instead of callbacks

### Naming Conventions
- Classes: `PascalCase` (e.g., `GitHubIntegration`)
- Functions: `snake_case` (e.g., `get_user()`)
- Constants: `UPPER_CASE` (e.g., `MAX_RETRIES`)
- Private: prefix with `_` (e.g., `_internal_method()`)

### Comments and Docstrings
- Docstrings for all public functions/classes
- Comments explain "why", not "what"
- Use triple quotes for docstrings

## Release Process

Maintainers follow this process for releases:

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md`
3. Create git tag: `git tag v0.2.0`
4. Build package: `python -m build`
5. Upload to PyPI: `python -m twine upload dist/*`
6. Create GitHub release with changelog
7. Tweet about release

## Getting Help

- **Questions**: Open GitHub Discussion
- **Bugs**: Open GitHub Issue
- **Ideas**: Start Discussion or Issue
- **Security**: Email security@mcp-hub.dev

## Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- GitHub contributors page

## License

By contributing, you agree your code is licensed under MIT License.

---

Thank you for making MCPHub better! 🎉
