# download-server-mods.ps1 — 服务端 mod 清单驱动的一键下载/校验脚本
# 用法: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\download-server-mods.ps1 [-ModsDir <目录>] [-Manifest <清单>]
# 依赖: Windows 10+ 自带 curl.exe（本机 PowerShell 的 Invoke-WebRequest/TLS 损坏，不使用 PS 网络栈）
# 数据源: server-mods-manifest.txt（格式: 文件名 | SHA1 | 来源，来源为 Modrinth: <slug> 或 手动下载）
# 行为:
#   1. 逐行读清单；jar 已存在且 SHA1 匹配 -> 跳过
#   2. Modrinth 项: curl.exe 下载到临时文件 -> 校验 SHA1 -> 不符即删除并报错
#   3. 手动下载项: 优先从仓库自带 manual-mods\server\ 复制（按文件名匹配 + SHA1 校验），仍缺失才警告
# 本脚本不改动 mods/ 中已存在且校验通过的 jar。
param(
    [string]$ModsDir = (Join-Path (Split-Path -Parent $PSScriptRoot) 'mods'),
    [string]$Manifest = (Join-Path $PSScriptRoot 'server-mods-manifest.txt')
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8

if (-not (Test-Path -LiteralPath $Manifest)) { throw "找不到清单: $Manifest" }
if (-not (Get-Command curl.exe -ErrorAction SilentlyContinue)) { throw "找不到 curl.exe（Windows 10+ 自带）" }
if (-not (Test-Path -LiteralPath $ModsDir)) {
    New-Item -ItemType Directory -Force -Path $ModsDir | Out-Null
    Write-Host "已创建目标目录: $ModsDir"
}
Write-Host "目标目录: $ModsDir"
Write-Host "清单: $Manifest"

$skipped = 0; $downloaded = 0; $failed = 0; $manualMissing = 0; $manualCopied = 0
$repoRoot = Split-Path -Parent $PSScriptRoot
$manualList = @()

foreach ($raw in (Get-Content -LiteralPath $Manifest -Encoding UTF8)) {
    $line = $raw.Trim()
    if ([string]::IsNullOrWhiteSpace($line) -or $line.StartsWith('#')) { continue }
    $parts = $line -split '\s*\|\s*'
    if ($parts.Count -lt 3) { Write-Warning "清单行格式异常，跳过: $line"; continue }
    $name = $parts[0].Trim()
    $sha1 = $parts[1].Trim().ToLower()
    $source = $parts[2].Trim()
    $dest = Join-Path $ModsDir $name

    # 已存在且 SHA1 匹配 -> 跳过
    if (Test-Path -LiteralPath $dest) {
        $actual = (Get-FileHash -LiteralPath $dest -Algorithm SHA1).Hash.ToLower()
        if ($actual -eq $sha1) { Write-Host "SKIP  $name  (SHA1 匹配)"; $skipped++; continue }
        Write-Warning "已存在但 SHA1 不符: $name (期望 $sha1，实际 $actual)，将重新下载覆盖"
    }

    # 手动下载项 -> 优先从仓库自带 manual-mods\server\ 复制（按文件名匹配 + SHA1 校验），找不到才警告
    if ($source -like '手动下载*') {
        $bundled = Join-Path $repoRoot "manual-mods\server\$name"
        if (Test-Path -LiteralPath $bundled) {
            $bundledSha = (Get-FileHash -LiteralPath $bundled -Algorithm SHA1).Hash.ToLower()
            if ($bundledSha -eq $sha1) {
                Copy-Item -LiteralPath $bundled -Destination $dest -Force
                Write-Host "COPY  $name  (来自仓库 manual-mods\server\)"
                $manualCopied++
                continue
            }
            Write-Warning "仓库自带手动 jar SHA1 不符: $name (期望 $sha1，实际 $bundledSha)"
        }
        Write-Warning "MANUAL $name  $source"
        $manualList += "$name  ($source)"
        $manualMissing++
        continue
    }

    # Modrinth 项 -> version_file API 按 SHA1 反查真实下载地址
    if ($source -notlike 'Modrinth:*') { Write-Warning "未知来源，跳过: $name [$source]"; continue }
    $tmpJson = Join-Path $env:TEMP "servermods_$sha1.json"
    $tmpJar = Join-Path $env:TEMP "servermods_$sha1.jar"
    & curl.exe -s -L --max-time 60 -o $tmpJson "https://api.modrinth.com/v2/version_file/$sha1`?algorithm=sha1"
    $info = $null
    try { $info = [IO.File]::ReadAllText($tmpJson) | ConvertFrom-Json } catch { }
    if (-not $info -or -not $info.files -or $info.files.Count -eq 0) {
        Write-Warning "API 未返回下载地址: $name (SHA1 $sha1)，请检查清单来源或网络"
        $failed++
        Remove-Item -LiteralPath $tmpJson -Force -ErrorAction SilentlyContinue
        continue
    }
    $file = $info.files | Where-Object { $_.hashes.sha1 -eq $sha1 } | Select-Object -First 1
    if (-not $file) { $file = $info.files | Where-Object { $_.primary } | Select-Object -First 1 }
    if (-not $file) { $file = $info.files[0] }
    $url = $file.url
    Write-Host "GET   $name  <- $url"
    & curl.exe -s -L --retry 2 -m 600 -o $tmpJar $url
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $tmpJar)) {
        Write-Warning "下载失败: $name (curl exit $LASTEXITCODE)"
        $failed++
        Remove-Item -LiteralPath $tmpJson,$tmpJar -Force -ErrorAction SilentlyContinue
        continue
    }
    $got = (Get-FileHash -LiteralPath $tmpJar -Algorithm SHA1).Hash.ToLower()
    if ($got -ne $sha1) {
        Write-Warning "SHA1 不符，删除临时文件: $name (期望 $sha1，实际 $got)"
        Remove-Item -LiteralPath $tmpJson,$tmpJar -Force -ErrorAction SilentlyContinue
        $failed++
        continue
    }
    Move-Item -LiteralPath $tmpJar -Destination $dest -Force
    Remove-Item -LiteralPath $tmpJson -Force -ErrorAction SilentlyContinue
    Write-Host "OK    $name  (SHA1 校验通过)"
    $downloaded++
}

Write-Host ""
Write-Host "==== 汇总 ===="
Write-Host "跳过(已存在且匹配): $skipped"
Write-Host "新下载并校验通过: $downloaded"
Write-Host "失败: $failed"
Write-Host "手动项从仓库自带目录复制: $manualCopied"
Write-Host "手动下载缺失(需人工处理): $manualMissing"
if ($manualList.Count -gt 0) {
    Write-Host "---- 需人工下载的条目 ----"
    $manualList | ForEach-Object { Write-Host "  $_" }
    Write-Host "提示: FTB 系见 https://www.curseforge.com/minecraft/mc-mods/ftb-library-neoforge 等官方页；"
    Write-Host "      女仆相关(feastwineallgone / kitsunes-vintage / laowu_maid / maiduuidfix / Promaid)见原发布页；"
    Write-Host "      下载后放入 $ModsDir 并核对清单 SHA1；或放入仓库 manual-mods\server\ 供脚本自动复制。"
}
if ($failed -gt 0) { exit 2 }
