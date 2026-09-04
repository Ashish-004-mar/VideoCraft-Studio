; Inno Setup Script for VideoCraft Studio AI
#define MyAppName "VideoCraft Studio"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "VideoCraft AI"
#define MyAppURL "https://github.com/imanandvardhan/VideoCraft-Studio"
#define MyAppExeName "VideoCraftStudio.exe"

[Setup]
AppId={{E8B78129-C43A-4D78-95F8-B270C81F1A2B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=D:\Antigravity\AntiG_Down\installer_output
OutputBaseFilename=VideoCraftStudio_Setup
SetupIconFile=D:\Antigravity\AntiG_Down\videocraft_studio\app_icon.ico
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
Compression=lzma2/ultra64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "D:\Antigravity\AntiG_Down\videocraft_studio\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "D:\Antigravity\AntiG_Down\videocraft_studio\app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "D:\Antigravity\AntiG_Down\videocraft_studio\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\app_icon.ico"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\app_icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
