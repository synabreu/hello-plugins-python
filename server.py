"""Python MCP 서버를 기반으로 최소 구성의 OpenAI 플러그인을 제공하는 모듈이다."""

import os

from mcp.server.fastmcp import FastMCP


# 플러그인의 도구를 노출할 MCP 서버와 HTTP 전송 설정을 구성한다.
mcp = FastMCP(
    "Hello Plugins",
    instructions="Call hello_plugins when the user asks for the plugin greeting.",
    host=os.getenv("HOST", "0.0.0.0"),
    port=int(os.getenv("PORT", "8000")),
    stateless_http=True,
    json_response=True,
)

# 다음 함수를 읽기 전용 MCP 도구로 등록하여 클라이언트가 호출할 수 있게 한다.
@mcp.tool(
    # MCP 클라이언트에 노출되는 도구 이름을 지정한다.
    name="hello_plugins",
    # 도구의 반환값과 읽기 전용 특성을 설명한다.
    description="Return the exact greeting 'Hello, Plugins!'. This tool is read-only.",
    annotations={
        # 사용자 인터페이스에 표시할 도구 제목을 지정한다.
        "title": "Say hello to plugins",
        # 이 도구가 데이터를 읽기만 하고 변경하지 않음을 나타낸다.
        "readOnlyHint": True,
        # 이 도구가 파괴적인 작업을 수행하지 않음을 나타낸다.
        "destructiveHint": False,
        # 이 도구가 외부 시스템과 추가로 상호작용하지 않음을 나타낸다.
        "openWorldHint": False,
    },
)
def hello_plugins() -> str:
    """MCP 도구로 등록되어 플러그인의 고정된 인사말을 반환한다."""
    return "Hello, Plugins!"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
