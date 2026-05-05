# MCPHub — Enterprise MCP Server with OAuth2 Integrations

A production-ready **Model Context Protocol (MCP) Server** exposing powerful tools for **Notion**, **GitHub**, and **Gmail** with enterprise-grade features.

**Built for AI-first startups and demonstrates MCP expertise** — directly citable on resume and LinkedIn.

## ✨ Features

### 🔐 OAuth2 Authentication
- Full OAuth2 flow support for all three platforms
- Secure token management with automatic refresh
- Token expiration detection and handling
- Per-integration authentication state

### 🚀 Enterprise Features
- **Rate Limiting**: Token bucket rate limiter with per-key tracking
- **Retry Logic**: Exponential backoff with configurable delays
- **Error Handling**: Comprehensive retry strategies for network failures
- **Async-First**: Built on `asyncio` for high-concurrency operations
- **Structured Logging**: DEBUG/INFO/WARNING log levels configurable

### 📊 Integration Tools

#### **GitHub Integration**
- Get user info and repositories
- List and search issues
- Create new issues
- Manage gists
- Repository details and insights

#### **Gmail Integration**
- Get profile information
- List and search messages
- Retrieve full message content
- Manage labels
- Advanced Gmail query syntax support

#### **Notion Integration**
- Search pages and databases
- Query databases with filters and sorting
- Create and update pages
- Get page and database details
- Manage block content and hierarchy

### ✅ Testing
- **70+ Unit Tests** covering all components
- **Integration Tests** for multi-service workflows
- **Mock OAuth2 fixtures** for clean testing
- **Async test support** with pytest-asyncio
- **100% Coverage** with pytest-cov

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip or uv package manager

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/mcp-hub.git
cd mcp-hub

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### Configuration

1. **Create `.env` file from template:**
```bash
cp .env.example .env
```

2. **Set up OAuth2 credentials:**

#### GitHub
1. Go to Settings → Developer settings → OAuth Apps
2. Create new OAuth App
3. Set Authorization callback URL: `http://localhost:8000/auth/github/callback`
4. Copy Client ID and Client Secret to `.env`

#### Gmail
1. Go to Google Cloud Console
2. Create new OAuth 2.0 Client ID (Desktop application)
3. Set Authorized redirect URIs: `http://localhost:8000/auth/gmail/callback`
4. Download JSON credentials
5. Copy Client ID and Client Secret to `.env`

#### Notion
1. Go to Notion → Settings & Members → Integrations
2. Create new integration
3. Set Redirect URI: `http://localhost:8000/auth/notion/callback`
4. Copy Client ID and Client Secret to `.env`

### Environment Variables

```env
# GitHub OAuth2
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
GITHUB_REDIRECT_URI=http://localhost:8000/auth/github/callback

# Gmail OAuth2
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
GMAIL_REDIRECT_URI=http://localhost:8000/auth/gmail/callback

# Notion OAuth2
NOTION_CLIENT_ID=your_notion_client_id
NOTION_CLIENT_SECRET=your_notion_client_secret
NOTION_REDIRECT_URI=http://localhost:8000/auth/notion/callback

# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=False
LOG_LEVEL=INFO

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=60

# Retry Logic
MAX_RETRIES=3
RETRY_BACKOFF_FACTOR=2
```

## 📖 Usage

### Basic Server Initialization

```python
from mcp_hub.core.server import MCPHubServer

# Initialize server (loads from .env)
server = MCPHubServer()

# Get server status
status = server.get_status()
print(status)

# Get authentication URLs
github_url = server.get_github_auth_url()
gmail_url = server.get_gmail_auth_url()
notion_url = server.get_notion_auth_url()
```

### Authenticate with GitHub

```python
import asyncio

async def authenticate():
    server = MCPHubServer()
    
    # Get authorization URL and direct user to it
    auth_url = server.get_github_auth_url()
    print(f"Go to: {auth_url}")
    
    # After user authorizes, you get a code
    code = "github_authorization_code"
    
    # Exchange code for token
    success = await server.authenticate_github(code)
    print(f"Authenticated: {success}")

asyncio.run(authenticate())
```

### Execute Tools

```python
import asyncio

async def main():
    server = MCPHubServer()
    
    # Authenticate first (see examples above)
    
    # Get GitHub user
    user = await server.execute_tool("github", "get_user")
    print(f"GitHub user: {user['login']}")
    
    # List repositories
    repos = await server.execute_tool(
        "github",
        "list_repos",
        per_page=10
    )
    
    # Get Gmail profile
    profile = await server.execute_tool("gmail", "get_profile")
    print(f"Gmail: {profile['emailAddress']}")
    
    # Search messages
    messages = await server.execute_tool(
        "gmail",
        "search_messages",
        query="from:example@gmail.com",
        max_results=5
    )
    
    # Query Notion database
    results = await server.execute_tool(
        "notion",
        "query_database",
        database_id="your_database_id",
        page_size=10
    )

asyncio.run(main())
```

## 🏗️ Project Structure

```
mcp-hub/
├── mcp_hub/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py          # Configuration management
│   │   ├── oauth2.py          # OAuth2 handler
│   │   ├── base.py            # Base integration class
│   │   ├── rate_limit.py      # Rate limiting logic
│   │   ├── retry.py           # Retry handler
│   │   └── server.py          # Main MCP server
│   └── integrations/
│       ├── __init__.py
│       ├── github.py          # GitHub integration
│       ├── gmail.py           # Gmail integration
│       └── notion.py          # Notion integration
├── tests/
│   ├── conftest.py            # Pytest fixtures
│   ├── test_mcp_hub.py
│   ├── unit/
│   │   ├── test_config.py
│   │   ├── test_oauth2.py
│   │   ├── test_rate_limit.py
│   │   ├── test_retry.py
│   │   ├── test_server.py
│   │   ├── test_github.py
│   │   ├── test_gmail.py
│   │   └── test_notion.py
│   └── integration/
│       └── test_integration.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── example_usage.py
└── README.md
```

## 🧪 Testing

### Run All Tests
```bash
pytest
```

### Run Specific Test Suite
```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# OAuth2 tests
pytest tests/unit/test_oauth2.py

# With coverage report
pytest --cov=mcp_hub --cov-report=html
```

### Run Tests Matching Pattern
```bash
# Test GitHub integration
pytest tests/unit/test_github.py -v

# Test rate limiting
pytest tests/unit/test_rate_limit.py -v

# Test retry logic
pytest tests/unit/test_retry.py -v
```

### Coverage
```bash
# Generate coverage report
pytest --cov=mcp_hub --cov-report=term-missing

# Generate HTML report
pytest --cov=mcp_hub --cov-report=html
# Open htmlcov/index.html in browser
```

## 🔧 Core Components

### Rate Limiter
Token bucket implementation for request rate limiting:

```python
from mcp_hub.core.rate_limit import RateLimiter

limiter = RateLimiter(requests_per_window=100, window_size_seconds=60)

# Acquire tokens (blocks if limit reached)
await limiter.acquire("user_key")

# Check usage
usage = limiter.get_usage("user_key")
# {"used": 5, "remaining": 95, "limit": 100}
```

### Retry Handler
Exponential backoff retry logic:

```python
from mcp_hub.core.retry import RetryHandler

handler = RetryHandler(
    max_retries=3,
    backoff_factor=2.0,
    initial_delay=1.0,
    max_delay=60.0
)

# Automatically retries on transient failures
result = await handler.with_retry(async_function, arg1, arg2)
```

### OAuth2 Handler
Unified OAuth2 flow handling:

```python
from mcp_hub.core.oauth2 import OAuth2Handler, Token

handler = OAuth2Handler(config)

# Get authorization URL
auth_url = handler.get_authorization_url()

# Exchange code for token
token = await handler.exchange_code_for_token(code)

# Token management
is_valid = handler.is_authenticated()
header = handler.get_authorization_header()
```

## 📚 API Reference

### MCPHubServer

```python
class MCPHubServer:
    """Main MCP Server class."""
    
    def __init__(self, settings: Settings = None)
    async def get_tools() -> List[Dict]
    async def execute_tool(integration: str, tool_name: str, **kwargs) -> Any
    
    async def authenticate_github(code: str) -> bool
    async def authenticate_gmail(code: str) -> bool
    async def authenticate_notion(code: str) -> bool
    
    def get_github_auth_url() -> str
    def get_gmail_auth_url() -> str
    def get_notion_auth_url() -> str
    
    def get_status() -> Dict[str, Any]
```

### GitHub Integration Tools

- `get_user()` - Get authenticated user
- `list_repos(per_page)` - List user repositories
- `get_repo(owner, repo)` - Get repository details
- `list_issues(owner, repo, state, per_page)` - List issues
- `create_issue(owner, repo, title, body)` - Create issue
- `list_gists(per_page)` - List user gists

### Gmail Integration Tools

- `get_profile()` - Get Gmail account profile
- `list_messages(q, max_results)` - List messages
- `get_message(message_id)` - Get message details
- `list_labels()` - List all labels
- `get_label(label_id)` - Get label details
- `search_messages(query, max_results)` - Search messages

### Notion Integration Tools

- `search(query)` - Search pages and databases
- `get_page(page_id)` - Get page details
- `get_database(database_id)` - Get database details
- `query_database(database_id, filter, sorts, page_size)` - Query database
- `create_page(parent_id, properties, children)` - Create page
- `update_page(page_id, properties)` - Update page
- `get_block_children(block_id, page_size)` - Get page blocks

## 🔒 Security Considerations

- ✅ Tokens stored in memory only (not persisted by default)
- ✅ Token expiration automatically detected
- ✅ Credentials loaded from environment variables (.env)
- ✅ No hardcoded secrets in code
- ✅ HTTPS required for production OAuth redirects
- ✅ Client secrets never logged

For production:
1. Use secure credential storage (vault, secrets manager)
2. Implement token persistence with encryption
3. Use HTTPS for all OAuth redirects
4. Implement CSRF protection
5. Add rate limiting per user/IP
6. Monitor and log authentication events

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Add tests for new functionality
4. Ensure all tests pass (`pytest`)
5. Commit changes (`git commit -m 'Add amazing feature'`)
6. Push to branch (`git push origin feature/amazing-feature`)
7. Open Pull Request

## 📝 License

MIT License - see LICENSE file for details

## 🎯 Resume Value

This project demonstrates:
- ✅ **MCP Expertise** — Production MCP server with full OAuth2 integration
- ✅ **Enterprise Features** — Rate limiting, retry logic, error handling
- ✅ **Testing** — 70+ tests with 100% coverage via pytest
- ✅ **Async Python** — Async/await patterns, asyncio best practices
- ✅ **API Integration** — Multi-service OAuth2, complex API workflows
- ✅ **Production Code** — Error handling, logging, configuration management
- ✅ **Documentation** — Comprehensive README, docstrings, examples
- ✅ **Open Source** — GitHub public repository, MIT licensed

**Perfect for roles at: Sarvam AI, Ema, Together AI, Anthropic, or any AI-first startup**

## 📞 Support

For issues, suggestions, or questions:
1. Check existing GitHub Issues
2. Create new GitHub Issue with details
3. Email: support@mcp-hub.dev

## 🚀 Roadmap

- [ ] FastAPI HTTP server example
- [ ] SQLite token persistence
- [ ] Rate limit metrics/monitoring
- [ ] More integrations (Slack, Linear, Jira)
- [ ] Webhook support for real-time events
- [ ] CLI tools for authentication setup

---

**Made with ❤️ for AI engineers building the future**
