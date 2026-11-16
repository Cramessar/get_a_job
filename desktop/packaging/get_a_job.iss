; Inno Setup script for the Windows installer. Run after PyInstaller has made dist\GetAJob\:
;   iscc /DAppVersion=0.1.0 desktop\packaging\get_a_job.iss
; Installs for the current user only, so no administrator password is needed.
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
; Never change AppId: Windows uses it to recognise an update of the same app.
AppId={{92EC6DE6-6D54-4F48-917D-CC81F3C39906}
AppName=Get a job
AppVersion={#AppVersion}
AppVerName=Get a job {#AppVersion}
AppPublisher=Get a job contributors
DefaultDirName={localappdata}\Programs\Get a job
DefaultGroupName=Get a job
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=lowest
OutputDir=..\..\dist
OutputBaseFilename=GetAJob-Setup-{#AppVersion}
SetupIconFile=app.ico
UninstallDisplayIcon={app}\GetAJob.exe
UninstallDisplayName=Get a job
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; An update closes the running app first.
CloseApplications=force

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the desktop"

[Files]
Source: "..\..\dist\GetAJob\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[InstallDelete]
; An update replaces the app's own files completely, so nothing from an older version is left behind.
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{autoprograms}\Get a job"; Filename: "{app}\GetAJob.exe"
Name: "{autodesktop}\Get a job"; Filename: "{app}\GetAJob.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\GetAJob.exe"; Description: "Open Get a job now"; Flags: nowait postinstall skipifsilent

; Your saved profile, answers and files live in %LOCALAPPDATA%\GetAJob and are kept when the app is
; uninstalled, so reinstalling brings them back. Delete that folder to remove them for good.
