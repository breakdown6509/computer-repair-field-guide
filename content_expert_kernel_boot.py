"""Expert-only kernel debugging, Driver Verifier, UEFI/boot repair, WinRE, offline repair, and boot error pages."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, codebox, make_table, steps,
)
from content_start import S


def kernel_verifier_pages(pages):
    out = [PageBreak(), S("Kernel debugging: WinDbg, Driver Verifier, pool tags", "bsod_verifier", size=19)]
    out.append(P("A bug check is a starting point, not a verdict. Capture the right dump, then confirm the suspected driver or hardware fault with symbols, stack arguments, pool data, and a targeted Driver Verifier run.", "Lead"))

    out.append(S("Dump collection and crash evidence", size=12.5))
    setup = [
        ["Setting", "Mechanism and command"],
        ["Kernel dump policy", "<font name='Mono' size='7'>reg add \"HKLM\\SYSTEM\\CurrentControlSet\\Control\\CrashControl\" /v CrashDumpEnabled /t REG_DWORD /d 2 /f</font><br/>1 = complete, 2 = kernel, 3 = small minidump, 7 = automatic. Set AutoReboot=0; set DumpFile and MinidumpDir if redirected. For user-mode WER dumps use the LocalDumps key with DumpFolder and DumpType=2."],
        ["BugCheck records", "<font name='Mono' size='7'>wevtutil qe System /q:\"*[System[(EventID=1001)]]\" /rd:true /c:10 /f:text</font><br/>Event 1001 names the bug check and dump path. Correlate timestamp with Kernel-Power 41, WHEA-Logger, display TDR (4101), and storage events (7, 11, 51, 129, 153)."],
        ["Live kernel dumps", "<font name='Mono' size='7'>dir C:\\Windows\\LiveKernelReports\\*.dmp /s</font><br/>WATCHDOG, WHEA, NDIS, USBHUB and GPU live dumps. Open with WinDbg and run <font name='Mono' size='7'>!analyze -v</font>; they often retain the failing component without a full bug check."],
        ["Symbols and reload", "<font name='Mono' size='7'>.symfix C:\\symbols; .reload /f</font><br/>Use the Microsoft public symbol server, or a private symbol path that contains the vendor PDBs. A wrong or missing symbol resolves the stack to the wrong function and sends you to the wrong driver."],
    ]
    out.append(make_table(setup, [108, 416], font="TableTiny", first_col_bold=True, pad_v=1.5, pad_h=4.0))

    out.append(S("WinDbg command set for a stop-code dump", size=12.5))
    windbg = [
        ["Command", "Use and interpretation"],
        ["!analyze -v", "Bug check code, arguments, probable cause, process, image, stack text, and failure bucket. Start here, then verify the claimed module against the raw stack and loaded image list."],
        [".bugcheck / .trap", "Raw bug check code and four arguments; decode the exception record and trap frame when the code is 0x1E, 0x3B, 0x50, 0x7E, or 0xD1."],
        ["k, kb, kc, kn", "Kernel stack with frames, arguments, and frame numbers. Caller frames show which driver passed the bad pointer or IRP; one-frame stacks usually mean a corrupted stack or bad unwind data."],
        ["lm / lmvm [module]", "Loaded modules and per-module image base, size, timestamp, checksum, and PDB path. A timestamp or path that differs from the installed package indicates a stale, replaced, or tampered binary."],
        ["!drvobj [driver] 2", "Driver object, dispatch table, and device object chain. Use it to confirm which driver owns the device object or IRP that faulted."],
        ["!devobj [device] / !irp [addr]", "Device object and attached stack; IRP stack locations and pending flags. Essential for 0x9F, 0xA5, 0xCE, and storage or power-management hangs."],
        ["!pool [addr] / !poolused 2", "Pool block tag and allocation context; pool usage by tag. Pool tags identify the component that allocated or freed the corrupted block (for example IRP, MmSt, Ntfs, and third-party tags)."],
        ["!process 0 0 / !thread / !peb", "Process list, current thread, and process environment block for user-mode crashes. Switch context with <font name='Mono' size='7'>.process /r /p [EPROCESS]</font> before inspecting user stacks."],
        ["!chkimg -d [module]", "Compares the loaded image in memory with the on-disk image. Differences flag hot-patched or corrupted code; confirm against the vendor package before blaming the file."],
        ["!verifier 3 / !errrec [addr]", "Verifier statistics and per-driver counters; WHEA error record decode via <font name='Mono' size='7'>!errrec</font>, then <font name='Mono' size='7'>!whea</font> for the error source table."],
    ]
    out.append(make_table(windbg, [126, 398], font="TableTiny", col_styles={0: "TableCodeSmall"}, pad_v=1.45, pad_h=4.0))

    out.append(S("Driver Verifier and WHEA attribution", size=12.5))
    vrows = [
        ["Task", "Command / rule"],
        ["Targeted Verifier", "<font name='Mono' size='7'>verifier /standard /driver nvlddmkm.sys rt640x64.sys</font><br/>Enable only suspected third-party drivers after creating a restore point. Standard flags cover special pool, forced IRQL, pool tracking, I/O verification, deadlock detection, DMA, and security checks."],
        ["Special-pool isolation", "<font name='Mono' size='7'>verifier /flags 0x1 /driver mydriver.sys</font><br/>Use when a stop code suggests an overrun or use-after-free. <font name='Mono' size='7'>verifier /querysettings</font> shows active flags; <font name='Mono' size='7'>verifier /query</font> shows live counters; <font name='Mono' size='7'>verifier /log vlog.txt</font> writes a log."],
        ["Boot-loop recovery", "<font name='Mono' size='7'>verifier /reset</font> from WinRE Command Prompt, or <font name='Mono' size='7'>verifier /bootmode resetonbootfail</font> before applying flags. Without this, a Verifier bug check can make the system unbootable."],
        ["WHEA decode", "Read the WHEA-Logger event XML (Severity, ErrorSource, ErrorType, ProcessorId, PCIe device fields) and the 0x124 arguments. Arg1 identifies the source class: 0 machine check, 1 corrected machine check, 2 corrected platform error, 3 NMI, 4 uncorrectable PCIe, 5 generic hardware error. Use <font name='Mono' size='7'>!errrec</font> for the record and MCACOD/MSCOD fields; distinguish CPU cache/ECC, memory patrol scrub, and PCIe AER before replacing parts."],
    ]
    out.append(make_table([["Driver Verifier and WHEA", ""]] + vrows, [108, 416], font="TableTiny", first_col_bold=True, pad_v=1.6, pad_h=4.0))
    out.append(callout("Verifier reset and triage rules", "On a Verifier stop, identify the driver from <b>!verifier 3</b> and the stack before changing flags. One WHEA event on an overclocked or XMP system does not prove bad hardware. Kernel-Power 41 is not a bug check.", "warning", small=True, space_before=1, space_after=1))
    return out


def boot_expert_chapter(pages):
    out = [PageBreak(), ChapterHeader("05", "Boot, UEFI & Secure Boot Repair", "ESP/GPT/BCD surgery, Secure Boot, TPM, offline repair, and firmware boot failures", "ch05")]

    # Page 1 — UEFI repair
    out += [S("UEFI boot repair: GPT, ESP, BCD, Secure Boot", "uefi_repair", size=19)]
    out.append(P("Identify the firmware mode first: UEFI uses GPT plus a FAT32 EFI System Partition (ESP) with \\EFI\\Microsoft\\Boot\\bootmgfw.efi; legacy/CSM uses MBR plus the active partition and bootmgr. Rebuild the mode that matches the installed Windows, not the mode that happens to boot your rescue stick.", "Lead"))
    uefi = [
        ["Fault / state", "Action and command"],
        ["Find the ESP and Windows volume", "<font name='Mono' size='7'>diskpart</font> -> <font name='Mono' size='7'>list disk</font> -> <font name='Mono' size='7'>select disk N</font> -> <font name='Mono' size='7'>list partition</font>. The ESP is the small FAT32 system partition (usually 100–500 MB). In WinRE assign it: <font name='Mono' size='7'>select partition X</font> -> <font name='Mono' size='7'>assign letter=S</font>. Confirm the Windows volume by label and size; it may not be C:."],
        ["ESP missing or unbootable", "If the disk is GPT and the ESP is intact but files are gone: assign S:, then <font name='Mono' size='7'>bcdboot D:\\Windows /s S: /f UEFI /l en-us</font>. If the ESP partition was deleted, recreate it with <font name='Mono' size='7'>create partition efi size=260</font>, <font name='Mono' size='7'>format fs=fat32 quick</font>, assign S:, then bcdboot. Do not use <font name='Mono' size='7'>diskpart clean</font> on a populated disk."],
        ["BCD store missing or corrupt", "<font name='Mono' size='7'>bcdboot D:\\Windows /s S: /f UEFI</font> rebuilds the store and boot files. For inspection: <font name='Mono' size='7'>bcdedit /store S:\\EFI\\Microsoft\\Boot\\BCD /enum all</font>. Check device/osdevice/path point to the real Windows volume and <font name='Mono' size='7'>\\Windows\\system32\\winload.efi</font>. Back up with <font name='Mono' size='7'>bcdedit /export S:\\BCD-backup</font> before manual edits."],
        ["Firmware boot entry absent or NVRAM lost", "Check <font name='Mono' size='7'>bcdedit /enum firmware</font>. If Windows Boot Manager is absent from NVRAM, use firmware setup (add boot file \\EFI\\Microsoft\\Boot\\bootmgfw.efi), a UEFI shell (<font name='Mono' size='7'>bcfg boot add 0 FS0:\\EFI\\Microsoft\\Boot\\bootmgfw.efi \"Windows Boot Manager\"</font>), or Linux <font name='Mono' size='7'>efibootmgr -c -d /dev/nvme0n1 -p 1 -L \"Windows Boot Manager\" -l '\\EFI\\Microsoft\\Boot\\bootmgfw.efi'</font>. A BIOS update or NVRAM clear can remove the entry without touching the disk."],
        ["GPT header or partition table damaged", "Check for a backup GPT header before any write. Linux: <font name='Mono' size='7'>sgdisk -v /dev/sdX</font> and <font name='Mono' size='7'>sgdisk -e /dev/sdX</font>; inspect with <font name='Mono' size='7'>gdisk -l</font>. DISKPART has no GPT repair; do not initialize or clean the disk. If the primary GPT is gone, restore from backup with TestDisk or gdisk and verify the ESP and MSR partitions exist."],
        ["Secure Boot violation / invalid signature", "Check state: <font name='Mono' size='7'>Confirm-SecureBootUEFI</font> in PowerShell, or BIOS setup for Secure Boot, Setup Mode, PK/KEK/db/dbx. An unsigned boot loader, an old shim, or a dbx revocation triggers the screen. Use only signed Microsoft or vendor media; update firmware keys; do not leave Secure Boot disabled permanently on a BitLocker system."],
        ["TPM / BitLocker recovery", "<font name='Mono' size='7'>manage-bde -status</font>, <font name='Mono' size='7'>manage-bde -protectors -get C:</font>, <font name='Mono' size='7'>tpmtool getdeviceinformation</font> or <font name='Mono' size='7'>Get-Tpm</font>. PCR 7/11 measurements change after Secure Boot, BIOS, or boot-order changes. Unlock with the 48-digit recovery key; suspend before firmware work: <font name='Mono' size='7'>manage-bde -protectors -disable C: -rebootcount 1</font>; re-enable afterwards. Never clear the TPM before escrowing the key."],
        ["Legacy/CSM repair", "MBR mode only: mark the system partition active (<font name='Mono' size='7'>diskpart select partition 1</font> -> <font name='Mono' size='7'>active</font>), then <font name='Mono' size='7'>bootsect /nt60 SYS /mbr</font>; run <font name='Mono' size='7'>bootrec /fixmbr</font>, <font name='Mono' size='7'>bootrec /fixboot</font>, and <font name='Mono' size='7'>bootrec /rebuildbcd</font> as separate commands. Rebuild legacy boot files with <font name='Mono' size='7'>bcdboot D:\\Windows /s C: /f BIOS</font> when the system volume is C:."],
        ["winload.efi missing or 0xc000000f/0xc0000225", "Rebuild ESP with bcdboot first; then verify the Windows volume with <font name='Mono' size='7'>chkdsk D: /f</font> and offline SFC. If winload.efi or winresume.efi itself is corrupt, replace via offline SFC or DISM from matching media; do not copy boot files from a different Windows build."],
        ["SATA/RAID/VMD/AHCI mismatch", "0x7B or INACCESSIBLE_BOOT_DEVICE after a firmware change is usually controller mode. Restore the original mode (AHCI vs RAID/Intel RST vs VMD). If the mode must change, boot Safe Mode with the BitLocker key available, or inject the storage driver offline with DISM and set its service Start value. Do not toggle modes repeatedly without the recovery key."],
    ]
    out.append(make_table(uefi, [126, 398], font="TableTiny", first_col_bold=True, pad_v=1.9, pad_h=4.0))
    out.append(codebox([
        "rem WinRE Command Prompt - verify volume letters in diskpart first",
        "diskpart",
        "  list disk",
        "  select disk 0",
        "  list partition",
        "  rem EFI System Partition (FAT32, 100-500 MB)",
        "  select partition 1",
        "  assign letter=S",
        "  exit",
        "bcdboot D:\\Windows /s S: /f UEFI /l en-us",
        "bcdedit /store S:\\EFI\\Microsoft\\Boot\\BCD /enum all",
        "manage-bde -status",
    ], label="UEFI ESP rebuild and BCD verification", small=True, space_before=2, space_after=2))

    # Page 2 — WinRE advanced repair
    out += [PageBreak(), S("WinRE: advanced repair sequence", "winre", size=19)]
    out.append(P("WinRE is a PE environment on the recovery partition or USB media. Its drive letters are assigned at boot, and its offline registry and servicing commands act on the image you name. Read <font name='Mono' size='8'>SrtTrail.txt</font>, CBS logs, and pending transactions before running repairs.", "Lead"))
    wr = [
        ["Task", "Command / path and rule"],
        ["WinRE registration", "<font name='Mono' size='7'>reagentc /info</font> shows enabled state, location, and recovery image. <font name='Mono' size='7'>reagentc /disable</font> stages Winre.wim under <font name='Mono' size='7'>C:\\Windows\\System32\\Recovery</font>; <font name='Mono' size='7'>reagentc /enable</font> re-registers it after partition or image repair. <font name='Mono' size='7'>reagentc /boottore</font> forces the next boot into WinRE. A 0x80070643 WinRE update failure usually means the recovery partition is too small or WinRE is disabled."],
        ["Find volumes and hives", "<font name='Mono' size='7'>diskpart</font> -> <font name='Mono' size='7'>list volume</font>. X: is the PE ramdisk; Windows may be D: or E:. Offline hives are <font name='Mono' size='7'>[Windows]:\\Windows\\System32\\config\\SYSTEM</font>, <font name='Mono' size='7'>SOFTWARE</font>, <font name='Mono' size='7'>SAM</font>, <font name='Mono' size='7'>SECURITY</font>, <font name='Mono' size='7'>DEFAULT</font>. SrtTrail: <font name='Mono' size='7'>[Windows]:\\Windows\\System32\\LogFiles\\Srt\\SrtTrail.txt</font>."],
        ["Offline component store", "<font name='Mono' size='7'>dism /Image:D:\\ /Cleanup-Image /ScanHealth</font><br/><font name='Mono' size='7'>dism /Image:D:\\ /Cleanup-Image /RestoreHealth /Source:wim:E:\\sources\\install.wim:6 /LimitAccess</font><br/>The index must match the installed edition and build; list it with <font name='Mono' size='7'>dism /Get-WimInfo /WimFile:E:\\sources\\install.wim</font>. Then run <font name='Mono' size='7'>dism /Image:D:\\ /Cleanup-Image /StartComponentCleanup /ResetBase</font> only after the image is healthy."],
        ["Offline SFC", "<font name='Mono' size='7'>sfc /scannow /offbootdir=D:\\ /offwindir=D:\\Windows /offlogfile:C:\\sfc-offline.log</font><br/>Use the real Windows volume. Offline SFC needs the correct boot directory and Windows directory; a wrong letter checks the wrong volume or fails with pending repairs."],
        ["Offline package rollback", "<font name='Mono' size='7'>dism /Image:D:\\ /Get-Packages /Format:Table</font><br/><font name='Mono' size='7'>dism /Image:D:\\ /Remove-Package /PackageName:Package_for_RollupFix~... /NoRestart</font><br/>Match the exact package identity from CBS.log or Get-Packages. For a stuck servicing transaction: <font name='Mono' size='7'>dism /Image:D:\\ /Cleanup-Image /RevertPendingActions</font>; read the log before deleting pending.xml."],
        ["Offline driver removal", "<font name='Mono' size='7'>dism /Image:D:\\ /Get-Drivers /Format:Table</font><br/><font name='Mono' size='7'>dism /Image:D:\\ /Remove-Driver /Driver:oem12.inf /NoRestart</font><br/>Use for a boot-looping third-party filter, storage, or AV driver. Removing the package does not remove UpperFilters/LowerFilters registry values; edit those in the loaded SYSTEM hive."],
        ["Load a registry hive", "<font name='Mono' size='7'>reg load HKLM\\OFF D:\\Windows\\System32\\config\\SYSTEM</font><br/>Query <font name='Mono' size='7'>HKLM\\OFF\\Select</font> for Current/Default/LastKnownGood; inspect <font name='Mono' size='7'>HKLM\\OFF\\ControlSet00X\\Services\\[svc]\\Start</font>. Always <font name='Mono' size='7'>reg unload HKLM\\OFF</font> before reboot."],
        ["Startup Repair log", "Read <font name='Mono' size='7'>SrtTrail.txt</font> for the failed repair action and bug check. Startup Repair can rebuild basic boot files and apply limited registry repairs; it will not fix a failing SSD, wrong controller mode, or corrupted hives."],
    ]
    out.append(make_table(wr, [120, 404], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=3.2, pad_h=4.0))
    out.append(codebox([
        "rem Offline service and hive inspection from X:\\Windows\\System32",
        "dism /Image:D:\\ /Cleanup-Image /ScanHealth",
        "dism /Image:D:\\ /Cleanup-Image /RestoreHealth /Source:wim:E:\\sources\\install.wim:6 /LimitAccess",
        "sfc /scannow /offbootdir=D:\\ /offwindir=D:\\Windows",
        "reg load HKLM\\OFF D:\\Windows\\System32\\config\\SYSTEM",
        "reg query HKLM\\OFF\\Select",
        "reg query HKLM\\OFF\\ControlSet001\\Services\\stornvme",
        "reg unload HKLM\\OFF",
    ], label="WinRE offline repair essentials", small=True, space_before=3, space_after=2))

    # Page 3 — Password reset from Command Prompt
    out += [PageBreak(), S("Reset a local Windows password from Command Prompt", "password_reset", size=18.5)]
    out.append(P("Use this only on a PC you own or have written permission to repair. It resets local Windows accounts only, not Microsoft or domain accounts. Back up data and have the BitLocker recovery key first.", "Lead"))
    pw_paths = [
        ["Situation", "Command Prompt path", "Limit or warning"],
        ["Signed in as an administrator", "Open Command Prompt as administrator. Use <b>net user</b> to list accounts and reset the local password.", "Local accounts only."],
        ["Locked out of a local account", "Open WinRE Command Prompt. Temporarily swap <b>utilman.exe</b> for <b>cmd.exe</b>, reset with <b>net user</b>, then restore the original file.", "Have the BitLocker recovery key, a backup, and owner permission first."],
        ["Microsoft or domain account", "Reset a Microsoft account online at account.microsoft.com/password. Ask IT to reset a domain account in Active Directory.", "<b>net user</b> cannot change Microsoft or domain passwords."],
    ]
    out.append(make_table(pw_paths, [118, 226, 180], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.0, pad_h=4.0))

    out.append(S("A. Reset from an administrator Command Prompt", size=12.5))
    out.append(codebox([
        "net user",
        "net user \"OwnerName\" *",
    ], label="Signed in as admin - * hides the new password and keeps it off command history", small=True, space_before=2, space_after=2))

    out.append(S("B. Reset a locked-out local account from WinRE", size=12.5))
    out.append(steps([
        "<b>Open WinRE Command Prompt.</b> Hold Shift while choosing Restart, or use Settings > System > Recovery > Advanced startup. On a PC that will not boot, use Windows installation USB > Repair your computer. Choose Troubleshoot > Advanced options > Command Prompt.",
        "<b>Find the Windows drive letter.</b> Run <b>diskpart</b>, then <b>list volume</b>, then <b>exit</b>. In WinRE the Windows volume is often D:, not C:. Use its real letter in every command below.",
        "<b>Swap the Accessibility tool for Command Prompt.</b> Delete any old <b>utilman.exe.bak</b> first, then run the backup, copy, and reboot commands below from WinRE. Keep <b>utilman.exe.bak</b>; you must restore it after the reset.",
        "<b>Reset at login, then restore utilman.exe from WinRE.</b> Click Accessibility to open Command Prompt. Run <b>net user</b> to get the account name, then run the commands below. After the reboot, open WinRE Command Prompt again and run the last two commands. If Accessibility does not open, restore <b>utilman.exe</b> from WinRE Command Prompt.",
    ], space_before=0, space_after=1, pad_v=3.0))
    out.append(codebox([
        "rem WinRE Command Prompt - replace D: with the Windows volume",
        "diskpart",
        "list volume",
        "exit",
        "D:",
        "cd \\Windows\\System32",
        "if exist utilman.exe.bak del utilman.exe.bak",
        "ren utilman.exe utilman.exe.bak",
        "copy cmd.exe utilman.exe",
        "wpeutil reboot",
    ], label="WinRE: back up the Accessibility tool and open Command Prompt at login", small=True, space_before=1, space_after=2))
    out.append(codebox([
        "net user",
        "net user \"OwnerName\" \"NewStrongPassword!\"",
        "shutdown /r /t 0",
        "rem In WinRE Command Prompt after reboot, replace D: with the Windows volume:",
        "del D:\\Windows\\System32\\utilman.exe",
        "ren D:\\Windows\\System32\\utilman.exe.bak utilman.exe",
    ], label="Login screen: reset, then restore utilman.exe from WinRE after reboot", small=True, space_before=1, space_after=2))
    out.append(callout("Restore utilman.exe and protect the account", "Never leave cmd.exe renamed as utilman.exe: anyone at the login screen could open a command prompt with system rights. A password reset can cut off EFS-encrypted files and stored credentials. Copy important data first and give the new password to the owner in person.", "danger", small=True, space_before=2, space_after=0))

    # Page 4 — Offline repair
    out += [PageBreak(), S("Offline system repair: hives, drivers, updates, and boot rollback", "offline_repair", size=18.5)]
    out.append(P("Offline repair edits the installed Windows image from WinRE or WinPE. Load hives under temporary keys, make the smallest change that addresses the logged failure, unload every hive, and verify boot-critical services and filters before the first reboot.", "Lead"))
    sig = [
        ["Failure signature", "Offline action and exact target"],
        ["INACCESSIBLE_BOOT_DEVICE (0x7B) after SATA/RAID/VMD change", "Restore the original firmware controller mode first. If intentionally changing mode, load SYSTEM and inspect <font name='Mono' size='7'>ControlSet00X\\Services\\storahci</font>, <font name='Mono' size='7'>stornvme</font>, <font name='Mono' size='7'>iaStorAC</font>, <font name='Mono' size='7'>iaStorVD</font>, <font name='Mono' size='7'>amd_sata</font>; set the matching driver Start=0. Inject a missing boot driver: <font name='Mono' size='7'>dism /Image:D:\\ /Add-Driver /Driver:E:\\drivers\\[file].inf /Recurse</font>."],
        ["Stuck update, CBS rollback, or 0x800F errors in WinRE", "Read <font name='Mono' size='7'>D:\\Windows\\Logs\\CBS\\CBS.log</font>. Run <font name='Mono' size='7'>dism /Image:D:\\ /Cleanup-Image /RevertPendingActions</font>, then remove the exact failing package with <font name='Mono' size='7'>dism /Image:D:\\ /Remove-Package /PackageName:[identity] /NoRestart</font>. Do not delete WinSxS or pending.xml without reading the CBS log and backing up the image."],
        ["AV, backup, or disk-filter driver boot loop", "Load SYSTEM and check <font name='Mono' size='7'>ControlSet00X\\Control\\Class\\{4D36E967-E325-11CE-BFC1-08002BE10318}\\UpperFilters</font> and LowerFilters, plus the driver service Start value. Remove the offending filter value; remove the package with <font name='Mono' size='7'>dism /Image:D:\\ /Remove-Driver /Driver:oemNN.inf</font>. Keep the class key backup; deleting all filters breaks storage."],
        ["Driver Verifier boot loop", "From WinRE Command Prompt run <font name='Mono' size='7'>verifier /reset</font>. If WinRE is unavailable, load the SYSTEM hive and inspect <font name='Mono' size='7'>ControlSet00X\\Control\\Session Manager\\Memory Management\\VerifyDrivers</font> and <font name='Mono' size='7'>VerifyDriverLevel</font> before clearing. Re-enable Verifier only for one named driver."],
        ["Registry hive corrupt (0xC000014C / 0xC0000218)", "Check <font name='Mono' size='7'>D:\\Windows\\System32\\config\\RegBack</font>. If it contains a valid hives backup, save the original as .bad and copy the matching backup over the corrupt hive while Windows is offline. To inspect a backup first, load it under a temporary key with <font name='Mono' size='7'>reg load</font>. RegBack is empty by default on many Windows 10/11 installs; use System Restore or repair install if no backup exists."],
        ["Pending file rename or stuck servicing", "Load SYSTEM and query <font name='Mono' size='7'>ControlSet00X\\Control\\Session Manager\\PendingFileRenameOperations</font>. Remove only entries tied to a known failed installer after saving the value to a .reg file. Also check <font name='Mono' size='7'>C:\\Windows\\WinSxS\\pending.xml</font> and the RebootPending/PackagesPending keys under the loaded SOFTWARE hive's <font name='Mono' size='7'>Microsoft\\Windows\\CurrentVersion\\Component Based Servicing</font> key; use DISM /RevertPendingActions before manual deletion."],
        ["User profile or shell failure after update", "Load <font name='Mono' size='7'>SOFTWARE</font> and check <font name='Mono' size='7'>Microsoft\\Windows NT\\CurrentVersion\\ProfileList\\[SID]</font> ProfileImagePath, State, and .bak keys. Load <font name='Mono' size='7'>D:\\Users\\[user]\\NTUSER.DAT</font> as a temporary hive to inspect shell folders and policies. Do not delete a profile before copying its data."],
        ["Boot files broken after servicing", "Rebuild with <font name='Mono' size='7'>bcdboot D:\\Windows /s S: /f UEFI</font> (or <font name='Mono' size='7'>/f BIOS</font> for legacy). Verify BCD with <font name='Mono' size='7'>bcdedit /store S:\\EFI\\Microsoft\\Boot\\BCD /enum all</font>. If BCD is intact but winload fails, run offline SFC and DISM first."],
        ["Windows Update pending packages or WinRE disabled", "Check <font name='Mono' size='7'>reagentc /info</font>; re-enable with <font name='Mono' size='7'>reagentc /enable</font>. Inspect pending packages with <font name='Mono' size='7'>dism /Image:D:\\ /Get-Packages</font>. Do not delete WinRE partition or recovery files to clear an update error; fix the partition size or disable/reset WinRE with reagentc."],
    ]
    out.append(make_table(sig, [146, 378], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=2.6, pad_h=4.0))
    out.append(codebox([
        "reg load HKLM\\OFF D:\\Windows\\System32\\config\\SYSTEM",
        "reg query HKLM\\OFF\\Select",
        "reg query HKLM\\OFF\\ControlSet001\\Control\\Session Manager\\PendingFileRenameOperations",
        "reg export HKLM\\OFF\\ControlSet001\\Control\\Session Manager\\PendingFileRenameOperations E:\\pfr-backup.reg",
        "reg delete HKLM\\OFF\\ControlSet001\\Control\\Session Manager /v PendingFileRenameOperations /f",
        "reg unload HKLM\\OFF",
        "dism /Image:D:\\ /Cleanup-Image /RevertPendingActions",
        "verifier /reset",
    ], label="Offline hive edit and pending-action rollback", small=True, space_before=3, space_after=2))

    # Page 4 — Boot error messages and codes
    out += [PageBreak(), S("Boot error messages and codes", "boot_errors", size=19)]
    out.append(P("Match the exact status code and the failing file or boot phase. Codes with the same hex value differ by context: 0xC000000F is a missing BCD/winload target, 0xC0000225 is a missing device or file in the boot chain, and 0xC0000185 is an I/O failure. Repair order runs from non-destructive boot reconstruction to offline servicing and hardware isolation.", "Lead"))
    errs = [
        ["Code / message", "Meaning", "Fix order"],
        ["0xC000000E", "STATUS_NO_SUCH_DEVICE: boot device or BCD entry not found.", "Verify firmware detection and boot mode; check ESP/BCD with bcdedit /enum; rebuild ESP via bcdboot; chkdsk; replace drive only if detection fails in BIOS and another system."],
        ["0xC000000F", "STATUS_NO_SUCH_FILE: missing BCD, winload.efi, or winresume.efi.", "Inspect BCD store and device/path values; bcdboot to ESP or system volume; offline SFC/DISM; chkdsk /f; repair install if the image is corrupt."],
        ["0xC0000225", "STATUS_NOT_FOUND: a required boot file or BCD device is missing.", "Confirm the Windows volume and ESP letters; bcdboot; verify BCD with bcdedit /enum all; chkdsk; check Secure Boot and firmware boot entry."],
        ["0xC0000001", "STATUS_UNSUCCESSFUL: generic boot failure from BCD, driver, or boot file.", "Startup Repair log; rebuild ESP/BCD via bcdboot; undo latest update/driver; offline SFC/DISM; test RAM and drive."],
        ["0xC000021A", "STATUS_SYSTEM_PROCESS_TERMINATED: winlogon, csrss, or another user-mode critical process died.", "Uninstall latest quality/feature update from WinRE; offline SFC/DISM; System Restore; in-place repair install; test RAM and disk if it recurs."],
        ["0xC0000185", "STATUS_IO_DEVICE_ERROR: Windows cannot read the boot device.", "Reseat SATA/NVMe and cables; check BIOS controller mode and drive detection; chkdsk /f; check SMART; test drive in another system."],
        ["0xC0000098", "BCD has no valid OS entry or the BCD store is corrupt.", "Boot WinRE; bcdboot D:\\Windows /s S: /f UEFI; if legacy use bootrec /scanos and /rebuildbcd; verify BCD enum; chkdsk."],
        ["0xC0000006", "STATUS_IN_PAGE_ERROR: required boot or driver file could not be read from disk.", "Check drive cables, SMART, and BIOS mode; chkdsk /f; offline SFC/DISM; test RAM; replace drive if sector errors return."],
        ["0xC000014C", "Bad system registry hive or missing registry file at boot.", "Try Last Known Good; System Restore; restore matching hive from RegBack; chkdsk /f; test RAM/disk; in-place repair install."],
        ["0xC0000221", "Image checksum mismatch: a system file or driver is corrupt.", "Offline SFC/DISM; undo recent unsigned driver; chkdsk /f; test RAM; in-place repair install."],
        ["0xC0000428", "Invalid image hash: boot loader blocked an altered or unsigned file.", "Remove newest unsigned driver/hardware; update firmware and Windows; check Secure Boot db/dbx and test-signing policy; repair boot files."],
        ["0xC0000605", "Image certificate revoked: boot file blocked by dbx or a revoked certificate.", "Check firmware date/time; update Windows and firmware; recreate boot media from current Microsoft sources; restore known-good boot files."],
        ["0xC000007B", "Invalid image format: 32/64-bit mismatch, corruption, or wrong firmware mode.", "Match UEFI/legacy mode and architecture; offline SFC/DISM; remove recent driver; verify boot files from matching build."],
        ["BOOTMGR is missing", "Legacy boot manager or active partition boot files missing.", "Check boot order and drive detection; mark the system partition active in diskpart; bootsect /nt60 SYS /mbr; bcdboot D:\\Windows /s C: /f BIOS; chkdsk."],
        ["winload.efi missing / not found", "UEFI loader missing from ESP or BCD path wrong.", "Assign S: to ESP and run bcdboot D:\\Windows /s S: /f UEFI; verify \\EFI\\Microsoft\\Boot\\bootmgfw.efi; offline SFC; check Secure Boot."],
        ["INACCESSIBLE_BOOT_DEVICE (0x7B)", "Windows loses the boot controller during kernel initialization.", "Restore original SATA/RAID/VMD/AHCI mode with BitLocker key; load storage driver offline via DISM; set service Start=0; chkdsk; test drive."],
        ["BitLocker recovery screen", "TPM measurements changed or key protector mismatch; not a boot file fault.", "Match key ID and enter 48-digit recovery key; check BIOS/TPM/boot changes; never clear TPM before escrowing key; suspend protectors before firmware work."],
        ["The Boot Configuration Data is missing", "BCD store missing or corrupt on the boot volume/ESP.", "Rebuild with bcdboot; inspect store with bcdedit; verify device/osdevice/path; run chkdsk on the ESP and Windows volume."],
    ]
    out.append(make_table(errs, [116, 152, 256], font="TableTiny", col_styles={0: "TableCodeSmall"}, pad_v=2.1, pad_h=4.0))
    out.append(callout("Boot repair decision rule", "Rebuild boot files only after confirming which volume holds Windows and which partition is the ESP. If bcdboot succeeds but the same status returns, stop rebuilding and read the boot log, CBS.log, and drive SMART; repeated BCD rebuilds on a failing SSD or mismatched controller mode hide the real fault. Keep BitLocker recovery keys available before changing firmware, ESP, or boot mode.", "info", small=True, space_before=2, space_after=2))
    return out
