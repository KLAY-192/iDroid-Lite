# C57 Pro read-only inventory

This repository includes a small Windows PowerShell helper to collect the exact board and kernel identifiers needed for the OUKITEL C57 Pro port investigation. A first handset capture was also supplied directly from Termux; see below.

## Run the Windows helper

1. Install Google's Android Platform Tools so `adb` is available in PowerShell.
2. Connect the C57 Pro to the PC with USB debugging enabled and approve the computer.
3. From the repository root, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\\tools\\collect-c57-pro-inventory.ps1
```

The script writes `c57-pro-readonly-inventory.txt` in the current folder.

## First handset capture (Termux, user-provided)

The following values were reported by the handset:

| Property | Observed value |
|---|---|
| Manufacturer / model | OUKITEL / C57 Pro |
| Product device | `C57_Pro` |
| `ro.product.board` | `s9863a1h10` |
| `ro.board.platform` | `sp9863a` |
| `ro.hardware` | `s9863a1h10` |
| Android | 14, API 34 |
| Primary ABI | `arm64-v8a` |
| Kernel | `5.15.123-android13-8-00042-g3c19baf38bc8-ab11190960` |
| Memory visible in `/proc/meminfo` | 3,902,284 kB |
| EGL hardware property | `powervr` |
| OpenGL ES property | `196610` (reported property value; not a GPU model) |
| Boot slot | `_b` |
| Verified Boot state | `green` |
| Bootloader lock property | `1` |

The capture did not expose `/proc/device-tree/model` or `/proc/device-tree/compatible` to the Termux process. Therefore the exact device-tree compatible string is still unknown.

## Interpretation and source matching

- `sp9863a` identifies the Unisoc SC9863A platform family. The reported board string `s9863a1h10` is a useful search key, but it is not by itself proof that this handset uses a particular public reference-board DTS.
- Mainline Linux contains a generic `sp9863a-1h10.dts` reference board file with compatible strings `sprd,sp9863a-1h10` and `sprd,sc9863a`. This is SoC/reference-board evidence only; it has not been verified as the OUKITEL C57 Pro's actual board description: https://github.com/torvalds/linux/blob/master/arch/arm64/boot/dts/sprd/sp9863a-1h10.dts
- Public code search finds the `s9863a1h10` label in device trees/build configurations for multiple other products. That demonstrates the label is not unique to this OUKITEL model; those device trees must not be copied as if they were C57 Pro support.
- Searching the exact kernel build suffix did not identify a C57 Pro kernel source. The same release string appears in a public report for a different Unisoc platform, which reinforces that the version string alone is not a reliable source match.
- The running kernel reports an Android 13-based 5.15.123 build string, despite Android 14 userspace. No matching C57 Pro kernel source or exact DTS has been verified yet.
- `powervr` confirms the EGL vendor family only. It does not reveal the exact GPU renderer or establish Vulkan feature support.
- `green` and `ro.boot.flash.locked=1` indicate verified boot is green and the bootloader reports locked. No bootloader or partition changes are part of this investigation.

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
