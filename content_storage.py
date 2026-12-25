"""Chapter 3 (RAM Faults) and Chapter 4 (Storage and Hard Drives)."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, checklist, codebox, compare_box,
    make_table, side_by_side, sidebar_box, steps,
)
from content_start import S, pg


def chapter_ram(pages):
    out = [PageBreak(), ChapterHeader("03", "RAM Faults", "Test memory in the right order, then repair or upgrade it", "ch03")]
    out += [
        P("Bad memory can look like a bad driver, a bad Windows install, or a bad motherboard. It can also leave no error at all. Test RAM directly, one variable at a time.", "Lead"),
        S("Signs of a RAM problem", "ram_signs", size=19),
    ]
    signs = [
        ["What you see", "Why RAM is on the list"],
        ["Blue screens at random, often under load or while gaming", "Memory corruption produces different stop codes each time; no single driver fits."],
        ["PC will not POST; no image with a RAM-related beep or DRAM debug LED", "Firmware stops at memory training before video is ready."],
        ["Programs close with access violations, or files save with corruption", "Data in RAM can be altered before it reaches the drive."],
        ["PC passes one day and fails the next; works with one stick only", "A marginal module, slot, or board connection changes with heat and position."],
        ["New RAM kit: no boot, black screen, or memory training loop", "Wrong generation, wrong slot, unstable XMP/EXPO profile, or bent CPU pins."],
        ["Crashes during sleep/wake or after moving a laptop", "Loose SO-DIMM or dirty contacts break during vibration."],
        ["Windows Memory Diagnostic or MemTest86 shows an error", "Direct evidence. Test each stick and slot to isolate the part."],
        ["Several mismatched stop codes after a RAM upgrade", "Mixing kits or ranks can force unstable timings. Go back to one stick."],
    ]
    out.append(make_table(signs, [208, 316], font="TableSmall", first_col_bold=True, pad_v=3.3, pad_h=4.5))
    out.append(S("Stop codes that often mean memory", "ram_codes"))
    code_rows = [
        ["Stop code", "Name", "Why memory is suspect"],
        ["0x0000001A", "MEMORY_MANAGEMENT", "A memory management error was caught. RAM, a driver, or the disk can cause it."],
        ["0x0000001E", "KMODE_EXCEPTION_NOT_HANDLED", "A kernel-mode driver touched bad memory or a bad fault address."],
        ["0x00000050", "PAGE_FAULT_IN_NONPAGED_AREA", "A driver or RAM referenced memory that was not there."],
        ["0x0000003B", "SYSTEM_SERVICE_EXCEPTION", "A system service hit an invalid address; RAM and drivers are the top two causes."],
        ["0x0000007E", "SYSTEM_THREAD_EXCEPTION_NOT_HANDLED", "A thread hit an exception. Test RAM before you blame the named driver."],
        ["0x0000000A", "IRQL_NOT_LESS_OR_EQUAL", "A kernel driver accessed memory at an invalid IRQL; often RAM or a driver."],
        ["0x000000EF", "CRITICAL_PROCESS_DIED", "A critical process ended. RAM, storage, and system files are all possible."],
    ]
    out.append(make_table(code_rows, [70, 182, 272], font="TableSmall", col_styles={0: "TableCodeSmall"},
                          first_col_bold=False, pad_v=2.7, pad_h=4.2))
    out.append(callout("A pass is not a guarantee", "Marginal RAM can pass one short test and fail under heat or load. If crashes continue after a clean Windows Memory Diagnostic, run MemTest86 for four full passes and test each stick alone. Also check storage, drivers, heat, and the power supply.", "warning", small=True, space_before=3, space_after=2))
    out.append(P("For the full blue-screen fix sequence, see Chapter 5 on page " + pg(pages, "bsod_read") + ". For memory-related stop codes, test RAM first, then drivers.", "Caption"))

    # Page 2 — test RAM
    out += [PageBreak(), S("Test RAM in the right order", "ram_test", size=19)]
    out.append(P("Start with the built-in tool. If it finds nothing, or you need proof for a return, boot MemTest86 from a USB drive and test each module alone.", "Lead"))
    out.append(steps([
        "<b>Record the layout.</b> Open Task Manager > Performance > Memory. Note total size, speed, slots used, and form factor. On a desktop or upgradeable laptop, confirm how many slots are free. RAM fixed to the board cannot be removed.",
        "<b>Run Windows Memory Diagnostic.</b> Press Win+R, type <b>mdsched.exe</b>, and choose “Restart now and check for problems”. The basic test takes about 10–30 minutes. Do not use the PC during the test.",
        "<b>Run MemTest86 when you need a real answer.</b> Download it only from <b>memtest86.com</b>. Write it to an empty USB drive, boot from that drive, and let all four passes finish. With 16 GB this can take several hours. Any red error line means the memory subsystem is not trustworthy.",
        "<b>Test one stick at a time.</b> Label the sticks A and B. Install only A in the first slot the manual names for single-stick boot. Run MemTest86. Repeat with B. A stick that fails alone is bad; test it in a second slot to be sure the slot is not the cause.",
        "<b>Test the slots and CPU memory controller.</b> Clean slots with air, reseat firmly, and try another channel. If known-good RAM fails in one slot only, suspect the slot, bent CPU pins, or the board. If it fails in every slot at high speed, lower the speed or disable XMP/EXPO and retest.",
        "<b>Handle laptop memory correctly.</b> Power off, unplug AC, disconnect the internal battery first, then release both SO-DIMM latches. Touch a ground point before handling the module. On some laptops the RAM is under the keyboard, not the bottom cover; check the service manual.",
        "<b>Read the result.</b> Errors in one stick = replace that stick. Errors in one slot with known-good RAM = board, slot, or CPU socket. Errors only with two sticks together = CPU memory controller, BIOS, or incompatible modules. No errors but crashes continue = test storage, PSU, heat, and drivers.",
        "<b>Verify after the fix.</b> Re-enable XMP/EXPO only after four clean passes at default speed. Then run four more passes, use the PC normally for a day, and record the result in the repair log.",
    ], space_before=0, space_after=3))
    out.append(codebox([
        "mdsched.exe",
        "Get-CimInstance Win32_PhysicalMemory | Format-Table BankLabel, DeviceLocator, Capacity, Speed, PartNumber",
    ], "Run mdsched.exe from Run (Win+R). Run the PowerShell line to list each module."))
    out.append(side_by_side(
        sidebar_box("Reading MemTest86", [
            "<b>0 errors after 4 passes</b> — memory passed this test. Keep investigating other causes.",
            "<b>Any red line</b> — a bit failed. Reseat, test each stick alone, and lower speed.",
            "<b>Thousands at one address</b> — likely the stick in a specific slot.",
            "<b>Errors spread across all sticks</b> — suspect the CPU memory controller or board.",
        ], "info", width=250, label="Results"),
        sidebar_box("Before you test", [
            "Save your work and close every app; the test reboots.",
            "Set BIOS to optimized defaults and turn off XMP/EXPO for the baseline.",
            "Use wired power on a laptop. A dead battery can end the test early.",
            "MemTest86 is a bootable tool, not a Windows app. A USB drive will be erased when you write it.",
        ], "tip", width=250, label="Bench notes"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 3 — fix and upgrade
    out += [PageBreak(), S("Repair, replace, or upgrade memory", "ram_fix", size=19)]
    out.append(P("Most RAM faults end with a replacement module. The goal is to buy the right part once, install it without ESD damage, and prove it is stable.", "Lead"))
    out.append(steps([
        "<b>Identify the form factor.</b> Desktops use long DIMMs. Most laptops use SO-DIMMs. Thin, light, and many modern gaming laptops use LPDDR fixed to the board. Search the exact model's service manual or use the memory report from the previous page.",
        "<b>Match the generation and voltage.</b> DDR3, DDR4, and DDR5 are not interchangeable and have different notches. Do not mix ECC server memory with non-ECC desktop memory unless the board and CPU support it. Laptop SO-DIMMs are usually non-ECC.",
        "<b>Check speed, rank, and capacity limits.</b> The board will run mixed sticks at the slowest supported speed. Check the maximum total and maximum per slot. For dual-channel performance, install equal sticks in the slots the manual pairs. With two sticks on a four-slot board, those are commonly A2 and B2.",
        "<b>Prefer a matched kit.</b> Two modules sold as a kit are tested together. Adding a second dissimilar stick often works at a lower speed, but it is not guaranteed. When you upgrade, replace rather than mix if stability matters.",
        "<b>Install with power removed.</b> Shut down, unplug AC, hold the power button for 15 seconds, and wear an ESD strap. Disconnect the laptop battery. Open the retaining clips, align the notch, and press evenly until the clips click. Do not touch the gold contacts.",
        "<b>Expect memory training.</b> A new kit can make the first boot take 1–2 minutes with a blank screen and a DRAM LED. Let it train once before you panic. If it still fails, reseat, test one stick, and clear CMOS.",
        "<b>Check BIOS, then stress-test.</b> Confirm the BIOS sees the full capacity and speed. Enable XMP/EXPO only if you want the rated profile. Run MemTest86 for four passes. A failed profile is not a bad stick if it passes at default speed.",
        "<b>Confirm in Windows.</b> Task Manager and <b>Get-CimInstance</b> should show the new total and speed. If blue screens return, remove the profile, test each stick alone, or return the kit.",
    ], space_before=0, space_after=3))
    ram_types = [
        ["Type", "Where you find it", "Buying note"],
        ["DDR3 DIMM", "Older desktops (roughly 2008–2016)", "1.5 V standard, 1.35 V DDR3L. Not compatible with DDR4 slots."],
        ["DDR4 DIMM", "Desktops from about 2015–2023", "1.2 V. Common speeds 2400–3600 MT/s. Check XMP support."],
        ["DDR5 DIMM", "Newer desktop boards (Intel 12th gen and later, AMD AM5)", "1.1 V, on-module power management. Two-stick kits are the safe choice."],
        ["SO-DIMM (DDR3/4/5)", "Laptops, mini PCs, some all-in-ones", "Short module with the same generation rules. Check thickness and slot access."],
        ["On-board LPDDR", "Thin laptops, tablets, many handhelds", "Not upgradeable. Confirm before you promise a RAM upgrade."],
    ]
    out.append(make_table(ram_types, [98, 190, 236], font="TableSmall", first_col_bold=True, pad_v=2.9, pad_h=4.2))
    out.append(callout("If the PC will not start after a RAM upgrade", "Power off, unplug, and reseat the module. Try one stick in the primary slot. Clear CMOS. Remove XMP/EXPO. Confirm the notch and generation. If the old stick works alone, the new kit or its compatibility is the problem, not the whole machine.", "warning", small=True, space_before=4, space_after=2))
    return out


# ---------------------------------------------------------------------------
# Chapter 4 — Storage and Hard Drives
# ---------------------------------------------------------------------------
def chapter_storage(pages):
    out = [PageBreak(), ChapterHeader("04", "Storage and Data Recovery", "Warning signs, SMART data, drive tests, cloning, recovery, and SSD upgrades", "ch04")]
    out += [
        P("Storage is the one part where a test can destroy the data you are trying to save. If the drive clicks, disappears, or holds something irreplaceable, back up or image it before you run any repair tool.", "Lead"),
        S("Twelve warning signs of a failing drive", "drive_signs", size=18.5),
    ]
    out.append(checklist([
        "<b>Clicking, ticking, grinding, or beeping</b> — a mechanical hard drive is in trouble. Stop using it.",
        "<b>Files open slowly, freeze Explorer, or copy at 1–5 MB/s</b> with no background task.",
        "<b>“Scan and fix” or chkdsk runs at every boot</b> after clean shutdowns.",
        "<b>SMART status is Caution or Bad</b> in CrystalDiskInfo or BIOS.",
        "<b>Files are corrupt after a clean shutdown</b>, or folders show as empty or RAW.",
        "<b>The drive vanishes</b> from BIOS, Disk Management, or Device Manager, then returns.",
        "<b>Task Manager shows 100% active time</b> with near-zero throughput.",
        "<b>Blue screens</b> with INACCESSIBLE_BOOT_DEVICE, UNEXPECTED_STORE_EXCEPTION, or KERNEL_DATA_INPAGE_ERROR.",
        "<b>Apps fail to update or save</b>; temporary files disappear; settings reset.",
        "<b>Windows asks to format a drive</b> that worked yesterday. Do not click Format.",
        "<b>SMART temperature stays high</b>, or the drive is hot enough to burn a finger.",
        "<b>SSD health falls fast</b>: low available spare, media errors, or read-only mode after a fault.",
    ], cols=2, style="BodySmall", space_after=3))
    out.append(S("SMART attributes that matter", "smart"))
    smart = [
        ["Indicator (ID)", "What it means", "What to do"],
        ["Reallocated sectors (05)", "The drive remapped bad sectors to a spare area. Raw value above 0.", "Back up now. Replace if the number grows on the next check."],
        ["Current pending sectors (C5)", "Sectors that could not be read and await remapping.", "Back up now. A surface scan may force a remap, but weak sectors can worsen."],
        ["Offline uncorrectable (C6)", "Bad sectors that the drive could not remap.", "Treat the drive as failing. Replace it."],
        ["Reported uncorrectable (BB)", "Errors the drive could not correct; data may be lost.", "Back up and replace. Do not use for important data."],
        ["Spin retry count (0A)", "The drive needed several tries to start its spindle.", "Mechanical wear. Replace the drive."],
        ["CRC errors (C7)", "Data got corrupted between the drive and the controller.", "Replace the SATA cable and reseat. This is usually a cable fault, not the disk."],
        ["Power-on hours (09)", "Total running hours. Not an error by itself.", "Over about five years, plan a backup and replacement for an HDD."],
        ["SSD wear / spare / media errors", "Percentage used, Available Spare, Media Errors, Critical Warning. Exact names vary by maker.", "Any Critical Warning, media errors, or spare near threshold: back up and replace."],
    ]
    out.append(make_table(smart, [112, 196, 216], font="TableSmall", first_col_bold=True, pad_v=2.7, pad_h=4.0))
    out.append(callout("Raw values are not always decimal", "Some drives report SMART values in hex or encode temperature and wear in vendor-specific bytes. Trust the tool's interpretation and the trend, not one number. A single pending sector, or any growing error count, is a serious warning on a drive that holds only data.", "info", small=True, space_before=3, space_after=2))

    # Page 2 — diagnose
    out += [PageBreak(), S("Diagnose the drive without killing it", "drive_diag", size=19)]
    out.append(P("Back up first. Then test the cable and connection, read SMART, and only run a repair scan when the drive is healthy enough to survive it.", "Lead"))
    out.append(compare_box(
        "Back up before you scan",
        ["Copy irreplaceable folders to an external drive or cloud storage.", "Use copy tools that report errors instead of skipping them silently.",
         "Clone the whole drive if it still reads and you need the OS too.", "Keep the original untouched until the copy is verified."],
        "Never do this to a failing drive",
        ["Run <b>chkdsk /r</b> or defragment on a clicking drive.", "Run factory “zero fill” or secure erase to “fix” errors.",
         "Keep booting a laptop that asks to format the only copy.", "Trust a freezer trick; condensation can finish the job."],
        space_before=0, space_after=4,
    ))
    out.append(steps([
        "<b>Copy the data.</b> Connect an external drive and copy the most important files first. If the drive disappears or copies stall, stop and go to the recovery steps on page " + pg(pages, "drive_replace") + ".",
        "<b>Check the physical link.</b> Power off. Reseat SATA data and power connectors or the M.2 drive. Try a new SATA cable and another motherboard port. For an external drive, try another USB cable and a rear port.",
        "<b>Read the SMART health.</b> Use CrystalDiskInfo (free) or the drive maker's tool. Note the health rating, temperature, reallocated sectors, pending sectors, uncorrectable sectors, and CRC errors. Save a screenshot or write the values down.",
        "<b>Run a read-only file-system check.</b> From an admin Command Prompt on the installed Windows, run <b>chkdsk C: /scan</b>. It checks the file system without dismounting the volume. It does not repair bad sectors.",
        "<b>Run a full surface test only after a backup.</b> <b>chkdsk C: /r</b> or the maker's long test can take hours. Use it when SMART is clean but files still corrupt, and you already have a copy. If the drive is failing, skip it.",
        "<b>Check how Windows sees the disk.</b> Run the PowerShell commands below. Note media type (HDD/SSD/Unspecified), health status, and size. Open Disk Management and confirm the disk is online and its partitions look correct.",
        "<b>Read the system log.</b> Open Event Viewer > Windows Logs > System. Filter for sources <b>disk</b>, <b>Ntfs</b>, <b>storahci</b>, <b>stornvme</b>, and <b>volmgr</b>. Event IDs such as 7, 11, 51, 129, and 153 indicate bad blocks, controller resets, or timeouts.",
        "<b>Check SSD-specific settings.</b> Keep 10–20% of the SSD free. Run <b>fsutil behavior query DisableDeleteNotify</b>: 0 means TRIM is enabled, 1 means disabled. Update firmware with the maker's tool only after suspending BitLocker. Check temperature and host writes.",
        "<b>Choose the repair.</b> Bad cable or CRC errors: replace the cable. Corrupt file system with clean SMART: repair and retest. Pending or uncorrectable sectors, clicking, or failing SMART: clone or replace. RAW partition: stop and use recovery software or a lab.",
    ], space_before=0, space_after=3))
    out.append(codebox([
        "chkdsk C: /scan",
        "Get-PhysicalDisk | Format-Table FriendlyName, MediaType, HealthStatus, OperationalStatus, Size",
        "fsutil behavior query DisableDeleteNotify",
    ], "Command Prompt (admin) or PowerShell (admin)"))
    out.append(callout("chkdsk /r is not a data-recovery tool", "A repair scan assumes the drive can read every sector. On a weak drive, long scans can take hours and push it past the point of recovery. If the data is valuable, image the drive first or send it to a professional lab.", "danger", small=True, space_before=0, space_after=2))

    # Page 3 — repair / clone / replace
    out += [PageBreak(), S("Repair, clone, or replace the drive", "drive_replace", size=19)]
    out.append(P("Pick the path by two questions: how sick is the drive, and how valuable is the data? The right answer is sometimes “stop and call a lab”, not “run more tools”.", "Lead"))
    paths = [
        ["Condition", "Goal", "Action"],
        ["Healthy SMART, Windows corrupt or slow", "Keep the drive", "Fix Windows with SFC and DISM. Run chkdsk /f. Check free space and startup load."],
        ["SMART warns, drive still reads, data matters", "Move the data now", "Copy files, then clone or image the drive to a new SSD. Keep the old drive unchanged until verified."],
        ["Clicking, beeping, not detected, critical data", "Protect the data", "Power off. Do not freeze, drop, or repeatedly retry it. Use a cleanroom data-recovery lab."],
        ["Old HDD, no important data, PC still boots", "Upgrade and refresh", "Replace with an SSD. Clone or clean-install Windows, then restore from backup."],
    ]
    out.append(make_table(paths, [150, 102, 272], font="TableSmall", first_col_bold=True, pad_v=3.3, pad_h=4.2))
    out.append(S("Clone or image a drive in 8 steps", "drive_clone"))
    out.append(steps([
        "<b>Get the right target.</b> For a clone, use a new SSD at least as large as the source drive's used space (same size or larger is simplest). For an image, use an external drive with at least 1.5 times the used space.",
        "<b>Choose a tool.</b> Clonezilla is free and bootable. Many SSD makers bundle Acronis or a clone utility. Use a reputable imaging tool that can verify the image. For a failing drive, <b>ddrescue</b> from a Linux rescue USB is the safer choice because it skips bad areas and can resume.",
        "<b>Back up the BitLocker key.</b> Suspend BitLocker protection before firmware, BIOS, or boot-mode changes. If the drive is encrypted and you clone it, the target still needs the key.",
        "<b>Boot the tool from USB.</b> Do not clone a running Windows system drive. Shut down completely (disable Fast Startup), boot the clone tool, and identify disks by capacity and model, not by drive letter.",
        "<b>Clone or image.</b> Source is the old drive; destination is the new drive. Choose to copy only used sectors when the destination is smaller. On a sick drive, image first, then clone from the image to the new SSD.",
        "<b>Verify before you wipe anything.</b> Boot the new drive or mount the image. Check that Windows starts, files open, and the user profile is intact. Keep the old drive untouched until this passes.",
        "<b>Swap safely.</b> Power off, unplug, drain, and wear a strap. For a laptop, disconnect the battery. Install a 2.5-inch SATA SSD in the same bay, or an M.2 SSD that matches the slot key and length. Secure the screw and reconnect all cables.",
        "<b>Finish the upgrade.</b> If the clone is larger, extend the partition in Disk Management. Confirm TRIM is on, install chipset and storage drivers, run Windows Update, then test reboot and sleep.",
    ], space_before=0, space_after=3))
    out.append(side_by_side(
        sidebar_box("If the drive will not read", [
            "Stop spinning it up repeatedly. Each attempt can damage the platters more.",
            "Do not put it in a freezer. Condensation inside the sealed chamber can be fatal.",
            "For deleted files or a lost partition on a healthy drive, try Recuva, PhotoRec, or TestDisk from a USB rescue system. Write recovered files to another drive.",
            "For clicking or unrecognized drives with critical data, use a professional cleanroom lab and ask for a free evaluation first.",
        ], "warning", width=250, label="Data recovery rules"),
        sidebar_box("Deleted data: act fast", [
            "Power off the PC if the files were on the system drive. Every write can overwrite them.",
            "Attach the drive read-only with a USB adapter, or boot a rescue USB.",
            "Recover to a different drive, never back onto the source.",
            "For an SSD with TRIM, deleted files are often unrecoverable because the cells were already erased.",
        ], "info", width=250, label="File recovery"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 4 — drive not detected
    out += [PageBreak(), S("Drive not detected in BIOS", "ssd_upgrade", size=21)]
    out.append(P("A missing drive is often a seating, cable, BIOS-mode, or slot-sharing problem. Test the cheap causes before you declare the drive dead.", "Lead"))
    out.append(S("Drive absent from BIOS: 8 checks", "drive_not_detected", size=14))
    out.append(steps([
        "<b>Enter BIOS/UEFI</b> and look at the storage or system information page. Confirm whether the drive appears at all, or only the boot entry is missing.",
        "<b>Reseat the drive.</b> Power off and unplug. Reconnect SATA data and power, or remove and refit the M.2 card at the correct angle. Clean contacts with isopropyl if they look dirty.",
        "<b>Try another SATA port, cable, and power lead.</b> A single dead port, cable, or splitter explains many “dead” drives. For an M.2 drive, try the other M.2 slot if one exists.",
        "<b>Check slot sharing.</b> Many boards disable SATA ports when an M.2 slot is populated. Read the manual's storage table. Move the SATA drive to a port that stays active.",
        "<b>Match the M.2 type.</b> Key M is common for NVMe; key B+M is often SATA. Check whether the slot supports PCIe 3.0, 4.0, or 5.0 and the drive length (2230, 2242, 2280). A new NVMe may need a BIOS update on an older board.",
        "<b>Check SATA, RAID, RST, and VMD mode.</b> Changing the controller mode can make an existing Windows install unbootable. Get the BitLocker key first. If you must change modes, use Safe Mode or the maker's documented procedure.",
        "<b>Test the drive in a USB enclosure</b> on another PC. If it appears there, the drive is alive and the fault is the slot, cable, or BIOS setting. If it clicks or stays absent, the drive may be dead.",
        "<b>Swap in a known-good drive.</b> If a known-good drive is also absent, the slot or board is at fault. If only the old drive is absent everywhere, replace it and restore from backup.",
    ], font_size="small", space_before=0, space_after=3))
    out.append(S("BIOS storage modes without the panic", size=14))
    modes = [
        ["Mode", "What it is", "When it matters"],
        ["AHCI", "Standard SATA controller mode.", "Default for most SATA SSDs and HDDs. Use it for a clean install unless the maker says otherwise."],
        ["RAID / Intel RST", "Firmware or software RAID with Intel Rapid Storage.", "Common on OEM laptops. Windows setup may need the RST driver. Changing to AHCI can stop an existing install from booting."],
        ["Intel VMD", "Volume Management Device on newer Intel platforms.", "NVMe drives can be hidden until Windows has the VMD/RST driver. Change VMD only with the BitLocker key and a recovery plan."],
        ["IDE / Legacy / Compatibility", "Old PATA emulation mode.", "Only for very old systems. Do not use it for a modern SSD; it removes AHCI features."],
    ]
    out.append(make_table(modes, [112, 152, 260], font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(side_by_side(
        sidebar_box("If the drive appears in BIOS but Windows will not boot", [
            "The drive is alive. The fault is likely the boot entry, Windows Boot Manager order, or file-system damage.",
            "Set Windows Boot Manager first, or run Startup Repair from WinRE. Rebuild BCD only after Startup Repair fails.",
            "Run chkdsk C: /scan from Windows or chkdsk C: /f from WinRE once the data is safe.",
            "See the boot repair chapter on page " + pg(pages, "boot_classify") + ".",
        ], "info", width=250, label="Drive detected"),
        sidebar_box("If no drive appears anywhere", [
            "Test the drive in a USB enclosure on another PC before you replace it.",
            "A clicking or beeping drive is a mechanical failure. Stop powering it and follow the data-recovery rules on page " + pg(pages, "drive_replace") + ".",
            "If a known-good drive is also missing, the slot, cable, or motherboard is the fault.",
        ], "warning", width=250, label="Drive absent"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 5 — SSD upgrade
    out += [PageBreak(), S("Install or upgrade to an SSD: 9 steps", "ssd_install", size=21)]
    out.append(P("An SSD is the single biggest speed upgrade for an older hard-drive PC. Plan the data move before you open the machine, and suspend BitLocker before any firmware or boot-mode change.", "Lead"))
    out.append(steps([
        "<b>Back up and plan.</b> Copy personal files, list installed apps, and save the BitLocker recovery key. Confirm whether the machine has a 2.5-inch bay, an M.2 slot, or both.",
        "<b>Buy the right SSD.</b> Match the connector, key, and length. For most upgrades, a 500 GB–1 TB NVMe drive is fast and affordable; a 2.5-inch SATA SSD is the easy choice when no M.2 slot exists.",
        "<b>Decide: clone or clean install.</b> Clone to keep apps and settings. Clean install when Windows is unhealthy, you are changing controller modes, or you want a fresh start. Make Windows USB media with the Media Creation Tool or Rufus.",
        "<b>Prepare the machine.</b> Suspend BitLocker, shut down fully, unplug AC, hold the power button for 15 seconds, and wear an ESD strap. Disconnect the battery on a laptop.",
        "<b>Install the SSD.</b> For 2.5-inch, mount it in the bay and connect power and data. For M.2, insert at about 30 degrees, press flat, and fit the screw. Do not overtighten.",
        "<b>Check BIOS.</b> Boot and confirm the SSD is detected. Set SATA to AHCI for a SATA SSD unless you have a documented reason not to. For a clean install, boot the Windows USB and choose the new SSD only.",
        "<b>Clone or install.</b> Clone: boot the clone tool from USB and copy the old drive to the new one. Clean install: skip the product key (digital license usually reactivates), choose Custom, and delete partitions only on the new SSD.",
        "<b>Restore and update.</b> Install chipset and storage drivers from the PC maker, run Windows Update, then restore files from the backup. Do not copy an old registry or driver folder.",
        "<b>Verify.</b> Confirm TRIM is enabled, check SSD health, and watch free space. A new SSD should make boot and app launch noticeably faster; if not, check RAM and startup load.",
    ], font_size="small", space_before=0, space_after=3))
    ssd_types = [
        ["Drive type", "Connector / fit", "Best for"],
        ["2.5-inch SATA SSD", "SATA data + power; fits old HDD bays; up to about 550 MB/s", "Older laptops and desktops without M.2"],
        ["M.2 SATA SSD", "M.2 key B+M; SATA speed; not all M.2 slots accept it", "Older M.2 laptops and desktops"],
        ["M.2 NVMe SSD", "M.2 key M; PCIe 3.0/4.0/5.0; up to several thousand MB/s", "Modern desktops and laptops with an NVMe slot"],
        ["External USB SSD", "USB-C/USB-A; portable", "Backups, extra storage, and data rescue"],
    ]
    out.append(S("Pick the right SSD", size=14))
    out.append(make_table(ssd_types, [112, 232, 180], font="TableSmall", first_col_bold=True, pad_v=3.3, pad_h=4.4))
    out.append(side_by_side(
        sidebar_box("SSD aftercare", [
            "Keep 10–20% of the SSD free so Windows has room for updates and wear leveling.",
            "Leave TRIM enabled. Do not defragment an SSD; Windows Optimize runs TRIM on a schedule.",
            "Check firmware once after installation with the maker's tool. Suspend BitLocker first, and never interrupt a firmware update.",
            "A cloned drive needs the boot entry checked in BIOS. If both drives are fitted and it boots the old one, remove or disable the old drive.",
        ], "tip", width=250, label="After the upgrade"),
        sidebar_box("BitLocker first", [
            "Before you change BIOS mode, update firmware, move an SSD, or boot a clone, save the 48-digit BitLocker recovery key.",
            "Suspend BitLocker for the change, then resume it and confirm protection is on when you finish.",
            "If Windows asks for the recovery key after the swap, enter it and back it up again.",
        ], "danger", width=250, label="Encryption"),
        left_w=250, gap=24, space_before=3, space_after=2,
    ))
    return out
