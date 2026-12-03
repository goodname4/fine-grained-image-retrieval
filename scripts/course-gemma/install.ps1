$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
Set-Location -LiteralPath $root
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Invoke-Python {
    param([string]$Executable, [string[]]$Arguments)
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Python step failed with exit code $LASTEXITCODE. Check the output above, then run install.cmd again." }
}

function Get-CoursePython {
    $automaticRoot = Join-Path $env:LOCALAPPDATA 'Programs\Python\FGIR-Python314'
    $installedPython = Join-Path $automaticRoot 'python.exe'
    if (Test-Path -LiteralPath $installedPython -PathType Leaf) { return $installedPython }

    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        $pythonCheck = 'import sys; assert sys.maxsize > 2**32; print(sys.executable)'
        $found = & $launcher.Source -3.14 -c $pythonCheck 2>$null
        if ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $found -PathType Leaf)) { return $found }
    }

    Write-Host 'Downloading official Python 3.14.2 for Windows x64...'
    $installer = Join-Path $env:TEMP 'fgir-python-3.14.2-amd64.exe'
    $expected = '9DB919CEFE30A0051658C600A9912ACB0CD2B872AAF35842C9EC2BF401EFA848'
    if (!(Test-Path -LiteralPath $installer -PathType Leaf) -or (Get-FileHash -LiteralPath $installer).Hash -ne $expected) {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.14.2/python-3.14.2-amd64.exe' -OutFile $installer
    }
    if ((Get-FileHash -LiteralPath $installer).Hash -ne $expected) { throw 'Python installer failed its SHA-256 check.' }
    $setup = Start-Process -FilePath $installer -ArgumentList @('/quiet', 'InstallAllUsers=0', 'Include_launcher=0', 'Include_test=0', 'AssociateFiles=0', 'PrependPath=0', "TargetDir=`"$automaticRoot`"") -WindowStyle Hidden -Wait -PassThru
    if ($setup.ExitCode -ne 0 -or !(Test-Path -LiteralPath $installedPython -PathType Leaf)) {
        throw "Python installation failed with exit code $($setup.ExitCode)."
    }
    return $installedPython
}

try {
    if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'This course installer requires Windows x64.' }
    $env:PYTHONNOUSERSITE = '1'
    $env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
    $python = Join-Path $root '.venv-course\Scripts\python.exe'
    if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
        Write-Host '[1/4] Creating the local Python environment...'
        Invoke-Python (Get-CoursePython) @('-m', 'venv', (Join-Path $root '.venv-course'))
    }
    Write-Host '[2/4] Installing CPU inference and web dependencies...'
    Invoke-Python $python @('-m', 'pip', 'install', '--index-url', 'https://download.pytorch.org/whl/cpu', 'torch==2.11.0+cpu', 'torchvision==0.26.0+cpu')
    Invoke-Python $python @('-m', 'pip', 'install', '-r', (Join-Path $PSScriptRoot 'requirements.txt'))
    Invoke-Python $python @('-m', 'pip', 'check')
    Write-Host '[3/4] Preparing the pinned EmbeddingGemma 2 model...'
    Invoke-Python $python @((Join-Path $PSScriptRoot 'prepare.py'))
    Write-Host '[4/4] Preparing the verified 1,000-image demo gallery...'
    $env:PYTHONPATH = Join-Path $root 'src'
    Invoke-Python $python @((Join-Path $root 'scripts\prepare-course-assets.py'), '--gallery-only')
    Write-Host 'Setup complete. Double-click start-course-demo.cmd to open the live demo.'
    exit 0
} catch {
    Write-Host $_ -ForegroundColor Red
    exit 1
}
