from __future__ import annotations

from app.runtime import build_runtime


def main() -> None:
    """脚本入口。

    仅负责装配运行时并启动主循环，
    不在入口层编写业务逻辑。
    """
    runtime = build_runtime()
    runtime.start()


if __name__ == "__main__":
    main()
