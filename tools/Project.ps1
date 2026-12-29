[CmdletBinding()]
param(
    [ValidateSet("Play","Models","Check","Export","Editor","Benchmark","CheckUI","Import")]
    [string] $Task = "Play",
    [string] $Godot = $env:GODOT_EXE,
    [string] $Blender = $env:BLENDER_EXE,
    [string[]] $Assets = @()
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Root

function Resolve-HomeBinary {
    param([string] $ExplicitPath, [string[]] $Candidates, [string] $ToolName)
    if ($ExplicitPath) { $Candidates = @($ExplicitPath) }
    foreach ($candidate in $Candidates) {
        if (!$candidate) { continue }
        $command = Get-Command $candidate -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($command) { return $command.Source }
        $file = Get-Item -Path $candidate -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
        if ($file -and !$file.PSIsContainer) { return $file.FullName }
    }
    if ($ExplicitPath) { throw "$ToolName not found at $ExplicitPath" }
    return $null
}

function Invoke-HomeTool {
    param([string] $Program, [string[]] $Arguments)
    Write-Host "> $Program $Arguments"
    & $Program @Arguments | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with code $LASTEXITCODE" }
}

$local = @{}
if (Test-Path -LiteralPath tools/paths.local.json) {
    $local = Get-Content -LiteralPath tools/paths.local.json -Raw -Encoding UTF8 | ConvertFrom-Json
}
$Godot = Resolve-HomeBinary $Godot @(
    "tools/portable/godot/Godot_v4.6.1-stable_win64_console.exe",
    $local.godot,"godot_console.exe","godot.exe","godot4.exe","Godot_v4.6.1-stable_win64_console.exe",
    "$env:ProgramFiles/Godot/Godot_v4.6.1-stable_win64_console.exe"
) "Godot"
if ($Task -eq "Models") {
    $Blender = Resolve-HomeBinary $Blender @(
        "tools/portable/blender-4.5.6-windows-x64/blender.exe",
        $local.blender,"$env:ProgramFiles/Blender Foundation/Blender 4.5/blender.exe","blender.exe"
    ) "Blender"
    if (!$Blender) { throw "Set BLENDER_EXE or run SetupTools.cmd first." }
    $modelArgs = @("--background","--factory-startup","--python-exit-code","1","--python","modeling/build.py","--") + $Assets
    Invoke-HomeTool $Blender $modelArgs
    if (!$Godot) { Write-Host "Models built. Open project.godot in Godot 4.6.1 to import."; exit 0 }
}
if (!$Godot) { throw "Set GODOT_EXE or run SetupTools.cmd first." }
if ($Task -eq "Editor") {
    Invoke-HomeTool $Godot @("--path",".","--editor")
    exit 0
}
Invoke-HomeTool $Godot @("--headless","--path",".","--import")
switch ($Task) {
    "Play" { Invoke-HomeTool $Godot @("--path",".") }
    "Check" {
        foreach ($case in @("walkthrough","physics","interface","weather")) {
            Invoke-HomeTool $Godot @("--headless","--path",".","--fixed-fps","60","--script","res://tests/$case.gd","--","--qa")
        }
        Invoke-HomeTool $Godot @("--headless","--path",".","--fixed-fps","60","--script","res://tests/walkthrough.gd","--","--qa","--snow-full")
    }
    "CheckUI" {
        Invoke-HomeTool $Godot @("--path",".","--script","res://tests/interface.gd","--","--qa")
        Invoke-HomeTool $Godot @("--path",".","--fixed-fps","60","--script","res://tests/snow_render.gd","--","--qa")
    }
    "Export" {
        New-Item -ItemType Directory -Path build -Force | Out-Null
        Invoke-HomeTool $Godot @("--headless","--path",".","--export-release","Windows Desktop","build/MyHome.exe")
        if (!(Test-Path -LiteralPath build/MyHome.exe)) { throw "Missing build/MyHome.exe" }
        Write-Host "Built $Root\build\MyHome.exe"
    }
    "Benchmark" {
        Invoke-HomeTool $Godot @("--path",".","--disable-vsync","--","--benchmark","--long")
    }
}
