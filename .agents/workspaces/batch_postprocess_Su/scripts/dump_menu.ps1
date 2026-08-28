Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;

public static class BatchPostProcessMenuApi
{
    [DllImport("user32.dll")]
    public static extern IntPtr GetMenu(IntPtr hWnd);

    [DllImport("user32.dll")]
    public static extern IntPtr GetSubMenu(IntPtr hMenu, int nPos);

    [DllImport("user32.dll")]
    public static extern int GetMenuItemCount(IntPtr hMenu);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    public static extern int GetMenuString(
        IntPtr hMenu,
        uint uIDItem,
        StringBuilder lpString,
        int nMaxCount,
        uint uFlag);

    [DllImport("user32.dll")]
    public static extern uint GetMenuItemID(IntPtr hMenu, int nPos);
}
"@

$process = Get-Process -Name "aviutl2" -ErrorAction Stop |
    Where-Object { $_.MainWindowHandle -ne 0 } |
    Select-Object -First 1

$menu = [BatchPostProcessMenuApi]::GetMenu($process.MainWindowHandle)
$byPosition = 0x400

function Dump-Menu([IntPtr] $handle, [string] $prefix) {
    $count = [BatchPostProcessMenuApi]::GetMenuItemCount($handle)
    for ($index = 0; $index -lt $count; $index++) {
        $text = New-Object System.Text.StringBuilder 512
        [void][BatchPostProcessMenuApi]::GetMenuString(
            $handle,
            [uint32]$index,
            $text,
            $text.Capacity,
            $script:byPosition)

        $id = [BatchPostProcessMenuApi]::GetMenuItemID($handle, $index)
        $submenu = [BatchPostProcessMenuApi]::GetSubMenu($handle, $index)
        Write-Output "$prefix$index id=$id text=[$text]"

        if ($submenu -ne [IntPtr]::Zero) {
            Dump-Menu $submenu "$prefix$index/"
        }
    }
}

Dump-Menu $menu ""
