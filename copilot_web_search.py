import argparse
import shutil
import subprocess
import sys
from typing import Optional

MODE_DEFAULT_MODEL = {
    "quick": "gpt-4.1",
    "research": "gpt-5.1-codex",
}

RESEARCH_FALLBACK_MODELS = [
    "gpt-4.1",
    "claude-opus-4.6-fast",
    "gpt-5.3-codex",
    "claude-opus-4.6",
    "gpt-5.2-codex",
    "gpt-5-mini",
]

QUICK_FALLBACK_MODELS = [
    "gpt-5-mini",
    "gpt-5.1-codex",
    "claude-opus-4.6-fast",
    "gpt-5.3-codex",
    "claude-opus-4.6",
]


def to_text(value: object) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, str):
        return value
    return ""


def build_mode_prompt(raw_query: str, mode: str) -> str:
    if mode == "quick":
        return (
            "Quickモードで Web 検索してください。\n"
            "要件:\n"
            "- 要点を短くまとめる\n"
            "- 重要な根拠URLを明示する\n"
            "- 日本語で回答する\n\n"
            f"Query: {raw_query}"
        )

    return (
        "Researchモードで Web 検索してください。\n"
        "要件:\n"
        "- 根拠となるURLを明示する\n"
        "- 可能なら複数ソースを横断して整理する\n"
        "- 重要な差分や注意点を含める\n"
        "- 日本語で回答する\n\n"
        f"Query: {raw_query}"
    )


def build_candidate_models(selected_model: str, mode: str) -> list[str]:
    candidates: list[str] = []

    fallback_models = RESEARCH_FALLBACK_MODELS
    if mode == "quick":
        fallback_models = QUICK_FALLBACK_MODELS

    for model_name in [selected_model, *fallback_models]:
        if model_name and model_name not in candidates:
            candidates.append(model_name)

    return candidates


def run_with_model(query: str, model_name: str, silent_output: bool, timeout_seconds: int) -> subprocess.CompletedProcess[str]:
    command = [
        "copilot",
        "-p",
        query,
        "--allow-all-tools",
        "--allow-all-urls",
        "--available-tools",
        "web_search",
        "--model",
        model_name,
    ]

    if silent_output:
        command.append("-s")

    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = to_text(exc.stdout)
        stderr_text = to_text(exc.stderr)

        stderr_parts = [f"Error: model '{model_name}' execution timed out ({timeout_seconds}s)"]
        if stderr_text:
            stderr_parts.insert(0, stderr_text)
        stderr = "\n".join(stderr_parts).strip()
        return subprocess.CompletedProcess(command, 124, stdout, stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="GitHub Copilot CLI で Web 検索を実行します。")
    parser.add_argument("query", help="検索に使うプロンプト")
    parser.add_argument("--mode", choices=["quick", "research"], default="research", help="検索モード")
    parser.add_argument("--model", default=None, help="利用するモデル（未指定時は mode に応じて既定値を使用）")
    parser.add_argument("--no-silent", action="store_true", help="-s を付けずに詳細出力する")
    parser.add_argument("--timeout", type=int, default=240, help="各モデル試行のタイムアウト秒数")
    args = parser.parse_args()

    if shutil.which("copilot") is None:
        print("Error: copilot コマンドが見つかりません。GitHub Copilot CLI をインストールして PATH を確認してください。", file=sys.stderr)
        return 1

    selected_model = args.model or MODE_DEFAULT_MODEL[args.mode]
    prompt_text = build_mode_prompt(args.query, args.mode)

    candidate_models = build_candidate_models(selected_model, args.mode)
    last_result: Optional[subprocess.CompletedProcess[str]] = None

    for candidate_model in candidate_models:
        result = run_with_model(prompt_text, candidate_model, silent_output=not args.no_silent, timeout_seconds=args.timeout)

        if result.returncode == 0:
            if candidate_model != selected_model:
                print(
                    f"Info: model '{selected_model}' を使用できなかったため '{candidate_model}' にフォールバックしました。",
                    file=sys.stderr,
                )

            if result.stdout:
                sys.stdout.write(result.stdout)
            if result.stderr:
                sys.stderr.write(result.stderr)

            return 0

        last_result = result

    print(
        "Error: 利用可能なモデルが見つかりませんでした。試行: " + ", ".join(candidate_models),
        file=sys.stderr,
    )

    if last_result is not None:
        if last_result.stderr:
            sys.stderr.write(last_result.stderr)
        elif last_result.stdout:
            sys.stderr.write(last_result.stdout)

        return last_result.returncode

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
