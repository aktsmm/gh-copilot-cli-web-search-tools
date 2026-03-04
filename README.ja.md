# Copilot CLI Web Search Tools

[![PowerShell](https://img.shields.io/badge/PowerShell-5.1%2B-blue?logo=powershell)](copilot-web-search.ps1)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](copilot_web_search.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

GitHub Copilot CLI の `web_search` ツールに限定し、非対話で Web 検索を実行するラッパースクリプトです。  
PowerShell と Python の両方で同じ動作を再現できます。

> **English version:** [README.md](README.md)

## 特徴

- `web_search` ツールのみに制限した安定的な非対話実行
- **Quick** / **Research** の 2 モード（プロンプト・既定モデルが異なる）
- モデル自動フォールバック（指定モデルが使えない場合に自動代替）
- CI / 自動化に適した終了コード設計

## 前提条件

- [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli) がインストール済み
- `copilot login` で認証済み
- Python 版を使う場合は **Python 3.9+**（標準ライブラリのみ使用）

## クイックスタート

```powershell
# PowerShell
./copilot-web-search.ps1 -Query "GitHub Copilot CLI の公式ドキュメント URL を1つ返して"

# PowerShell（Quick モード）
./copilot-web-search.ps1 -Query "VS Code Copilot の最新情報をざっくり" -Mode quick

# Python
python copilot_web_search.py "GitHub Copilot CLI の公式ドキュメント URL を1つ返して"

# Python（Research モード）
python copilot_web_search.py "VS Code Copilot の最新情報を調査して" --mode research

# Python（タイムアウト指定）
python copilot_web_search.py "VS Code Copilot の最新情報を調査して" --mode research --timeout 300
```

## 引数

### PowerShell: `copilot-web-search.ps1`

| パラメータ  | 必須 | 既定値      | 説明                           |
| ----------- | :--: | ----------- | ------------------------------ |
| `-Query`    |  ✅  | —           | 検索に使うプロンプト           |
| `-Mode`     |      | `research`  | `quick` / `research`           |
| `-Model`    |      | mode に依存 | 明示指定モデル                 |
| `-NoSilent` |      | —           | 指定時は `-s` を付けず詳細出力 |

### Python: `copilot_web_search.py`

| パラメータ    | 必須 | 既定値      | 説明                           |
| ------------- | :--: | ----------- | ------------------------------ |
| `query`       |  ✅  | —           | 検索に使うプロンプト           |
| `--mode`      |      | `research`  | `quick` / `research`           |
| `--model`     |      | mode に依存 | 明示指定モデル                 |
| `--no-silent` |      | —           | 指定時は `-s` を付けず詳細出力 |
| `--timeout`   |      | `240`       | 各モデル試行のタイムアウト秒数 |

## モード別の既定モデル

| モード     | 既定モデル      | 特徴                       |
| ---------- | --------------- | -------------------------- |
| `quick`    | `gpt-4.1`       | 高速・簡潔な回答           |
| `research` | `gpt-5.1-codex` | 複数ソース横断・詳細な回答 |

## モデル自動フォールバック

指定モデルが利用できない場合、以下の順で自動代替します（重複は除外）。

1. 指定モデル（既定: `gpt-5.1-codex`）
2. `gpt-4.1`
3. `claude-opus-4.6-fast`
4. `gpt-5.3-codex`
5. `claude-opus-4.6`
6. `gpt-5.2-codex`
7. `gpt-5-mini`

フォールバック発生時は標準エラー出力に `Info:` として採用モデルを表示します。

## 内部で付与する Copilot CLI オプション

| オプション                     | 目的                                  |
| ------------------------------ | ------------------------------------- |
| `--available-tools web_search` | モデルが使えるツールを Web 検索に限定 |
| `--allow-all-tools`            | ツール使用の確認プロンプトを省略      |
| `--allow-all-urls`             | URL 許可の確認プロンプトを省略        |
| `-p`                           | 非対話（パイプ）モード                |

## 終了コード

| コード | 意味                                         |
| ------ | -------------------------------------------- |
| `0`    | 正常終了                                     |
| `1`    | `copilot` 未検出、または候補モデル全てが失敗 |

## 使用例

```powershell
# 公式ドキュメント URL を取得
./copilot-web-search.ps1 -Query "GitHub Copilot CLI の公式ドキュメント URL を1つ返して"

# 最新アップデートを調査
python copilot_web_search.py "VS Code Copilot の最新アップデートを公式ソースから2件、URL付きで要約して"

# 管理者向け設定項目を列挙
python copilot_web_search.py "GitHub Copilot for Business の管理者向け設定項目を公式 docs から3点、URL付きで列挙して"
```

## ベンチマーク

モデル別の応答速度・URL 取得数の比較結果は [benchmarks/VALIDATION_RESULTS.md](benchmarks/VALIDATION_RESULTS.md) を参照してください。

再実行用のベンチマークスクリプト（PowerShell / Python 両対応）も `benchmarks/` に含まれています。

```powershell
# PowerShell版
./benchmarks/benchmark-models.ps1 -Models gpt-5.1-codex,gpt-4.1 -Runs 1

# Python版
python benchmarks/benchmark_models.py --models gpt-5.1-codex gpt-4.1 --runs 1
```

## フォルダ構成

```
├── copilot-web-search.ps1          # メインスクリプト（PowerShell）
├── copilot_web_search.py           # メインスクリプト（Python）
├── benchmarks/
│   ├── benchmark-models.ps1        # ベンチマーク（PowerShell）
│   ├── benchmark_models.py         # ベンチマーク（Python）
│   ├── VALIDATION_RESULTS.md       # ベンチマーク結果
│   └── data/                       # ベンチマーク生データ（CSV）
├── .gitignore
├── LICENSE
├── README.md                       # 英語版
└── README.ja.md                    # 日本語版（本ファイル）
```

## トラブルシュート

| 症状                             | 対処                                             |
| -------------------------------- | ------------------------------------------------ |
| `copilot コマンドが見つからない` | GitHub Copilot CLI のインストールと PATH を確認  |
| 認証エラー                       | `copilot login` を再実行                         |
| `--model` エラー                 | `copilot --help` の choices から有効モデルを選択 |

## 関連リンク

- [GitHub Copilot CLI – Use Copilot in the CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli)
- [About Copilot CLI](https://docs.github.com/copilot/concepts/agents/about-copilot-cli)

## ライセンス

[MIT](LICENSE)
