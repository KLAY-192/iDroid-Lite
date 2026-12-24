[CmdletBinding()]
param(
    [string]$OutputPath = (Join-Path $PWD "c57-pro-readonly-inventory.txt")
)

$ErrorActionPreference = "Stop"

# Read-only inventory. This script never reboots the phone, requests root,
# changes settings, unlocks the bootloader, or writes to device partitions.

$adb = Get-Command "adb.exe" -ErrorAction SilentlyContinue
if (-not $adb) { $adb = Get-Command "adb" -ErrorAction SilentlyContinue }
if (-not $adb) {
    throw "Android Platform Tools (adb) were not found in PATH. Install Google's official Platform Tools, then run this script again."
}

$deviceLines = @(& $adb.Source devices 2>$null | Select-Object -Skip 1 | Where-Object { $_ -match "\S+\s+device$" })
if ($LASTEXITCODE -ne 0) { throw "adb could not list devices." }
if ($deviceLines.Count -ne 1) {
    throw "Connect exactly one Android phone, enable USB debugging, approve the computer prompt, and run again. No device data was changed."
}

function Read-DeviceValue([string]$Command) {
    $result = & $adb.Source shell $Command 2>$null
    if ($LASTEXITCODE -ne 0) { return "[unavailable]" }
    $value = ($result | Out-String).Trim()
    if ([string]::IsNullOrWhiteSpace($value)) { return "[empty or unavailable]" }
    return $value
}

$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add("OUKITEL C57 Pro - read-only device inventory")
$lines.Add("Collected: $(Get-Date -Format o)")
$lines.Add("Privacy: ADB serial, IMEI, phone number, account data and MAC addresses are not collected.")
$lines.Add("Safety: read-only commands only; no root, reboot, unlock, flash or partition writes.")
$lines.Add("")

$properties = @(
    "ro.product.manufacturer",
    "ro.product.brand",
    "ro.product.model",
    "ro.product.device",
    "ro.product.name",
    "ro.product.board",
    "ro.board.platform",
    "ro.hardware",
    "ro.boot.hardware",
    "ro.boot.board_id",
    "ro.boot.hardware.sku",
    "ro.boot.product.hardware.sku",
    "ro.bootloader",
    "ro.build.version.release",
    "ro.build.version.sdk",
    "ro.build.version.security_patch",
    "ro.build.version.incremental",
    "ro.product.cpu.abi",
    "ro.product.cpu.abilist",
    "ro.config.low_ram",
    "ro.boot.slot_suffix",
    "ro.boot.flash.locked",
    "ro.boot.verifiedbootstate",
    "ro.boot.vbmeta.device_state"
)

$lines.Add("=== Android properties (allow-listed; no serial identifiers) ===")
foreach ($property in $properties) {
    $value = Read-DeviceValue "getprop $property"
    $lines.Add("$property=$value")
}

$lines.Add("")
$lines.Add("=== Kernel ===")
$lines.Add("uname -a: $(Read-DeviceValue 'uname -a')")
$lines.Add("kernel version: $(Read-DeviceValue 'cat /proc/version')")

$lines.Add("")
$lines.Add("=== Device tree identity ===")
$lines.Add("model: $(Read-DeviceValue "cat /proc/device-tree/model 2>/dev/null | tr '\000' ' '")")
$lines.Add("compatible: $(Read-DeviceValue "cat /proc/device-tree/compatible 2>/dev/null | tr '\000' ' '")")

$lines.Add("")
$lines.Add("=== Memory and page size ===")
$lines.Add("MemTotal: $(Read-DeviceValue "grep '^MemTotal:' /proc/meminfo")")
$lines.Add("page size: $(Read-DeviceValue 'getconf PAGE_SIZE')")

$lines.Add("")
$lines.Add("=== Read-only partition label inventory (names only) ===")
$lines.Add("/dev/block/by-name: $(Read-DeviceValue 'ls -1 /dev/block/by-name 2>/dev/null')")
$lines.Add("/dev/block/bootdevice/by-name: $(Read-DeviceValue 'ls -1 /dev/block/bootdevice/by-name 2>/dev/null')")

$lines.Add("")
$lines.Add("=== GPU / graphics properties ===")
$lines.Add("EGL vendor: $(Read-DeviceValue 'getprop ro.hardware.egl')")
$lines.Add("Vulkan implementation: $(Read-DeviceValue 'getprop ro.hardware.vulkan')")
$lines.Add("GPU sysfs class entries: $(Read-DeviceValue 'ls -1 /sys/class/kgsl 2>/dev/null; ls -1 /sys/class/misc 2>/dev/null')")

$lines.Add("")
$lines.Add("=== End of report ===")
$lines.Add("Review the report before sharing it. It is designed to omit personal identifiers, but check the contents yourself.")

$parent = Split-Path -Parent $OutputPath
if ($parent -and -not (Test-Path $parent)) {
    New-Item -ItemType Directory -Path $parent -Force | Out-Null
}
$lines | Set-Content -Path $OutputPath -Encoding UTF8
Write-Host "Read-only inventory saved to: $OutputPath"
Write-Host "No settings or partitions on the phone were changed."
