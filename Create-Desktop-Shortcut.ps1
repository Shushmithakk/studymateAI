# Create Desktop Shortcut for StudyMate AI
$desktopPath = [Environment]::GetFolderPath('Desktop')
$projectRoot = "C:\Users\Shushmitha\.gemini\antigravity\scratch\StudyMate-AI"
$targetBatch = Join-Path $projectRoot "Start-StudyMate.bat"
$shortcutPath = Join-Path $desktopPath "StudyMate AI.lnk"

$wsh = New-Object -ComObject WScript.Shell
$shortcut = $wsh.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $targetBatch
$shortcut.WorkingDirectory = $projectRoot
$shortcut.Description = "StudyMate AI - Intelligent Study Assistant Desktop Application"
$shortcut.IconLocation = "$env:SystemRoot\System32\shell32.dll,24"
$shortcut.Save()

Write-Host "Desktop shortcut created successfully at: $shortcutPath"
