"""Exits non-zero unless this Python can run the agent, its native helper and the bridge's MCP server.

Run it with PYTHONPATH set to the bridge folder being checked.
"""

import sys

import computer_use_agent  # noqa: F401
import computer_use_native_tools.native  # noqa: F401
import openskydive_bridge.mcp_server  # noqa: F401
from computer_use.paths import installed_backend_unavailable_reason

reason = installed_backend_unavailable_reason()
if reason:
    sys.exit(f"The agent's native helper is not usable: {reason}")
print(f"The agent runtime is ready: {sys.prefix}")
