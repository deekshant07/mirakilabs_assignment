This page showcases various Model Context Protocol (MCP) servers that demonstrate the protocol’s capabilities and versatility. These servers enable Large Language Models (LLMs) to securely access tools and data sources.

## [​](https://modelcontextprotocol.io/examples\#reference-implementations)  Reference implementations

These official reference servers demonstrate core MCP features and SDK usage:

### [​](https://modelcontextprotocol.io/examples\#current-reference-servers)  Current reference servers

- **[Filesystem](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem)** \- Secure file operations with configurable access controls
- **[Fetch](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch)** \- Web content fetching and conversion optimized for LLM usage
- **[Memory](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)** \- Knowledge graph-based persistent memory system
- **[Sequential Thinking](https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking)** \- Dynamic problem-solving through thought sequences

###

⚠️ **Note**: The following servers have been moved to the [servers-archived repository](https://github.com/modelcontextprotocol/servers-archived) and are no longer actively maintained. They are provided for historical reference only.

#### [​](https://modelcontextprotocol.io/examples\#data-and-file-systems)  Data and file systems

- **[PostgreSQL](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/postgres)** \- Read-only database access with schema inspection capabilities
- **[SQLite](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/sqlite)** \- Database interaction and business intelligence features
- **[Google Drive](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/gdrive)** \- File access and search capabilities for Google Drive

#### [​](https://modelcontextprotocol.io/examples\#development-tools)  Development tools

- **[Git](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/git)** \- Tools to read, search, and manipulate Git repositories
- **[GitHub](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/github)** \- Repository management, file operations, and GitHub API integration
- **[GitLab](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/gitlab)** \- GitLab API integration enabling project management
- **[Sentry](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/sentry)** \- Retrieving and analyzing issues from Sentry.io

#### [​](https://modelcontextprotocol.io/examples\#web-and-browser-automation)  Web and browser automation

- **[Brave Search](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/brave-search)** \- Web and local search using Brave’s Search API
- **[Puppeteer](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/puppeteer)** \- Browser automation and web scraping capabilities

#### [​](https://modelcontextprotocol.io/examples\#productivity-and-communication)  Productivity and communication

- **[Slack](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/slack)** \- Channel management and messaging capabilities
- **[Google Maps](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/google-maps)** \- Location services, directions, and place details

#### [​](https://modelcontextprotocol.io/examples\#ai-and-specialized-tools)  AI and specialized tools

- **[EverArt](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/everart)** \- AI image generation using various models
- **[AWS KB Retrieval](https://github.com/modelcontextprotocol/servers-archived/tree/main/src/aws-kb-retrieval-server)** \- Retrieval from AWS Knowledge Base using Bedrock Agent Runtime

## [​](https://modelcontextprotocol.io/examples\#official-integrations)  Official integrations

Visit the [MCP Servers Repository (Official Integrations section)](https://github.com/modelcontextprotocol/servers?tab=readme-ov-file#%EF%B8%8F-official-integrations) for a list of MCP servers maintained by companies for their platforms.

## [​](https://modelcontextprotocol.io/examples\#community-implementations)  Community implementations

Visit the [MCP Servers Repository (Community section)](https://github.com/modelcontextprotocol/servers?tab=readme-ov-file#-community-servers) for a list of MCP servers maintained by community members.

## [​](https://modelcontextprotocol.io/examples\#getting-started)  Getting started

### [​](https://modelcontextprotocol.io/examples\#using-reference-servers)  Using reference servers

TypeScript-based servers can be used directly with `npx`:

Copy

```
npx -y @modelcontextprotocol/server-memory

```

Python-based servers can be used with `uvx` (recommended) or `pip`:

Copy

```
# Using uvx
uvx mcp-server-git

# Using pip
pip install mcp-server-git
python -m mcp_server_git

```

### [​](https://modelcontextprotocol.io/examples\#configuring-with-claude)  Configuring with Claude

To use an MCP server with Claude, add it to your configuration:

Copy

```
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    },
    "filesystem": {
      "command": "npx",
      "args": [\
        "-y",\
        "@modelcontextprotocol/server-filesystem",\
        "/path/to/allowed/files"\
      ]
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "<YOUR_TOKEN>"
      }
    }
  }
}

```

## [​](https://modelcontextprotocol.io/examples\#additional-resources)  Additional resources

Visit the [MCP Servers Repository (Resources section)](https://github.com/modelcontextprotocol/servers?tab=readme-ov-file#-resources) for a collection of other resources and projects related to MCP.Visit our [GitHub Discussions](https://github.com/orgs/modelcontextprotocol/discussions) to engage with the MCP community.