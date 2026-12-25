"""Advanced data-recovery and encryption pages for Chapter 4."""
from guide_lib import (P, PageBreak, callout, codebox, make_table, side_by_side, sidebar_box,
    steps,
)
from content_start import S


def recovery_extra_pages(pages):
    out = []

    # Page 1 — deep recovery workflow
    out += [PageBreak(), S("Deep data recovery: image before you repair", "data_recovery_deep", size=19)]
    out.append(P("When a drive is failing, every minute of use can destroy more data. The goal is to copy the drive once, at the lowest stress, to another disk. Repair the file system on a copy, never on the original. If the drive clicks, beeps, or is not detected, stop and consider a lab.", "Lead"))
    out.append(steps([
        "<b>Ask what matters most.</b> Find out which folders, accounts, or databases the owner needs. Recover those first, not the whole drive in alphabetical order. Confirm the owner accepts that some files may be lost.",
        "<b>Stop writes to the patient drive.</b> Do not install software on it. Do not run chkdsk, diskpart clean, factory reset, or Windows startup repair on it. Set the BIOS boot order so you boot from rescue media instead.",
        "<b>Triage the fault.</b> Healthy drive with deleted files: software recovery. Slow or bad-sector drive: image it. Clicking, spinning down, or not detected in BIOS: physical fault; power it off and use a lab. SSD that disappears: controller or power fault; limit power-on time.",
        "<b>Connect with the safest adapter.</b> Use a direct SATA connection or a known-good USB dock/UCSI adapter. A failing USB bridge can drop the drive mid-copy. Prefer SATA or NVMe in a desktop over a cheap USB enclosure for long copies.",
        "<b>Check capacity and destination.</b> Use a destination drive at least as large as the used data on the source. Format it with a file system that can hold the files: NTFS or exFAT on Windows, ext4 or exFAT on Linux. Do not use FAT32 for files over 4 GB.",
        "<b>Image or clone the drive.</b> Use ddrescue, HDDSuperClone, or a hardware imager. Save a map file so you can resume. If the drive overheats, stops responding, or makes new noises, stop and let it cool or send it to a lab.",
        "<b>Work on the image.</b> Mount the image read-only, run file-system checks only on the copy, and recover files to a third drive. Keep the source untouched until the customer confirms the data.",
    ], space_before=0, space_after=3))
    out.append(side_by_side(
        sidebar_box("What you need", [
            "A known-good rescue PC or Linux Live USB with enough ports.",
            "Destination drive with free space greater than the source used space.",
            "ddrescue/HDDSuperClone, TestDisk, PhotoRec, DMDE or R-Studio, and a write blocker if available.",
            "Labeled drives: patient, image, and output. Never work on an unlabeled disk.",
        ], "info", width=250, label="Kit"),
        sidebar_box("Do not do this", [
            "Do not run chkdsk /f or /r on a clicking drive.",
            "Do not initialize, format, or “clean” the disk in Disk Management.",
            "Do not copy recovered files back onto the failing drive.",
            "Do not freeze a drive in a sealed bag except as a last short attempt; condensation can make it worse.",
        ], "warning", width=250, label="Data killers"),
        left_w=250, gap=24, space_before=3, space_after=3,
    ))
    out.append(callout("When to send it to a lab", "Use a professional lab for clicking drives, drives not detected in BIOS, strong burnt smells, dropped drives, failed SSD controllers, encrypted drives with no key, or RAID arrays with more than one failed member. Ask for a written quote, no-recovery/no-fee terms, and whether they open the drive in a cleanroom. Do not open the drive yourself; one dust particle on the platters can end recovery.", "danger", small=True, space_before=2, space_after=2))

    # Page 2 — ddrescue and HDDSuperClone
    out += [PageBreak(), S("Clone a failing drive with ddrescue or HDDSuperClone", "ddrescue_clone", size=19)]
    out.append(P("A full clone copies every sector, including bad ones. An image file works the same and lets you try multiple recovery tools without touching the patient drive again. Always keep the map file; it lets the tool resume without re-reading good areas.", "Lead"))
    out.append(S("ddrescue: image a drive in Linux"))
    out.append(codebox([
        "# List disks first. Confirm the patient and destination by size and model.",
        "lsblk -o NAME,SIZE,MODEL,SERIAL",
        "",
        "",
        "# First pass: fast copy, skip bad areas, write a map file.",
        "sudo ddrescue -f -n /dev/sdb /dev/sdc /root/drive.map",
        "",
        "",
        "# Second pass: retry bad areas, direct access, trim errors.",
        "sudo ddrescue -f -r3 -d /dev/sdb /dev/sdc /root/drive.map",
        "",
        "",
        "# Image to a file instead of a disk (mounted destination):",
        "sudo ddrescue -f -r3 /dev/sdb /mnt/backup/drive.img /mnt/backup/drive.map",
        "",
        "",
        "# Mount an image read-only for recovery tools:",
        "sudo mount -o ro,loop,offset=$((2048*512)) /mnt/backup/drive.img /mnt/rescue",
    ], label="ddrescue commands — use the real device letters", space_after=6, pad_v=35))
    out.append(side_by_side(
        sidebar_box("HDDSuperClone", [
            "Linux GUI tool built for failing drives. Choose source, destination, and map file; run a quick pass, then retries.",
            "It can power-cycle the drive through a supported relay to reset a hung controller.",
            "Use direct AHCI/SATA ports where possible. USB bridges drop more often on bad sectors.",
        ], "tip", width=250, label="GUI option", pad_v=36),
        sidebar_box("Read the ddrescue output", [
            "<b>rescued</b> grew to the full size: the copy is complete. Check the error count.",
            "<b>errsize</b> is unreadable data. Try a second pass with more retries or another tool.",
            "<b>Mapfile</b> records finished, failed, and pending areas. Keep it with the image.",
        ], "info", width=250, label="Pass or fail", pad_v=36),
        left_w=250, gap=24, space_before=6, space_after=6,
    ))
    out.append(callout("Healthy drives: Clonezilla is fine", "For a healthy drive upgrade, a USB dock and Clonezilla or bootable vendor software work well. For a failing drive, use ddrescue or HDDSuperClone, not a one-click clone tool that stops at the first bad sector. After cloning, remove the original drive from service and verify the copy boots and opens files.", "tip", small=True, space_before=6, space_after=2, pad_v=34))

    # Page 3 — deleted file recovery tools
    out += [PageBreak(), S("Recover deleted files: TestDisk, PhotoRec, DMDE, and R-Studio", "file_recovery_tools", size=18.5)]
    out.append(P("Deleted files are recoverable when their data blocks have not been overwritten. Stop using the drive or installing software on it. Scan a clone or image if the drive has bad sectors. Recover to a different drive every time.", "Lead"))
    tools = [
        ["Tool", "Best for", "How to use it safely"],
        ["TestDisk", "Lost or damaged partitions and boot sectors", "Scan the disk, list partitions, copy files from the damaged partition, then write a new partition table only on a clone or after backing up the table."],
        ["PhotoRec", "Deleted photos, videos, documents by file signature", "Choose the source disk or image, choose a destination on another drive, choose file types, and run deep search if needed. File names are lost; files are grouped by type."],
        ["DMDE", "Undelete, partition recovery, and raw file extraction on Windows/Linux", "Use a clone when possible. Run full scan, preview files, and recover to another drive. Do not write to the source."],
        ["R-Studio / UFS Explorer", "Professional recovery from damaged file systems, RAID, and NAS", "Create an image first, then scan the image. Supports RAID reconstruction and many file systems. Paid tools with trial scan."],
        ["Recuva / Windows File Recovery", "Undelete on healthy NTFS/exFAT volumes", "Install on another PC or run portable, not on the patient drive. Recover to a different disk. Limited for overwritten or SSD data."],
        ["Windows Previous Versions / File History", "Accidental edits or deletion when protection was on", "Right-click the folder > Properties > Previous Versions, or restore from File History/OneDrive version history if sync is enabled."],
    ]
    out.append(make_table(tools, [108, 152, 264], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=9.5, pad_h=3.9))
    out.append(steps([
        "<b>Stop writes now.</b> Every file saved, app installed, or Windows update downloaded can overwrite deleted data. Shut down cleanly or connect the drive read-only from another PC.",
        "<b>Check backups first.</b> Look at File History, OneDrive/Google Drive versions, Volume Shadow Copies, recycle bin, and the app's autosave/temp folders. It is faster and safer than a scan.",
        "<b>Clone the drive.</b> If the drive is healthy you may scan it read-only. If it clicks, stops responding, or has bad sectors, clone it with ddrescue first and scan the image.",
        "<b>Recover to a third drive.</b> Never recover files onto the same disk. Keep the original untouched until the owner confirms all important files open.",
        "<b>Explain SSD limits.</b> TRIM tells an SSD to erase deleted blocks, so waiting makes recovery less likely. Power the SSD off after the initial failure and keep writes to a minimum. Encryption without the key cannot be recovered by file tools.",
    ], space_before=6, space_after=6, pad_v=13.9))
    out.append(callout("Freezing a drive is a last resort", "A drive that clicks may spin for a few minutes after chilling. Put it in a sealed anti-static bag in the fridge or freezer only as a last attempt, dry it fully, and copy fast. Condensation can destroy it. Do not freeze an SSD, and never freeze a drive that may hold the only copy of important data if a lab is an option.", "warning", small=True, space_before=6, space_after=2))

    # Page 4 — encrypted drives
    out += [PageBreak(), S("Encrypted drives: BitLocker, FileVault, and keys", "encrypted_drives", size=19)]
    out.append(P("Full-disk encryption protects data with a key. A repair cannot decrypt the drive without the key. Ask for the password, recovery key, or BitLocker recovery key before you begin. Save the key and prove it works before firmware, boot, or disk changes.", "Lead"))
    enc = [
        ["System", "Where to find the key", "Before you repair"],
        ["Windows BitLocker", "48-digit recovery key in Microsoft account, Entra/Active Directory, printed copy, or USB. Find key ID with manage-bde -protectors -get C:.", "Run manage-bde -status. Suspend protection for one reboot before BIOS, TPM, Secure Boot, or boot-order work. Re-enable after."],
        ["Windows device encryption", "Recovery key in the Microsoft account that first signed in on the device.", "Sign in to the account and save the key. Check Settings > Privacy and security > Device encryption."],
        ["macOS FileVault", "Personal recovery key shown at setup, iCloud account, or institutional recovery key from IT.", "Boot Recovery and unlock with the password/key. Save a new key before reinstalling or replacing parts."],
        ["Hardware encrypted SSD (SED)", "Drive password or BIOS/UEFI user/HDD password set by the OEM.", "If the BIOS password is lost, the drive cannot be unlocked; replace it or contact the maker with proof of purchase."],
        ["VeraCrypt / third-party", "Password or key file held by the owner.", "Mount read-only from another PC with the same or newer version. Do not format when prompted."],
    ]
    out.append(make_table(enc, [104, 214, 206], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.5, pad_h=3.9))
    out.append(steps([
        "<b>Check the lock state.</b> In Windows run manage-bde -status C:. In WinRE the drive letters may shift; run manage-bde -status to list volumes and protection status.",
        "<b>Find the key by ID.</b> The recovery screen shows a key ID. Search the owner's Microsoft account at account.microsoft.com/devices/recoverykey or the work account's recovery keys. Match the ID, not just any key from the account.",
        "<b>Save the key before any change.</b> Print or write the key and test it by rebooting. A firmware update or TPM clear without the key can make the data unrecoverable.",
        "<b>Suspend for one reboot.</b> Run manage-bde -protectors -disable C: -rebootcount 1 (or pause in Settings) before a BIOS update or hardware move. Re-enable protection and confirm after the repair.",
        "<b>Do not bypass protection.</b> The owner or their IT admin must provide the key. Do not clear TPM, wipe the drive, or use cracking tools. If the key is lost, tell the owner clearly and offer data recovery or a clean install only with permission.",
        "<b>Recovering from a clone.</b> A sector clone preserves encryption. Open the image on a trusted PC with the key, or use recovery software that supports the encryption. The key is still required.",
    ], space_before=3, space_after=3))
    out.append(codebox([
        "manage-bde -status",
        "manage-bde -protectors -get C:",
        "manage-bde -unlock C: -RecoveryPassword <48-digit-key>",
        "manage-bde -protectors -disable C: -rebootcount 1",
        "manage-bde -protectors -enable C:",
    ], label="BitLocker: status, unlock, suspend, re-enable"))
    out.append(callout("Diskpart clean is not a repair", "On an encrypted or failing drive, diskpart clean removes the partition table and makes recovery harder. It does not unlock BitLocker and it does not fix failing hardware. If a Windows installer or online guide tells you to run clean to get past an error, stop and back up or get the key first.", "danger", small=True, space_before=2, space_after=2))
    return out
