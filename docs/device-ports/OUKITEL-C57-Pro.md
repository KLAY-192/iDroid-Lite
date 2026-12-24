# KLAY standalone OS feasibility: OUKITEL C57 Pro

Status: **hardware bring-up investigation only**. This document does not claim that the phone is supported or that an installable image exists.

## Goal

Investigate whether this repository can be adapted into a standalone, bootable KLAY system for the OUKITEL C57 Pro, rather than an Android APK that hosts iDroid.

The requested end state is a system image that boots independently. This is a different execution model from the current iDroid application.

## What the current code actually is

The current repository runs iOS user space on top of a Linux kernel supplied by Android. The Android application is the host process: it owns the sandbox, starts `ikernel`, stages firmware, presents the display, and bridges audio and device input.

`ikernel` is a Linux userspace program that implements the XNU-facing system-call and kernel-object behavior needed by the iOS guest. It is **not** a Linux kernel, bootloader, Android replacement, or device firmware.

Therefore, changing the APK packaging or relaxing the GPU check cannot turn this repository into a standalone OS.

## Confirmed C57 Pro identity

The owner supplied a read-only Termux inventory for the handset. The observed values are recorded in [C57-Pro-inventory.md](C57-Pro-inventory.md). Key identifiers:

| Item | Observed value |
| --- | --- |
| Product | OUKITEL C57 Pro EEA |
| Product device | `C57_Pro` |
| Firmware | `OUKITEL_C57_Pro_EEA_14.0_V10_20260112` |
| SoC | Unisoc / Spreadtrum SC9863A |
| Board property | `s9863a1h10` |
| Platform | `sp9863a` |
| Android userspace | Android 14 / API 34 |
| Vendor SDK | 33 |
| Kernel release | `5.15.123-android13-8-00042-g3c19baf38bc8-ab11190960` |
| ABI | `arm64-v8a` |
| RAM visible to userspace | 3,902,284 kB |
| GPU | PowerVR GE8322 (product-level identification) |
| Boot slot | `_b` |
| Verified Boot | `green` |
| Bootloader lock property | `1` |

The Android 14 userspace / Android 13 vendor SDK / android13-labelled 5.15 kernel combination must be preserved when matching vendor interfaces and kernel sources. Do not select a kernel branch from the Android version alone.

## Device-tree and kernel evidence gaps

Termux could see the device-tree directory symlink but could not read its `model`, `compatible`, or `chosen/bootargs` files. Directory listing did not expose its entries. `/proc/version` and `/proc/config.gz` were also inaccessible to the unprivileged Termux process. The kernel release remains available from the earlier `uname -a` capture.

The by-name partition directories were not visible to Termux. Therefore the following remain unknown:

- Exact DTB `model` and `compatible` strings for this handset.
- C57 Pro-specific kernel source, defconfig, config, and source commit.
- Boot image header/version and whether the DTB is in boot or vendor_boot.
- Physical and logical partition layout.
- Verified boot / bootloader procedures supported by the exact product variant.

The fingerprint `OUKITEL/C57_Pro_EEA/C57_Pro:14/UP1A.231005.010/20260112:user/release-keys` identifies the product build but does not reveal those missing artifacts.

## Exact firmware package located (not yet inspected)

A third-party firmware index currently lists the exact product/build string reported by the handset:
- Package name: `OUKITEL_C57_Pro_EEA_14.0_V10_20260112.rar`
- Listed size: 2.63 GB
- Listing date shown by the index: 2026-02-26
- Listing: https://support.halabtech.com/index.php?a=downloads&b=folder&id=192030

This is a third-party listing, not an official OUKITEL download endpoint. The archive itself has **not** been downloaded, authenticated, or inspected in this investigation. The listing does not disclose whether the RAR contains a PAC image, separate boot/vendor_boot images, or a kernel source bundle. Do not flash firmware obtained from an unverified mirror.

A read-only helper, [inspect-c57-firmware.py](../../tools/inspect-c57-firmware.py), has been added. On a trusted local copy of the archive, it uses 7-Zip's listing mode to report candidate image/metadata filenames and sizes; it does not extract files or communicate with the phone. The helper can establish only what filenames are present at the archive's top level, not whether their contents are valid or device-compatible.

## Kernel release string is not a unique board identifier

The reported kernel release string `5.15.123-android13-8-00042-g3c19baf38bc8-ab11190960` also appears in public device records for unrelated Qualcomm and Unisoc devices. For example, a public record for an ACE BUZZ 6 Prime reports the same broad SC9863A family and a `s9863a1h10_go` platform, while other records with the same kernel release identify entirely different SoCs. Therefore the kernel release suffix alone cannot identify the C57 Pro kernel source, DTB, or board revision. It must not be used as a kernel download/build selector.

## Public platform reference (not a compatible port)

A public FOXXD A67L device-tree repository documents a *different* SC9863A handset with Android 14 and a 5.15 GKI kernel. Its documentation reports a vendor DTB compatible with `sprd,sp9863a-1h10` and `sprd,sc9863a`, and describes boot/vendor_boot images. This is useful as a platform research reference only; it does not establish that the C57 Pro uses the same board design, panel, storage, power tree, modem, or boot layout. Do not copy its DTB, recovery, partition map, or images to the C57 Pro.

Reference: https://github.com/1ndevelopment/TWRP_A67L_device_tree

Upstream Linux also has generic SC9863A SoC and SP9863A-1H10 reference-board DTS files. Those are not C57 Pro-specific evidence:
- https://github.com/torvalds/linux/blob/master/arch/arm64/boot/dts/sprd/sc9863a.dtsi
- https://github.com/torvalds/linux/blob/master/arch/arm64/boot/dts/sprd/sp9863a-1h10.dts

## Confirmed graphics blocker

The supplied log reports that the PowerVR Rogue GE8322 driver lacks `VK_EXT_line_rasterization` and multiple Vulkan 1.2 descriptor-indexing features required by the current `metal2vulkan` runtime. The GPU host then exits with status 5.

This means the current hardware Metal/Vulkan path cannot be assumed to work on this phone. A reduced capability floor is not automatically safe: every feature used by the guest renderer must be checked, and unsupported features need a real alternative implementation.

Possible research directions are:
1. Determine whether the guest can use the existing CPU framebuffer renderer without starting the Metal/Vulkan host.
2. Measure whether software rendering is usable on this SoC; do not describe it as smooth before measuring.
3. Only investigate another Vulkan implementation if it supports this exact PowerVR GPU and Android/Linux kernel interface. Do not spoof Vulkan feature bits.

## What a standalone port would require

A standalone image needs a separate host platform layer and device bring-up work that this repository does not currently provide:

1. Verified boot-chain and bootloader capabilities for this exact board.
2. A matching Linux kernel source/configuration, device tree, and vendor modules or replacement drivers.
3. Working display, touchscreen, storage, USB, audio, battery/charging, Wi-Fi, Bluetooth, sensors, and modem support.
4. A minimal Linux userspace/init system capable of starting the required iDroid host components without Android framework services.
5. A display/input/audio host implementation to replace the current Android application bridges.
6. A tested recovery and restore path before any persistent installation is considered.

Even if these pieces are obtained, this would be a substantial new platform port, not a configuration change. The iOS guest would still run through `ikernel`; it would not become Apple's native XNU kernel or an officially supported iOS installation.

## Safety and acceptance gates

- Keep the stock Android installation and user data untouched during investigation.
- Do not build or publish a flashable image until the exact board, boot chain, kernel, and partition map are verified.
- Do not write to boot, vendor_boot, vbmeta, super, or userdata as part of this investigation.
- A successful build is not proof of a successful boot.
- Acceptance requires repeatable boot, display, touch, storage, audio, charging, thermal, suspend/resume, and recovery tests on the exact C57 Pro variant.

## Next engineering milestone

The unprivileged inventory has identified the exact product firmware label and kernel family. A third-party index lists the matching V10 archive, but the archive has not yet been inspected. The next engineering task is to obtain a trusted local copy and inspect its archive listing for PAC/boot/vendor_boot/DTB artifacts, then verify any extracted metadata against the handset. The matching kernel source, device-specific DTB, and boot-chain layout remain unverified. Until those are established, no C57 Pro standalone image can be built responsibly.

Current conclusion: **not yet demonstrated feasible; no standalone image or device-tested build exists.**
