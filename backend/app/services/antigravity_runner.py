"""
Antigravity CLI subprocess runner — integration point for the Antigravity toolchain.
"""

import asyncio
import logging
import shutil

logger = logging.getLogger("samudravanni.antigravity")


async def run_antigravity_loop(command: str = "status", timeout: int = 30) -> dict:
    """
    Run an Antigravity CLI command as a subprocess.

    Args:
        command: The Antigravity CLI subcommand to run
        timeout: Maximum seconds to wait

    Returns:
        dict with stdout, stderr, returncode
    """
    antigravity_bin = shutil.which("antigravity")

    if not antigravity_bin:
        logger.warning("[Antigravity] CLI binary not found in PATH.")
        return {
            "stdout": "",
            "stderr": "antigravity binary not found",
            "returncode": -1,
        }

    try:
        process = await asyncio.create_subprocess_exec(
            antigravity_bin, command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await asyncio.wait_for(
            process.communicate(), timeout=timeout
        )

        return {
            "stdout": stdout.decode("utf-8", errors="replace"),
            "stderr": stderr.decode("utf-8", errors="replace"),
            "returncode": process.returncode,
        }

    except asyncio.TimeoutError:
        logger.error("[Antigravity] Command timed out after %ds", timeout)
        process.kill()
        return {"stdout": "", "stderr": "timeout", "returncode": -2}
    except Exception as e:
        logger.error("[Antigravity] Failed: %s", e)
        return {"stdout": "", "stderr": str(e), "returncode": -3}
