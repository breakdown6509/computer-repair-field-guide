"""Chapter 5 (Blue Screen) and Chapter 6 (Boot and Startup Repair)."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, codebox, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S, pg


def chapter_bsod(pages):
    out = [PageBreak(), ChapterHeader("04", "BSOD & Kernel Crash Analysis", "Bug-check reference, dump capture, crash triage, WinDbg and Driver Verifier", "ch04")]
    out += [
        P("A bug check is a recorded exception, not a diagnosis. Capture the dump and its parameters, identify the failing layer from the stack and faulting data, and confirm the suspect with a controlled driver or hardware test before changing parts.", "Lead"),
        S("Crash dump pipeline: capture, correlate, first-pass WinDbg", "bsod_read", size=18.5),
    ]
    dumps = [
        ["Setting", "Mechanism and command"],
        ["Dump policy", "<font name='Mono' size='7'>HKLM\\SYSTEM\\CurrentControlSet\\Control\\CrashControl</font>: CrashDumpEnabled 0=none, 1=complete, 2=kernel, 3=small (minidump), 7=automatic; AutoReboot=0 keeps the stop screen visible; DumpFile/MaxDumpFile and MinidumpDir set locations. Reboot required."],
        ["Crash records", "System log Event 1001 (BugCheck) gives code, parameters, and dump path. Pair it with Kernel-Power 41 (no clean shutdown), WHEA-Logger events, display TDR 4101, and storage 7/11/51/129/153. Get XML with wevtutil or Get-WinEvent."],
        ["Dump files", "Minidump: C:\\Windows\\Minidump\\*.dmp (usually enough for bug check and stack). Kernel/complete: C:\\Windows\\MEMORY.DMP. Live kernel dumps: C:\\Windows\\LiveKernelReports\\*.dmp (including subfolders) for WATCHDOG/WHEA/GPU/USB hangs that did not bug check."],
        ["WinDbg first pass", "Install Microsoft.WinDbg (winget or Windows SDK). Set <b>.symfix C:\\symbols; .reload /f; !analyze -v</b>. Read bug check code and args, then verify the claimed module against <b>kb</b>, <b>lmvm</b>, and the raw stack; !analyze can misattribute pool corruption."],
        ["Interpretation", "Arg1..4 meaning is code-specific: decode them with <b>.bugcheck</b>, <b>.trap</b>, or the reference table. One fixed module + stable args = driver/app. Changing codes or args across dumps = RAM/IMC/power/heat until tested. 0x124/WHEA = machine-check path; inspect ErrorSource/MCACOD, not just the bug check name."],
        ["Deeper pass", "Use <b>!pool / !poolused</b> for pool tags, <b>!irp</b> for stuck power/storage IRPs, <b>!drvobj</b> for dispatch ownership, <b>!chkimg</b> for modified code, and <b>.process/.thread</b> for user-mode context. Targeted Driver Verifier is the next step for a suspected third-party driver."],
    ]
    out.append(make_table(dumps, [94, 420], font="TableTiny", first_col_bold=True, pad_v=1.95, pad_h=4.0))
    out.append(side_by_side(
        sidebar_box("Choose the right dump", [
            "Small minidump (256 KB): fast, includes bug check, loaded-module list, current thread stack, and a limited context. Use for triage and most driver faults.",
            "Kernel dump: all kernel-mode memory; captures pool and larger driver state. Size roughly tracks installed RAM minus user pages.",
            "Complete dump: includes user-mode memory; needed for process/desktop heap or graphics user-mode faults. Large (RAM-sized).",
            "Automatic: Windows decides. For intermittent faults, set kernel or complete with page file sized to hold the dump and use a dedicated dump file if needed.",
            "Live dumps: no reboot; useful for GPU TDR, WHEA, NDIS and USB hangs. They may be overwritten; copy immediately.",
        ], "info", width=248, label="Capture trade-offs"),
        sidebar_box("Correlation beats guessing", [
            "Event 41 without a 1001 means the system hard-locked or lost power without writing a dump; look for WHEA, thermal, rail droop, or storage hang.",
            "A bug check that only occurs after a specific driver install or Windows update is still a driver/update fault until that change is reverted and the crash pattern disappears.",
            "Check BIOS, microcode, chipset, and SSD firmware versions against vendor release notes before condemning hardware.",
            "Record the crash time and workload. Stop code alone rarely identifies which physical part failed.",
        ], "warning", width=248, label="Timing and context"),
        left_w=248, gap=20, space_before=3, space_after=2
    ))
    out.append(codebox([
        "wevtutil qe System /q:\"*[System[(EventID=1001)]]\" /rd:true /c:5 /f:text",
        "Get-WinEvent -FilterHashtable @{LogName='System';Id=41,1001,4101} -MaxEvents 20 |",
        "  Format-List TimeCreated,Id,ProviderName,Message",
        "dir C:\\Windows\\Minidump\\*.dmp; dir C:\\Windows\\LiveKernelReports\\*.dmp /s",
        "winget install Microsoft.WinDbg",
    ], "Crash evidence collection (admin; WinDbg via Store/winget)", small=True, space_before=2, space_after=1))

    # Page 2 — code table 1
    out += [PageBreak(), S("BSOD code reference: 0x0… to 0xD…", "bsod_codes1", size=19)]
    out.append(P("Use the fix order in the last column. It starts with the safest and most likely cause, then moves toward hardware. A code can have more than one cause.", "Lead"))
    rows1 = [
        ["0x0000000A", "IRQL_NOT_LESS_OR_EQUAL", "A driver or RAM touched invalid memory at a bad interrupt level.", "1 Undo recent driver or update. 2 Test RAM. 3 Disable OC/XMP. 4 SFC and DISM. 5 Update or roll back the named driver."],
        ["0x0000001A", "MEMORY_MANAGEMENT", "The memory manager found corrupt data or a bad page.", "1 Test RAM with MemTest86. 2 chkdsk C: /scan. 3 Undo update/app. 4 Disable XMP/EXPO. 5 SFC and DISM."],
        ["0x0000001E", "KMODE_EXCEPTION_NOT_HANDLED", "A kernel driver hit an exception it could not handle.", "1 Note the named .sys file. 2 Roll back or update that driver. 3 Test RAM. 4 SFC and DISM. 5 Use WinRE if it repeats."],
        ["0x00000024", "NTFS_FILE_SYSTEM", "NTFS hit an error reading or writing the disk.", "1 Back up. 2 chkdsk C: /scan. 3 Check SMART and cables. 4 Undo storage driver or third-party AV. 5 Test the drive."],
        ["0x0000002B", "PANIC_STACK_SWITCH", "The kernel needed more stack space than it had; a driver or heat fault.", "1 Update BIOS and chipset. 2 Check CPU temps and cooler. 3 Test RAM. 4 Roll back recent driver. 5 SFC and DISM."],
        ["0x0000003B", "SYSTEM_SERVICE_EXCEPTION", "A system service or driver hit an invalid address.", "1 Undo recent driver/update. 2 SFC and DISM. 3 Test RAM. 4 Update GPU and network drivers. 5 Safe Mode for isolation."],
        ["0x00000050", "PAGE_FAULT_IN_NONPAGED_AREA", "A reference to memory that was not in the paged pool; RAM or driver.", "1 Undo recent driver/update. 2 Run MemTest86. 3 chkdsk C: /scan. 4 SFC and DISM. 5 Disable OC/XMP."],
        ["0x0000007B", "INACCESSIBLE_BOOT_DEVICE", "Windows lost access to the boot drive or its controller.", "1 Check BIOS SATA/RAID/AHCI mode and BitLocker key. 2 Reseat drive. 3 chkdsk /f in WinRE. 4 Load the matching storage driver offline (dism /Add-Driver, or set the storage service Start=0 in the loaded SYSTEM hive). 5 Test drive."],
        ["0x0000007E", "SYSTEM_THREAD_EXCEPTION_NOT_HANDLED", "A system thread hit an unhandled exception; often a driver or RAM.", "1 Roll back the named driver. 2 Test RAM. 3 SFC and DISM. 4 Uninstall latest update. 5 Check GPU driver."],
        ["0x0000009F", "DRIVER_POWER_STATE_FAILURE", "A driver failed to complete a power transition, usually sleep or wake.", "1 Update chipset, GPU, network, and audio drivers. 2 Run powercfg /lastwake. 3 Disable Fast Startup. 4 Unplug USB devices. 5 Roll back a driver."],
        ["0x000000D1", "DRIVER_IRQL_NOT_LESS_OR_EQUAL", "A driver accessed pageable memory at too high an IRQL.", "1 Note the named driver. 2 Update or roll back network, GPU, or storage drivers. 3 Test RAM. 4 Disable OC/XMP. 5 SFC and DISM."],
    ]
    data = [["Stop code", "Name", "Usually means", "Fix in order"]] + rows1
    out.append(make_table(data, [64, 144, 118, 198], font="Table", col_styles={0: "TableCode"},
                          pad_v=3.5, pad_h=4.2))
    out.append(side_by_side(
        sidebar_box("A note on the named file", [
            "If the screen names a driver such as nvlddmkm.sys, roll that driver back or install the official version before you test deeper.",
            "If it names ntoskrnl.exe or win32k.sys, that is the Windows kernel, not proof the kernel is bad. Treat it as “test RAM, storage, and recent drivers”.",
        ], "info", width=250, label="Read the clue"),
        sidebar_box("One code, many causes", [
            "<b>One new code after a change</b> — undo that change first.",
            "<b>Different codes each time</b> — test RAM and storage first.",
            "<b>Same code in one app or game</b> — update or remove that app, its anti-cheat, or the GPU driver.",
            "<b>Codes at idle or boot</b> — test RAM, drive health, and system files before drivers.",
        ], "tip", width=250, label="Read the pattern"),
        left_w=250, gap=24, space_before=3, space_after=2,
    ))

    # Page 3 — code table 2
    out += [PageBreak(), S("BSOD code reference: 0xE… to 0xC…", "bsod_codes2", size=19)]
    out.append(P("These codes cover storage, video, power, CPU, and boot-critical faults. A boot-looping code is repaired from Windows Recovery, not from the desktop.", "Lead"))
    rows2 = [
        ["0x000000EF", "CRITICAL_PROCESS_DIED", "A process Windows needs to run ended unexpectedly.", "1 Restart once. 2 Check SMART and chkdsk /scan. 3 SFC and DISM. 4 Test RAM. 5 Undo update; use System Restore in WinRE."],
        ["0x000000F4", "CRITICAL_OBJECT_TERMINATION", "A critical system process or thread was terminated; storage or driver.", "1 Check drive cables, SMART, and chkdsk. 2 SFC and DISM. 3 Update storage driver or BIOS. 4 Test RAM. 5 Roll back recent change."],
        ["0x00000101", "CLOCK_WATCHDOG_TIMEOUT", "A secondary CPU did not respond in time; overclock, heat, or CPU/board.", "1 Load BIOS defaults and disable OC. 2 Clean cooling and check fan/pump. 3 Update BIOS/chipset. 4 Test PSU. 5 Test CPU/board."],
        ["0x00000116", "VIDEO_TDR_FAILURE", "The graphics driver stopped responding and Windows could not recover it.", "1 Check GPU temps and dust. 2 Undo GPU OC. 3 Clean-install official GPU driver (DDU). 4 Update BIOS. 5 Reseat or test another GPU."],
        ["0x00000119", "VIDEO_SCHEDULER_INTERNAL_ERROR", "The video scheduler hit an internal fault; GPU or driver.", "1 Update or clean-install GPU driver. 2 Check temps and power cables. 3 Undo OC. 4 Update BIOS. 5 Test GPU in another PC."],
        ["0x00000124", "WHEA_UNCORRECTABLE_ERROR", "A hardware machine-check error: CPU, RAM, cache, bus, or power.", "1 Load BIOS defaults, disable OC/XMP. 2 Update BIOS. 3 Check temps, cooler, and PSU. 4 Test RAM. 5 Inspect CPU/socket. 6 Board."],
        ["0x00000133", "DPC_WATCHDOG_VIOLATION", "A driver held a processor too long, or storage/CPU stalled.", "1 Update chipset, storage, GPU, and network drivers. 2 Unplug USB devices. 3 Update SSD firmware. 4 SFC and DISM. 5 Check CPU/heat."],
        ["0x00000139", "KERNEL_SECURITY_CHECK_FAILURE", "A kernel structure was corrupted; bad driver, RAM, or malware.", "1 Undo recent driver/app. 2 SFC and DISM. 3 Test RAM. 4 Scan for malware. 5 Update BIOS/chipset. 6 Use Driver Verifier only with a plan."],
        ["0x00000154", "UNEXPECTED_STORE_EXCEPTION", "The storage stack lost a data structure; SSD, cable, or storage driver.", "1 Check SMART and cables. 2 chkdsk /scan. 3 Update SSD firmware and storage driver. 4 Undo update. 5 Test the drive in another PC."],
        ["0xC000021A", "STATUS_SYSTEM_PROCESS_TERMINATED", "A user-mode critical process (winlogon, csrss) failed; boot error.", "1 Uninstall latest update from WinRE. 2 SFC and DISM. 3 System Restore. 4 Reset or in-place repair install. 5 Test drive/RAM."],
        ["0xC000000E", "STATUS_NO_SUCH_DEVICE", "The boot device or BCD entry cannot be found.", "1 Check BIOS drive detection and boot order. 2 Startup Repair. 3 bcdboot to the EFI partition. 4 chkdsk. 5 Reseat/replace drive."],
        ["0xC0000225", "STATUS_NOT_FOUND", "A required boot file or BCD entry is missing.", "1 Remove USB drives. 2 Startup Repair. 3 Rebuild BCD (bootrec). 4 bcdboot for UEFI. 5 chkdsk. 6 System Restore."],
        ["0xC0000185", "STATUS_IO_DEVICE_ERROR", "Windows could not read the boot device; storage or cable fault.", "1 Check drive cables/connections. 2 Check BIOS mode. 3 chkdsk /f in WinRE. 4 bootrec/bcdboot. 5 Test/replace drive."],
    ]
    data = [["Stop code", "Name", "Usually means", "Fix in order"]] + rows2
    out.append(make_table(data, [62, 132, 130, 200], font="TableSmall", col_styles={0: "TableCodeSmall"},
                          pad_v=2.45, pad_h=4.0))
    out.append(callout("Boot-looping codes", "For 0xC000021A, 0xC000000E, 0xC0000225, and 0xC0000185, stop at the Windows Recovery screen if it appears. Run Startup Repair, then uninstall the latest update or rebuild the boot files. The exact commands are in Chapter 6.", "tip", small=True, space_before=3, space_after=2))

    # Page 4 — BSOD fix protocol
    out += [PageBreak(), S("The BSOD repair protocol", "bsod_fix", size=19)]
    out.append(P("Work from the dump and the code-specific plane, not from a generic checklist. Stop when a controlled change eliminates the crash pattern; record which change fixed it and verify under the original trigger workload.", "Lead"))
    out.append(steps([
        "<b>Baseline the evidence.</b> Record bug check code and args, Event 1001, loaded modules, which dump file was written, and the last driver/update/hardware/BIOS change. Correlate with Kernel-Power 41, WHEA, TDR 4101, and storage events on the same timeline.",
        "<b>Classify from the dump.</b> Run <b>.reload /f; !analyze -v</b>, then verify against <b>kb</b> and <b>lmvm</b>. Treat ntoskrnl/wdf/win32k as pool/RAM/storage clues, not the culprit. Pool corruption needs <b>!pool / !poolused</b> and a targeted Driver Verifier pass.",
        "<b>Revert the delta when one exists.</b> Roll back the exact display/network/storage/audio driver from Device Manager or <b>pnputil</b>; uninstall the specific quality/feature update via WUSA or WinRE; remove new RAM/GPU/PCIe/USB hardware. A crash that began at the change stays suspect until the change is reverted and the trigger no longer reproduces.",
        "<b>Direct hardware tests by code.</b> Memory-class codes (0x1A/3B/50/7E/D1/139): JEDEC baseline, MemTest86 4 passes, per-DIMM/slot isolation. Storage codes (0x24/EF/F4/7B/154): SMART/NVMe logs, PCIe link, VMD/AHCI mode, firmware, cable. Video codes (0x116/117/119/10E): DDU clean install, VRAM/thermal/PCIe power. WHEA 0x124 and WHEA-Logger events: <b>!errrec</b>, BIOS/microcode, rails, RAM, CPU socket.",
        "<b>Isolate drivers safely.</b> Disable only non-Microsoft services/drivers and recently added filter drivers. Enable Driver Verifier on one suspect third-party driver at a time with a restore point and WinRE <b>verifier /reset</b> recovery path; never select all drivers on a work system.",
        "<b>Repair the image when corruption is real.</b> Run <b>sfc /verifyonly</b>, then <b>DISM /Online /Cleanup-Image /ScanHealth</b> and <b>/RestoreHealth</b> with a matching source if needed; <b>chkdsk /scan</b>; read CBS.log for the failed package. Malware/bootkit checks apply when code-integrity or unsigned-driver events appear.",
        "<b>Burn in the suspected plane.</b> Run combined CPU/GPU/furmark-class load with HWiNFO64 logging and a known-good PSU; full MemTest86; SSD vendor long test after SMART is clean. A pass at idle or in Safe Mode does not clear RAM, VRAM, VRM, or PSU transient faults.",
        "<b>Use offline repair for boot-looping crashes.</b> In WinRE, run offline SFC/DISM, remove the failing package or driver, load SYSTEM to remove bad UpperFilters, and restore hives or boot files as needed. If system corruption is broad, perform an in-place upgrade from matching ISO media; keep logs before wiping anything.",
        "<b>Make the hardware call.</b> Reproducing the same code on a clean Windows install or Linux live USB, or failing MemTest86/SSD/PSU load tests, moves the fault to firmware, CPU/IMC, board, or power delivery. Isolate with known-good parts one at a time and document each result.",
    ], space_before=0, space_after=3))
    out.append(side_by_side(
        sidebar_box("Lock the next crash dump", [
            "Set <b>HKLM\\SYSTEM\\CurrentControlSet\\Control\\CrashControl</b>: <b>AutoReboot=0</b>; <b>CrashDumpEnabled=2</b> (kernel) or <b>7</b> (automatic); reboot required.",
            "Size the pagefile or set a dedicated <b>DumpFile</b> with enough free space, or kernel dumps fail silently.",
            "After the crash, confirm Event 1001 shows the dump path and the .dmp timestamp matches.",
            "Copy <b>C:\\Windows\\LiveKernelReports\\*.dmp</b> (use dir /s) before overwrite.",
        ], "tip", width=250, label="Capture the crash"),
        sidebar_box("Driver Verifier: targeted only", [
            "Verifier flags force a suspect driver to fail at the violating call; they do not find hardware faults.",
            "Enable one suspect third-party driver at a time with a restore point and a WinRE USB ready.",
            "Never select all drivers or boot-critical storage/filter drivers without a documented recovery path.",
            "If Windows will not boot, WinRE Command Prompt: <b>verifier /reset</b>; then inspect the resulting dump.",
        ], "warning", width=250, label="Recovery path first"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))
    return out


# ---------------------------------------------------------------------------
# Chapter 6 — Boot and Startup Repair
# ---------------------------------------------------------------------------
def chapter_boot(pages):
    out = [PageBreak(), ChapterHeader("06", "Boot and Startup Repair", "Classify the failure, use Windows Recovery, and know when to reinstall", "ch06")]
    out += [
        P("“It will not boot” is a symptom, not a diagnosis. Find the last screen that works. That tells you whether to repair power, boot files, the drive, or Windows itself.", "Lead"),
        S("Won't boot? Classify the fault first", "boot_classify", size=19),
    ]
    rows = [
        ["Where it stops", "Likely area", "First safe move"],
        ["No lights, fan, or sound", "Power: outlet, adapter, PSU, battery, button", f"Run the no-power steps on page {pg(pages, 'no_power')}."],
        ["Fan or LED runs, no image, beeps or blinks", "POST: RAM, video, BIOS, board", f"Decode the pattern, then use the no-POST playbook on page {pg(pages, 'post_fix')}."],
        ["Manufacturer logo, then restart or “Automatic Repair”", "Boot files, update, driver, storage, RAM", f"Enter WinRE, run Startup Repair, then uninstall the latest update. Page {pg(pages, 'winre')}."],
        ["“No bootable device” or “Operating system not found”", "Drive not detected, boot order, boot mode, boot files", f"Check BIOS detection and boot order; remove USB drives; reseat the drive. Page {pg(pages, 'boot_errors')}."],
        ["“BOOTMGR is missing”, 0xc000000e, 0xc0000225", "BCD store, boot partition, boot mode", f"Startup Repair, then rebuild BCD or run bcdboot. Page {pg(pages, 'boot_errors')}."],
        ["“winload.efi is missing” or 0xc0000001", "Boot files, Secure Boot, BCD, drive", f"Startup Repair, bcdboot, check Secure Boot/CSM, then chkdsk. Page {pg(pages, 'boot_errors')}."],
        ["Blue screen during startup", "Driver, update, RAM, storage, system files", f"Use the BSOD protocol; boot-looping codes are on page {pg(pages, 'bsod_fix')}."],
        ["Automatic Repair loop or reset fails", "System files, pending update, disk space, failing drive", f"Back up from WinRE. Try System Restore and Uninstall Updates. Page {pg(pages, 'reset_reinstall')}."],
        ["BitLocker recovery screen", "TPM/BIOS change, boot change, drive moved", "Enter the 48-digit key. This is encryption, not corruption. Do not clear TPM yet."],
        ["Login loop, black desktop, or Start menu dead", "Profile, Explorer, update, malware, disk", f"Try Safe Mode, restart Explorer, scan, and test a new profile. Page {pg(pages, 'audio_printer')}."],
    ]
    out.append(make_table([["Where it stops", "Likely area", "First safe move"]] + rows, [168, 150, 206],
                          font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(S("Four moves before any boot repair", size=13.5))
    out.append(steps([
        "<b>Protect the data.</b> If the drive is readable from WinRE or another PC, copy the user folders now. A repair that goes wrong is much less painful with a backup.",
        "<b>Find the BitLocker key.</b> If the drive is encrypted, get the 48-digit recovery key before you change BIOS settings or rebuild boot files. Without it, the data cannot be recovered by ordinary tools.",
        "<b>Strip USB devices and check BIOS.</b> Unplug USB drives, docks, and cards. Enter BIOS and confirm the SSD/HDD is detected, the boot order points to Windows Boot Manager, and SATA/NVMe mode matches the installation.",
        "<b>Try the smallest repair first.</b> Choose “Continue to Windows” or run Startup Repair once. Do not jump to a clean install before you try WinRE, System Restore, and a repair install.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(callout("A BitLocker screen is not a boot failure", "The PC is asking for the recovery key because the TPM measured a change: a BIOS update, Secure Boot change, boot order change, or moved drive. Sign in to the Microsoft account that stored the key at account.microsoft.com/devices/recoverykey, or check the printed/backed-up key. Do not clear the TPM or wipe the drive before you find it.", "warning", small=True, space_before=0, space_after=2))

    # Page 2 — WinRE
    out += [PageBreak(), S("Enter Windows Recovery and run the repairs", "winre", size=19)]
    out.append(P("Windows Recovery Environment (WinRE) runs outside Windows from a hidden partition or a USB drive. It can repair startup, restore a point, remove an update, and give you a Command Prompt.", "Lead"))
    out.append(S("Five ways into WinRE", size=13.5))
    ways = [
        ["Method", "How", "When to use"],
        ["Shift + Restart", "At the sign-in screen, hold Shift while you click Power > Restart.", "Windows loads far enough to show the login screen."],
        ["Settings", "Settings > System > Recovery > Advanced startup > Restart now.", "You can sign in and reach the desktop."],
        ["Automatic Repair", "Let Windows fail to start twice, or interrupt startup three times.", "A boot loop. Wait 10 seconds between power-offs."],
        ["Windows USB", "Boot the installation USB, choose Repair your computer.", "WinRE is missing or the drive is replaced."],
    ]
    out.append(make_table(ways, [88, 232, 204], font="TableSmall", first_col_bold=True, pad_v=2.8, pad_h=4.2))
    out.append(S("Repair order in WinRE", "winre_order", size=13.5))
    out.append(steps([
        "<b>Try Startup Repair.</b> Troubleshoot > Advanced options > Startup Repair. Let it run and restart. It repairs missing boot files and some registry and update faults.",
        "<b>Try Safe Mode.</b> Startup Settings > Restart > press 4 or F4 for Safe Mode, or 5/F5 for Safe Mode with Networking. If Windows starts, uninstall the recent driver, app, or update from there.",
        "<b>Uninstall the latest update.</b> Troubleshoot > Advanced options > Uninstall Updates. Try “Uninstall latest quality update” first, then “Uninstall latest feature update”.",
        "<b>Use System Restore.</b> Troubleshoot > Advanced options > System Restore. Pick a restore point from before the fault. It changes system files and settings, not your personal files.",
        "<b>Run Startup Settings options if needed.</b> Option 6 opens Safe Mode with Command Prompt. Option 8 disables early anti-malware protection. Option 7 disables driver signature enforcement for one boot only.",
        "<b>Check the disk.</b> Open Command Prompt. Run <b>diskpart</b> > <b>list volume</b> to find the Windows drive letter. Then run <b>chkdsk C: /f</b>, using the real letter. Do not run /r until the data is backed up.",
        "<b>Repair system files.</b> In WinRE, run <b>sfc /scannow /offbootdir=C:\\ /offwindir=C:\\Windows</b> with the correct Windows drive letter. Online DISM usually needs a running Windows, so do that after boot.",
        "<b>Rebuild boot files for legacy BIOS.</b> Run <b>bootrec /fixmbr</b>, <b>bootrec /fixboot</b>, <b>bootrec /scanos</b>, and <b>bootrec /rebuildbcd</b>. Accept adding the Windows installation if found.",
        "<b>Rebuild boot files for UEFI.</b> In diskpart, select the FAT32 EFI system partition, assign it a letter such as S:, then run <b>bcdboot C:\\Windows /s S: /f UEFI</b>. Use the real Windows volume letter.",
        "<b>Reboot and test.</b> If Startup Repair, update removal, and boot repair fail, use System Restore, reset, or an in-place repair install. A failing drive or RAM will undo every software repair.",
    ], font_size="small", space_before=0, space_after=3))
    out.append(codebox([
        "bootrec /fixmbr",
        "bootrec /fixboot",
        "bootrec /scanos",
        "bootrec /rebuildbcd",
        "chkdsk C: /f",
        "sfc /scannow /offbootdir=C:\\ /offwindir=C:\\Windows",
        "bcdboot C:\\Windows /s S: /f UEFI",
    ], "Recovery Command Prompt • confirm drive letters with diskpart > list volume first"))
    out.append(callout("Drive letters change in WinRE", "X: is the recovery RAM disk. The Windows drive may be C:, D:, or E:. Run diskpart, then list volume, and look at the label and size. Never format or clean a partition until you are sure which disk it is. The EFI system partition is a small FAT32 volume, usually 100–500 MB.", "danger", small=True, space_before=0, space_after=2))

    # Page 3 — boot errors
    out += [PageBreak(), S("Boot error messages and codes", "boot_errors", size=19)]
    out.append(P("Match the exact message on screen. A boot error is not always a dead drive: the boot entry, firmware mode, cable, or update can be the cause.", "Lead"))
    errs = [
        ["Message / code", "What it means", "Fix in order"],
        ["BOOTMGR is missing", "The legacy boot manager or BCD store is missing or the boot order is wrong.", "1 Remove USB drives. 2 Check boot order. 3 Startup Repair. 4 bootrec /rebuildbcd. 5 chkdsk. 6 bcdboot."],
        ["No bootable device / Operating system not found", "Firmware found no bootable disk or no valid boot entry.", "1 Check BIOS detects the drive. 2 Reseat drive. 3 Match UEFI/Legacy mode. 4 Startup Repair. 5 bootrec/bcdboot. 6 Replace drive."],
        ["0xc000000e", "A required device is unavailable; BCD entry points to a missing volume.", "1 Check BIOS detection. 2 Startup Repair. 3 Rebuild BCD. 4 bcdboot. 5 chkdsk."],
        ["0xc000000f", "A required boot file (often winload) could not be read.", "1 Startup Repair. 2 bcdboot. 3 chkdsk. 4 System Restore. 5 Repair install."],
        ["0xc0000225", "The boot configuration points to a missing or corrupt device/file.", "1 Remove USB. 2 Startup Repair. 3 bootrec /rebuildbcd. 4 bcdboot. 5 chkdsk. 6 Restore."],
        ["0xc0000001", "Generic boot failure: BCD, boot file, driver, or RAM.", "1 Startup Repair. 2 bcdboot. 3 Undo latest update/driver. 4 SFC. 5 Test RAM and drive."],
        ["0xc000021A", "A critical user-mode process failed (winlogon or csrss).", "1 Uninstall latest update. 2 SFC/DISM. 3 System Restore. 4 Repair install. 5 Test RAM/drive."],
        ["0xc0000185", "I/O error reading the boot device; storage read failure.", "1 Reseat drive/cable. 2 Check BIOS mode. 3 chkdsk /f. 4 bootrec/bcdboot. 5 Test drive."],
        ["winload.efi missing / 0xc0000225", "The UEFI boot loader or BCD is missing or Secure Boot blocks the loader.", "1 Startup Repair. 2 bcdboot. 3 Check Secure Boot and CSM settings. 4 chkdsk. 5 Repair install."],
        ["INACCESSIBLE_BOOT_DEVICE (0x7B)", "Windows cannot reach the system drive; controller mode or driver fault.", "1 BIOS SATA/RAID/AHCI mode with BitLocker key. 2 Safe Mode. 3 Last known good. 4 chkdsk. 5 bootrec. 6 Test drive."],
        ["BitLocker recovery screen", "Encryption key is needed after a firmware, TPM, or boot change.", "1 Enter the 48-digit key. 2 Check the Microsoft account. 3 Do not clear TPM. 4 After boot, back up the key and check BitLocker status."],
        ["Missing operating system", "No active MBR partition or missing boot files.", "1 Check boot order. 2 Check BIOS mode. 3 Startup Repair. 4 bootrec. 5 bcdboot. 6 For legacy MBR only, mark the system partition active in diskpart."],
    ]
    data = [["Message / code", "What it means", "Fix in order"]] + errs
    out.append(make_table(data, [116, 160, 248], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.75, pad_h=4.0))
    out.append(side_by_side(
        sidebar_box("UEFI or Legacy: pick one", [
            "UEFI mode uses a GPT disk and a FAT32 EFI system partition. Windows Boot Manager is the boot entry.",
            "Legacy/CSM mode uses an MBR disk and the active partition. <b>bootrec /fixmbr</b> and <b>/fixboot</b> apply here.",
            "Do not switch modes to “try something”. An existing Windows install normally boots in the mode it was installed with.",
        ], "info", width=250, label="Firmware modes"),
        sidebar_box("MBR2GPT: advanced", [
            "MBR2GPT converts a legacy MBR disk to GPT so it can boot in UEFI mode. It is not a repair for a missing BCD.",
            "Run it only from a running Windows or WinPE, with a backup and a verified BitLocker key.",
            "The disk must have room for the EFI and MSR partitions. Do not use it on a failing drive.",
        ], "warning", width=250, label="Do not rush"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 4 — reset / in-place / clean install
    out += [PageBreak(), S("Last resort: reset, repair install, clean install", "reset_reinstall", size=19)]
    out.append(P("When repairs fail, choose the least destructive option that can fix the fault. A reset or repair install keeps files; a clean install does not.", "Lead"))
    choices = [
        ["Option", "Keeps", "Removes", "Best for"],
        ["Reset this PC (Keep my files)", "Personal files, most settings", "Apps, some settings; optional “clean drives” removes files", "Windows corruption, malware, persistent crashes, slow PC when you want a clean start"],
        ["In-place repair install", "Files, apps, most settings", "Nothing by default; reinstalls Windows over itself", "System-file corruption, failed updates, boot errors that WinRE cannot fix"],
        ["Clean install", "Nothing unless you back it up first", "Everything on the OS drive", "Severe corruption, malware, new SSD, changing disk mode, selling the PC"],
    ]
    out.append(make_table(choices, [108, 108, 138, 170], font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(S("Reset this PC: 6 steps", size=13.0))
    out.append(steps([
        "Back up personal files and get the BitLocker key. Connect AC power on a laptop.",
        "Open Settings > System > Recovery > Reset this PC. Choose <b>Keep my files</b> unless you plan to sell or give away the PC.",
        "Choose <b>Cloud download</b> if you have fast internet, or <b>Local reinstall</b> to use the recovery image already on the PC.",
        "Confirm the app list that will be removed, then start the reset. It can take 30–90 minutes and may restart several times.",
        "At the setup screen, reconnect to Wi-Fi, sign in, and let Windows Update finish.",
        "Reinstall your apps, restore files, and check that the original fault is gone. If it returns on a clean system, suspect hardware.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(S("In-place repair install: 6 steps", size=13.0))
    out.append(steps([
        "Back up files and get the BitLocker key. Free at least 20 GB on the system drive.",
        "Download the official Windows 11 ISO from microsoft.com/software-download/windows11. For Windows 10, use Microsoft's Windows 10 download page if it is still supported.",
        "Right-click the ISO > Mount, then run <b>setup.exe</b> from the mounted drive. Do not boot from the ISO for a repair install.",
        "Choose <b>Keep personal files and apps</b>. If that option is unavailable, the editions, language, or architecture do not match.",
        "Disable third-party antivirus temporarily, keep AC power connected, and let setup complete its restarts.",
        "After login, run Windows Update, confirm activation, and re-enable security software.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(callout("Clean install: know before you wipe", "A clean install erases every partition you delete on the target disk. Back up files and verify the copy on a different drive. Save the BitLocker key, browser passwords, app licenses, and Wi-Fi details. Download the storage and Wi-Fi drivers to a USB stick first, because Windows setup may not include them. Full steps are on page " + pg(pages, "clean_install") + ".", "warning", small=True, space_before=2, space_after=3))
    out.append(side_by_side(
        sidebar_box("Rescue files from a PC that will not boot", [
            "Power off. Remove the drive and connect it with a USB SATA/NVMe adapter to a working PC, or boot a Linux live USB.",
            "Copy the user folders (Desktop, Documents, Downloads, Pictures, and browser profiles) to another drive.",
            "If BitLocker is on, unlock the drive with the recovery key or run <b>manage-bde</b> from WinRE.",
            "If the drive clicks or is not detected, stop and use a recovery lab.",
        ], "tip", width=250, label="Data first"),
        sidebar_box("Windows 10 end of support", [
            "Windows 10 passed the end of standard support on October 14, 2025. Consumer Extended Security Updates ended on October 13, 2026; business ESU terms differ.",
            "A Windows 10 PC can still be repaired, but plan an upgrade to Windows 11 where the hardware is supported.",
            "Check Microsoft's current lifecycle page before promising future security updates.",
        ], "warning", width=250, label="Lifecycle note"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))
    return out
