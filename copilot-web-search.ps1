param(
    [Parameter(Mandatory = $true)]
    [string]$Query,

    [ValidateSet("quick", "research")]
    [string]$Mode = "research",

    [string]$Model,

    [switch]$NoSilent
)

$quickDefaultModel = "gpt-4.1"
$researchDefaultModel = "gpt-5.1-codex"

$quickFallbackModels = @(
    "gpt-5-mini",
    "gpt-5.1-codex",
    "claude-opus-4.6-fast",
    "gpt-5.3-codex",
    "claude-opus-4.6"
)

$researchFallbackModels = @(
    "gpt-4.1",
    "claude-opus-4.6-fast",
    "gpt-5.3-codex",
    "claude-opus-4.6",
    "gpt-5.2-codex",
    "gpt-5-mini"
)

$copilotCmd = Get-Command copilot -ErrorAction SilentlyContinue
if (-not $copilotCmd) {
    Write-Error "copilot コマンドが見つかりません。GitHub Copilot CLI をインストールして PATH を確認してください。"
    exit 1
}

function Build-SearchPrompt {
    param(
        [string]$RawQuery,
        [string]$SelectedMode
    )

    if ($SelectedMode -eq "quick") {
        return @"
Quickモードで Web 検索してください。
要件:
- 要点を短くまとめる
- 重要な根拠URLを明示する
- 日本語で回答する

Query: $RawQuery
"@
    }

    return @"
Researchモードで Web 検索してください。
要件:
- 根拠となるURLを明示する
- 可能なら複数ソースを横断して整理する
- 重要な差分や注意点を含める
- 日本語で回答する

Query: $RawQuery
"@
}

function Invoke-CopilotWithModel {
    param(
        [string]$Prompt,
        [string]$SelectedModel,
        [bool]$UseSilent
    )

    $cliParams = @(
        "-p", $Prompt,
        "--allow-all-tools",
        "--allow-all-urls",
        "--available-tools", "web_search",
        "--model", $SelectedModel
    )

    if ($UseSilent) {
        $cliParams += "-s"
    }

    $output = & copilot @cliParams 2>&1
    $exitCode = $LASTEXITCODE
    $text = ($output | Out-String).TrimEnd()

    return [PSCustomObject]@{
        ExitCode = $exitCode
        Text = $text
    }
}

$selectedModel = $Model
if (-not $PSBoundParameters.ContainsKey("Model") -or [string]::IsNullOrWhiteSpace($Model)) {
    if ($Mode -eq "quick") {
        $selectedModel = $quickDefaultModel
    }
    else {
        $selectedModel = $researchDefaultModel
    }
}

$fallbackModels = $researchFallbackModels
if ($Mode -eq "quick") {
    $fallbackModels = $quickFallbackModels
}

$promptText = Build-SearchPrompt -RawQuery $Query -SelectedMode $Mode

$candidateModels = @()
foreach ($candidateModel in @($selectedModel) + $fallbackModels) {
    if (-not [string]::IsNullOrWhiteSpace($candidateModel) -and -not $candidateModels.Contains($candidateModel)) {
        $candidateModels += $candidateModel
    }
}

$attemptedModels = @()
$lastResult = $null

foreach ($candidateModel in $candidateModels) {
    $attemptedModels += $candidateModel
    $result = Invoke-CopilotWithModel -Prompt $promptText -SelectedModel $candidateModel -UseSilent:(-not $NoSilent)

    if ($result.ExitCode -eq 0) {
        if ($candidateModel -ne $selectedModel) {
            [Console]::Error.WriteLine("Info: model '$selectedModel' を使用できなかったため '$candidateModel' にフォールバックしました。")
        }

        if (-not [string]::IsNullOrWhiteSpace($result.Text)) {
            Write-Output $result.Text
        }

        exit 0
    }

    $lastResult = $result
}

[Console]::Error.WriteLine("Error: 利用可能なモデルが見つかりませんでした。試行: $($attemptedModels -join ', ')")

if ($null -ne $lastResult -and -not [string]::IsNullOrWhiteSpace($lastResult.Text)) {
    [Console]::Error.WriteLine($lastResult.Text)
}

$lastExitCode = 1
if ($null -ne $lastResult) {
    $lastExitCode = $lastResult.ExitCode
}

exit $lastExitCode
