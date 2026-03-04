# Validation Results

最終更新: 2026-03-04

## 検証目的

主目的は以下の2点のみ。

1. モデルごとの応答時間（`seconds`）
2. モデルごとのURL取得数（`url_count` / `unique_url_count`）

## 条件A: 件数指定なし（デフォルトクエリ）

クエリ:

```text
Web検索ツールを使って VS Code Copilot の公式ドキュメントURLを返してください。出力はURLのみ、1行1URL。重複なし。
```

### 実行1: run=1

実行コマンド（PowerShell）:

```powershell
$allModels = @(
  "claude-sonnet-4.6","claude-sonnet-4.5","claude-haiku-4.5","claude-opus-4.6","claude-opus-4.6-fast",
  "claude-opus-4.5","claude-sonnet-4","gemini-3-pro-preview","gpt-5.3-codex","gpt-5.2-codex","gpt-5.2",
  "gpt-5.1-codex-max","gpt-5.1-codex","gpt-5.1","gpt-5.1-codex-mini","gpt-5-mini","gpt-4.1"
)
./benchmark-models.ps1 -Models $allModels -Runs 1 -OutputCsv data/all-models-default-q-20260304.csv
```

生データ: [data/all-models-default-q-20260304.csv](data/all-models-default-q-20260304.csv)

| model                | seconds | url_count | unique_url_count |
| -------------------- | ------: | --------: | ---------------: |
| claude-sonnet-4.6    |   39.73 |        11 |               11 |
| claude-sonnet-4.5    |   24.49 |         3 |                3 |
| claude-haiku-4.5     |   38.95 |         9 |                9 |
| claude-opus-4.6      |   67.52 |        21 |               21 |
| claude-opus-4.6-fast |   87.31 |        18 |               18 |
| claude-opus-4.5      |   96.38 |        10 |               10 |
| claude-sonnet-4      |   26.01 |         6 |                6 |
| gemini-3-pro-preview |   26.06 |         5 |                5 |
| gpt-5.3-codex        |   66.78 |         7 |                7 |
| gpt-5.2-codex        |   33.65 |         5 |                5 |
| gpt-5.2              |   36.32 |         6 |                6 |
| gpt-5.1-codex-max    |   19.03 |         2 |                2 |
| gpt-5.1-codex        |   21.52 |         4 |                4 |
| gpt-5.1              |   27.05 |         5 |                5 |
| gpt-5.1-codex-mini   |   30.69 |         3 |                3 |
| gpt-5-mini           |   51.64 |         4 |                4 |
| gpt-4.1              |   22.50 |         4 |                4 |

### 実行2: runs=3（平均）

実行コマンド（PowerShell）:

```powershell
./benchmark-models.ps1 -Models $allModels -Runs 3 -OutputCsv data/all-models-default-q-runs3-20260304.csv
```

生データ: [data/all-models-default-q-runs3-20260304.csv](data/all-models-default-q-runs3-20260304.csv)

| model                | runs | avg_seconds | min_seconds | max_seconds | avg_url_count | avg_unique_url_count |
| -------------------- | ---: | ----------: | ----------: | ----------: | ------------: | -------------------: |
| gpt-4.1              |    3 |       17.35 |       15.08 |       20.09 |          4.67 |                 4.67 |
| gpt-5.1-codex-max    |    3 |       19.32 |       16.47 |       21.63 |          4.00 |                 4.00 |
| gpt-5.2-codex        |    3 |       19.75 |       16.40 |       22.47 |          4.00 |                 4.00 |
| gpt-5.1-codex        |    3 |       20.75 |       20.16 |       21.82 |          5.33 |                 5.33 |
| gpt-5.1-codex-mini   |    3 |       21.04 |       19.12 |       23.36 |          3.33 |                 3.33 |
| claude-haiku-4.5     |    3 |       22.23 |       18.36 |       26.13 |          5.67 |                 5.67 |
| claude-sonnet-4.5    |    3 |       22.99 |       19.94 |       24.93 |          4.33 |                 4.33 |
| gpt-5.1              |    3 |       23.17 |       19.00 |       25.42 |          4.67 |                 4.67 |
| gpt-5.3-codex        |    3 |       25.12 |       22.17 |       29.95 |          4.33 |                 4.33 |
| claude-sonnet-4      |    3 |       26.37 |       17.83 |       36.59 |          3.33 |                 3.33 |
| gemini-3-pro-preview |    3 |       31.52 |       25.89 |       36.91 |          4.33 |                 4.33 |
| gpt-5-mini           |    3 |       37.62 |       29.14 |       47.18 |          5.33 |                 5.33 |
| claude-opus-4.5      |    3 |       58.53 |       21.87 |       93.20 |          7.33 |                 7.33 |
| claude-opus-4.6      |    3 |       59.84 |       25.98 |       91.90 |         12.33 |                12.33 |
| claude-sonnet-4.6    |    3 |       62.03 |       32.38 |       97.97 |         11.67 |                11.67 |
| gpt-5.2              |    3 |       82.39 |       29.98 |      176.90 |          5.00 |                 5.00 |
| claude-opus-4.6-fast |    3 |      128.93 |       72.39 |      229.02 |         14.00 |                14.00 |

## 条件B: 件数指定あり（5件）

クエリ:

```text
Web検索ツールを使って VS Code Copilot の公式ドキュメントURLを5つ返してください。出力はURLのみ、1行1URL。
```

実行コマンド（PowerShell）:

```powershell
./benchmark-models.ps1 -Models $allModels -Query "Web検索ツールを使って VS Code Copilot の公式ドキュメントURLを5つ返してください。出力はURLのみ、1行1URL。" -Runs 1 -OutputCsv data/all-models-q5-20260304.csv
```

生データ: [data/all-models-q5-20260304.csv](data/all-models-q5-20260304.csv)

| model                | seconds | url_count | unique_url_count |
| -------------------- | ------: | --------: | ---------------: |
| claude-sonnet-4.6    |   26.33 |         5 |                5 |
| claude-sonnet-4.5    |   24.46 |         5 |                5 |
| claude-haiku-4.5     |   32.50 |         5 |                5 |
| claude-opus-4.6      |   26.26 |         5 |                5 |
| claude-opus-4.6-fast |   28.07 |         5 |                5 |
| claude-opus-4.5      |   27.96 |         5 |                5 |
| claude-sonnet-4      |   33.31 |         5 |                5 |
| gemini-3-pro-preview |   42.28 |         5 |                5 |
| gpt-5.3-codex        |   24.59 |         5 |                5 |
| gpt-5.2-codex        |   15.65 |         5 |                5 |
| gpt-5.2              |   23.72 |         5 |                5 |
| gpt-5.1-codex-max    |   30.38 |         5 |                5 |
| gpt-5.1-codex        |   19.36 |         5 |                5 |
| gpt-5.1              |   18.74 |         5 |                5 |
| gpt-5.1-codex-mini   |   34.57 |         5 |                5 |
| gpt-5-mini           |   65.99 |         5 |                5 |
| gpt-4.1              |   25.14 |         5 |                5 |

## 条件C: 件数可変クエリ（10件指定）

クエリ:

```text
Web検索ツールを使って VS Code Copilot の公式ドキュメントURLを10個返してください。出力はURLのみ、1行1URL。
```

生データ: [data/all-models-variable-q-20260304.csv](data/all-models-variable-q-20260304.csv)

> 条件A・B との件数指定差によるモデル挙動の違いを確認するためのデータです。

## 読み取り方

- 件数指定あり（条件B: 5件 / 条件C: 10件）は、URL取得数の差が消えるため速度比較向け。
- 件数指定なし（条件A）は、モデルごとの収集傾向（どれだけURLを返すか）比較向け。
- 最終判断は runs=3 の平均値を優先する。
