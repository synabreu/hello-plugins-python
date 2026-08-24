from server import hello_plugins


def test_hello_plugins_returns_exact_greeting() -> None:
    """인사말 도구가 약속된 문자열을 정확히 반환하는지 검증한다."""
    assert hello_plugins() == "Hello, Plugins!"
