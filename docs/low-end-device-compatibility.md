# Low-end device compatibility profile

Status: compatibility policy and implementation plan. This document does not claim that every low-end device can run iOS smoothly.

## Goal

Make the project fail gracefully on phones with limited RAM or GPUs whose Vulkan drivers do not meet the current Metal translation runtime's requirements. Prefer a usable, clearly labelled reduced mode over pretending unsupported hardware features exist.

## Compatibility tiers

| Tier | Hardware result | Behavior |
| --- | --- | --- |
| Full GPU | System Vulkan driver passes the complete runtime probe | Full GPU rendering |
| Reduced GPU | A documented reduced-floor or adapter attempt passes | Use only compositor/services verified by the probe; keep unsupported compositor work on CPU where supported |
| Services-only | GPU host initializes but the full guest renderer cannot | GPU only for services explicitly selected by existing policy; guest display remains CPU-rendered |
| CPU fallback | GPU initialization is refused or unavailable, and user explicitly accepts CPU rendering | Boot with CPU rendering; warn that animation and scrolling can be slow |
| Unsupported | CPU fallback is declined, or host/runtime cannot initialize safely | Stop before guest boot and show diagnostics |

## Existing mechanisms to reuse

The repository already has:
- Gpu.Probe outcomes (YES, EXPERIMENTAL, APPS, SERVICES, NO_HOST, REFUSED, FAILED).
- Small-floor and Vulkan adapter attempts in Gpu.attempts(...).
- CPU fallback consent in SetupActivity.chooseCpu() and the cpu_rendering preference.
- CPU-rendered guest display with a GPU host retained only for supported services.
- A no-gpu development switch.

Build on these mechanisms rather than adding a second renderer-selection system.

## Low-end policy

1. Never spoof Vulkan version numbers, feature bits, descriptor-indexing support, or extension names. False-positive probes can cause driver crashes or corrupted output.
2. Keep the full GPU attempt first. Try only reduced modes already implemented and validated by the host.
3. If the GPU is refused for missing capabilities, expose the existing CPU fallback as a clearly labelled compatibility option. Do not describe it as smooth.
4. Keep the confirmation warning: CPU rendering can be slow, especially for animations, blur, and scrolling.
5. If a host can safely start in services-only mode, retain only explicitly supported services; do not claim that this accelerates the guest's main display.
6. Use conservative defaults on low-memory devices: avoid optional GPU services unless host initialization succeeds; do not preload optional components solely because the device reports a high Vulkan API version.
7. Record actual driver, probe tier, missing capabilities, Android version, ABI, RAM class, and GPU vendor/device identifiers in diagnostics. Do not infer support from model names.
8. Stop guest boot cleanly when neither GPU nor user-approved CPU mode is viable.

## OUKITEL C57 Pro / PowerVR GE8322

The supplied log shows that metal2vulkan refuses the PowerVR Rogue GE8322 because it lacks VK_EXT_line_rasterization and multiple Vulkan 1.2 descriptor-indexing features, after which gpu-host reports no graphics device (status 5).

No bundled driver in this repository is demonstrated to support this PowerVR device:
- Turnip targets Qualcomm Adreno, not PowerVR.
- PanVK targets ARM Mali's kbase interface, not PowerVR.
- The Vulkan adapter can translate selected API operations but cannot manufacture missing hardware capabilities or a working PowerVR kernel driver.

Do not try Turnip or PanVK on this phone, and do not lower the feature floor by pretending missing features exist. The practical compatibility path to test is CPU rendering, with the services-only host retained only if its own probe passes.

## Performance expectations

CPU fallback is a compatibility path, not a performance optimization. It may boot successfully but still feel slow. A smooth experience on this PowerVR device would require a real supported GPU backend/driver or a substantially different renderer; neither is established by the supplied log.

Measure cold boot and time to SpringBoard, idle and peak resident memory, frame pacing during home-screen scrolling, app launch and animation latency, thermal throttling over a 15-minute session, and stability after suspend/resume. Publish results by exact device variant and driver build.

## Acceptance criteria

- Setup accurately identifies the detected tier.
- Missing Vulkan features remain visible in diagnostics.
- CPU fallback requires explicit user consent and clearly states the performance trade-off.
- No false Vulkan feature advertisement or unsupported driver substitution.
- The app does not crash or loop when the GPU host refuses the device.
- At least one real low-end device test is recorded before claiming support.