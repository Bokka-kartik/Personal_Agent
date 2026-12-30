[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$Target = (Join-Path ([Environment]::GetFolderPath('UserProfile')) '.agents\skills'),
    [string[]]$Skill,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

$source = Join-Path (Join-Path $PSScriptRoot '.agents') 'skills'
$Target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Target)
$excluded = '^(\.env($|\.)|\.git$|\.ssh$|\.aws$|\.npmrc$|\.netrc$|__pycache__$|id_(?:rsa|ed25519)($|\.)|client_secret|service-account.*\.json$|(?:private|personal|private-notes)$|(?:photos?|videos?|media)$|(?:credentials?|secrets?|passwords?|tokens?|private[-_ ]?keys?)(?:[._-]|$))|\.(?:pyc|pem|key|p12|pfx|png|jpe?g|gif|webp|bmp|tiff?|mp4|mov|avi|mkv|webm|wav|mp3)$'
$manifestName = '.sync-manifest'
$paths = if ([IO.Path]::DirectorySeparatorChar -eq '\') { [StringComparer]::OrdinalIgnoreCase } else { [StringComparer]::Ordinal }
$skipped = New-Object System.Collections.Generic.List[string]

# In a git checkout, only tracked or non-ignored files may be copied.
function Get-GitFiles {
    if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot '.git'))) { return }
    $encoding = [Console]::OutputEncoding
    try {
        [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
        $output = & git -C $PSScriptRoot ls-files -z --cached --others --exclude-standard -- .agents/skills
        if ($LASTEXITCODE -ne 0) { throw 'git could not list the source files.' }
    } finally {
        [Console]::OutputEncoding = $encoding
    }
    $files = New-Object 'System.Collections.Generic.HashSet[string]' $paths
    foreach ($path in (($output -join "`n") -split "`0")) {
        if ($path) { [void]$files.Add($path.Substring('.agents/skills/'.Length)) }
    }
    , $files
}

# The manifest uses one portable relative path per line.
function Assert-SyncPath([string]$Relative) {
    if ($Relative -match '[\\:\r\n]' -or $Relative -match '(^|/)(\.{0,2})(/|$)' -or
        $Relative.Split('/')[0] -eq $manifestName) {
        throw "Invalid $manifestName path: unsafe or reserved name."
    }
}

# Lists source files as forward-slash paths relative to the skills directory.
function Get-SourceFiles([string]$From, [string]$Prefix) {
    foreach ($item in Get-ChildItem -LiteralPath $From -Force) {
        $relative = "$Prefix$($item.Name)"
        if ($item.Name -match $excluded) { $skipped.Add($relative); continue }
        Assert-SyncPath $relative
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.LinkType -eq 'HardLink') {
            throw "Refusing to sync a linked entry: $relative"
        }
        if ($item.PSIsContainer) {
            Get-SourceFiles $item.FullName "$relative/"
        } elseif ($null -ne $gitFiles -and -not $gitFiles.Contains($relative)) {
            $skipped.Add($relative)
        } else {
            $relative
        }
    }
}

function Get-Destination([string]$Relative) {
    $path = $Target
    $parts = $Relative.Split('/')
    for ($i = 0; $i -lt $parts.Count; $i++) {
        $path = Join-Path $path $parts[$i]
        $item = Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
        if (-not $item) { continue }
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.LinkType -eq 'HardLink') {
            throw "Refusing to sync a linked entry: $Relative"
        }
        if ($item.PSIsContainer -ne ($i -lt $parts.Count - 1)) {
            throw "File/directory conflict at $path"
        }
    }
    $path
}

function Assert-OrdinaryDirectory([string]$Path) {
    $parent = Split-Path -Parent $Path
    if ($parent) { Assert-OrdinaryDirectory $parent }
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($item -and (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint))) {
        throw "Expected an ordinary directory at $Path"
    }
}

function Get-Sha256([string]$Path) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($sha.ComputeHash([IO.File]::ReadAllBytes($Path))) -replace '-' }
    finally { $sha.Dispose() }
}

function Get-TargetHash([string]$Relative) {
    $path = Get-Destination $Relative
    if (Test-Path -LiteralPath $path) { Get-Sha256 $path }
}

function Assert-Unchanged([string]$Relative, $Before) {
    if ((Get-TargetHash $Relative) -ne $Before) {
        throw "Target changed during sync: $Relative. Review it and retry."
    }
}

function Assert-SourcePath($File) {
    Assert-OrdinaryDirectory (Split-Path -Parent $File.Source)
    $item = Get-Item -LiteralPath $File.Source -Force
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.LinkType -eq 'HardLink') {
        throw "Refusing to sync a linked entry: $($File.Relative)"
    }
    if ($item.PSIsContainer) { throw "File/directory conflict at $($File.Source)" }
}

function Assert-SourceHash($File, [string]$Path) {
    if ((Get-Sha256 $Path) -ne $File.Hash) {
        throw "Source changed during sync: $($File.Relative). Review it and retry."
    }
}

if ($Target -eq $source -or
    $Target.StartsWith("$source$([IO.Path]::DirectorySeparatorChar)", [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Choose a target outside the source skills directory.'
}

Assert-OrdinaryDirectory $source
Assert-OrdinaryDirectory $Target

$gitFiles = Get-GitFiles
$sourceFiles = @(Get-SourceFiles $source '')
$selected = $sourceFiles

if ($PSBoundParameters.ContainsKey('Skill')) {
    # "powershell -File" passes a,b as one string, so split on commas too.
    $names = @($Skill -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    $known = @($sourceFiles | Where-Object { $_ -match '^[^/]+/SKILL\.md$' } | ForEach-Object { $_.Split('/')[0] } | Select-Object -Unique)
    $unknown = @($names | Where-Object { $known -notcontains $_ })
    if (-not $names -or $unknown) { throw "Unknown skill: $($unknown -join ', ')" }
    # Shared notices live under sibling owners. Preserve their relative links.
    $selected = @($sourceFiles | Where-Object {
        -not $_.Contains('/') -or $names -contains $_.Split('/')[0] -or
        $_ -match '/(LICENSE(-MIT)?|LICENSING\.md|TRADEMARK\.md|NOTICE(\.md)?|[^/]+-LICENSE\.txt|licenses/[^/]+\.txt)$'
    })
}

# The manifest records what earlier runs wrote, one "<sha256> <path>" per line.
$manifestPath = Get-Destination $manifestName
$manifest = New-Object 'System.Collections.Generic.Dictionary[string,string]' $paths
$manifestHash = Get-TargetHash $manifestName
if ($manifestHash) {
    foreach ($line in [IO.File]::ReadAllLines($manifestPath)) {
        if ($line -notmatch '^([0-9A-F]{64}) (.+)$') {
            throw "Invalid $manifestName record. Preserve the file and check the target."
        }
        $hash, $relative = $Matches[1], $Matches[2]
        Assert-SyncPath $relative
        if ($manifest.ContainsKey($relative)) { throw "Invalid $manifestName duplicate path." }
        $manifest[$relative] = $hash
    }
}

$plan = @()
$updates = @()
$changed = @()
foreach ($relative in $selected) {
    $file = @{
        Relative = $relative
        Source = Join-Path $source $relative
        Destination = Get-Destination $relative
    }
    $file.Hash = Get-Sha256 $file.Source
    $file.Before = if (Test-Path -LiteralPath $file.Destination) { Get-Sha256 $file.Destination }
    if ($file.Before -eq $file.Hash) {
        $manifest[$relative] = $file.Hash
        continue
    }
    $plan += $file
    if (-not $file.Before) { continue }
    if ($manifest.ContainsKey($relative) -and $manifest[$relative] -eq $file.Before) {
        $updates += $relative
    } else {
        $changed += $relative
    }
}

$inSource = New-Object 'System.Collections.Generic.HashSet[string]' $paths
foreach ($relative in $sourceFiles) { [void]$inSource.Add($relative) }

foreach ($path in $skipped) { Write-Output "Skipped: $path" }
foreach ($path in @($manifest.Keys)) {
    if (-not (Test-Path -LiteralPath (Get-Destination $path))) {
        [void]$manifest.Remove($path)
    } elseif (-not $inSource.Contains($path)) {
        Write-Output "No longer in the source (not deleted): $path"
    }
}
# Older installs had no manifest. Surface competing entries without claiming ownership.
if (Test-Path -LiteralPath $Target) {
    foreach ($folder in Get-ChildItem -LiteralPath $Target -Directory -Force) {
        if ($folder.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
        $entry = "$($folder.Name)/SKILL.md"
        if (-not $inSource.Contains($entry) -and -not $manifest.ContainsKey($entry) -and
            (Test-Path -LiteralPath (Join-Path $folder.FullName 'SKILL.md') -PathType Leaf)) {
            Write-Output "Extra entry (not deleted): $entry"
        }
    }
}
if ($WhatIfPreference) {
    foreach ($path in $updates) { Write-Output "Would update: $path" }
}
$verb = if ($WhatIfPreference) { 'Would overwrite local changes (needs -Force)' }
    elseif ($Force) { 'Overwriting' } else { 'Changed at the target' }
foreach ($path in $changed) { Write-Output "${verb}: $path" }
if ($changed -and -not $Force -and -not $WhatIfPreference) {
    throw "Nothing was copied. $($changed.Count) target files would lose changes. Save them, or use -Force to overwrite."
}

if ($PSCmdlet.ShouldProcess($Target, "Sync $($plan.Count) skill files")) {
    # Prompting can take time. Revalidate the whole batch before the first write.
    Assert-OrdinaryDirectory $Target
    Assert-Unchanged $manifestName $manifestHash
    foreach ($file in $plan) {
        Assert-SourcePath $file
        Assert-SourceHash $file $file.Source
        Assert-Unchanged $file.Relative $file.Before
    }
    foreach ($file in $plan) {
        # Check the actual bytes to be installed without reopening the source after hashing.
        Assert-SourcePath $file
        $parent = Split-Path -Parent $file.Destination
        [void][IO.Directory]::CreateDirectory($parent)
        $staged = Join-Path $parent ([IO.Path]::GetRandomFileName())
        [IO.File]::Copy($file.Source, $staged)
        try {
            Assert-SourceHash $file $staged
            Assert-Unchanged $file.Relative $file.Before
            if ($file.Before) {
                [IO.File]::Replace($staged, $file.Destination, [NullString]::Value)
            } else {
                [IO.File]::Move($staged, $file.Destination)
            }
            $manifest[$file.Relative] = $file.Hash
        } finally {
            if ([IO.File]::Exists($staged)) { [IO.File]::Delete($staged) }
        }
    }
    [void][IO.Directory]::CreateDirectory($Target)
    $lines = [string[]]@($manifest.Keys | Sort-Object |
        ForEach-Object { "$($manifest[$_]) $_" })
    $tempManifest = Join-Path $Target ([IO.Path]::GetRandomFileName())
    try {
        [IO.File]::WriteAllLines($tempManifest, $lines)
        Assert-Unchanged $manifestName $manifestHash
        if ($manifestHash) {
            [IO.File]::Replace($tempManifest, $manifestPath, [NullString]::Value)
        } else {
            [IO.File]::Move($tempManifest, $manifestPath)
        }
    } finally {
        if ([IO.File]::Exists($tempManifest)) { [IO.File]::Delete($tempManifest) }
    }
    Write-Output "Synced $($plan.Count) skill files to $Target"
}
