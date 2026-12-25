"""Build the error-code search index from the finished guide PDF."""
import json
import os
import re
import shutil

import pymupdf as fitz

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_NAME = "Computer-Repair-Field-Guide-Bench-Reference.pdf"
PDF_PATH = os.path.join(BASE_DIR, PDF_NAME)
SITE_DIR = os.path.join(BASE_DIR, "site")
PUBLIC_DIR = os.path.join(SITE_DIR, "public")

HEADER_WORDS = {"code", "code or", "code or error", "stop code", "error code",
                "event id", "message on screen", "error"}
HEX_RE = re.compile(r"^0x[0-9A-Fa-f]+$")
CODE_START_RE = re.compile(r"^(?:0x|Code\s+\d+|\d)", re.I)
TABLE_HEADER_RE = re.compile(
    r"^(?:stop code\b|code\b|error code\b|code\s*/\s*message\b|event id\b|"
    r"message on screen\b|screen or message\b)", re.I
)

# Curated numbered steps for code rows whose guide text is prose, not a numbered list.
# Each key is (PDF page, exact code cell).
STEP_OVERRIDES = {
    (12, "0x0000000A"): [
        "Open the minidump in WinDbg and run !analyze -v. Record arg1 (the referenced address) and the named module.",
        "Undo the most recent driver, Windows update, BIOS update, or hardware change.",
        "Load BIOS defaults and turn off XMP/EXPO. Test each DIMM alone with MemTest86 for at least 4 passes.",
        "Update or roll back the driver named in the dump; update chipset, storage, and NIC drivers.",
        "Run SFC and DISM. If crashes move to random addresses, replace suspect RAM before blaming drivers.",
    ],
    (12, "0x0000001A"): [
        "Back up data and record the dump parameters.",
        "Run MemTest86 for at least 4 passes at JEDEC settings; test one DIMM at a time.",
        "Open the dump in WinDbg and run !analyze -v and !pool. Note the faulting driver or corrupt PFN.",
        "Run chkdsk /scan and check SMART/NVMe health; update storage firmware and driver.",
        "Undo recent overclock/XMP or BIOS change; replace RAM if errors repeat.",
    ],
    (12, "0x0000001E"): [
        "Open the dump and run !analyze -v. Record the exception code and named module.",
        "If parameters change between crashes, test one DIMM at a time with MemTest86 and disable XMP/EXPO.",
        "If the same module repeats, roll back or update that driver.",
        "Run SFC and DISM; update chipset and GPU drivers.",
        "Check temperatures and power; replace RAM or PSU if random crashes continue.",
    ],
    (12, "0x0000003B"): [
        "Open the minidump and run !analyze -v; record the faulting module and exception.",
        "Undo the recent driver or update; update or roll back the named driver.",
        "Run SFC and DISM; run chkdsk /scan.",
        "Test RAM with MemTest86 and turn off XMP/EXPO.",
        "Update BIOS/chipset; test with a clean boot if a third-party service remains suspect.",
    ],
    (12, "0x0000004E"): [
        "Open the dump and run !analyze -v; note the faulting driver and referenced page.",
        "Test RAM with MemTest86, one DIMM at a time, with XMP/EXPO off.",
        "Enable Driver Verifier on third-party drivers only; restart and repeat until the culprit loads.",
        "Run chkdsk /scan and check storage SMART/firmware.",
        "Run SFC and DISM; remove or update the driver named in the dump.",
    ],
    (12, "0x00000050"): [
        "Open the dump with !analyze -v; record the referenced address and module.",
        "Reseat DIMMs and clean contacts; test each DIMM with MemTest86; disable XMP/EXPO.",
        "Roll back or update the named driver; update chipset, storage, and GPU drivers.",
        "Run chkdsk /scan and check SMART; run offline SFC and DISM if file system errors show.",
        "Use Driver Verifier on third-party drivers if the same module keeps appearing.",
    ],
    (12, "0x0000007E"): [
        "Open the dump and run !analyze -v; record the exception and module.",
        "Load BIOS defaults and disable XMP/EXPO.",
        "Test each DIMM alone in each slot with MemTest86.",
        "Update chipset, storage, NIC, and GPU drivers; roll back the recent driver or update.",
        "Check CPU/SoC voltages and temperatures if overclocked; replace RAM or PSU if faults continue.",
    ],
    (12, "0x000000C4"): [
        "Run !analyze -v and !verifier 3 to identify the driver and violation.",
        "Keep one suspect third-party driver per verification pass.",
        "Update, roll back, or remove that driver; repeat with the next suspect.",
        "If Windows hangs, boot WinRE and run verifier /reset.",
        "Run SFC and DISM after clearing Verifier and confirm under the original workload.",
    ],
    (12, "0x000000D1"): [
        "Open the dump and note the named driver and faulting address.",
        "Test RAM and turn off XMP/EXPO.",
        "Update chipset, NIC, storage, and GPU drivers; roll back the named driver if it repeats.",
        "Run SFC and DISM and check the network/storage events in Event Viewer.",
        "Use Driver Verifier on third-party drivers if the code returns.",
    ],
    (12, "0x000000EF"): [
        "Run chkdsk /scan and check SMART/NVMe health first; back up data.",
        "Open the dump with !analyze -v to see whether the process image came from a bad disk.",
        "Run offline SFC and DISM from WinRE.",
        "Test RAM with MemTest86; update storage firmware and driver.",
        "Replace the drive if SMART or file system errors return; repair install only after hardware passes.",
    ],
    (12, "0x00000109"): [
        "Open the dump and run !analyze -v; record the modified structure and module.",
        "Test RAM at JEDEC settings, one DIMM at a time.",
        "Update or roll back BIOS; check for pending firmware updates.",
        "Check Driver Verifier settings and code-integrity events in Event Viewer.",
        "Run SFC and DISM; remove unsigned or suspect drivers; test with a clean boot.",
    ],
    (12, "0x00000124"): [
        "Record the WHEA details in Event Viewer (ErrorSource, MCACOD, bank) and run !analyze -v.",
        "Load BIOS defaults; disable XMP/EXPO and overclock.",
        "Test each DIMM alone; inspect CPU socket pins and cooler contact.",
        "Check CPU Vcore/SoC rails and temperatures; update BIOS.",
        "Swap the PSU if 12 V droops, then test CPU/motherboard with known-good parts.",
    ],
    (12, "0x00000139"): [
        "Open the dump and check arg2 (subcode) and the named module with !analyze -v.",
        "Test RAM with MemTest86; disable XMP/EXPO.",
        "Update or roll back the named driver; run Driver Verifier on third-party drivers only.",
        "Run SFC and DISM and check code-integrity events.",
        "Check storage and BIOS/firmware if the fault repeats with different modules.",
    ],
    (12, "0xC0000374"): [
        "Check whether the fault happens in one app or across apps.",
        "For one app: reinstall or update it, clear its cache, and test a clean profile.",
        "For many apps: test RAM with MemTest86 and disable XMP/EXPO.",
        "Update or roll back drivers; run Driver Verifier on third-party drivers.",
        "Run SFC and DISM and scan for malware; repair install if corruption persists.",
    ],
    (28, "0x000000E2"): [
        "Ask who ran a crash tool or debug command at the recorded time.",
        "Check keyboard and power-button mapping; test with another keyboard.",
        "Review Event 41/1001 and Security events for remote tools or scripts.",
        "Update BIOS and drivers; disable vendor crash utilities.",
        "Scan for malware and remote access tools. No repair is needed if the crash was intentional.",
    ],
    (35, "0xC000000E"): [
        "Enter firmware setup; check drive detection, boot mode (UEFI or legacy), and boot order.",
        "Boot WinRE and open Command Prompt. Identify the Windows volume and EFI/System partition.",
        "Run bcdboot D:\\Windows /s S: /f UEFI (or /f BIOS for legacy) after assigning letters with diskpart.",
        "Verify with bcdedit /enum; run chkdsk /f on both volumes; run Startup Repair.",
        "Reseat or replace the drive only if BIOS and another system cannot detect it.",
    ],
    (35, "0xC000000F"): [
        "Boot WinRE Command Prompt and run bcdedit /enum to inspect BCD store, device, osdevice, and path.",
        "Check that the Windows volume and EFI/System partition have the right letters.",
        "Rebuild boot files with bcdboot D:\\Windows /s S: /f UEFI.",
        "Run chkdsk /f and offline SFC/DISM on the Windows volume.",
        "Repair install if the Windows image is corrupt after boot files are rebuilt.",
    ],
    (35, "0xC0000225"): [
        "Boot WinRE Command Prompt and confirm Windows volume and ESP letters with diskpart > list volume.",
        "Run bcdboot D:\\Windows /s S: /f UEFI (use /f BIOS for legacy).",
        "Verify with bcdedit /enum all; check device and osdevice paths.",
        "Check Secure Boot and firmware boot entries; run chkdsk /f on ESP and Windows volumes.",
        "Run Startup Repair; repair install if boot files fail to build.",
    ],
    (35, "0xC0000001"): [
        "Read Startup Repair log SrtTrail.txt from WinRE.",
        "Rebuild ESP/BCD with bcdboot after checking drive letters.",
        "Uninstall the latest update or driver from WinRE.",
        "Run offline SFC and DISM; run chkdsk /f.",
        "Test RAM and drive; repair install if the error repeats.",
    ],
    (35, "0xC000021A"): [
        "Boot WinRE and uninstall the latest quality or feature update.",
        "Run offline SFC and DISM on the Windows volume.",
        "Try System Restore to a point before the failure.",
        "Check drive health and test RAM.",
        "Run an in-place repair install if the error returns.",
    ],
    (35, "0xC0000185"): [
        "Reseat SATA/NVMe drive and cables; check drive detection and controller mode in BIOS.",
        "Boot WinRE and run chkdsk /f on the Windows volume.",
        "Check SMART/NVMe health and update drive firmware.",
        "Test the drive in another system or with another cable.",
        "Replace the drive if errors return; restore backup after replacement.",
    ],
    (35, "0xC0000098"): [
        "Boot WinRE Command Prompt and list volumes with diskpart.",
        "Run bcdboot D:\\Windows /s S: /f UEFI for UEFI; for legacy run bootrec /scanos and /rebuildbcd.",
        "Verify with bcdedit /enum; run chkdsk /f on the Windows and system volumes.",
        "Recreate boot media from current Microsoft sources if WinRE itself is damaged.",
        "Repair install if the BCD cannot be rebuilt.",
    ],
    (35, "0xC0000006"): [
        "Check drive cables, BIOS mode, and drive detection.",
        "Back up data and run chkdsk /f.",
        "Run offline SFC and DISM.",
        "Test RAM with MemTest86.",
        "Replace the drive if sector errors return.",
    ],
    (35, "0xC000014C"): [
        "Try Last Known Good Configuration from advanced boot options.",
        "Boot WinRE and run System Restore.",
        "Restore matching registry hives from RegBack only after backing up current hives.",
        "Run chkdsk /f; test RAM and disk.",
        "Run an in-place repair install if the registry cannot be repaired.",
    ],
    (35, "0xC0000221"): [
        "Boot WinRE and run offline SFC and DISM.",
        "Undo the most recent unsigned or third-party driver.",
        "Run chkdsk /f on the Windows volume.",
        "Test RAM with MemTest86.",
        "Run an in-place repair install if the system file cannot be repaired.",
    ],
    (35, "0xC0000428"): [
        "Remove the newest unsigned driver or hardware.",
        "Update firmware and Windows to the current signed versions.",
        "Check Secure Boot db/dbx and test-signing policy in firmware and Windows.",
        "Repair boot files with bcdboot and offline SFC/DISM.",
        "Re-enable Secure Boot after confirming signed drivers.",
    ],
    (35, "0xC0000605"): [
        "Check firmware date and time; correct them.",
        "Update Windows and firmware.",
        "Recreate Windows boot media from current Microsoft sources.",
        "Restore known-good boot files with bcdboot and offline SFC/DISM.",
        "Back up data and repair install if the error persists.",
    ],
    (35, "0xC000007B"): [
        "Match UEFI/legacy boot mode and OS architecture (x64 or ARM64).",
        "Boot WinRE and run offline SFC/DISM.",
        "Remove the recent driver or app that changed boot files.",
        "Verify boot files come from the matching Windows build.",
        "Rebuild BCD with bcdboot; repair install if the mismatch remains.",
    ],
    (35, "BOOTMGR is missing"): [
        "Check boot order and drive detection in BIOS.",
        "Boot WinRE; mark the system partition active in diskpart (legacy/MBR only).",
        "Run bootsect /nt60 SYS /mbr for legacy BIOS.",
        "Run bcdboot D:\\Windows /s C: /f BIOS for legacy or /f UEFI with the ESP.",
        "Run chkdsk /f; replace the drive if BIOS cannot detect it.",
    ],
    (35, "winload.efi missing / not found"): [
        "Boot WinRE Command Prompt and assign S: to the EFI System Partition with diskpart.",
        "Run bcdboot D:\\Windows /s S: /f UEFI.",
        "Verify \\EFI\\Microsoft\\Boot\\bootmgfw.efi exists on S:.",
        "Run offline SFC/DISM and chkdsk /f.",
        "Check Secure Boot and boot order; repair install if the loader remains missing.",
    ],
    (35, "INACCESSIBLE_BOOT_DEVICE (0x7B)"): [
        "Restore the original SATA/RAID/VMD/AHCI mode in BIOS; have the BitLocker key ready.",
        "Boot WinRE and load the storage driver offline with DISM if needed.",
        "Set the storage controller service Start=0 only for the documented workaround.",
        "Run chkdsk /f and check drive cables and health.",
        "Test the drive in another system; replace it if detection still fails.",
    ],
    (35, "BitLocker recovery screen"): [
        "Match the key ID on screen and enter the 48-digit recovery key.",
        "Check for BIOS/TPM/boot changes and undo the last change.",
        "Never clear the TPM before the recovery key is escrowed.",
        "Suspend BitLocker protectors before firmware or boot changes.",
        "Escrow the key again and check drive health after recovery.",
    ],
    (35, "The Boot Configuration Data is missing"): [
        "Boot WinRE Command Prompt and list volumes with diskpart.",
        "Rebuild with bcdboot D:\\Windows /s S: /f UEFI (or /f BIOS for legacy).",
        "Inspect the store with bcdedit /enum; verify device, osdevice, and path.",
        "Run chkdsk /f on the ESP and Windows volume.",
        "Run Startup Repair; repair install if the store cannot be rebuilt.",
    ],
    (54, "41"): [
        "Record the event time and previous shutdown time; check Event 41 details.",
        "Pair with Event 6008 and BugCheck 1001. If BugCheck exists, treat it as a blue screen.",
        "Check temperatures, PSU/adapter, battery, and power-button/cable.",
        "Update BIOS and chipset/storage drivers; disable overclock/XMP.",
        "Stress test power and run hardware diagnostics if it repeats without a bug check.",
    ],
    (54, "1001"): [
        "Open the event to read the stop code, parameters, and dump path.",
        "Open the minidump in WinDbg and run !analyze -v.",
        "Follow the matching stop-code row and the BSOD repair protocol.",
        "Correlate the time with Kernel-Power 41, WHEA, display 4101, and storage events.",
        "Undo the latest change and retest under the original workload.",
    ],
    (54, "6008"): [
        "Note the unexpected shutdown time and compare it with Event 41 and 1001.",
        "Check the Windows clock and time zone.",
        "If paired with 1001, follow the stop code. If paired with 41, check power and heat.",
        "Check for power loss, forced shutdown, or battery failure.",
        "Replace the CMOS battery or PSU if the clock or power faults repeat.",
    ],
    (54, "4101"): [
        "Update or roll back the GPU driver; check Event Viewer for the driver name.",
        "Check GPU temperatures and fan; clean dust and replace thermal paste if hot.",
        "Check PCIe/display cables and power connectors.",
        "Test with another monitor/cable and a known-good GPU if possible.",
        "Update motherboard BIOS/chipset; lower overclock if faults continue.",
    ],
    (54, "7 / 11 / 51 / 129 / 153"): [
        "Back up data immediately.",
        "Check SMART/NVMe health and drive temperatures.",
        "Reseat the drive and cables; try another port or cable.",
        "Run chkdsk /scan; update drive firmware and storage driver.",
        "Replace the drive if errors return or SMART warns.",
    ],
    (54, "7000 / 7001 / 7026"): [
        "Read the event to get the service name and failure reason.",
        "Run sc qc <service> and check its dependencies.",
        "Restore the expected start type; start the service.",
        "Check Event Viewer for the failing dependency and service account permissions.",
        "Reapply policy or repair/reinstall the affected component if it still fails.",
    ],
    (54, "1000 / 1001"): [
        "Read the event for the faulting app, module, and exception code.",
        "Update or reinstall the app and its runtime.",
        "Run SFC and DISM.",
        "Test RAM and update drivers if multiple apps crash.",
        "Use Event Viewer and a clean boot to isolate conflicts.",
    ],
    (54, "10016"): [
        "Confirm whether the warning is paired with a real failure; ignore harmless noise.",
        "Check DCOM permissions for the named CLSID/APPID.",
        "Update the app and Windows; re-register the component if needed.",
        "Test a clean boot to identify the caller.",
        "Fix only if a real function fails.",
    ],
}

# Related guide pages for each code-table page. Keys are anchor names in build/pages.json.
PAGE_GUIDE_REFS = {
    12: ["ram_test", "bsod_read", "bsod_fix"],
    22: ["bsod_read", "bsod_fix", "bsod_verifier"],
    23: ["bsod_read", "bsod_fix", "bsod_verifier"],
    25: ["bsod_read", "bsod_fix", "bsod_verifier"],
    26: ["bsod_read", "bsod_fix", "bsod_verifier"],
    27: ["bsod_read", "bsod_fix", "bsod_verifier"],
    28: ["bsod_read", "bsod_fix", "bsod_verifier"],
    29: ["bsod_read", "bsod_fix", "bsod_verifier"],
    35: ["winre", "uefi_repair", "offline_repair"],
    36: ["boot_errors", "winre", "uefi_repair"],
    37: ["boot_errors", "winre", "offline_repair"],
    38: ["secure_boot_errors", "encrypted_drives", "winre"],
    40: ["wu_advanced", "wu_reset", "update_logs"],
    41: ["wu_advanced", "wu_manual", "update_logs"],
    42: ["wu_reset", "wu_feature", "update_logs"],
    45: ["wu_advanced", "wu_manual", "update_logs"],
    47: ["devmgr_codes", "cmd_health", "decode_any_code"],
    48: ["devmgr_codes", "cmd_health", "decode_any_code"],
    49: ["cmd_health", "decode_any_code"],
    50: ["cmd_health", "decode_any_code"],
    51: ["cmd_powershell", "cmd_health", "decode_any_code"],
    52: ["cmd_net", "cmd_health", "decode_any_code"],
    53: ["cmd_net", "decode_any_code"],
    54: ["cmd_boot", "cmd_health", "cmd_net"],
}

ANCHOR_LABELS = {
    "app_store_codes": "Store, app, and installer codes",
    "boot_errors": "Boot error messages and codes",
    "boot_messages": "Boot messages without a code",
    "bsod_fix": "BSOD repair protocol",
    "bsod_read": "Read a stop code and dump",
    "bsod_verifier": "Driver Verifier workflow",
    "cmd_boot": "Boot recovery commands",
    "cmd_health": "Windows health commands",
    "cmd_net": "Network commands",
    "cmd_powershell": "PowerShell commands",
    "decode_any_code": "Decode any error code",
    "devmgr_codes": "Device Manager error codes",
    "encrypted_drives": "BitLocker and FileVault recovery keys",
    "net_tls_codes": "Network, TLS, and activation codes",
    "offline_repair": "Offline Windows repair",
    "ram_test": "Memory isolation with MemTest86",
    "secure_boot_errors": "Secure Boot, TPM, and BitLocker errors",
    "uefi_repair": "UEFI and boot repair",
    "update_logs": "Read Windows Update logs",
    "winre": "Windows Recovery Environment",
    "wu_advanced": "Advanced Windows Update repair",
    "wu_codes1": "Update code reference",
    "wu_feature": "Feature update rollback",
    "wu_manual": "Manual update install",
    "wu_reset": "Reset Windows Update",
}



def clean(text):
    if text is None:
        return ""
    text = str(text).replace("\r", "")
    # Join identifier wraps such as SYSTEM_THREAD_EXCEPTION_NOT_HA + NDLED_M.
    if re.fullmatch(r"[A-Z0-9_\s]+", text) and "_" in text:
        text = re.sub(r"\s+", "", text)
    else:
        text = re.sub(r"_\s*\n\s*", "_", text)
        text = re.sub(r"\s+", " ", text)
    return text.strip()


def section_title(page):
    candidates = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"]:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                size = round(span["size"], 1)
                text = span["text"].strip()
                if not text or span["bbox"][1] > 230:
                    continue
                if 13.0 <= size <= 21.0:
                    candidates.append((size, span["bbox"][1], text))
    if not candidates:
        return "Error codes"
    # Section headings are the largest body heading near the top of the page.
    candidates.sort(key=lambda item: (-item[0], item[1]))
    return clean(candidates[0][2])


def starts_new_entry(cells):
    code = cells[0]
    if code.startswith("("):
        return False
    if CODE_START_RE.match(code):
        return True
    if not code[:1].islower():
        return bool(cells[1] and cells[2])
    # Some boot messages start with a lowercase filename such as winload.efi.
    return bool(cells[1] and cells[1][:1].isupper() and cells[2] and cells[2][:1].isupper())


def merge_rows(rows):
    """Merge wrapped table row fragments into one entry per code."""
    entries = []
    for raw in rows:
        cells = [clean(c) for c in raw]
        if not any(cells):
            continue
        if entries and entries[-1][0].rstrip().endswith("/"):
            # A code cell wrapped with a slash, such as "BitLocker: This drive is locked /" + "0x80310000".
            for i, value in enumerate(cells):
                if not value or i >= len(entries[-1]):
                    continue
                prev = entries[-1][i]
                joiner = "" if prev.endswith(("_", "-")) else " "
                entries[-1][i] = (prev + joiner + value).strip()
        elif entries and all(not v for v in cells[1:]):
            # Wrapped first-cell continuation, for example event group "7000 / 7001 /" + "7026".
            if cells[0] and (not starts_new_entry(cells) or entries[-1][0].endswith("/")):
                prev = entries[-1][0]
                joiner = "" if prev.endswith(("_", "-")) else " "
                entries[-1][0] = (prev + joiner + cells[0]).strip()
        elif entries and (not cells[0] or not starts_new_entry(cells)):
            for i, value in enumerate(cells):
                if not value or i >= len(entries[-1]):
                    continue
                prev = entries[-1][i]
                joiner = "" if prev.endswith(("_", "-")) else " "
                entries[-1][i] = (prev + joiner + value).strip()
        elif cells[0]:
            entries.append(cells)
    return entries


def extract_merged_stop_table(page):
    """Extract a stop-code table whose grid merges two column pairs."""
    lines = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"]:
            continue
        for line in block["lines"]:
            text = clean("".join(s["text"] for s in line["spans"]))
            if not text:
                continue
            x0, y0 = line["bbox"][0], line["bbox"][1]
            if 130 < y0 < 680:
                lines.append((x0, y0, text))
    code_lines = sorted((y, t) for x, y, t in lines if x < 100 and HEX_RE.match(t))
    rows = []
    for idx, (y, code) in enumerate(code_lines):
        end = code_lines[idx + 1][0] if idx + 1 < len(code_lines) else 9999
        cells = []
        for xmin, xmax in ((100, 250), (250, 370), (370, 600)):
            part = [t for x, yy, t in sorted(lines, key=lambda item: (item[1], item[0]))
                    if xmin <= x < xmax and y - 2 <= yy < end - 2]
            cells.append(clean(" ".join(part)))
        rows.append([code] + cells)
    return rows


def table_headers(raw):
    header = [clean(c) for c in raw[0]]
    second = [clean(c) for c in raw[1]] if len(raw) > 1 else []
    first = header[0] if header else ""
    if not TABLE_HEADER_RE.match(first):
        return None
    # p46 has a header cell that wraps to a second row: "Code or" + "error".
    skip = 1
    if len(raw) > 1 and first.lower() in ("code or", "code") and second and second[0].lower() == "error":
        header[0] = (first + " " + second[0]).strip()
        skip = 2
    return header, skip


STEP_MARK_RE = re.compile(r"(?:^|(?<=[\s.;:]))([1-9])\s+")


def split_numbered_steps(fix):
    """Split a numbered fix string into a lead-in sentence and ordered steps."""
    text = clean(fix)
    if not text:
        return "", []
    matches = list(STEP_MARK_RE.finditer(text))
    seq = []
    expected = 1
    for match in matches:
        number = int(match.group(1))
        if number == expected:
            if expected == 1:
                seq = []
            seq.append(match)
            expected += 1
    if len(seq) < 2:
        return "", []
    intro = text[:seq[0].start()].strip()
    steps = []
    for index, match in enumerate(seq):
        end = seq[index + 1].start() if index + 1 < len(seq) else len(text)
        step = text[match.end():end].strip().rstrip(" .;")
        if step:
            steps.append(step)
    return intro, steps


def enrich_entries(entries):
    """Add step-by-step fixes and repair split identifiers for every code row."""
    for entry in entries:
        name = entry.get("name", "")
        if name and "_" in name and re.fullmatch(r"[A-Z0-9_ ]+", name):
            entry["name"] = name.replace(" ", "")
        key = (entry.get("page"), entry.get("code"))
        override = STEP_OVERRIDES.get(key)
        if override:
            steps = list(override)
            entry["fixIntro"] = ""
            entry["fix"] = " ".join(f"{i}. {step}" for i, step in enumerate(steps, 1))
        else:
            intro, steps = split_numbered_steps(entry.get("fix", ""))
            entry["fixIntro"] = intro
        if not steps and entry.get("fix"):
            steps = [entry["fix"].strip()]
        entry["steps"] = steps
    return entries


def add_guide_refs(entries, anchor_pages):
    """Attach related guide-page references to each code row."""
    for entry in entries:
        refs = []
        seen = {entry.get("page")}
        keys = PAGE_GUIDE_REFS.get(entry.get("page"), ["decode_any_code"])
        for key in keys:
            page = anchor_pages.get(key)
            if not page or page in seen:
                continue
            seen.add(page)
            refs.append({
                "page": page,
                "key": key,
                "label": ANCHOR_LABELS.get(key, key.replace("_", " ").title()),
            })
        entry["refs"] = refs
    return entries


def build_entries(doc):
    entries = []
    pages_with_entries = []
    for page_no, page in enumerate(doc, 1):
        heading = section_title(page)
        found_page = False
        raw_tables = [table.extract() for table in page.find_tables().tables]
        merged_stop = any(
            raw and raw[0] and len(raw[0]) == 2
            and clean(raw[0][0]).startswith("Stop code")
            and "Fix in order" in clean(raw[0][1])
            for raw in raw_tables
        )
        if merged_stop:
            rows = extract_merged_stop_table(page)
            header = ["Stop code", "Name", "Usually means", "Fix in order"]
            page_tables = [(header, rows)]
        else:
            page_tables = []
            for raw in raw_tables:
                if not raw or len(raw) < 2:
                    continue
                parsed = table_headers(raw)
                if not parsed:
                    continue
                header, skip = parsed
                page_tables.append((header, merge_rows(raw[skip:])))
        for header, rows in page_tables:
            first_header = " ".join(header).lower()
            second_header = header[1].lower() if len(header) > 1 else ""
            is_event = first_header.startswith("event id")
            is_message = "where it comes from" in second_header
            for row in rows:
                if len(row) < 3:
                    continue
                code, b, c, *rest = row
                if not code or code.lower() in HEADER_WORDS:
                    continue
                if code.lower().startswith(("stop code", "error code", "code or", "message on")):
                    continue
                name = ""
                meaning = ""
                fix = ""
                fix_label = "Fix in order"
                if len(row) >= 4:
                    name, meaning, fix = b, c, clean(rest[0]) if rest else ""
                elif is_event:
                    name, fix = b, c
                    fix_label = "What it tells you"
                elif is_message:
                    name, fix = b, c
                    fix_label = "Why it happens and fix in order"
                else:
                    meaning, fix = b, c
                if not meaning and not fix:
                    continue
                entries.append({
                    "code": code,
                    "name": name,
                    "meaning": meaning,
                    "fix": fix,
                    "page": page_no,
                    "section": heading,
                    "fixLabel": fix_label,
                })
                found_page = True
        if found_page:
            pages_with_entries.append(page_no)
    # Remove accidental duplicate rows while keeping distinct contexts.
    seen = set()
    unique = []
    for entry in entries:
        key = (entry["code"], entry["meaning"], entry["fix"], entry["page"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(entry)
    return unique, pages_with_entries


def guide_topics(anchor_pages):
    return [
        {
            "code": "Password reset",
            "name": "Local account reset: signed in as admin or from WinRE",
            "meaning": "Resets local Windows accounts only, not Microsoft or domain accounts. Use it only on a PC you own or have written permission to repair. Back up data and have the BitLocker recovery key first.",
            "commands": [
                "net user",
                "net user \"OwnerName\" *",
                "net user \"OwnerName\" \"NewStrongPassword!\"",
                "rem WinRE: back up utilman.exe, copy cmd.exe over it, reboot",
                "ren utilman.exe utilman.exe.bak",
                "copy cmd.exe utilman.exe",
                "wpeutil reboot",
                "rem After the reset and reboot, restore the file from WinRE Command Prompt:",
                "del D:\\Windows\\System32\\utilman.exe",
                "ren D:\\Windows\\System32\\utilman.exe.bak utilman.exe",
            ],
            "page": anchor_pages.get("password_reset", 33),
            "section": "Reset a local Windows password from Command Prompt",
            "keywords": "password reset local windows account command prompt net user winre locked out utilman login",
        },
    ]


def load_anchor_pages():
    path = os.path.join(BASE_DIR, "build", "pages.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_site(entries, anchor_pages):
    os.makedirs(PUBLIC_DIR, exist_ok=True)
    # Copy the guide PDF next to the search page for the embedded viewer and download.
    shutil.copy2(PDF_PATH, os.path.join(PUBLIC_DIR, PDF_NAME))
    data = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    topics = json.dumps(guide_topics(anchor_pages), ensure_ascii=False, separators=(",", ":"))
    pages_json = json.dumps(anchor_pages, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    js = ("window.ERROR_CODES=" + data + ";\n"
          "window.GUIDE_TOPICS=" + topics + ";\n"
          "window.GUIDE_PAGES=" + pages_json + ";\n")
    with open(os.path.join(PUBLIC_DIR, "error-codes.js"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(js)
    return len(entries)


def main(anchor_pages=None):
    doc = fitz.open(PDF_PATH)
    entries, pages = build_entries(doc)
    if anchor_pages is None:
        anchor_pages = load_anchor_pages()
    entries = enrich_entries(entries)
    entries = add_guide_refs(entries, anchor_pages)
    count = write_site(entries, anchor_pages)
    print(f"Error-code search index: {count} entries across {len(pages)} pages")
    print("Pages with code entries:", pages)


if __name__ == "__main__":
    main()
