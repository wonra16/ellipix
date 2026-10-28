; Ellipix installer hooks. The person's data lives in %LOCALAPPDATA%\Ellipix (veri, config, choices) and is never
; touched here: uninstalling removes the program files only. Before files are replaced or removed, the desk this
; program runs is stopped (its python.exe would otherwise hold them open).
; Before the rename (RotaHQ -> Ellipix, 0.3.x) the program file was RotaHQ.exe and the bundled desk lived in
; $INSTDIR\RotaHQ: an update stops what runs from there too, moves the shortcuts over and takes the old program parts.

!macro Ellipix_Stop
  IfFileExists "$INSTDIR\Ellipix\python\python.exe" 0 +2
    nsExec::Exec '"$INSTDIR\Ellipix\python\python.exe" -I "$INSTDIR\Ellipix\app\masaustu\masaustu.pyc" dur'
  IfFileExists "$INSTDIR\RotaHQ\python\python.exe" 0 +2
    nsExec::Exec '"$INSTDIR\RotaHQ\python\python.exe" -I "$INSTDIR\RotaHQ\app\masaustu\masaustu.pyc" dur'
  ; anything else still running from this program (the agent bridge, a desk started outside the app) holds its
  ; files open too: 23 Eki the installer stopped on a locked python .pyd. Only processes run from this folder.
  nsExec::Exec `powershell -NoProfile -NonInteractive -Command "Get-CimInstance Win32_Process | Where-Object { $$_.ExecutablePath -like '$INSTDIR\Ellipix\*' -or $$_.ExecutablePath -like '$INSTDIR\RotaHQ\*' -or $$_.ExecutablePath -eq '$INSTDIR\RotaHQ.exe' } | ForEach-Object { Stop-Process -Id $$_.ProcessId -Force -ErrorAction SilentlyContinue }"`
  Sleep 800
!macroend

; One shortcut of before the rename: an Ellipix one takes its place (an update makes no shortcuts of its own, so
; without this the person would be left with none), then the old one goes.
!macro Ellipix_MoveShortcut OLD NEW
  ${If} ${FileExists} "${OLD}"
    ${IfNot} ${FileExists} "${NEW}"
      CreateShortcut "${NEW}" "$INSTDIR\${MAINBINARYNAME}.exe"
      !insertmacro SetLnkAppUserModelId "${NEW}"
    ${EndIf}
    Delete "${OLD}"
  ${EndIf}
!macroend

!macro NSIS_HOOK_PREINSTALL
  ; Tauri's per-user default is $LOCALAPPDATA\Ellipix, which is the desk's DATA folder (apps/desk/yerel/runtime.py):
  ; program files go to $LOCALAPPDATA\Programs\Ellipix instead, so the two never mix (a folder the person picked stays)
  ; (a copy installed before the rename keeps its folder, Programs\RotaHQ: the registry key brings $INSTDIR back)
  StrCmp $INSTDIR "$LOCALAPPDATA\Ellipix" 0 +3
    StrCpy $INSTDIR "$LOCALAPPDATA\Programs\Ellipix"
    SetOutPath $INSTDIR
  StrCmp $INSTDIR "$LOCALAPPDATA\RotaHQ" 0 +3
    StrCpy $INSTDIR "$LOCALAPPDATA\Programs\RotaHQ"
    SetOutPath $INSTDIR
  !insertmacro Ellipix_Stop
!macroend

!macro NSIS_HOOK_POSTINSTALL
  ${If} ${FileExists} "$SMPROGRAMS\RotaHQ\RotaHQ.lnk"
    CreateDirectory "$SMPROGRAMS\Ellipix"
  ${EndIf}
  !insertmacro Ellipix_MoveShortcut "$SMPROGRAMS\RotaHQ\RotaHQ.lnk" "$SMPROGRAMS\Ellipix\Ellipix.lnk"
  RMDir "$SMPROGRAMS\RotaHQ"
  !insertmacro Ellipix_MoveShortcut "$SMPROGRAMS\RotaHQ.lnk" "$SMPROGRAMS\Ellipix.lnk"
  !insertmacro Ellipix_MoveShortcut "$DESKTOP\RotaHQ.lnk" "$DESKTOP\Ellipix.lnk"
  ; a taskbar pin keeps its place: its shortcut is pointed at the new program file (the old one is gone)
  ${If} ${FileExists} "$APPDATA\Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar\RotaHQ.lnk"
    !insertmacro SetShortcutTarget "$APPDATA\Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar\RotaHQ.lnk" "$INSTDIR\${MAINBINARYNAME}.exe"
  ${EndIf}
  ; the bundled desk of before the rename: only its own program parts, and only once the new one is in place
  ${If} ${FileExists} "$INSTDIR\Ellipix\app\*.*"
    RMDir /r "$INSTDIR\RotaHQ\app"
    RMDir /r "$INSTDIR\RotaHQ\python"
    RMDir /r "$INSTDIR\RotaHQ\node"
    RMDir /r "$INSTDIR\RotaHQ\packages"
    Delete "$INSTDIR\RotaHQ\RotaHQ.cmd"
    Delete "$INSTDIR\RotaHQ\RotaHQ-Baglan.cmd"
    Delete "$INSTDIR\RotaHQ\RotaHQ-Paketi-Geri-Al.cmd"
    Delete "$INSTDIR\RotaHQ\BENI-OKU.txt"
    Delete "$INSTDIR\RotaHQ\surum.json"
    RMDir "$INSTDIR\RotaHQ"
  ${EndIf}
!macroend

!macro NSIS_HOOK_PREUNINSTALL
  !insertmacro Ellipix_Stop
  ; "Undo" for every agent app (Tur 2a step 4): our entry, its key (to the archive), skills, sub-agents and hooks.
  ; Their settings files keep everything else; nothing is deleted (archive under ~\.ellipix\archive).
  ; the per-user folder: Ellipix, or RotaHQ on a computer whose desk has not opened since the rename
  StrCpy $R9 "$LOCALAPPDATA\Ellipix"
  IfFileExists "$LOCALAPPDATA\Ellipix\*.*" +2 0
    StrCpy $R9 "$LOCALAPPDATA\RotaHQ"
  IfFileExists "$INSTDIR\Ellipix\node\node.exe" 0 +2
    nsExec::Exec '"$INSTDIR\Ellipix\node\node.exe" "$INSTDIR\Ellipix\packages\connect\bin\ellipix.mjs" disconnect --client claude,claude-desktop,codex,cursor,gemini,opencode --skills --home "$R9"'

  ; the start-at-login shortcut points at this program: it goes with it (a setting, not data; RotaHQ.cmd before)
  Delete "$APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\Ellipix.cmd"
  Delete "$APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\RotaHQ.cmd"
!macroend
