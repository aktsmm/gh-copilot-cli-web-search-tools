param(
    [string]$Query = "Web検索ツールを使って VS Code Copilot の公式ドキュメントURLを返してください。出力はURLのみ、1行1URL。重複なし。",
    [string[]]$Models = @(
        "gpt-5.1-codex",
        "gpt-4.1",
        "claude-opus-4.6-fast",
        "claude-opus-4.6",
        "gpt-5.3-codex"
    ),
    [int]$Runs = 1,
    [string]$OutputCsv = "",
    [switch]$NoSilent
)

$copilotCmd = Get-Command copilot -ErrorAction SilentlyContinue
if (-not $copilotCmd) {
    Write-Error "copilot コマンドが見つかりません。GitHub Copilot CLI をインストールして PATH を確認してください。"
    exit 1
}

if ($Runs -lt 1) {
    Write-Error "Runs は 1 以上を指定してください。"
    exit 1
}

$allRows = @()
$timestamp = Get-Date -Format "yyyy-MM-ddTHH:mm:ss"

foreach ($model in $Models) {
    for ($runIndex = 1; $runIndex -le $Runs; $runIndex++) {
        $tokens = New-Object System.Collections.ArrayList
        $null = $tokens.Add("-p")
        $null = $tokens.Add($Query)
        $null = $tokens.Add("--allow-all-tools")
        $null = $tokens.Add("--allow-all-urls")
        $null = $tokens.Add("--available-tools")
        $null = $tokens.Add("web_search")
        $null = $tokens.Add("--model")
        $null = $tokens.Add($model)

        if (-not $NoSilent) {
            $null = $tokens.Add("-s")
        }

        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        $output = & copilot $tokens.ToArray() 2>&1
        $exitCode = $LASTEXITCODE
        $sw.Stop()

        $text = ($output | Out-String)
        $urls = [regex]::Matches($text, 'https?://\S+') | ForEach-Object { $_.Value.TrimEnd('.', ',', ')', ']', '"') }
        $urlCount = @($urls).Count
        $uniqueUrlCount = @($urls | Select-Object -Unique).Count

        $row = [PSCustomObject]@{
            timestamp = $timestamp
            model = $model
            run = $runIndex
            seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 2)
            exit_code = $exitCode
            url_count = $urlCount
            unique_url_count = $uniqueUrlCount
        }
        $allRows += $row

        Write-Host ("DONE model={0} run={1} sec={2} exit={3} urls={4}/{5}" -f $model, $runIndex, $row.seconds, $exitCode, $urlCount, $uniqueUrlCount)
    }
}

Write-Host "`n=== Raw Results ==="
$allRows | Sort-Object model, run | Format-Table -AutoSize

$summary = $allRows | Group-Object model | ForEach-Object {
    $g = $_.Group
    $successCount = ($g | Where-Object { $_.exit_code -eq 0 }).Count
    [PSCustomObject]@{
        model = $_.Name
        runs = $g.Count
        avg_seconds = [Math]::Round((($g | Measure-Object seconds -Average).Average), 2)
        min_seconds = [Math]::Round((($g | Measure-Object seconds -Minimum).Minimum), 2)
        max_seconds = [Math]::Round((($g | Measure-Object seconds -Maximum).Maximum), 2)
        avg_url_count = [Math]::Round((($g | Measure-Object url_count -Average).Average), 2)
        avg_unique_url_count = [Math]::Round((($g | Measure-Object unique_url_count -Average).Average), 2)
        success_rate = "$successCount/$($g.Count)"
    }
}

Write-Host "`n=== Summary (speed + URL count) ==="
$summary | Sort-Object avg_seconds | Format-Table -AutoSize

if (-not [string]::IsNullOrWhiteSpace($OutputCsv)) {
    $allRows | Export-Csv -Path $OutputCsv -NoTypeInformation -Encoding UTF8
    Write-Host "`nCSV exported: $OutputCsv"
}
