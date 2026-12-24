# KLAY standalone OS feasibility: OUKITEL C57 Pro

Status: **hardware bring-up investigation only**. This document does not claim that the phone is supported or that an installable image exists.

## Goal

Investigate whether this repository can be adapted into a standalone, bootable KLAY system for the OUKITEL C57 Pro, rather than an Android APK that hosts iDroid.

The requested end state is a system image that boots independently. This is a different execution model from the current iDroid application.

## What the current code actually is

The current repository runs iOS user space on top of a Linux kernel supplied by Android. The Android application is the host process: it owns the sandbox, starts `ikernel`, stages firmware, presents the display, and bridges audio and device input.

`ikernel` is a Linux userspace program that implements the XNU-facing system-call and kernel-object behavior needed by the iOS guest. It is **not** a Linux kernel, bootloader, Android replacement, or device firmware.

Therefore, changing the APK packaging or relaxing the GPU check cannot turn this repository into a standalone OS.

## C57 Pro facts currently available

| Item | Current evidence | Status |
| --- | --- | --- |
| Product | OUKITEL C57 Pro | User-provided target |
| RAM | 4 GB | Previously reported; verify on-device |
| Android version | Android 14 | Previously reported; verify on-device |
| GPU | PowerVR Rogue GE8322 | Confirmed by the supplied iDroid log |
| SoC | Unisoc SC9863A | Previously reported; verify exact board variant |
| CPU ABI / supported ISA | Not yet collected | Unknown |
| Board codename / DT compatible strings | Not yet collected | Unknown |
| Bootloader unlock state | Not yet collected | Unknown |
| Boot image / vendor boot layout | Not yet collected | Unknown |
| Kernel version and config | Not yet collected | Unknown |
| Vendor kernel source and device tree | Not yet located/verified | Unknown |
| Verified Vulkan capabilities | Supplied log shows required features missing | Current GPU path rejected |

Do not infer board identity, partition layout, bootloader state, or kernel compatibility from the marketing model name alone. Variants can differ.

## Public source findings

OUKITEL's official C57 Pro specifications identify the SoC as Unisoc SC9863A, the GPU as PowerVR GE8322, the OS as Android 14, and memory as 4 GB RAM + 128 GB storage ([official specifications](https://oukitel.com/pages/oukitel-c57-pro-specs)). This confirms the product-level platform, but does not identify the exact board revision, board codename, or boot configuration. Independent device listings also identify the GPU as IMG8322 ([Notebookcheck](https://www.notebookcheck.net/Oukitel-C57-Pro.916029.0.html)).

Upstream Linux contains a generic `sc9863a.dtsi` SoC description and a separate reference-board file, `sp9863a-1h10.dts` ([SoC description](https://github.com/torvalds/linux/blob/master/arch/arm64/boot/dts/sprd/sc9863a.dtsi), [reference board](https://github.com/torvalds/linux/blob/master/arch/arm64/boot/dts/sprd/sp9863a-1h10.dts)). That is useful SoC-level groundwork, but it is not evidence that the C57 Pro uses the SP9863A-1H10 board or that its display, storage, modem, power and boot chain are supported by that device tree.

No C57 Pro-specific board device tree, matching kernel configuration/source package, or verified boot-chain information has been established by this investigation. The port remains blocked on exact-device identification.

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

Collect a read-only hardware inventory from the target phone and identify the exact board/kernel combination. Then make a go/no-go decision on whether a standalone Linux host is technically possible for this variant.

Until those facts are available, the honest status is **not yet demonstrated feasible**; no C57 Pro standalone image is being claimed.
