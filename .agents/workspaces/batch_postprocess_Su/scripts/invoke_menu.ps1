param(
    [Parameter(Mandatory = $true)]
    [uint32] $CommandId
)

Add-Type @"
using System;
using System.Runtime.InteropServices;

public static class BatchPostProcessCommandApi
{
    [DllImport("user32.dll")]
    public static extern bool PostMessage(
        IntPtr hWnd,
        uint message,
        IntPtr wParam,
        IntPtr lParam);
}
"@

$process = Get-Process -Name "aviutl2" -ErrorAction Stop |
    Where-Object { $_.MainWindowHandle -ne 0 } |
    Select-Object -First 1

$wmCommand = 0x0111
$sent = [BatchPostProcessCommandApi]::PostMessage(
    $process.MainWindowHandle,
    $wmCommand,
    [IntPtr]$CommandId,
    [IntPtr]::Zero)

if (-not $sent) {
    throw "Failed to post command $CommandId"
}

Write-Output "Posted command $CommandId to AviUtl2"
