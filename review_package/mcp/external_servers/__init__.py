"""
External MCP Servers
Author: Jinghang Sun
Student ID: 12583592

This module provides external MCP servers that agents can access through MCP.
"""

from .filesystem_server import FilesystemMCPServer
from .database_server import DatabaseMCPServer
from .sentry_server import SentryMCPServer
from .github_server import GitHubMCPServer

__all__ = [
    'FilesystemMCPServer',
    'DatabaseMCPServer',
    'SentryMCPServer',
    'GitHubMCPServer'
]

