"""More boot status codes, boot messages, and BitLocker/Secure Boot errors for Chapter 6."""
from guide_lib import (P, PageBreak, callout, codebox, make_table, steps,
)
from content_start import S


def _boot_page(title, anchor, lead, header, rows, widths, cols, trailing=None):
    data = [header] + rows
    out = [PageBreak(), S(title, anchor, size=19), P(lead, "Lead")]
    out.append(make_table(data, widths, font="TableSmall", col_styles=cols,
                          pad_v=2.35, pad_h=4.0))
    if trailing:
        out.extend(trailing)
    return out


def boot_extra_pages(pages):
    out = []
    widths = [88, 142, 294]
    out += _boot_page(
        "More boot status codes and setup errors", "boot_codes_more",
        "These codes appear on a black screen, in Windows Recovery, or during Windows setup. Write the exact code and any named file before you change anything. Most are boot-file or storage faults, not a dead motherboard.",
        ["Code", "What it means", "Why it happens and fix in order"],
        [
            ["0xC0000005", "Access violation during boot", "A boot-critical driver or system file touched invalid memory. 1 Undo the latest driver/update from WinRE. 2 SFC and DISM. 3 Test RAM. 4 Startup Repair. 5 In-place repair."],
            ["0xC0000006", "In-page I/O error", "Windows could not read a required file from disk. 1 Check drive cables and BIOS detection. 2 chkdsk /f in WinRE. 3 SFC/DISM. 4 Test SMART. 5 Replace the drive if errors return."],
            ["0xC000000D", "Invalid parameter", "The BCD or a boot file has invalid data. 1 Startup Repair. 2 Rebuild BCD (bootrec). 3 For UEFI run bcdboot. 4 chkdsk /f. 5 System Restore."],
            ["0xC0000034", "Object name not found", "A boot file or BCD entry is missing. 1 Remove USB drives. 2 Startup Repair. 3 bootrec /rebuildbcd. 4 bcdboot or bcdedit repair. 5 In-place repair."],
            ["0xC000007B", "Invalid image format", "A 32/64-bit mismatch or corrupt system file/driver. 1 Startup Repair. 2 SFC/DISM from WinRE. 3 Remove recent unsigned driver. 4 Check BIOS/UEFI mode. 5 In-place repair."],
            ["0xC0000098", "BCD has no valid OS entry", "The BCD store exists but contains no working Windows entry. 1 Boot from WinRE media. 2 Run bootrec /rebuildbcd. 3 Run bcdboot C:\\Windows. 4 chkdsk /f. 5 Repair install."],
            ["0xC00000E9", "Unexpected I/O error", "Windows lost the boot device during startup. 1 Remove USB/SD devices. 2 Reseat drive and cables. 3 Check BIOS detects the drive. 4 chkdsk and SMART. 5 Test/replace the drive."],
            ["0xC000014C", "Bad registry file", "A registry hive needed at boot is missing or damaged. 1 Try Last Known Good. 2 System Restore in WinRE. 3 chkdsk /f. 4 Restore hive from backup. 5 In-place repair."],
            ["0xC0000218", "Cannot load registry file", "Registry file is corrupt or unreadable. 1 Last Known Good. 2 System Restore. 3 chkdsk /f. 4 Test RAM/disk. 5 In-place repair or clean install."],
            ["0xC0000221", "Image checksum mismatch", "A system driver or file is corrupt. 1 SFC/DISM from WinRE. 2 Test RAM. 3 chkdsk /f. 4 Startup Repair. 5 In-place repair."],
            ["0xC0000428", "Invalid image hash", "The boot loader blocked an unsigned or altered file. 1 Remove the newest unsigned driver/hardware. 2 Update BIOS and Windows. 3 Check Secure Boot settings. 4 Use official signed files. 5 Do not leave test signing on."],
            ["0xC0000605", "Image certificate revoked", "A boot file's certificate is revoked or blocked. 1 Check date/time in BIOS. 2 Update Windows/boot files. 3 Recreate USB/ISO from Microsoft. 4 System Restore. 5 In-place repair."],
            ["0x80070017", "Data error (CRC) during setup", "Install media, USB drive, or the target drive has a read error. 1 Recreate the USB with the official Media Creation Tool. 2 Try another USB port/drive. 3 Test RAM. 4 Check SMART. 5 Replace faulty hardware."],
            ["0x8007025D", "Windows cannot install required files", "The install image or USB media is corrupt, or RAM/disk is faulty. 1 Re-download the ISO. 2 Recreate USB with Rufus or Media Creation Tool. 3 Try a different USB stick/port. 4 Test RAM. 5 Check SMART."],
            ["0x80070570", "File or directory is corrupted", "Setup cannot read a file from the media or target disk. 1 Recreate USB. 2 Check drive cables and SMART. 3 Run diskpart clean only after backup. 4 Use another USB drive. 5 Replace the drive if it fails."],
            ["0x8007000D", "Invalid data", "A file in the ISO or download is corrupt. 1 Re-download the official ISO. 2 Verify the hash if offered. 3 Recreate the USB. 4 Use another USB port/drive. 5 Retry setup."],
            ["0x80300024", "Cannot install to this location", "The selected partition/disk is unsupported or has conflicting partitions. 1 Back up data. 2 In setup press Shift+F10 and use diskpart to check. 3 Delete only the target partitions. 4 Check BIOS RAID/AHCI mode. 5 Disconnect other drives."],
        ],
        widths,
        {0: "TableCodeSmall"},
    )

    out += _boot_page(
        "Boot messages without a code", "boot_messages",
        "Some firmware and boot-loader errors print only a sentence. Read the exact sentence, then check the drive and boot mode before you reinstall Windows. Any procedure that erases a disk starts with a backup.",
        ["Message on screen", "Where it comes from", "Why it happens and fix in order"],
        [
            ["Bootmgr is missing", "Windows Boot Manager", "The active partition, BCD, or drive is missing. 1 Remove USB drives. 2 Check BIOS drive detection and boot order. 3 Startup Repair from install media. 4 bootrec /rebuildbcd or bcdboot. 5 Test drive."],
            ["NTLDR is missing", "Legacy MBR boot loader", "Old BIOS boot files are missing or boot order is wrong. 1 Check boot order and legacy/CSM mode. 2 Disconnect other drives. 3 Startup Repair. 4 Repair MBR/BCD. 5 Reinstall only if the disk has no valid OS."],
            ["Operating system not found", "BIOS/UEFI boot", "The firmware cannot find a bootable drive. 1 Check BIOS detection and boot order. 2 Reseat drive/cable. 3 Match UEFI vs Legacy mode to the OS install. 4 Repair MBR/BCD. 5 Test or replace the drive."],
            ["No bootable device", "BIOS/UEFI boot", "Same as above: no bootable drive or wrong boot mode. 1 Remove USB/SD. 2 Check BIOS storage page. 3 Reseat drive. 4 Repair boot files. 5 Test the drive on another PC."],
            ["Invalid partition table", "MBR boot loader", "The partition table is damaged or has conflicting active partitions. 1 Back up the drive from rescue media. 2 Bootrec /fixmbr and /fixboot from WinRE. 3 TestDisk can repair the table. 4 chkdsk. 5 Replace the drive if SMART is bad."],
            ["A disk read error occurred", "MBR boot loader", "A bad sector, cable, or MBR read failure. 1 Back up data first. 2 Check drive cable and SMART. 3 chkdsk /f from WinRE. 4 Repair MBR/BCD. 5 Replace the drive if sector errors return."],
            ["Reboot and select proper Boot device", "BIOS/UEFI boot", "The firmware tried a non-boot device or the drive is missing. 1 Remove USB/SD. 2 Check boot order. 3 Confirm the drive is detected. 4 Match UEFI/Legacy mode. 5 Repair boot files or test drive."],
            ["Windows failed to start. A recent hardware or software change...", "Windows Boot Manager", "Windows needs Startup Repair. Read the Status code and File shown. 1 Use Startup Repair. 2 Undo the recent hardware/software change. 3 Use the exact status code row. 4 System Restore. 5 In-place repair."],
            ["The Boot Configuration Data is missing or contains errors", "Windows Boot Manager", "The BCD store is corrupt or points to a missing OS. 1 Startup Repair. 2 bootrec /rebuildbcd. 3 bcdboot C:\\Windows. 4 chkdsk /f. 5 Repair install."],
            ["Your PC needs to be repaired", "Windows Boot Manager", "A required device or file is missing. Read the code and file shown. 1 Startup Repair. 2 Check drive detection and cables. 3 Use the matching code in the boot tables. 4 chkdsk. 5 In-place repair."],
            ["Windows Boot Manager has no entries", "Windows Boot Manager", "The BCD store lost its Windows entry. 1 Boot WinRE. 2 Run bootrec /scanos. 3 bootrec /rebuildbcd. 4 bcdboot C:\\Windows. 5 chkdsk if the OS volume is unreadable."],
            ["Missing operating system", "MBR boot loader", "The active partition has no boot files or the drive is missing. 1 Check BIOS detection and boot order. 2 Remove USB/SD. 3 Startup Repair. 4 Repair MBR/BCD. 5 Test the drive."],
            ["PXE-E61: Media test failure, check cable", "Network boot (PXE)", "The PC tried to boot from the network because no local boot device worked. 1 Check boot order; disable network boot. 2 Check drive detection. 3 Reseat drive/cable. 4 Repair boot files. 5 Test the drive."],
            ["An operating system wasn't found", "Firmware boot", "No bootable OS or wrong boot mode. 1 Remove USB/SD. 2 Set correct boot order. 3 Match UEFI/Legacy mode. 4 Startup Repair or repair MBR/BCD. 5 Test drive."],
        ],
        [132, 112, 280],
        {0: "TableBoldSmall"},
    )

    out += _boot_page(
        "Secure Boot, TPM, and BitLocker recovery screens", "secure_boot_errors",
        "Stop and save the recovery key before you change firmware, TPM, or boot settings. A BitLocker recovery screen is a protection feature, not a Windows failure. Never clear a TPM or wipe a drive to get past it.",
        ["Screen or message", "What it means", "Why it happens and fix in order"],
        [
            ["BitLocker Recovery: Enter recovery key", "Windows needs the 48-digit key to unlock the drive.", "Triggered by TPM change, BIOS update, Secure Boot change, boot order change, or moved drive. 1 Find the key ID on screen. 2 Get the key from the Microsoft account, Entra/work account, printed copy, or USB. 3 Enter it and boot. 4 Suspend BitLocker before firmware or boot changes. 5 Save the key somewhere safe."],
            ["Secure Boot Violation / Invalid signature detected", "UEFI Secure Boot found an unsigned or altered boot file.", "Unsigned bootloader/driver, Linux dual-boot shim, or BIOS keys. 1 Check date/time. 2 Remove the new hardware or boot media. 3 Update BIOS from the maker. 4 In BIOS, confirm Secure Boot keys are installed. 5 Use official signed OS files; do not disable Secure Boot permanently."],
            ["TPM device not found / TPM 2.0 missing", "The firmware TPM is off, cleared, or not detected.", "Disabled PTT/fTPM/AMD fTPM, BIOS update, or damaged TPM. 1 Enter BIOS and enable Intel PTT or AMD fTPM. 2 Update BIOS. 3 Save BitLocker key first. 4 Clear TPM only if the key is saved. 5 Repair install if BitLocker still fails."],
            ["This device cannot use BitLocker / TPM not ready", "BitLocker cannot use the TPM in its current state.", "TPM disabled or not owned. 1 Enable TPM in BIOS. 2 Initialize/clear TPM with the recovery key saved. 3 Check tpm.msc. 4 Update BIOS. 5 Re-enable BitLocker after the key is escrowed."],
            ["BitLocker: Recovery key does not match", "The entered key is for another drive or has a typing error.", "Wrong key ID, language/keyboard layout, or wrong account. 1 Compare the key ID on screen. 2 Use the on-screen keyboard. 3 Check Microsoft account, work account, printed copy, and USB. 4 Ask the owner or IT admin. 5 Do not erase the drive."],
            ["BitLocker recovery loop after BIOS update", "TPM measurements changed and the key is not accepted.", "Firmware or Secure Boot changed. 1 Get the recovery key. 2 Boot and enter it. 3 In Windows run manage-bde -protectors -disable C: -rebootcount 1 before the next firmware change. 4 Re-enable after updates. 5 Check TPM in tpm.msc."],
            ["BitLocker: This drive is locked / 0x80310000", "The volume is locked and cannot be read.", "Key not provided or TPM change. 1 Use manage-bde -status. 2 Unlock with manage-bde -unlock C: -RecoveryPassword &lt;key&gt; from admin/WinRE. 3 Save the key. 4 Suspend before boot changes. 5 Check drive health."],
            ["Secure Boot: System cannot find required file", "A boot file is missing or blocked by Secure Boot.", "Corrupt BCD/winload or unsigned file. 1 Startup Repair. 2 SFC/DISM in WinRE. 3 Update BIOS. 4 Use official Windows media to repair boot. 5 In-place repair."],
        ],
        [136, 130, 258],
        {0: "TableBoldSmall"},
        [
            steps([
                "<b>Save the key before any firmware or disk work.</b> Print the 48-digit BitLocker recovery key or store it where the owner can reach it. The key ID on the recovery screen must match the key you use.",
                "<b>Suspend BitLocker for one reboot.</b> In an admin prompt run the command below, or pause protection in Settings. Re-enable it after the repair and save the new key.",
                "<b>Check the TPM without clearing it.</b> Run tpm.msc and confirm TPM 2.0 is ready. Clearing the TPM destroys the protector, so never clear it until the recovery key is saved and tested.",
                "<b>If the key is blocked, fix the disk without wiping it.</b> Check BIOS mode, Secure Boot, and boot order. Try the drive in another PC if it is removable. Do not use diskpart clean or factory reset to bypass encryption.",
                "<b>Get authorized help when the owner has no key.</b> Microsoft cannot recover a lost key. The owner or their IT admin must supply it. A data-recovery lab may ask for the key too; encryption is not a repairable Windows fault.",
            ], space_before=3, space_after=3),
            codebox([
                "rem Run in an administrator Command Prompt",
                "manage-bde -status C:",
                "manage-bde -protectors -get C:",
                "manage-bde -protectors -disable C: -rebootcount 1",
                "manage-bde -protectors -enable C:",
            ], label="BitLocker: inspect, suspend, and re-enable"),
            callout("What not to do", "Do not disable Secure Boot and leave it off. Do not clear the TPM to silence a prompt. Do not delete or format a locked volume. Do not run diskpart clean from random online guides. Each step can destroy the data or the key that opens it.", "danger", small=True, space_before=0, space_after=2),
        ],
    )
    return out
