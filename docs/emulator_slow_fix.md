# Emulator Running Slow — Fix Guide

## Symptom
Android emulator takes more than 1 hour to boot on Windows.

## Current device config (from screenshot)
| Setting | Current | Recommended |
|---------|---------|-------------|
| Device | Pixel 6 | ✅ OK |
| API Level | 34 | ✅ OK |
| ABI | x86_64 | ✅ OK |
| Translated ABI | arm64-v8a | ✅ OK |
| Graphics acceleration | Automatic | ✅ OK |
| Default boot | Quick | ✅ OK |
| CPU cores | 2 | ⚠️ Change to **4** — if your machine allows it (physical limit may restrict to 2) |
| RAM | 2 GB | ⚠️ Change to **4 GB** ✅ done |
| VM heap size | 228 MB | ⚠️ Change to **512 MB** ✅ done |

## Root cause — Hyper-V not enabled (most likely)

The emulator image and ABI are correct. Slowness is almost certainly missing hardware acceleration.

---

## Step 1 — Fix emulator settings

In Android Studio → Device Manager → edit Pixel 6 → Additional Settings:
- CPU cores: **4**
- RAM: **4 GB**
- VM heap size: **512 MB**

---

## Step 2 — Enable Hyper-V and Windows Hypervisor Platform

1. Press `Win + R` → type `optionalfeatures.exe` → Enter
2. Enable these two:
   - ✅ **Hyper-V**
   - ✅ **Windows Hypervisor Platform**
3. Click OK → **restart the PC**

---

## Step 3 — Verify GPU acceleration

After restarting:
1. Launch the emulator
2. Click **⋮ (Extended Controls)** on the emulator sidebar
3. Go to **Settings** → check the **GPU mode**
   - ✅ Should be: `auto` or `host`
   - ❌ If it shows `swiftshader_indirect` → acceleration is still off

---

## Step 4 — Cold boot the emulator

If it was stuck mid-boot:
1. Android Studio → Device Manager → click **▾** next to the device
2. Choose **Cold Boot Now**
3. Wait for it to fully boot before pressing ▶ Run

---

## Notes

- First cold boot after enabling Hyper-V still takes ~2–5 min — that is normal
- Subsequent warm boots take ~30 sec
- If Hyper-V is greyed out in Windows Features, check BIOS → enable **Intel VT-x** or **AMD-V**
