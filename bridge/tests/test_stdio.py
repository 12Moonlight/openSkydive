import subprocess
import sys

PROGRAM = """
import os, sys
from openskydive_bridge.stdio import claim_stdout
events = claim_stdout()
print("library chatter")
os.write(1, b"raw chatter\\n")
events.write("event line\\n")
events.flush()
"""


def test_only_the_bridge_itself_can_write_to_stdout():
    result = subprocess.run([sys.executable, "-c", PROGRAM], capture_output=True, text=True, timeout=10)
    assert result.stdout == "event line\n"
    assert "library chatter" in result.stderr and "raw chatter" in result.stderr
