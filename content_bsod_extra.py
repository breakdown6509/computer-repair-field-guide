"""More BSOD bug check codes for Chapter 5."""
from guide_lib import P, PageBreak, callout, make_table
from content_start import S


def _bug_page(title, anchor, lead, rows, trailing=None):
    data = [["Stop code", "Name", "Why it happens", "Fix in order"]] + rows
    out = [PageBreak(), S(title, anchor, size=18.5), P(lead, "Lead")]
    out.append(make_table(data, [64, 144, 120, 196], font="TableSmall",
                          col_styles={0: "TableCodeSmall"}, pad_v=2.35, pad_h=4.0))
    if trailing:
        out.extend(trailing)
    return out


def bsod_extra_pages(pages):
    out = []
    out += _bug_page(
        "More BSOD codes: kernel and memory faults (1 of 5)", "bsod_more",
        "These are additional Windows bug checks. Match the code, then follow the fix order. A code that changes each time points to RAM, storage, power, or heat before it points to software.",
        [
            ["0x00000001", "APC_INDEX_MISMATCH", "A kernel driver unbalanced an APC call; usually an old or buggy driver.", "1 Undo recent driver/app. 2 Update chipset, GPU, and network drivers. 3 SFC and DISM. 4 Test RAM. 5 Use Driver Verifier only on purpose."],
            ["0x00000012", "TRAP_CAUSE_UNKNOWN", "The CPU hit an unknown trap; driver, BIOS, RAM, or heat can cause it.", "1 Load BIOS defaults. 2 Check temps and cooling. 3 Test RAM. 4 Update drivers and BIOS. 5 SFC and DISM."],
            ["0x00000022", "FILE_SYSTEM", "A file-system driver or filter hit a fatal error.", "1 Back up data. 2 chkdsk /scan. 3 SFC and DISM. 4 Remove third-party antivirus or backup filters. 5 Test the drive."],
            ["0x00000023", "FAT_FILE_SYSTEM", "FAT or exFAT corruption, often on a USB drive or memory card.", "1 Remove USB drives and cards. 2 Back up the FAT volume. 3 chkdsk X: /f. 4 Test the device on another port or PC. 5 Replace if it fails again."],
            ["0x0000002C", "PORT_DRIVER_INTERNAL", "A storage or port miniport driver failed internally.", "1 Update storage/chipset drivers. 2 Check cables and drive seating. 3 chkdsk /scan. 4 Update SSD/NVMe firmware. 5 Test the drive."],
            ["0x0000002D", "SCSI_DISK_DRIVER_INTERNAL", "The SCSI/storage driver hit an internal error.", "1 Reseat the drive and cable. 2 Update storage driver and firmware. 3 Check SMART. 4 Run chkdsk. 5 Test the drive in another PC."],
            ["0x0000002E", "DATA_BUS_ERROR", "A parity or data-bus error: RAM, cache, CPU, or motherboard.", "1 Reseat RAM and clean contacts. 2 Run MemTest86. 3 Disable XMP/EXPO. 4 Update BIOS. 5 Test one stick at a time; check CPU/socket and board."],
            ["0x0000002F", "INSTRUCTION_BUS_ERROR", "The CPU could not fetch an instruction; CPU, cache, or board fault.", "1 Load BIOS defaults; disable overclock. 2 Update BIOS. 3 Check CPU temps and socket. 4 Test RAM. 5 Swap CPU/board if it repeats."],
            ["0x00000031", "PHASE0_INITIALIZATION_FAILED", "Windows failed during early kernel initialization.", "1 Run Startup Repair. 2 Load BIOS defaults; check SATA mode. 3 Test RAM. 4 SFC/DISM in WinRE. 5 System Restore or in-place repair."],
            ["0x00000032", "PHASE1_INITIALIZATION_FAILED", "Windows failed in the next initialization phase.", "1 Run Startup Repair. 2 Remove new hardware and USB devices. 3 Test RAM and disk. 4 SFC/DISM in WinRE. 5 In-place repair."],
            ["0x00000034", "CACHE_MANAGER", "The file-system cache hit an error; storage, RAM, or a filter driver.", "1 Back up data. 2 Check SMART and cables. 3 chkdsk /scan. 4 Test RAM. 5 Remove third-party antivirus/backup filters."],
            ["0x00000035", "NO_MORE_IRP_STACK_LOCATIONS", "A driver stack ran out of request slots; a filter driver is the usual cause.", "1 Uninstall third-party antivirus, VPN, and backup filter drivers. 2 Update chipset/storage drivers. 3 SFC and DISM. 4 System Restore. 5 Verifier for the named driver."],
            ["0x00000036", "DEVICE_REFERENCE_COUNT_NOT_ZERO", "A driver released a device while references were still open.", "1 Update the named driver or filter. 2 Uninstall old backup/AV tools. 3 Update BIOS/chipset. 4 Use Driver Verifier to name the driver. 5 Roll back the change."],
            ["0x00000037", "FLOPPY_INTERNAL_ERROR", "An obsolete floppy controller or driver failed.", "1 Disable the floppy controller in BIOS if unused. 2 Remove old floppy driver/software. 3 Update chipset. 4 SFC and DISM. 5 Ignore if no floppy hardware is present."],
        ],
    )

    out += _bug_page(
        "More BSOD codes: drivers and storage (2 of 5)", None,
        "Driver bug checks often name the file. When the file is ntoskrnl.exe or win32k.sys, treat it as a clue to test RAM, storage, and recent drivers, not as proof that Windows itself is bad.",
        [
            ["0x00000040", "TARGET_MDL_TOO_SMALL", "A driver asked DMA to map a buffer that was too small.", "1 Update the named driver. 2 Update chipset/BIOS. 3 Remove old backup/AV filter drivers. 4 Use Verifier on the suspect driver. 5 Roll back recent hardware driver."],
            ["0x00000044", "MULTIPLE_IRP_COMPLETE_REQUESTS", "A driver completed the same I/O request twice.", "1 Update or remove the named filter driver. 2 Uninstall third-party antivirus/VPN. 3 SFC and DISM. 4 Check storage/network drivers. 5 Verifier to isolate."],
            ["0x0000004B", "STREAMS_INTERNAL_ERROR", "A legacy streams filter driver failed.", "1 Remove old antivirus, CD/DVD, or backup filter software. 2 Update storage and chipset drivers. 3 SFC and DISM. 4 Check drives. 5 System Restore."],
            ["0x0000004C", "FATAL_UNHANDLED_HARD_ERROR", "The kernel hit an unhandled hard error, often disk I/O.", "1 Back up data. 2 Check SMART and drive cables. 3 chkdsk /scan. 4 Test RAM. 5 SFC/DISM; repair install if it repeats."],
            ["0x0000004D", "NO_PAGES_AVAILABLE", "The system ran out of paged pool memory.", "1 Restart and close heavy apps. 2 Check RAM and commit charge. 3 Update drivers with known leaks. 4 Use a system-managed page file. 5 Test RAM."],
            ["0x0000004E", "PFN_LIST_CORRUPT", "The memory page-frame list is corrupt; bad RAM or a driver.", "1 Run MemTest86. 2 Disable XMP/EXPO and overclock. 3 Update BIOS and chipset. 4 Update the named driver. 5 Test one RAM stick at a time."],
            ["0x0000004F", "NDIS_INTERNAL_ERROR", "The network driver stack hit an internal error.", "1 Update or roll back Wi-Fi/Ethernet driver. 2 Remove VPN and network filter drivers. 3 Disable the NIC in Device Manager to confirm. 4 Reset winsock. 5 Test another adapter."],
            ["0x00000051", "REGISTRY_ERROR", "The registry hive could not be read or written; disk or memory fault.", "1 Back up data. 2 chkdsk /scan and check SMART. 3 Test RAM. 4 Use System Restore or Last Known Good. 5 Repair install if the hive is corrupt."],
            ["0x00000058", "FTDISK_INTERNAL_ERROR", "The fault-tolerant disk driver failed, often with dynamic disks or RAID.", "1 Back up immediately. 2 Check Disk Management and drive cables. 3 Update storage/RAID driver. 4 Run SMART and chkdsk. 5 Rebuild or replace the failing member."],
            ["0x0000005A", "CRITICAL_SERVICE_FAILED", "A critical system service did not start.", "1 Boot to Last Known Good or System Restore. 2 Uninstall the latest update/driver. 3 SFC and DISM in WinRE. 4 Test drive/RAM. 5 In-place repair."],
            ["0x0000005C", "HAL_INITIALIZATION_FAILED", "The hardware abstraction layer failed to start; BIOS/ACPI or OS files.", "1 Load BIOS defaults and update BIOS. 2 Remove added cards/RAM. 3 SFC/DISM from WinRE. 4 Test RAM. 5 In-place repair or clean install."],
            ["0x0000005D", "UNSUPPORTED_PROCESSOR", "The CPU or CPU features are not supported by the BIOS or OS image.", "1 Confirm CPU support for the board and OS. 2 Update BIOS/microcode. 3 Clear CMOS and load defaults. 4 Check VM CPU settings. 5 Use a supported CPU."],
            ["0x00000074", "BAD_SYSTEM_CONFIG_INFO", "The system registry configuration is corrupt or missing.", "1 Try Last Known Good Configuration. 2 System Restore. 3 SFC/DISM in WinRE. 4 Test RAM and disk. 5 In-place repair or clean install."],
            ["0x00000077", "KERNEL_STACK_INPAGE_ERROR", "Windows could not read kernel data from the paging file.", "1 Reseat drive cables and test SMART. 2 chkdsk /f in WinRE. 3 Test RAM. 4 Update storage firmware/driver. 5 Replace the drive if errors return."],
        ],
    )

    out += _bug_page(
        "More BSOD codes: video, power, and CPU (3 of 5)", None,
        "Video and power-management codes usually point to a driver, heat, or power delivery. Update the official driver before you replace the GPU. Check power cables and temperatures before you replace the board.",
        [
            ["0x0000007A", "KERNEL_DATA_INPAGE_ERROR", "Windows could not read kernel data from the page file.", "1 Back up. 2 Check SMART and drive cables. 3 chkdsk /f in WinRE. 4 Test RAM. 5 Update storage firmware; replace the drive if it repeats."],
            ["0x0000007C", "BUGCODE_NDIS_DRIVER", "A network interface driver failed.", "1 Update or roll back Wi-Fi/Ethernet driver. 2 Remove VPN/filter drivers. 3 Reset winsock. 4 Disable the adapter to confirm. 5 Swap the adapter."],
            ["0x0000007F", "UNEXPECTED_KERNEL_MODE_TRAP", "The CPU hit a trap the kernel cannot handle; RAM, overclock, or driver.", "1 Load BIOS defaults; disable OC/XMP. 2 Test RAM. 3 Check CPU temps. 4 Update BIOS and drivers. 5 Test PSU/CPU/board."],
            ["0x0000009C", "MACHINE_CHECK_EXCEPTION", "A CPU machine-check exception: CPU, memory, bus, heat, or power.", "1 Load BIOS defaults; disable OC. 2 Clean cooling and check fan/pump. 3 Test RAM. 4 Update BIOS. 5 Test PSU; reseat CPU; inspect socket."],
            ["0x0000009E", "USER_MODE_HEALTH_MONITOR", "A health-monitor watchdog timed out; a service or driver hung.", "1 Update chipset, storage, and GPU drivers. 2 Check Event Viewer for the hung service. 3 Update BIOS. 4 Remove recent tune-up tools. 5 Test drive health."],
            ["0x000000A0", "INTERNAL_POWER_ERROR", "A power policy or driver failed during sleep, wake, or hibernate.", "1 Update chipset, GPU, and network drivers. 2 Run powercfg /lastwake. 3 Disable Fast Startup and hibernate for testing. 4 Update BIOS. 5 Test PSU/battery."],
            ["0x000000A5", "ACPI_BIOS_ERROR", "The BIOS ACPI tables do not work with Windows.", "1 Update BIOS to the latest stable release. 2 Load BIOS defaults. 3 Remove added cards/RAM. 4 Reinstall chipset driver. 5 In-place repair; report the BIOS bug to the maker."],
            ["0x000000A7", "BAD_EXHANDLE", "A driver used an invalid executive handle.", "1 Update or roll back the named driver. 2 Remove third-party AV/VPN. 3 SFC and DISM. 4 Use Driver Verifier. 5 System Restore."],
            ["0x000000B4", "VIDEO_DRIVER_INIT_FAILURE", "The graphics driver failed to start; often a driver or GPU fault.", "1 Boot Safe Mode and use DDU. 2 Install the official GPU driver. 3 Check GPU power cables and temps. 4 Update BIOS. 5 Test another GPU or slot."],
            ["0x000000B8", "ATTEMPTED_SWITCH_FROM_DPC", "A driver tried to switch threads inside a deferred procedure call.", "1 Update or remove the named driver. 2 Remove VPN/AV/network filters. 3 Update chipset/BIOS. 4 Use Driver Verifier. 5 Roll back the last change."],
            ["0x000000B9", "CHIPSET_DETECTED_ERROR", "The chipset reported a hardware error.", "1 Update BIOS and chipset drivers. 2 Load BIOS defaults; disable OC. 3 Check temps and power. 4 Test RAM. 5 Inspect the board for damage."],
            ["0x000000C5", "DRIVER_CORRUPTED_EXPOOL", "A driver wrote to memory it no longer owned.", "1 Update or roll back the named driver. 2 Test RAM. 3 Remove AV/VPN filters. 4 Use Driver Verifier. 5 SFC and DISM."],
            ["0x000000C7", "TIMER_OR_DPC_INVALID", "A driver scheduled an invalid timer or DPC.", "1 Update BIOS and chipset drivers. 2 Roll back the recent driver. 3 Remove AV/VPN filters. 4 Use Verifier. 5 Check CPU temps and overclock."],
            ["0x000000C9", "DRIVER_VERIFIER_IOMANAGER_VIOLATION", "Driver Verifier caught an invalid driver request. The dump names the driver.", "1 Run !analyze -v on the dump to find the driver. 2 Update or remove that driver. 3 Turn Driver Verifier off after testing. 4 Check the vendor's known issues. 5 Retest."],
        ],
    )

    out += _bug_page(
        "More BSOD codes: security, hypervisor, and safe mode (4 of 5)", None,
        "A manual crash (0xE2) is not a fault. The others in this table often come from a driver, a security feature, or a corrupted Windows file. Safe Mode and the dump file are your best clues.",
        [
            ["0x000000CA", "PNP_DETECTED_FATAL_ERROR", "Plug and Play detected a fatal device or driver error.", "1 Remove the newest hardware and USB device. 2 Boot Safe Mode. 3 Update chipset and device drivers. 4 Load BIOS defaults. 5 Update BIOS or in-place repair."],
            ["0x000000E1", "WORKER_THREAD_RETURNED_AT_BAD_IRQL", "A driver worker thread returned at the wrong interrupt level.", "1 Update or remove the named driver. 2 Remove AV/VPN filters. 3 Use Driver Verifier. 4 Update chipset/BIOS. 5 SFC and DISM."],
            ["0x000000E2", "MANUALLY_INITIATED_CRASH", "A person or tool forced a crash with the keyboard or a debug command.", "No repair is needed unless it happens without a reason. Check who ran a crash tool, test keyboard keys, and scan for remote tools or malware."],
            ["0x000000ED", "UNMOUNTABLE_BOOT_VOLUME", "Windows cannot mount the boot volume; file-system damage or disk fault.", "1 Back up if you can. 2 In WinRE run chkdsk C: /f. 3 Check BIOS SATA/RAID mode. 4 Startup Repair. 5 Test the drive and replace if SMART is bad."],
            ["0x000000F2", "HARDWARE_INTERRUPT_STORM", "A device generated an interrupt storm.", "1 Update BIOS and drivers. 2 Remove added cards/USB devices. 3 Disable unused devices in Device Manager. 4 Check Wi-Fi/GPU/storage firmware. 5 Test hardware."],
            ["0x000000F7", "DRIVER_OVERRAN_STACK_BUFFER", "A driver overflowed a stack buffer; buggy or malicious driver.", "1 Update or remove the named driver. 2 Run a full malware scan. 3 Use Verifier. 4 Remove AV/VPN filters. 5 System Restore or repair install."],
            ["0x0000010E", "VIDEO_MEMORY_MANAGEMENT_INTERNAL", "The video memory manager hit an internal error; GPU driver or VRAM.", "1 Clean-install the official GPU driver with DDU. 2 Check GPU temps and power. 3 Undo GPU overclock. 4 Update BIOS. 5 Test another GPU."],
            ["0x00000113", "VIDEO_DXGKRNL_FATAL_ERROR", "The graphics kernel (dxgkrnl) hit a fatal error.", "1 Boot Safe Mode; use DDU and reinstall the GPU driver. 2 Update Windows. 3 Check GPU power and temps. 4 Update BIOS. 5 Test a known-good GPU."],
            ["0x00000117", "VIDEO_TDR_TIMEOUT_DETECTED", "The GPU did not respond in time; driver, heat, power, or GPU.", "1 Check GPU temps and fans. 2 Undo overclock. 3 Clean-install the official driver. 4 Check PCIe/GPU power cables. 5 Test the GPU in another PC."],
            ["0x0000011B", "DRIVER_RETURNED_HOLDING_CANCEL_LOCK", "A driver returned while still holding a cancel lock.", "1 Update or roll back the named driver. 2 Remove old AV/VPN filters. 3 Use Verifier. 4 SFC and DISM. 5 System Restore."],
            ["0x0000011C", "ATTEMPTED_WRITE_TO_CM_PROTECTED_STORAGE", "A driver tried to write to protected registry storage.", "1 Update or roll back the named driver. 2 Scan for malware. 3 Remove AV/VPN filters. 4 SFC and DISM. 5 Use Verifier."],
            ["0x00000120", "BITLOCKER_FATAL_ERROR", "BitLocker hit a fatal error, often after disk, BIOS, or TPM changes.", "1 Save the recovery key first. 2 Check disk health and cables. 3 Reset TPM only with the key saved. 4 Update BIOS. 5 Suspend BitLocker before repairs."],
            ["0x00000122", "WHEA_INTERNAL_ERROR", "The hardware error logger hit an internal error.", "1 Update BIOS and chipset. 2 Load BIOS defaults; disable OC. 3 Check CPU temps and power. 4 Test RAM. 5 Inspect CPU/socket and board."],
            ["0x0000013A", "KERNEL_MODE_HEAP_CORRUPTION", "The kernel heap was corrupted; a driver or failing RAM.", "1 Test RAM with MemTest86. 2 Update or roll back recent drivers. 3 SFC and DISM. 4 Scan for malware. 5 Use Verifier on suspect drivers."],
        ],
    )

    out += _bug_page(
        "More BSOD codes: late kernel, registry, and image faults (5 of 5)", None,
        "These codes cover boot-time image checks, watchdog timeouts, and modern security features. A single code with a clear trigger is easier to fix than a pattern that changes every time.",
        [
            ["0x1000007E", "SYSTEM_THREAD_EXCEPTION_NOT_HANDLED_M", "64-bit form of 0x7E: a system thread hit an unhandled exception.", "1 Note the named driver. 2 Roll back that driver. 3 Test RAM. 4 SFC/DISM. 5 Uninstall latest update; check GPU driver."],
            ["0x1000008E", "KERNEL_MODE_EXCEPTION_NOT_HANDLED_M", "64-bit form of 0x8E: a kernel-mode exception was not handled.", "1 Note the named file. 2 Update or roll back that driver. 3 Test RAM. 4 SFC/DISM. 5 Boot Safe Mode to isolate."],
            ["0x0000012F", "VHD_BOOT_INITIALIZATION_FAILED", "A VHD or VHDX boot image failed to start.", "1 Check the VHD file and host disk space. 2 Rebuild the BCD entry. 3 Check BIOS/UEFI boot mode. 4 Run chkdsk. 5 Boot from a normal install if this is not needed."],
            ["0x00000130", "DYNAMIC_ADD_PROCESSOR_MISMATCH", "A CPU added while the system was running did not match the platform.", "1 Update BIOS. 2 Check CPU support and socket seating. 3 Load BIOS defaults. 4 Avoid CPU hot-add in VMs. 5 Test the CPU on another board."],
            ["0x00000136", "VHD_BOOT_HOST_VOLUME_NOT_ENOUGH_SPACE", "The host volume does not have enough free space for a VHD boot.", "1 Free space on the host volume. 2 Expand the volume. 3 Shrink or move the VHD. 4 Retry. 5 Check disk health."],
            ["0x00000140", "STORAGE_DEVICE_ABNORMALITY_DETECTED", "The storage device reported an abnormal condition to Windows.", "1 Back up data now. 2 Check SMART and cables. 3 Update SSD/NVMe firmware. 4 Check BIOS/storage driver. 5 Replace the drive if the warning returns."],
            ["0x0000014F", "PDC_WATCHDOG_TIMEOUT", "A power or processor power-management watchdog timed out.", "1 Update BIOS and chipset. 2 Load defaults. 3 Update GPU and network drivers. 4 Check temps. 5 Test PSU/battery."],
            ["0x00000151", "UNSUPPORTED_INSTRUCTION_MODE", "The CPU executed an instruction mode that is not supported.", "1 Update BIOS/microcode. 2 Check CPU/OS compatibility. 3 Check VM CPU settings. 4 Update drivers. 5 Test the CPU on another board."],
            ["0x0000015B", "WORKER_THREAD_RETURNED_WITH_SYSTEM_PAGE_PRIORITY_ACTIVE", "A worker thread returned while holding a system page priority.", "1 Update or remove the named driver. 2 Remove AV/VPN filters. 3 Use Verifier. 4 Update BIOS/chipset. 5 SFC and DISM."],
            ["0x00000189", "BAD_OBJECT_HEADER", "A kernel object header was corrupted; driver bug or bad RAM.", "1 Test RAM. 2 Update or roll back recent drivers. 3 Scan for malware. 4 SFC and DISM. 5 Use Verifier."],
            ["0x0000018B", "SECURE_KERNEL_ERROR", "A secure-kernel violation; driver, update, or security conflict.", "1 Update drivers and Windows. 2 Scan for malware. 3 Check memory integrity settings. 4 SFC and DISM. 5 Remove recent security software."],
            ["0x0000018C", "HYPERGUARD_VIOLATION", "HyperGuard blocked an unsafe kernel change; driver or malware.", "1 Update all drivers, especially GPU and chipset. 2 Run a full malware scan. 3 SFC and DISM. 4 Update BIOS. 5 Test RAM."],
            ["0xC0000218", "STATUS_CANNOT_LOAD_REGISTRY_FILE", "A registry hive could not be loaded at boot.", "1 Try Last Known Good. 2 System Restore in WinRE. 3 chkdsk /f. 4 Copy the hive from RegBack only if you know how. 5 In-place repair or reinstall."],
            ["0xC0000221", "STATUS_IMAGE_CHECKSUM_MISMATCH", "A boot file failed its checksum; corrupt file, RAM, or disk.", "1 SFC/DISM in WinRE. 2 Test RAM. 3 chkdsk /f. 4 Startup Repair. 5 In-place repair or clean install if it returns."],
        ],
        trailing=[callout("How to use these tables together", "The two earlier BSOD pages and these five pages cover 94 common bug checks. For a code that is not listed, run !analyze -v on the minidump, read the named driver, and follow the same order: undo the last change, test RAM and storage, repair Windows files, then inspect hardware.", "info", small=True, space_before=3, space_after=2)],
    )
    return out
