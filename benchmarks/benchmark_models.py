import argparse
import csv
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from statistics import mean
from typing import Dict, List, TypedDict


class BenchmarkRow(TypedDict):
    timestamp: str
    model: str
    run: int
    seconds: float
    exit_code: int
    url_count: int
    unique_url_count: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Copilot CLI web_search のモデル別ベンチマーク")
    parser.add_argument(
        "--query",
        default="Web検索ツールを使って VS Code Copilot の公式ドキュメントURLを返してください。出力はURLのみ、1行1URL。重複なし。",
        help="ベンチマークで使用するプロンプト",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=[
            "gpt-5.1-codex",
            "gpt-4.1",
            "claude-opus-4.6-fast",
            "claude-opus-4.6",
            "gpt-5.3-codex",
        ],
        help="対象モデル一覧",
    )
    parser.add_argument("--runs", type=int, default=1, help="各モデルの実行回数")
    parser.add_argument("--output-csv", default="", help="生データCSV出力先（任意）")
    parser.add_argument("--no-silent", action="store_true", help="-s を付けずに実行")
    return parser.parse_args()


def extract_urls(text: str) -> List[str]:
    raw_urls = re.findall(r"https?://\S+", text)
    return [url.rstrip(".,)]\"") for url in raw_urls]


def run_benchmark(models: List[str], query: str, runs: int, no_silent: bool) -> List[BenchmarkRow]:
    if runs < 1:
        raise ValueError("runs は 1 以上を指定してください。")

    timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    rows: List[BenchmarkRow] = []

    for model_name in models:
        for run_index in range(1, runs + 1):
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
            if not no_silent:
                command.append("-s")

            started = time.perf_counter()
            completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
            seconds = round(time.perf_counter() - started, 2)

            combined_text = (completed.stdout or "") + "\n" + (completed.stderr or "")
            urls = extract_urls(combined_text)

            row: BenchmarkRow = {
                "timestamp": timestamp,
                "model": model_name,
                "run": run_index,
                "seconds": seconds,
                "exit_code": completed.returncode,
                "url_count": len(urls),
                "unique_url_count": len(set(urls)),
            }
            rows.append(row)
            print(
                f"DONE model={model_name} run={run_index} sec={seconds} exit={completed.returncode} "
                f"urls={row['url_count']}/{row['unique_url_count']}"
            )

    return rows


def print_raw(rows: List[BenchmarkRow]) -> None:
    print("\n=== Raw Results ===")
    print("model\trun\tseconds\texit\turls\tunique")
    for row in sorted(rows, key=lambda x: (str(x["model"]), int(x["run"]))):
        print(
            f"{row['model']}\t{row['run']}\t{row['seconds']}\t{row['exit_code']}\t"
            f"{row['url_count']}\t{row['unique_url_count']}"
        )


def print_summary(rows: List[BenchmarkRow]) -> None:
    grouped: Dict[str, List[BenchmarkRow]] = {}
    for row in rows:
        grouped.setdefault(str(row["model"]), []).append(row)

    summary = []
    for model_name, model_rows in grouped.items():
        seconds_list = [float(r["seconds"]) for r in model_rows]
        url_count_list = [int(r["url_count"]) for r in model_rows]
        unique_url_count_list = [int(r["unique_url_count"]) for r in model_rows]
        success_count = sum(1 for r in model_rows if int(r["exit_code"]) == 0)
        summary.append(
            {
                "model": model_name,
                "runs": len(model_rows),
                "avg_seconds": round(mean(seconds_list), 2),
                "min_seconds": min(seconds_list),
                "max_seconds": max(seconds_list),
                "avg_url_count": round(mean(url_count_list), 2),
                "avg_unique_url_count": round(mean(unique_url_count_list), 2),
                "success_rate": f"{success_count}/{len(model_rows)}",
            }
        )

    summary.sort(key=lambda x: float(x["avg_seconds"]))
    print("\n=== Summary (speed + URL count) ===")
    print("model\truns\tavg_sec\tmin\tmax\tavg_urls\tavg_unique\tsuccess")
    for row in summary:
        print(
            f"{row['model']}\t{row['runs']}\t{row['avg_seconds']}\t{row['min_seconds']}\t{row['max_seconds']}\t"
            f"{row['avg_url_count']}\t{row['avg_unique_url_count']}\t{row['success_rate']}"
        )


def export_csv(rows: List[BenchmarkRow], output_csv: str) -> None:
    if not output_csv:
        return

    fieldnames = ["timestamp", "model", "run", "seconds", "exit_code", "url_count", "unique_url_count"]
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nCSV exported: {output_csv}")


def main() -> int:
    args = parse_args()

    if shutil.which("copilot") is None:
        print("Error: copilot コマンドが見つかりません。GitHub Copilot CLI をインストールして PATH を確認してください。", file=sys.stderr)
        return 1

    try:
        rows = run_benchmark(args.models, args.query, args.runs, args.no_silent)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print_raw(rows)
    print_summary(rows)
    export_csv(rows, args.output_csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
