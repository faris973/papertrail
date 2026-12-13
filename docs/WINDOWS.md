# Windows setup

Choose **Papertrail-Setup-x64.exe** in [the beta release](https://github.com/faris973/papertrail/releases/tag/v0.2.0-beta). The source ZIP is for developers. The download includes OCR, Python and the photo model. Unpacking can take a few minutes.

## First search

1. Choose **Try a sample receipt**. This adds a local example and highlights “warranty”. Choose **Read document** to see the matching text.
2. Clear the search. Use **Add files** to save a copy or **Connect folder** to leave originals in place. Start with a small folder. Imports include subfolders.
3. Choose **Import photo library** to skip documents. Try a photo of a car, then search for “car”. The model can take a minute to load.

## Troubleshooting

- **Unknown publisher warning** — This beta is unsigned. Use the repository release and compare its checksum to `Get-FileHash "$HOME\Downloads\Papertrail-Setup-x64.exe"` in PowerShell. Stop if they differ. Follow your computer's security policy.
- **No browser tab** — Double-click Papertrail near the clock. Check the hidden icons menu. If it exits, check `%LOCALAPPDATA%\Papertrail\startup.log`. A missing MSVCP140.dll may require the [Microsoft Visual C++ x64 runtime](https://aka.ms/vs/17/release/vc_redist.x64.exe). Redact personal paths before sharing logs.
- **Disconnected** — Open Papertrail from Start and use the new tab. The local address changes after a restart.
- **Updates and uninstall** — Quit from the notification area before running setup again or using Windows Settings → Apps → Installed apps → Papertrail → Uninstall. Your library stays on the computer, including uploaded copies.

## Switching from source

The desktop app starts with an empty library. Keep your existing project and its .papertrail folder as a backup. Reconnect your original folders in the desktop app. If you used Add files, the copies are in .papertrail/uploads under your old project. Connect that folder to index those copies in place.
