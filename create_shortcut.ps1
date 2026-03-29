# Create desktop shortcut for Window Resizer
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$env:USERPROFILE\Desktop\Window Resizer.lnk")
$Shortcut.TargetPath = "python.exe"
$Shortcut.Arguments = "$PSScriptRoot\resizer.py"
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.IconLocation = "$PSScriptRoot\icon.ico,0"
$Shortcut.Description = "Window Resizer - Streaming Service Presets"
$Shortcut.Save()
Write-Host "Desktop shortcut created!"