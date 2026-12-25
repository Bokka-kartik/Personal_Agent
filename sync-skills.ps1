[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$Target = (Join-Path ([Environment]::GetFolderPath('UserProfile')) '.agents\skills')
)

$ErrorActionPreference = 'Stop'

$source = Join-Path $PSScriptRoot '.agents\skills'
$Target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Target)
$excluded = '^(\.env($|\.)|\.git$|\.ssh$|\.aws$|(?:private|personal|private-notes)$|(?:photos?|videos?|media)$|(?:credentials?|secrets?|passwords?|tokens?|private[-_ ]?keys?)(?:[._-]|$))|\.(?:pem|key|p12|pfx|png|jpe?g|gif|webp|bmp|tiff?|mp4|mov|avi|mkv|webm|wav|mp3)$'

function Get-CopyPlan([string]$From, [string]$To) {
    foreach ($item in Get-ChildItem -LiteralPath $From -Force) {
        if ($item.Name -match $excluded) { continue }
        $destination = Join-Path $To $item.Name
        $existing = Get-Item -LiteralPath $destination -Force -ErrorAction SilentlyContinue
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            ($existing -and ($existing.Attributes -band [IO.FileAttributes]::ReparsePoint))) {
            throw "Refusing to sync a linked entry: $($item.Name)"
        }
        if ($existing -and $existing.PSIsContainer -ne $item.PSIsContainer) {
            throw "File/directory conflict at $destination"
        }
        if ($item.PSIsContainer) {
            Get-CopyPlan $item.FullName $destination
        } else {
            @{ Source = $item.FullName; Destination = $destination }
        }
    }
}

function Assert-OrdinaryDirectory([string]$Path) {
    $parent = Split-Path -Parent $Path
    if ($parent) { Assert-OrdinaryDirectory $parent }
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($item -and (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint))) {
        throw "Expected an ordinary directory at $Path"
    }
}

if ($Target -eq $source -or $Target.StartsWith("$source\", [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Choose a target outside the source skills directory.'
}

Assert-OrdinaryDirectory $source
Assert-OrdinaryDirectory $Target
$plan = @(Get-CopyPlan $source $Target)
if ($PSCmdlet.ShouldProcess($Target, "Sync $($plan.Count) skill files")) {
    foreach ($file in $plan) {
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $file.Destination))
        Copy-Item -LiteralPath $file.Source -Destination $file.Destination -Force
    }
    Write-Output "Synced $($plan.Count) skill files to $Target"
}
