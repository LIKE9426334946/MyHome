# Optional connected setup only. Gameplay, modelling and exports are offline.
[CmdletBinding()]
param([switch] $EngineOnly, [string] $Cache)
$ErrorActionPreference="Stop"
$Portable=Join-Path $PSScriptRoot "portable"
if (!$Cache) { $Cache=Join-Path $Portable "cache" }
New-Item -ItemType Directory -Force -Path $Portable,$Cache | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
function Get-VerifiedArchive {
    param([string] $Address,[string] $Digest)
    $dest = Join-Path $Cache ($Address.Split("/")[-1])
    $algorithm=if ($Digest.Length -eq 64) { "SHA256" } else { "SHA512" }
    if (!(Test-Path -LiteralPath $dest) -or (Get-FileHash -LiteralPath $dest -Algorithm $algorithm).Hash -ne $Digest) {
        $partial=$dest + ".part"
        Write-Host "Downloading $Address"
        & curl.exe --fail --location --retry 3 --continue-at - --output $partial $Address
        if ($LASTEXITCODE -ne 0) { throw "Download interrupted. Re-run SetupTools.cmd to resume." }
        if ((Get-FileHash -LiteralPath $partial -Algorithm $algorithm).Hash -ne $Digest) {
            throw "Digest mismatch for $partial. Inspect the file before retrying."
        }
        Move-Item -LiteralPath $partial -Destination $dest -Force
    }
    Write-Host "Verified $algorithm $dest"
    return $dest
}
function Install-HomeArchive {
    param([string] $Archive,[string] $Destination,[string] $Match)
    $zip=[IO.Compression.ZipFile]::OpenRead($Archive)
    try {
        $prefix=[IO.Path]::GetFullPath($Destination).TrimEnd('\')+'\'
        foreach ($entry in $zip.Entries) {
            if (!$entry.Name -or $entry.FullName -notmatch $Match) { continue }
            $rel=$entry.FullName -replace '^templates/', ''
            $path=[IO.Path]::GetFullPath((Join-Path $Destination $rel))
            if (!$path.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase)) { throw "Unexpected ZIP path" }
            [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path)) | Out-Null
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$path,$true)
        }
    } finally { $zip.Dispose() }
}
$release="https://github.com/godotengine/godot-builds/releases/download/4.6.1-stable"
$editor=Get-VerifiedArchive "$release/Godot_v4.6.1-stable_win64.exe.zip" "67c63291115c66ebe7145415b5aac235e1667e417d6cd3d1975848670a1d31cbfad111c8231cb53195bb62e6e4fde951d97aaca227736a94f93dcbf8f23b1fbb"
Install-HomeArchive $editor "$Portable/godot" '\.exe$'
New-Item -ItemType File -Force -Path "$Portable/godot/_sc_" | Out-Null
if (!$EngineOnly) {
    $tpz=Get-VerifiedArchive "$release/Godot_v4.6.1-stable_export_templates.tpz" "d80001711c07973b1fd3e88077ba99644e19db7c9e52627e16f38a2937879f809f94dbd8493936fb8204908bbc57a521d41173dce5208061fe4c99772490c541"
    Install-HomeArchive $tpz "$Portable/godot/editor_data/export_templates/4.6.1.stable" '^templates/windows_(debug|release)_x86_64(_console)?\.exe$'
    $blend=Get-VerifiedArchive "https://download.blender.org/release/Blender4.5/blender-4.5.6-windows-x64.zip" "4fa8b29737d7bf9d83e5c931d4dd7bb75c61fb26f82eb276c5eaec545d98907a"
    Install-HomeArchive $blend $Portable '^blender-4\.5\.6-windows-x64/'
}
Write-Host "Portable tools ready in $Portable"
