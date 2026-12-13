# Run with PowerShell 7 from a clean Python 3.12 x64 virtual environment.
param([Parameter(Mandatory)][string]$BuildDir)
$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $true
$root = (Resolve-Path "$PSScriptRoot\..").Path
$build = (New-Item -ItemType Directory -Path $BuildDir).FullName
$stage = "$build\stage"
$env:PAPERTRAIL_MODELS = "$build\cache"
Invoke-WebRequest https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip -OutFile "$build\python.zip"
Invoke-WebRequest https://downloads.sourceforge.net/project/nsis/NSIS%203/3.11/nsis-3.11.zip -OutFile "$build\nsis.zip"
if ((Get-FileHash "$build\nsis.zip").Hash -ne 'C7D27F780DDB6CFFB4730138CD1591E841F4B7EDB155856901CDF5F214394FA1') {
    throw 'NSIS download checksum did not match'
}
Expand-Archive -LiteralPath "$build\nsis.zip" -DestinationPath $build
python -m pip install --only-binary=:all: --index-url https://download.pytorch.org/whl/cpu torch==2.15.0+cpu --no-deps
python -m pip install --only-binary=:all: -r "$PSScriptRoot\requirements.lock"
python "$root\vision.py"
python "$PSScriptRoot\stage.py" "$build\python.zip" "$stage\runtime"
python "$PSScriptRoot\finish.py" $stage
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /platform:x64 "/win32icon:$PSScriptRoot\papertrail.ico" "/out:$stage\Papertrail.exe" "$PSScriptRoot\Launcher.cs"
& "$build\nsis-3.11\makensis.exe" /V2 "/DSTAGE=$stage" "/DOUT=$build" "$PSScriptRoot\setup.nsi"
Get-FileHash "$build\Papertrail-Setup-x64.exe"
