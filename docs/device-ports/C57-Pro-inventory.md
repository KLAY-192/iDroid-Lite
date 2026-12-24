# C57 Pro read-only inventory

This repository includes a small Windows PowerShell helper to collect the exact board and kernel identifiers needed for the OUKITEL C57 Pro port investigation.

## Run

1. Install Google's Android Platform Tools so `adb` is available in PowerShell.
2. Connect the C57 Pro to the PC with USB debugging enabled and approve the computer.
3. From the repository root, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\collect-c57-pro-inventory.ps1
```

The script writes `c57-pro-readonly-inventory.txt` in the current folder.

## What it collects

- Allow-listed Android properties for manufacturer/model/product/device, SoC/board, Android build, ABI, slot and boot verification state.
- Kernel version and uname.
- Device-tree model and compatible strings.
- Total memory and page size.
- Partition **labels only**, not partition contents.
- A small set of GPU/graphics properties.

It intentionally does not collect ADB serial, IMEI, phone number, MAC addresses, account data, photos, messages, or app data.

## Safety properties

The script only invokes read-only `adb shell` commands. It does not request root, reboot the phone, unlock the bootloader, change settings, read partition contents, or write to any partition. It does not use fastboot.

If the report contains an unexpected personal identifier, remove that line before sharing it. The report is evidence for identifying the exact board and matching kernel; it is not permission to flash anything.
