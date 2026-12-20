param(
    [string]$Checkpoint = 'E:\model\PRNT\runs\stage3\latest.pt',
    [string]$Deck = 'b_blue',
    [int]$Stake = 8,
    [string]$LogPrefix = 'live-gold-blue',
    [string]$RecordFile = 'E:\model\stream\live_record.json',
    [switch]$NoEma,
    [int]$MaxBatches = 40
)
$ErrorActionPreference = 'Continue'
$genPy = 'E:\model\.tools\python\cpython-3.12-windows-x86_64-none\python.exe'
$genScript = 'E:\model\tools\pick_live_seeds.py'
$queueScript = 'E:\model\tools\run_live_seed_queue.ps1'
$stopFlag = 'E:\model\stream\live_stop.flag'
for ($b = 1; $b -le $MaxBatches; $b++) {
    if (Test-Path -LiteralPath $stopFlag) {
        Write-Output "STOP FLAG FOUND at $(Get-Date -Format o); ending auto live loop"
        break
    }
    $queue = "E:\model\runs\live-auto-queue-$b.txt"
    Write-Output "=== AUTO BATCH $b $(Get-Date -Format o) ==="
    & $genPy $genScript $queue 4
    if ($LASTEXITCODE -ne 0) { Write-Output "SEED PICK FAILED exit=$LASTEXITCODE"; break }
    & $queueScript -QueueFile $queue -Checkpoint $Checkpoint -Deck $Deck -Stake $Stake -LogPrefix $LogPrefix -RecordFile $RecordFile -NoEma:$NoEma
    Write-Output "=== AUTO BATCH $b DONE $(Get-Date -Format o) ==="
}
Write-Output "AUTO_LIVE_LOOP_DONE $(Get-Date -Format o)"
