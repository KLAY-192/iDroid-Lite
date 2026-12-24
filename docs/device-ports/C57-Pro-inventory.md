# C57 Pro read-only inventory

This document records read-only properties reported by the OUKITEL C57 Pro owner through Termux. It is evidence for port research, not proof that a boot image or device tree is compatible.

## Device identity and firmware

| Property | Observed value |
|---|---|
| Manufacturer / model | OUKITEL / C57 Pro |
| Product device | `C57_Pro` |
| Vendor device / model / name | `C57_Pro` / `C57 Pro` / `C57_Pro_EEA` |
| Board property | `s9863a1h10` |
| Board platform | `sp9863a` |
| Hardware property | `s9863a1h10` |
| Boot hardware | `s9863a1h10` |
| SoC property | `SC9863A` |
| SoC manufacturer property | `Spreadtrum` |
| Android | 14, API 34 |
| Vendor SDK | 33 (Android 13 vendor level) |
| Primary ABI | `arm64-v8a` |
| Kernel | `5.15.123-android13-8-00042-g3c19baf38bc8-ab11190960` |
| Kernel build date | Thu Dec 7 10:47:52 UTC 2023 (from uname output) |
| Firmware build display ID | `OUKITEL_C57_Pro_EEA_14.0_V10_20260112` |
| Firmware incremental | `20260112` |
| Firmware build date | Mon Jan 12 12:03:46 CST 2026 |
| Build fingerprint | `OUKITEL/C57_Pro_EEA/C57_Pro:14/UP1A.231005.010/20260112:user/release-keys` |
| Vendor fingerprint | `OUKITEL/C57_Pro_EEA/C57_Pro:13/TP1A.220624.014/20260112:user/release-keys` |
| RAM visible in `/proc/meminfo` | 3,902,284 kB |
| EGL hardware property | `powervr` |
| OpenGL ES property | `196610` (raw property value; not a GPU model) |
| Boot slot | `_b` |
| Verified Boot state | `green` |
| Bootloader lock property | `1` |
| Data filesystem reported by `df` | `/dev/block/dm-55`, 110G total, 75G available at capture |

The product-level GPU is PowerVR GE8322 according to the supplied device identification and public product specifications. The Termux capture's `powervr` value identifies the EGL vendor family but does not independently identify the exact renderer or Vulkan feature set.

## Device tree and kernel visibility limitations

The Termux process could see that `/proc/device-tree` links to `/sys/firmware/devicetree/base`, but attempts to read `model`, `compatible`, and `chosen/bootargs` returned permission denied / not readable. Listing the root directory also returned no entries to that process.

`/proc/version` and `/proc/config.gz` were not readable from Termux. The kernel release string was captured earlier through `uname -a`, so it remains the available kernel identifier. This does not prove that the kernel has no configuration; only that the tested unprivileged interfaces did not expose it.

The attempted `/dev/block/by-name` and `/dev/block/bootdevice/by-name` listings returned no visible entries. Partition layout and boot/vendor_boot format therefore remain unknown.

## Interpretation and source matching

- `sp9863a` and `SC9863A` identify the SoC family. The property `s9863a1h10` is a useful board-family search key, but it is not by itself a device-tree compatible string.
- Android 14 userspace with vendor SDK 33 and a kernel release labelled `android13-8` is a mixed platform stack. The exact vendor interface and GKI/KMI compatibility must be established from the matching firmware and kernel source, not inferred from the Android Settings version.
- The firmware fingerprint identifies the EEA product build and date, but does not expose the boot image, vendor_boot DTB, kernel config, or source revision.
- A public FOXXD A67L device-tree project documents a different SC9863A device using Android 14 and a 5.15 GKI kernel, with a DTB compatible of `sprd,sp9863a-1h10` / `sprd,sc9863a`. It is a useful example of the platform's boot-image and DTB organization only. It is not an OUKITEL C57 Pro tree and must not be copied or treated as compatible without a C57 Pro DTB match: https://github.com/1ndevelopment/TWRP_A67L_device_tree
- Upstream Linux contains generic SC9863A SoC and SP9863A-1H10 reference-board descriptions. These are SoC/reference-board sources, not proof of the C57 Pro's exact board wiring: https://github.com/torvalds/linux/tree/master/arch/arm64/boot/dts/sprd
- The exact C57 Pro kernel source, kernel config, device-specific DTS/DTB, boot image layout, vendor_boot layout, and partition map have not been located or verified.

## What was attempted

The Windows PowerShell inventory helper was not run on the phone. The owner instead ran read-only shell commands directly in Termux. These commands did not request root and did not modify the device.

The attempted property and sysfs reads were limited to device/build identity, kernel version, memory, graphics properties, boot state, and directory names. No partition contents, serial number, IMEI, phone number, MAC address, account data, photos, messages, or app data were intentionally collected.

## Safety and acceptance gates

- Keep stock Android and user data untouched during investigation.
- Do not unlock the bootloader or write to boot, vendor_boot, vbmeta, super, or userdata as part of this research.
- Do not treat another SC9863A device's kernel, DTB, recovery image, or partition map as interchangeable.
- A successful compile is not proof of a successful boot.
- A C57 Pro port is not accepted until exact-device boot, display, touch, storage, audio, charging, thermal, suspend/resume, and recovery behavior are demonstrated.

## Current conclusion

The handset's SoC family, product variant, firmware build, ABI, kernel release, and boot-lock state are now substantially better identified. However, the exact C57 Pro board compatible string, kernel source/config, DTB, boot-chain layout, and partition map remain unavailable from the unprivileged capture. A standalone bootable port is still **not demonstrated feasible**.


## Firmware package lead added after the handset capture

A third-party index lists `OUKITEL_C57_Pro_EEA_14.0_V10_20260112.rar` at 2.63 GB (listing date 2026-02-26): https://support.halabtech.com/index.php?a=downloads&b=folder&id=192030. This is a listing only; the archive has not been downloaded or authenticated. Its internal files and any PAC/boot/vendor_boot/DTB contents are unknown.

The kernel release string captured by `uname -a` is not a unique board identifier: the same release string appears in public records for unrelated SoCs and devices. Do not infer the C57 Pro's DTB or source tree from that suffix.

The repository now includes `tools/inspect-c57-firmware.py`, a local read-only 7-Zip listing helper. It reports candidate image/metadata filenames and sizes without extracting the archive or accessing the phone.
