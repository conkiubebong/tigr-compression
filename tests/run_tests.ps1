# Run the tigr-compression tests from a clean checkout.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File tests/run_tests.ps1 [-Daomai PATH] [-Differential] [-Rust]
#
# Needs sibling checkouts of tigr-deflate, tigr-base64 and tigr-bytesutil. -Differential also builds the Go reference from
# ../tigr-deflate/tests/reference, decodes Go's zlib and gzip files with the Tigr streaming and one-shot decoders and has
# Go verify the Tigr output (plus the gzip header fields with tests/reference/gzhdr). -Rust repeats it against C zlib.
param([string]$Daomai = $(if ($env:DAOMAI) { $env:DAOMAI } else { 'daomai' }), [switch]$Differential, [switch]$Rust)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$parent = Split-Path $root -Parent
$work = Join-Path ([IO.Path]::GetTempPath()) 'tigr-compression-tests'
New-Item -ItemType Directory -Force $work | Out-Null
$paths = @('--path', $root)
foreach ($sibling in 'tigr-deflate', 'tigr-base64', 'tigr-bytesutil') {
    $dir = Join-Path $parent $sibling
    if (Test-Path $dir) { $paths += @('--path', $dir) }
}
$paths += @('--path', (Join-Path $parent 'tigr-bytesutil\bytes_utils\exports'))
$exe = if ($IsLinux) { '' } else { '.exe' }
function Build-Run([string]$Source, [string[]]$Arguments = @()) {
    $out = Join-Path $work ([IO.Path]::GetFileNameWithoutExtension($Source) + $exe)
    & $Daomai build (Join-Path $root $Source) @paths --release -o $out
    if ($LASTEXITCODE -ne 0) { throw "build failed: $Source" }
    & $out @Arguments
    if ($LASTEXITCODE -ne 0) { throw "test failed: $Source" }
}
Build-Run 'tests\test_compression.tg'
Build-Run 'tests\probe.tg'
if ($Differential -or $Rust) {
    $reference = Join-Path $parent 'tigr-deflate\tests\reference'
    $corpus = Join-Path $work 'corpus'
    $zref = Join-Path $work ('zref-go' + $exe)
    Push-Location (Join-Path $reference 'go\zref'); go build -o $zref .; Pop-Location
    $gzhdr = Join-Path $work ('gzhdr' + $exe)
    Push-Location (Join-Path $root 'tests\reference\gzhdr'); go build -o $gzhdr .; Pop-Location
    & $zref corpus $corpus
    & $zref ref $corpus (Join-Path $work 'ref-go')
    Build-Run 'tests\differential.tg' @('decode', $corpus, (Join-Path $work 'ref-go'))
    $ours = Join-Path $work 'ours'
    New-Item -ItemType Directory -Force $ours | Out-Null
    Build-Run 'tests\differential.tg' @('encode', $corpus, $ours)
    & $zref check $corpus $ours (Join-Path $work 'ref-go') | Select-Object -Last 1
    if ($LASTEXITCODE -ne 0) { throw 'Go could not decode Tigr output' }
    $fields = & $gzhdr (Join-Path $ours 'hdr_fields.gz')
    if ($fields -ne 'name=name.txt comment=a comment mtime=1700000000 os=3 body=payload') { throw "gzip header fields differ: $fields" }
    'gzip header fields read back by Go: ok'
    if ($Rust) {
        Push-Location (Join-Path $reference 'rust\zref')
        cargo build --release --target-dir (Join-Path $work 'rust-target')
        Pop-Location
        $rz = Join-Path $work ('rust-target\release\zref' + $exe)
        & $rz ref $corpus (Join-Path $work 'ref-rust')
        Build-Run 'tests\differential.tg' @('decode', $corpus, (Join-Path $work 'ref-rust'))
        & $rz check $corpus $ours (Join-Path $work 'ref-rust') | Select-Object -Last 1
        if ($LASTEXITCODE -ne 0) { throw 'zlib could not decode Tigr output' }
    }
}
'all tigr-compression tests passed'
