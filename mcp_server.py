"""
mcp_server.py — MCP (Model Context Protocol) server for the Code Review Agent.

This script exposes three tools via a stdio-based FastMCP server:

  • read_file     — Read and validate a Python source file from disk.
  • write_report  — Save a markdown review report to the /reports directory.
  • list_reports  — List all previously saved reports with timestamps.

The agent (agent.py) launches this script as a subprocess and communicates
with it over stdin/stdout using the MCP protocol.  The agent never touches
the file system directly; all I/O is mediated through these tools.

Usage (as a subprocess — handled automatically by agent.py):
    python mcp_server.py
"""

import json
import os
from datetime import datetime

from mcp.server.fastmcp import FastMCP

from config import REPORTS_DIR

# Ensure the reports directory exists before the server accepts any requests
os.makedirs(REPORTS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Initialise the FastMCP server
# ---------------------------------------------------------------------------

mcp = FastMCP("Code Review MCP Server")


# ---------------------------------------------------------------------------
# Tool: read_file
# ---------------------------------------------------------------------------

@mcp.tool()
def read_file(file_path: str) -> str:
    """
    Read a Python source file from disk and return its contents as a string.

    Validates that the path exists and that the file has a .py extension.
    Raises a ValueError if either check fails so the agent can surface a
    meaningful error rather than crashing silently.

    Args:
        file_path: Absolute or relative path to the target .py file.

    Returns:
        The full text content of the file.
    """
    if not os.path.exists(file_path):
        raise ValueError(f"File not found: {file_path}")

    if not file_path.endswith(".py"):
        raise ValueError(
            f"Expected a Python (.py) file, got: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------------------
# Tool: write_report
# ---------------------------------------------------------------------------

@mcp.tool()
def write_report(filename: str, content: str) -> str:
    """
    Save a markdown code-review report to the /reports directory.

    The filename must end with '.md'.  The tool appends a leading timestamp
    to the path so that repeated reviews of the same file do not overwrite
    each other.  Returns the absolute path of the saved report.

    Args:
        filename: The desired filename for the report (e.g. 'script_review.md').
        content:  The full markdown content to write.

    Returns:
        The absolute file path of the saved report.
    """
    if not filename.endswith(".md"):
        filename = filename + ".md"

    # Sanitise the filename to remove path traversal characters
    safe_name = os.path.basename(filename)
    report_path = os.path.join(REPORTS_DIR, safe_name)

    with open(report_path, "w", encoding="utf-8") as fh:
        fh.write(content)

    return report_path


# ---------------------------------------------------------------------------
# Tool: list_reports
# ---------------------------------------------------------------------------

@mcp.tool()
def list_reports() -> str:
    """
    Return a JSON-encoded list of all previously saved review reports.

    Each entry contains the filename and the ISO-8601 last-modified timestamp
    of the report file.  Reports are sorted newest-first.

    Returns:
        A JSON string representing a list of objects with 'filename' and
        'modified_at' keys.  Returns an empty JSON array if no reports exist.
    """
    entries = []
    for name in os.listdir(REPORTS_DIR):
        if name.endswith(".md"):
            full_path = os.path.join(REPORTS_DIR, name)
            mtime = os.path.getmtime(full_path)
            entries.append(
                {
                    "filename": name,
                    "modified_at": datetime.fromtimestamp(mtime).isoformat(),
                }
            )

    entries.sort(key=lambda e: e["modified_at"], reverse=True)
    return json.dumps(entries, indent=2)


# ---------------------------------------------------------------------------
# Entry point — run via stdio transport
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run(transport="stdio")
