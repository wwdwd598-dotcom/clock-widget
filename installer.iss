[Setup]
AppName=Clock Widget
AppVersion=1.0
AppPublisher=Clock Widget
DefaultDirName={autopf}\ClockWidget
DefaultGroupName=Clock Widget
OutputDir=Output
OutputBaseFilename=ClockWidget-Setup
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\ClockWidget.exe
Compression=lzma
SolidCompression=yes
PrivilegesRequired=lowest

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Files]
Source: "dist\ClockWidget.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Clock Widget"; Filename: "{app}\ClockWidget.exe"
Name: "{autodesktop}\Clock Widget"; Filename: "{app}\ClockWidget.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ClockWidget.exe"; Description: "Launch Clock Widget"; Flags: nowait postinstall skipifsilent
