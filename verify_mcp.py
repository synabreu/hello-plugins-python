"""Streamable HTTP MCP 엔드포인트를 종단 간 방식으로 검증하는 모듈이다."""

import asyncio
import os
import subprocess
import sys
import time

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def verify() -> None:
    """MCP 서버에 접속하여 도구 목록과 호출 결과를 검증한다."""
    async with streamablehttp_client("http://127.0.0.1:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            # 세션을 초기화한 뒤 서버가 약속한 도구만 제공하는지 확인한다.
            await session.initialize()
            tools = await session.list_tools()
            assert [tool.name for tool in tools.tools] == ["hello_plugins"]

            # 도구를 실제로 호출하여 고정된 인사말이 반환되는지 확인한다.
            result = await session.call_tool("hello_plugins", {})
            assert result.content[0].text == "Hello, Plugins!"
            print("MCP verification passed: Hello, Plugins!")


def main() -> None:
    """프록시 영향을 제거한 상태에서 서버를 실행하고 검증 절차를 수행한다."""
    proxy_keys = (
        "ALL_PROXY",
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "all_proxy",
        "https_proxy",
        "http_proxy",
    )
    saved_proxy_env = {key: os.environ[key] for key in proxy_keys if key in os.environ}
    # 로컬 서버 접속이 외부 프록시를 통하지 않도록 관련 환경 변수를 임시로 제거한다.
    for key in proxy_keys:
        os.environ.pop(key, None)

    # 검증이 끝날 때까지 MCP 서버를 별도 프로세스로 실행한다.
    server = subprocess.Popen(
        [sys.executable, "server.py"],
        env=os.environ.copy(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(1)
        asyncio.run(verify())
    finally:
        # 성공 여부와 관계없이 서버를 종료하고 기존 프록시 설정을 복원한다.
        server.terminate()
        server.wait(timeout=5)
        os.environ.update(saved_proxy_env)


if __name__ == "__main__":
    main()
