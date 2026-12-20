param(
    [string[]]$Decks = @('b_yellow','b_green','b_ghost','b_zodiac','b_nebula','b_red','b_abandoned','b_anaglyph','b_checkered','b_magic','b_erratic','b_painted','b_black','b_plasma','b_blue'),
    [int]$GamesPerDeck = 4,
    [string]$Checkpoint = 'E:\model\PRNT\runs\stage3\latest.pt',
    [int]$Stake = 8,
    [string]$LogPrefix = 'live-gold-rot',
    [string]$RecordFile = 'E:\model\stream\live_record.json',
    [switch]$NoEma,
    [int]$MaxRounds = 20
)
$ErrorActionPreference = 'Continue'
$genPy = 'E:\model\.tools\python\cpython-3.12-windows-x86_64-none\python.exe'
$genScript = 'E:\model\tools\pick_live_seeds.py'
$queueScript = 'E:\model\tools\run_live_seed_queue.ps1'
$stopFlag = 'E:\model\stream\live_stop.flag'
for ($round = 1; $round -le $MaxRounds; $round++) {
    foreach ($deck in $Decks) {
        if (Test-Path -LiteralPath $stopFlag) {
            Write-Output "STOP FLAG FOUND at $(Get-Date -Format o); rotation ending"
            return
        }
        $short = $deck -replace '^b_', ''
        $queue = "E:\model\runs\live-rot-r$round-$short.txt"
        Write-Output "=== ROTATION round $round deck $deck games $GamesPerDeck $(Get-Date -Format o) ==="
        & $genPy $genScript $queue $GamesPerDeck
        if ($LASTEXITCODE -ne 0) { Write-Output "SEED PICK FAILED exit=$LASTEXITCODE"; break }
        $prefix = "$LogPrefix-$short"
        & $queueScript -QueueFile $queue -Checkpoint $Checkpoint -Deck $deck -Stake $Stake -LogPrefix $prefix -RecordFile $RecordFile -NoEma:$NoEma
        Write-Output "=== ROTATION DONE round $round deck $deck $(Get-Date -Format o) ==="
    }
}
Write-Output "ROTATION_LOOP_DONE $(Get-Date -Format o)"
