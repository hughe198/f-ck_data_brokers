param(
    [switch]$RemoveStartup
)

$ErrorActionPreference = 'Stop'
$startupFolder = [Environment]::GetFolderPath('Startup')
$shortcutPath = Join-Path $startupFolder 'Privacy Desk Dashboard.lnk'

if ($RemoveStartup) {
    if (Test-Path -LiteralPath $shortcutPath) {
        Remove-Item -LiteralPath $shortcutPath -Force
        Write-Output "Removed startup shortcut: $shortcutPath"
    } else {
        Write-Output 'The Privacy Desk startup shortcut is not installed.'
    }
    exit 0
}

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Get-Command python -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $python) {
    Add-Type -AssemblyName System.Windows.Forms
    [System.Windows.Forms.MessageBox]::Show(
        'Python was not found. Install Python or add it to PATH, then start this script again.',
        'Privacy Desk', 'OK', 'Error'
    ) | Out-Null
    exit 1
}

# Keep the source checkout importable without requiring a separate install.
$sourcePath = Join-Path $repoRoot 'src'
if ($env:PYTHONPATH) {
    $env:PYTHONPATH = "$sourcePath;$env:PYTHONPATH"
} else {
    $env:PYTHONPATH = $sourcePath
}

# Install a per-user startup shortcut. Remove it with: .\start-dashboard.ps1 -RemoveStartup
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = (Get-Command powershell.exe -CommandType Application).Source
$shortcut.Arguments = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + $MyInvocation.MyCommand.Path + '"'
$shortcut.WorkingDirectory = $repoRoot
$shortcut.Description = 'Start the local Privacy Desk dashboard and tray controls'
$iconPath = Join-Path $repoRoot 'src\fuck_data_brokers\web\privacy-desk.ico'
$shortcut.IconLocation = $iconPath + ',0'
$shortcut.Save()

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

function Open-Dashboard {
    $tabCondition = [System.Windows.Automation.PropertyCondition]::new(
        [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
        [System.Windows.Automation.ControlType]::TabItem
    )
    foreach ($browser in (Get-Process -Name chrome, msedge, firefox, brave -ErrorAction SilentlyContinue)) {
        if ($browser.MainWindowHandle -eq [IntPtr]::Zero) { continue }
        try {
            $window = [System.Windows.Automation.AutomationElement]::FromHandle($browser.MainWindowHandle)
            $tabs = $window.FindAll([System.Windows.Automation.TreeScope]::Descendants, $tabCondition)
            foreach ($tab in $tabs) {
                if ($tab.Current.Name -like '*Privacy Desk*' -or $tab.Current.Name -like '*Privacy Requests*') {
                    $pattern = $tab.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern)
                    $pattern.Select()
                    [void]$shell.AppActivate([int]$browser.Id)
                    return
                }
            }
            if ($browser.MainWindowTitle -match 'Privacy Desk|Privacy Requests') {
                [void]$shell.AppActivate([int]$browser.Id)
                return
            }
        } catch {
            # Browser UI Automation may be unavailable; try other open browsers, then open the URL.
        }
    }
    Start-Process 'http://127.0.0.1:8765'
}

$logFolder = Join-Path $env:LOCALAPPDATA 'PrivacyDesk'
New-Item -ItemType Directory -Path $logFolder -Force | Out-Null
$stdoutLog = Join-Path $logFolder 'dashboard.log'
$stderrLog = Join-Path $logFolder 'dashboard-error.log'
$dashboard = $null
$keepRunning = $true

try {
    $dashboard = Start-Process -FilePath $python.Source `
        -ArgumentList @('-m', 'fuck_data_brokers.web') `
        -WorkingDirectory $repoRoot `
        -WindowStyle Hidden `
        -RedirectStandardOutput $stdoutLog `
        -RedirectStandardError $stderrLog `
        -PassThru

    $menu = New-Object System.Windows.Forms.ContextMenuStrip
    $openItem = $menu.Items.Add('Open Privacy Desk')
    $openItem.Add_Click({ Open-Dashboard })
    $menu.Items.Add('-') | Out-Null
    $statusItem = $menu.Items.Add('Dashboard is running')
    $statusItem.Enabled = $false
    $stopItem = $menu.Items.Add('Stop server and quit')
    $stopItem.Add_Click({ $script:keepRunning = $false })

    $tray = New-Object System.Windows.Forms.NotifyIcon
    $tray.Icon = [System.Drawing.Icon]::new($iconPath)
    $tray.Text = 'Privacy Desk dashboard'
    $tray.ContextMenuStrip = $menu
    $tray.Visible = $true
    $tray.Add_DoubleClick({ Open-Dashboard })

    while ($keepRunning) {
        [System.Windows.Forms.Application]::DoEvents()
        if ($dashboard.HasExited) {
            $statusItem.Text = 'Dashboard stopped · check local logs'
            $tray.Text = 'Privacy Desk stopped · check logs'
        }
        Start-Sleep -Milliseconds 200
    }
} finally {
    if ($tray) {
        $tray.Visible = $false
        $tray.Dispose()
    }
    if ($menu) { $menu.Dispose() }
    if ($dashboard -and -not $dashboard.HasExited) {
        Stop-Process -Id $dashboard.Id -Force -ErrorAction SilentlyContinue
    }
}
