"""Expert chapters: Chapter 02 (Memory and CPU memory controller) and Chapter 03 (Storage diagnostics)."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, codebox, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S


# ---------------------------------------------------------------------------
# Chapter 02 - Memory and CPU Memory Controller
# ---------------------------------------------------------------------------
def memory_expert_pages(pages):
    out = [PageBreak(), ChapterHeader(
        "02", "Memory & CPU Memory Controller",
        "DDR training, IMC faults, ECC, timing instability, and stop-code isolation", "ch02"
    )]
    out.append(P(
        "Treat a memory suspect as four separate parts: the DRAM devices, the DIMM PCB and SPD, the slot and "
        "board path, and the CPU integrated memory controller (IMC). Stop codes only tell you which layer "
        "tripped. Separate those four with per-module tests, JEDEC baselines, and address-pattern analysis.",
        "Lead"
    ))

    # Page 1 - stop-code patterns
    out.append(S("RAM fault patterns and stop codes", "ram_codes", size=19))
    rows = [
        ["0x0000000A", "IRQL_NOT_LESS_OR_EQUAL", "Kernel driver touched invalid memory at IRQL >= DISPATCH_LEVEL. A single bad DRAM bit or a corrupt IMC queue entry is enough.", "Disassemble the dump (arg1 = address). Test RAM at JEDEC. Driver Verifier the named .sys only after RAM passes."],
        ["0x0000001A", "MEMORY_MANAGEMENT", "Page-frame database or PFN corruption: bad DRAM cell, IMC, or a storage driver writing over kernel pages.", "MemTest86 4 passes; chkdsk /scan and SMART; inspect dump with !analyze -v and !pool."],
        ["0x0000001E", "KMODE_EXCEPTION_NOT_HANDLED", "Unhandled exception in kernel mode. Random parameter-1 values across crashes point to DRAM or IMC; a repeatable module name points to a driver.", "If parameters vary between dumps: test one DIMM at a time. If fixed: roll back the named driver."],
        ["0x0000003B", "SYSTEM_SERVICE_EXCEPTION", "Win32k or system service hit an invalid page while kernel APC/IRQL state was active. RAM, IMC, or GPU/network driver.", "SFC and DISM; MemTest86; update or roll back the named driver; test with XMP/EXPO off."],
        ["0x0000004E", "PFN_LIST_CORRUPT", "The PFN list was corrupted by a driver freeing the same page twice or by failing DRAM.", "Run !analyze -v; look for the faulting driver. Test RAM; enable Driver Verifier only on third-party drivers."],
        ["0x00000050", "PAGE_FAULT_IN_NONPAGED_AREA", "Reference to an invalid or freed nonpaged address. Bad DIMM, overclocked IMC, stale driver object, or corrupted pool.", "Reseat/clean DIMM contacts; MemTest86; Driver Verifier; check dump for the referenced address and module."],
        ["0x0000007E", "SYSTEM_THREAD_EXCEPTION_NOT_HANDLED", "System thread exception. Varying codes with the same 7E signature mean unstable memory timings; a fixed .sys means that driver.", "Baseline BIOS defaults, test each DIMM alone, then test slots. Check IMC/SoC voltage if overclocked."],
        ["0x000000C4", "DRIVER_VERIFIER_DETECTED_VIOLATION", "Driver Verifier caught pool corruption, IRQL misuse, or a DMA overwrite. Parameters name the violation and the target pool.", "Read args with !analyze -v and !verifier 3; keep one suspect driver per pass; use verifier /reset from WinRE if it hangs."],
        ["0x000000D1", "DRIVER_IRQL_NOT_LESS_OR_EQUAL", "Driver accessed pageable memory at high IRQL. On overclocked systems, IMC/DRAM errors also present as D1 in random network/storage drivers.", "Test RAM and disable XMP/EXPO; check the named driver; update chipset and NIC/storage drivers."],
        ["0x000000EF", "CRITICAL_PROCESS_DIED", "A critical user-mode process (csrss, wininit, services) died. Storage corruption is the top cause; DRAM is second.", "SMART and chkdsk /scan first; !analyze -v to see whether the process image was paged in from a bad disk."],
        ["0x00000109", "CRITICAL_STRUCTURE_CORRUPTION", "Kernel code or a critical structure was modified. Unstable RAM, bad BIOS patch, or a malicious driver.", "Test RAM at JEDEC; update/roll back BIOS; check Driver Verifier and code-integrity events."],
        ["0x00000124", "WHEA_UNCORRECTABLE_ERROR", "Machine-check exception: IMC, DRAM, cache, PCIe, or power delivery. WinDbg !errrec on the WHEA_ERROR_RECORD shows the exact bank.", "BIOS defaults; test each DIMM; inspect socket pins; check CPU Vcore/SoC rails; swap PSU if 12 V droops."],
        ["0x00000139", "KERNEL_SECURITY_CHECK_FAILURE", "Kernel structure check failed (pool header, list entry, or stack cookie). Pool overwrite by a driver or DRAM bit flip.", "Check arg2 (subcode); !analyze -v; MemTest86; Driver Verifier on third-party drivers."],
        ["0xC0000374", "STATUS_HEAP_CORRUPTION", "User-mode heap corruption detected by ntdll. Application bug, injected DLL, or DRAM instability.", "Fault in one app only: test that app clean. Fault across apps: test RAM and run Driver Verifier on drivers."],
    ]
    data = [["Stop code", "Name", "Memory-subsystem mechanism", "Immediate isolation"]] + rows
    out.append(make_table(
        data, [62, 122, 168, 172], font="TableTiny", col_styles={0: "TableCodeSmall"},
        pad_v=2.05, pad_h=3.8
    ))
    out.append(callout(
        "Pattern beats a single code",
        "One repeatable code with the same parameter and named module points to that driver or app. Two or more "
        "different memory codes, or changing parameters, point to DRAM, IMC, or timings: stop chasing drivers "
        "until MemTest86 and a JEDEC baseline are clean. A 0x124 with WHEA-Logger events in the same boot is a "
        "hardware path until proven otherwise.",
        "tip", small=True, space_before=2, space_after=2
    ))

    # Page 2 - isolation protocol
    out += [PageBreak(), S("Memory isolation protocol: MemTest86 and slot/socket mapping", "ram_test", size=18.5)]
    out.append(P(
        "Population matters: two DIMMs can train at a profile that one DIMM cannot, and a slot fault can look "
        "identical to a dead module. Map errors to a physical slot before ordering parts.",
        "Lead"
    ))
    out.append(steps([
        "<b>Record the baseline.</b> BIOS defaults, XMP/EXPO off, Command Rate 2T if exposed, integrated GPU and "
        "unused controllers off where practical. Note BIOS version, DIMM part number, rank, and SPD voltage.",
        "<b>Tag every module.</b> Label A/B/C/D and photograph the slot map. Use the manual's single-DIMM slot "
        "(usually A2) as the control slot. Clean edge contacts with IPA; inspect for lifted pads or burnt fingers.",
        "<b>Test one module at a time in the control slot.</b> Four full MemTest86 passes per module. One red "
        "error at any address is a failure. A module that fails alone in the control slot is bad; if known-good "
        "modules also fail in every slot only when hot, suspect IMC or slot.",
        "<b>Test each slot with a known-good module.</b> If errors follow the slot, inspect for bent socket pins, "
        "cracked pads, corroded DIMM fingers, or a damaged IMC channel. Re-seat the CPU and check torque.",
        "<b>Test full population.</b> Install all modules and retest at JEDEC. Errors only at full population "
        "point to rank/channel loading, BIOS training, or IMC limits, not a single bad DIMM.",
        "<b>Decode the error address.</b> MemTest86 lists the failing address and module/slot when SPD mapping "
        "works. Repeating bit errors in one column/row suggest a failing DRAM die; errors spread across many "
        "addresses and bits suggest IMC, voltage, or signal integrity.",
        "<b>Stress thermally and electrically.</b> A module that passes cold but fails after 10-15 minutes at "
        "35-45 C or under load has a marginal DRAM/IMC path. Repeat with a fan on the DIMMs to confirm, then "
        "test with a known-good PSU and a JEDEC baseline (DDR4 2133/2400; DDR5 4800).",
        "<b>Only then tune.</b> Enable XMP/EXPO, retest four passes. If it fails, lower data rate one step or "
        "raise IMC/SA (Intel) or VSOC/VDDG (AMD) only within the board vendor's safe range. Document the "
        "stable profile and test again after any BIOS update.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(codebox([
        "mdsched.exe",
        "Get-CimInstance Win32_PhysicalMemory |",
        "  Select BankLabel,DeviceLocator,Capacity,Speed,ConfiguredClockSpeed,PartNumber,SerialNumber",
        "Get-CimInstance Win32_PhysicalMemoryArray | Select MemoryDevices,MaxCapacityEx",
        "wmic memorychip get BankLabel,Capacity,ConfiguredClockSpeed,Manufacturer,PartNumber,SerialNumber",
        "Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-WHEA-Logger'} -MaxEvents 20",
    ], label="Inventory, memory map, and WHEA records (admin PowerShell)", small=True, space_before=2, space_after=3))
    out.append(side_by_side(
        sidebar_box("Result matrix: map the failure", [
            "<b>Errors with one DIMM in every slot</b> - replace the DIMM.",
            "<b>Errors in one slot with every DIMM</b> - slot, socket pin, trace, or IMC channel.",
            "<b>Errors only with two or more DIMMs</b> - rank loading, BIOS training, or IMC; test JEDEC and one module per channel.",
            "<b>Errors only after warm-up or load</b> - thermal margin, Vtt/VDDQ droop, or IMC; retest with a fan and a known-good PSU.",
            "<b>No errors but random bug checks continue</b> - test CPU/IMC, PSU ripple, storage, and drivers before blaming DIMMs.",
        ], "info", width=252, label="Bench decision"),
        sidebar_box("MemTest86 readings that matter", [
            "Pass count must reach 4; a pass is not a certificate at one pass.",
            "Run with SMP on; on ECC systems enable ECC polling and log corrected errors; record the CPU test mode.",
            "Record failing address and bit position; a single stuck bit is a DRAM die or trace.",
            "Rowhammer or high-address failures can signal marginal refresh timings; test JEDEC first.",
            "On DDR5, test with both XMP disabled and the board's memory training defaults reset.",
        ], "purple", width=252, label="Read the screen"),
        left_w=252, gap=20, space_before=2, space_after=2
    ))
    out.append(callout(
        "Address-pattern heuristics when the log gives an address",
        "Errors confined to one data bit across many lines point to a DRAM die, its package connection, or one data trace. "
        "Errors spread across the 64-bit burst and many addresses point to the IMC, VDDQ/Vtt, or training. Errors "
        "repeating at one row but different columns suggest a row/rank decode fault; errors rotating by rank with "
        "two or more DIMMs installed suggest rank-to-rank loading or tCCD/tRCD margin. Test the suspected DIMM "
        "alone in the control slot to separate die failure from slot or channel mapping.",
        "info", small=True, space_before=2, space_after=2
    ))

    # Page 3 - advanced mechanisms
    out += [PageBreak(), S("DDR training, XMP/EXPO, ranks, ECC and signal integrity", "ram_advanced", size=18)]
    out.append(P(
        "Server and desktop memory faults usually start at link training or voltage margin, not at a dead chip. "
        "The same DIMM can pass at JEDEC and fail at XMP because the IMC, not the DRAM, runs out of margin.",
        "Lead"
    ))
    rows = [
        ["Cold boot stalls at DRAM LED for 30-120 s, then boots", "Memory training / retrying failed timings; common on DDR5 and 4-DIMM AM5/LGA1700 boards", "Wait for one training cycle; if it repeats, set JEDEC, update BIOS, test 2-DIMM population, clear CMOS."],
        ["POST fails after enabling XMP/EXPO, passes at defaults", "IMC SA/VSOC or DRAM VDDQ margin; board topology; 4-DIMM rank loading", "Use 2 DIMMs in A2/B2; raise SA/VSOC within vendor limits; lower one frequency step; test each kit separately."],
        ["Random 0x1A, 0x50, 0xD1 only under load or gaming", "VDDQ/Vtt droop, IMC temperature, DRAM temperature > 50 C on budget kits", "Add airflow; lower tREFI or frequency; test with XMP off; monitor DIMM SPD temps with HWiNFO64."],
        ["WHEA 0x124 with cache/IMC bank, no DIMM errors", "CPU IMC, cache, or socket contact rather than DIMM", "Reseat CPU, inspect pins, test one DIMM in alternate channel, disable OC, swap CPU if repeatable."],
        ["WHEA corrected errors on one DIMM/slot (ECC)", "Single-bit CE rising on one rank; UCE = uncorrectable machine check", "Track CE count per DIMM; UCE or CE climbing -> replace that DIMM, then test slot/IMC."],
        ["Mixed kits: one rank per channel vs two ranks per channel", "Rank interleaving changes electrical load and training; mixed SPD/timings", "Use matched kit; if mixing, run slowest JEDEC, 2T, and validate full population with 4 passes."],
        ["System unstable only with 4 DIMMs on a 4-slot (2-DIMM-per-channel) board", "Board topology (daisy-chain vs T-topology) and rank limit", "Check QVL for 4-DIMM speed; reduce to 2 DIMMs or lower frequency; confirm BIOS memory support list."],
        ["Errors only after sleep/wake or cold start", "DRAM not re-trained on resume; RTC/CMOS or power rail instability", "Disable ErP/deep sleep for test; replace CMOS cell; check +5 VSB and VDDQ at resume."],
        ["ECC or PCIe errors in dmesg / Windows WHEA after IMC overclock", "Uncore/IMC frequency or voltage too low; PCIe controller shares uncore rail", "Load BIOS defaults; test IMC stress (y-cruncher, OCCT memory); verify PCIe link width did not drop."],
        ["One channel dead: half capacity or single-channel only", "Bent socket pin, failed IMC channel, open DIMM slot pin", "Test known-good DIMM in each slot; inspect socket with magnification; swap CPU; check for shorted pin."],
    ]
    out.append(make_table(
        [["Symptom", "Mechanism", "Test / fix"]] + rows,
        [128, 188, 208], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.4, pad_h=4.0
    ))
    out.append(codebox([
        "Get-CimInstance Win32_PhysicalMemory |",
        "  Format-List BankLabel,DeviceLocator,Capacity,Speed,ConfiguredClockSpeed,SMBIOSMemoryType,FormFactor",
        "Get-CimInstance Win32_Processor | Select Name,MaxClockSpeed,NumberOfCores,NumberOfLogicalProcessors",
        "# Read SPD/timings and per-DIMM temperatures with HWiNFO64 or CPU-Z; confirm rank and channel in BIOS",
    ], label="DDR generation, width, and rank sanity check (admin PowerShell)", small=True, space_before=2, space_after=3))
    out.append(callout(
        "WHEA attribution: IMC vs DIMM vs board",
        "A WHEA 0x124 bug check is only a symptom. Open the dump in WinDbg, run !analyze -v, then !errrec on the "
        "WHEA_ERROR_RECORD address. Machine-check bank and ErrorType name the failing unit (core/cache, IMC/DRAM, "
        "PCIe, or uncore); decode the bank against the CPU model's MCA table (Intel SDM or AMD PPR). WHEA-Logger corrected machine-check events "
        "(typically Event ID 17 or 19) tracked to one DIMM/slot justify replacing that DIMM; the same corrected error moving with the CPU, or "
        "appearing across all slots at JEDEC, points to the CPU IMC or socket. Clear case airflow and a stable PSU "
        "are part of the test, not an afterthought.",
        "warning", small=True, space_before=2, space_after=2
    ))
    out.append(side_by_side(
        sidebar_box("Baseline before blaming the DIMMs", [
            "Load optimized defaults; disable XMP/EXPO, PBO/Intel MCE overclock, and memory fast boot.",
            "Set the board's native JEDEC rate (DDR4 2133/2400; DDR5 4800) and Command Rate auto.",
            "Use two DIMMs in the manual's paired slots (A2/B2) before testing four-DIMM population.",
            "Check CPU socket torque and cooler pressure; uneven mounting bends the IMC pin field.",
            "Update BIOS after recording the current version; memory training code changes between AGESA/microcode releases.",
        ], "tip", width=252, label="Test baseline"),
        sidebar_box("When the fault is CPU or board", [
            "Known-good DIMM fails in every slot at JEDEC: suspect CPU IMC or socket pins.",
            "A channel disappears or capacity is halved after a CPU reseat: inspect pins with magnification.",
            "WHEA 0x124 follows the CPU to another board: replace/return the CPU.",
            "Same DIMM fails on another known-good board: module fault. Same DIMM passes there: original board/slot/BIOS.",
            "Errors only after adding a GPU or NVMe: check PCIe lane sharing and SoC/IMC voltage sag under load.",
        ], "warning", width=252, label="Escalation"),
        left_w=252, gap=20, space_before=2, space_after=2
    ))
    return out


# ---------------------------------------------------------------------------
# Chapter 03 - Storage Diagnostics & Data Recovery
# ---------------------------------------------------------------------------
def storage_expert_pages(pages):
    out = [PageBreak(), ChapterHeader(
        "03", "Storage Diagnostics & Data Recovery",
        "SMART/NVMe thresholds, storage-stack faults, controller modes, and low-level diagnostics", "ch03"
    )]

    # Page 1 - SMART and NVMe health
    out.append(S("SMART and NVMe health: thresholds that matter", "smart", size=19))
    out.append(P(
        "SMART is a trend sensor, not a verdict. The raw value, the normalized value, and the vendor encoding "
        "all matter. A drive with pending sectors, a rising reallocated count, or a critical NVMe warning is "
        "already losing data even when Windows still boots. USB bridges often hide SMART and the real error log.",
        "Lead"
    ))
    rows = [
        ["ATA 05", "Reallocated sectors", "Sectors remapped from the spare pool after read/write errors.", "Raw > 0: image and replace if count grows; any growth on an SSD is serious."],
        ["ATA 0A", "Spin retry count", "Spindle motor needed retries at spin-up (HDD only).", "Raw > 0 with noise or slow spin-up: mechanical wear, replace HDD."],
        ["ATA C5", "Current pending sectors", "Unstable sectors waiting for a remap; data inside may still be readable once.", "Any raw > 0: image with ddrescue; do not run chkdsk /r on a drive with pending sectors."],
        ["ATA C6", "Offline uncorrectable", "Sectors that could not be remapped and may be permanently unreadable.", "Any raw > 0: treat as failing; recover/image, do not reuse."],
        ["ATA BB", "Reported uncorrectable errors", "Errors reported up to the host that ECC could not correct.", "Rising value or data CRC errors: failing media, cable, or controller; replace."],
        ["ATA C7", "UDMA CRC error count", "Link errors on the SATA cable/connector, not the media.", "Replace SATA cable, check backplane/port; confirm count stops rising."],
        ["ATA 09/0C", "Power-on hours / power cycles", "Age and duty-cycle context, not an error by itself.", "Combine with 05/C5/C6/BB for end-of-life planning; high load/unload cycles suggest head parking wear."],
        ["ATA AB/B1/B3/B5", "Program/erase or NAND wear (vendor)", "SSD wear indicators vary by vendor; B1 is often NAND writes, B3 used reserve, B5 program fail.", "Use vendor tool; B5/B3 changing or normalized below 10-20% = replace."],
        ["USB bridge", "SMART unavailable behind USB-SATA/NVMe bridge", "USB mass-storage translation may not pass SMART or temperature.", "Attach directly to SATA/NVMe or use a UASP/Thunderbolt bridge that passes SMART."],
        ["NVMe log 02h byte 0", "Critical Warning", "Bits: 0 spare below threshold; 1 temperature threshold; 2 degraded reliability; 3 media read-only; 4 volatile-memory backup failed.", "Any bit set: back up now. Bit 3 = media read-only; bit 4 = backup power/capacitor fault; persistent bits 0-2 = replace."],
        ["NVMe log 02h byte 3/4", "Available Spare / spare threshold", "Remaining spare blocks and the threshold that triggers a critical warning.", "Below threshold or dropping fast: replace; do not wait for read-only mode."],
        ["NVMe log 02h byte 5", "Percentage Used", "Vendor endurance consumed estimate; not linear.", "Near/exceed 100% plus media errors or spare loss: replace; monitor trend."],
        ["NVMe log 02h fields", "Media errors / error log entries / unsafe shutdowns / temperature", "Uncorrectable media errors, logged command errors, host power losses, composite temp.", "Media errors > 0: replace or image first. Unsafe shutdowns + error-log growth: check power/controller."],
        ["Vendor tool", "Samsung Magician, WD Dashboard, Seagate SeaTools, Crucial Storage Executive, Kingston SSD Manager", "Firmware updates and vendor-specific counters (NAND writes, wear, thermal throttle).", "Match exact model; suspend BitLocker before firmware; flash only with stable AC/bench power and never interrupt erase/write."],
    ]
    out.append(make_table(
        [["ID / field", "Indicator", "Meaning and failure mechanism", "Action threshold"]] + rows,
        [66, 142, 164, 152], font="TableSmall", col_styles={0: "TableCodeSmall"},
        pad_v=2.25, pad_h=3.8
    ))
    out.append(callout(
        "Predictive, not proof",
        "A drive can pass SMART and still corrupt data through a failing controller, bad firmware, or a dry "
        "capacitor. A drive with clean SMART but repeatable Event ID 7/11/51/129/153, or an SSD that drops "
        "offline under load, is still faulty. Conversely, raw values are often hex or packed vendor fields: "
        "trust the normalized trend and the vendor tool over one decoded number. Never test with a write "
        "workload until the only copy of the data is imaged elsewhere.",
        "warning", small=True, space_before=3, space_after=2
    ))

    # Page 2 - storage stack diagnostics
    out += [PageBreak(), S("Storage-stack diagnostics: SATA/NVMe, VMD/RST, firmware, Event IDs", "drive_diag", size=18)]
    out.append(P(
        "When Windows sees the drive, the fault may still be the cable, backplane, PCIe link, VMD/RST mode, "
        "firmware, or power state. Read the storage stack from firmware to file system and correlate it with "
        "SMART/NVMe logs and the System event log before you run a repair.",
        "Lead"
    ))
    out.append(steps([
        "<b>Confirm firmware detection and link speed.</b> BIOS/UEFI storage page: model, capacity, SATA port, or "
        "NVMe slot. For NVMe check PCIe link width/speed in BIOS or HWiNFO64: an x4 Gen4 drive linked at x2 Gen3 "
        "or x1 indicates slot sharing, riser, or seating fault.",
        "<b>Identify the controller mode.</b> AHCI vs RAID/Intel RST vs Intel VMD. Switching mode on an existing "
        "install causes INACCESSIBLE_BOOT_DEVICE; get the BitLocker recovery key before any change. VMD hides "
        "NVMe in Windows setup until the RST/VMD driver is loaded.",
        "<b>Read SMART and NVMe logs directly.</b> smartctl -x for ATA, smartctl -a -d nvme for NVMe, nvme "
        "smart-log / error-log / id-ctrl. Check error-log entries, temperature, critical warning, spare, and "
        "unsafe shutdowns; do not rely on a Windows widget alone.",
        "<b>Check the physical path.</b> SATA data + power reseat, known-good cable, different port, no port "
        "multiplier or cheap splitter. M.2: reseat, check key/length, try another M.2 slot, remove the "
        "motherboard M.2 heatsink and inspect the connector for bent pins. Backplane: reseat drive and check "
        "SAS/SATA power cable seating.",
        "<b>Check power and thermals under load.</b> NVMe drives can disappear when hot or when the slot's 3.3 V "
        "rail sags. Watch temperature and PCIe errors with HWiNFO64; test with the case open or airflow on the "
        "controller. Compare with a known-good PSU.",
        "<b>Read the Event Log by source.</b> Filter System for disk, Ntfs, storahci, stornvme, storport, volmgr, "
        "and partmgr around the failure timestamp. Event 129 is a controller reset/timeout; Event 153 is an I/O "
        "retry; Event 7/11/51 indicate bad blocks or paging errors; Event 157 is a disk surprise removal.",
        "<b>Repair the file system only after imaging.</b> chkdsk C: /scan is online read-only; /spotfix is "
        "targeted; /offlinescanandfix (WinRE) dismounts the volume. Never run /r on a drive with pending or "
        "uncorrectable sectors; ddrescue the patient first.",
        "<b>Check SSD behavior and firmware.</b> DRAM-less/QLC drives stall on large writes; firmware bugs often "
        "show as disappearing drives or I/O resets under idle power states. Update firmware only with stable AC "
        "power and suspended BitLocker. After flashing, retest SMART and full load.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(codebox([
        "Get-PhysicalDisk | Format-Table FriendlyName,MediaType,HealthStatus,OperationalStatus,Size",
        "Get-PhysicalDisk | Get-StorageReliabilityCounter | Format-List Wear,Temperature,ReadErrorsTotal,WriteErrorsTotal",
        "smartctl -a /dev/sdX     |     smartctl -x -d nvme /dev/nvme0",
        "nvme smart-log /dev/nvme0 ; nvme error-log /dev/nvme0 ; nvme id-ctrl /dev/nvme0",
        "Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='disk','storahci','stornvme','Ntfs','volmgr'} -MaxEvents 60",
        "chkdsk C: /scan    |    chkdsk C: /spotfix    |    (WinRE) chkdsk C: /f",
    ], label="Storage stack queries (admin PowerShell; smartctl/nvme-cli from Linux rescue or vendor build)", small=True, space_before=2, space_after=3))
    out.append(side_by_side(
        sidebar_box("Event IDs that change the diagnosis", [
            "<b>7 / 11 / 51 (disk/Ntfs)</b> - bad block, controller error, or paging I/O error. Correlate with pending/uncorrectable sectors and cable/power path.",
            "<b>129 (storahci/stornvme)</b> - controller reset or command timeout. Check power state, firmware, PCIe link, or drive electronics.",
            "<b>153 (storport/disk)</b> - I/O retried. Rare on healthy SATA; frequent retries point to cable, backplane, or failing media.",
            "<b>157 (disk)</b> - surprise removal. Check M.2 seating, SATA power, backplane, or thermal shutdown of the SSD.",
            "<b>98/140 (Ntfs)</b> - 98: volume needs offline chkdsk; 140: transaction-log flush failed. Image first; check SMART, write cache, power, and cable.",
        ], "info", width=252, label="Read the System log"),
        sidebar_box("NVMe disappears from BIOS or Windows", [
            "Intel VMD/AMD RAID enabled: drive hidden until driver/BIOS setting matches install mode.",
            "M.2 slot shares lanes with SATA/PCIe x16 or a second M.2; check the board block diagram.",
            "PCIe ASPM or low-power state: disable ASPM/link power management for the test.",
            "Drive overheated: controller throttles then drops; test with active cooling.",
            "Firmware bug or worn NAND: update firmware, check critical warning and spare; replace if it drops again.",
            "Known-good NVMe also absent: slot, CPU PCIe lanes, or board fault, not the drive.",
        ], "warning", width=252, label="Isolation"), left_w=252, gap=20, space_before=2, space_after=2
    ))
    return out
