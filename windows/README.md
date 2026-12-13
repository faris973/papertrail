# Build the Windows x64 installer

On Windows x64, use PowerShell 7.4 or newer and a clean Python 3.12 x64 virtual environment. From the repository root with that environment active, run the following with a new, short output path.

```powershell
./windows/build.ps1 -BuildDir C:\build\pt02
python tests/windows_smoke.py C:\build\pt02\stage C:\fixtures\IMG_001.jpg
```

The test expects the car fixture from [the fixture guide](../tests/FIXTURES.md). It imports into a temporary library, searches offline, restarts and searches again. Pass the installation folder instead of stage to test installed files.

The script uses the Windows .NET Framework compiler, portable NSIS 3.11, CPython's embedded archive and the CPU build of Torch. The pinned model files and embedded runtime are checked before packaging. Only files listed by the locked distributions, explicit app files, licenses and the checked model snapshot enter the package. Keep the build folder outside the repository. The installer is unsigned. For a new icon, run python windows/icon.py before building.
