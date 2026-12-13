Unicode True
!include "MUI2.nsh"
!include "x64.nsh"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\PapertrailDesktop"
Name "Papertrail"
OutFile "${OUT}\Papertrail-Setup-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\Papertrail"
RequestExecutionLevel user
SetCompressor zlib
SetDatablockOptimize off

Icon "papertrail.ico"
!define MUI_ICON "papertrail.ico"
!define MUI_UNICON "papertrail.ico"
!define MUI_ABORTWARNING
!define MUI_PAGE_HEADER_TEXT "Install Papertrail"
!define MUI_PAGE_HEADER_SUBTEXT "Private search for your photos and documents"
!define MUI_DIRECTORYPAGE_TEXT_TOP "Includes offline photo search, text recognition and a private Python runtime. Setup will add Papertrail to your Start menu and desktop. Your library is stored separately."
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\Papertrail.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Papertrail in my browser"
!define MUI_FINISHPAGE_TEXT "Choose files or try the sample receipt. To stop Papertrail later, right-click the Papertrail icon near the Windows clock and choose Quit Papertrail."
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

!macro CheckRunning
  System::Call 'kernel32::OpenEventW(i 0x100000, i 0, w "Local\Papertrail.Desktop.Open") p.r0'
  StrCmp $0 0 done
    System::Call 'kernel32::CloseHandle(p r0)'
    MessageBox MB_OK "Quit Papertrail from the notification area near the clock, then try again." /SD IDOK
    Abort
  done:
!macroend

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "This installer requires 64-bit Windows." /SD IDOK
    Abort
  ${EndIf}
  !insertmacro CheckRunning
FunctionEnd

Function un.onInit
  !insertmacro CheckRunning
FunctionEnd

Section
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File "${STAGE}\Papertrail.exe"
  SetOutPath "$INSTDIR\runtime"
  SetOutPath "$INSTDIR\runtime\models"
  SetCompress off
  File /r "${STAGE}\runtime\models\*"
  SetCompress auto
  SetOutPath "$INSTDIR\runtime"
  File /r /x models--openai--clip-vit-base-patch32 /x __pycache__ /x *.pyc "${STAGE}\runtime\*"
  SetOutPath "$INSTDIR"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  IfSilent +3
  CreateShortcut "$SMPROGRAMS\Papertrail.lnk" "$INSTDIR\Papertrail.exe"
  CreateShortcut "$DESKTOP\Papertrail.lnk" "$INSTDIR\Papertrail.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "Papertrail"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\Papertrail.exe"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "0.2.0-beta"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\Papertrail.lnk"
  Delete "$DESKTOP\Papertrail.lnk"
  DeleteRegKey HKCU "${KEY}"
  Delete "$INSTDIR\Papertrail.exe"
  !include "${STAGE}\remove-files.nsh"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
