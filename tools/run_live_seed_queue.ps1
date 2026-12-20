param(
    [string]$QueueFile = 'E:\model\runs\live-seed-queue.txt',
    [string]$Checkpoint = 'E:\model\PRNT\runs\stage2\best.pt',
    [string]$Deck = 'b_red',
    [int]$Stake = 1,
    [string]$LogPrefix = 'live-stage2',
    [string]$RecordFile = '',
    [switch]$NoEma
)
$ErrorActionPreference = 'Continue'
. 'E:\model\.tools\env.ps1'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
Set-Location 'E:\model\PRNT'
$py = 'E:\model\PRNT\.venv\Scripts\python.exe'
$seeds = Get-Content -LiteralPath $QueueFile | Where-Object { $_.Trim() }
$idx = 0
foreach ($s in $seeds) {
    $s = $s.Trim()
    $idx++
    Write-Output "=== LIVE SEED $s ($idx/$($seeds.Count)) $(Get-Date -Format o) ==="
    try {
        $body = '{"jsonrpc":"2.0","method":"menu","params":{},"id":1}'
        $r = Invoke-RestMethod -Uri 'http://127.0.0.1:12346' -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 60
        Write-Output "menu -> $($r.result.state)"
    } catch {
        Write-Output "menu ERR $($_.Exception.Message)"
    }
    Start-Sleep -Seconds 1
    $log = "E:\model\logs\$LogPrefix-$s.log"
    $cliArgs = @('-u', '-m', 'prnt.live_steam', '--checkpoint', $Checkpoint, '--deck', $Deck, '--stake', "$Stake", '--seed', $s, '--delay', '0.4', '--cash-out-wait', '1.5', '--games', '1', '--device', 'cpu', '--max-steps', '2500')
    if ($NoEma) { $cliArgs += '--no-ema' }
    & $py @cliArgs *> $log
    $exit = $LASTEXITCODE
    Write-Output "LIVE_SEED_EXIT $s = $exit at $(Get-Date -Format o)"
    Get-Content -LiteralPath $log -Tail 2

    if ($RecordFile) {
        try {
            if (Test-Path -LiteralPath $RecordFile) {
                $rec = Get-Content -LiteralPath $RecordFile -Raw -Encoding UTF8 | ConvertFrom-Json
            } else {
                $rec = [pscustomobject]@{ label = '直播战绩'; wins = 0; losses = 0; aborted = 0; win_streak = 0; loss_streak = 0 }
            }
            $txt = Get-Content -LiteralPath $log -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
            $outcome = 'aborted'
            if ($txt -match '=== WIN!') { $outcome = 'win' }
            elseif ($txt -match '=== GAME OVER') { $outcome = 'loss' }
            elseif ($txt -match 'DivergenceError') { $outcome = 'aborted' }
            $wins = [int]$rec.wins; $losses = [int]$rec.losses; $aborted = [int]$rec.aborted
            $ws = [int]$rec.win_streak; $ls = [int]$rec.loss_streak
            if ($outcome -eq 'win') { $wins++; $ws++; $ls = 0 }
            elseif ($outcome -eq 'loss') { $losses++; $ls++; $ws = 0 }
            else { $aborted++; $ws = 0; $ls = 0 }
            $rec.wins = $wins; $rec.losses = $losses; $rec.aborted = $aborted
            $rec.win_streak = $ws; $rec.loss_streak = $ls
            $json = $rec | ConvertTo-Json -Depth 6
            $tmp = $RecordFile + '.tmp'
            $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
            [System.IO.File]::WriteAllText($tmp, $json, $utf8NoBom)
            Move-Item -LiteralPath $tmp -Destination $RecordFile -Force
            Write-Output "RECORD $outcome -> wins=$wins losses=$losses aborted=$aborted win_streak=$ws loss_streak=$ls"
        } catch {
            Write-Output "RECORD UPDATE ERR $($_.Exception.Message)"
        }
    }
}
Write-Output "SEEDED_SESSION_DONE $(Get-Date -Format o)"
