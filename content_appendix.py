"""Chapters 13 and 15: driver portals and printable worksheets."""
from reportlab.lib.styles import ParagraphStyle
from guide_lib import (BLUE, BLUE_BRIGHT, CONTENT_W, ChapterHeader, LINE, MUTED, P, PageBreak,
    Paragraph, SKY_2, Table, TableStyle, callout, checklist, make_table, side_by_side,
    sidebar_box, spacer, st,
)
from content_start import S, pg

URL_STYLE = ParagraphStyle(
    "URLStyle", fontName="Mono", fontSize=6.55, leading=8.3, textColor=BLUE, wordWrap="CJK"
)
URL_SMALL = ParagraphStyle("URLSmall", parent=URL_STYLE, fontSize=6.25, leading=8.0)


def url(text, small=False):
    return Paragraph(text, URL_SMALL if small else URL_STYLE)


# ---------------------------------------------------------------------------
# Chapter 11 — Drivers and Official Support
# ---------------------------------------------------------------------------
def chapter_drivers(pages):
    out = [PageBreak(), ChapterHeader("13", "OEM Portals & Diagnostic Tools", "Official firmware, driver, diagnostic, and rescue-media sources", "ch13")]
    out += [
        P("Use the OEM portal that matches the exact model, board revision, or serial number. Verify BIOS/EC/SSD firmware and driver release notes against the installed version before flashing or rolling back; third-party driver packs and mirrors are not valid bench sources.", "Lead"),
        S("OEM firmware, driver and diagnostic portals", "driver_brands", size=19),
    ]
    rows = [
        ["Dell", "Drivers, BIOS, diagnostics, manuals by Service Tag or model.", "https://www.dell.com/support/home/en-us?app=drivers"],
        ["HP", "Drivers and software for laptops, desktops, and printers by model or serial.", "https://support.hp.com/us-en/drivers"],
        ["Lenovo", "ThinkPad, ThinkCentre, IdeaPad, Legion drivers, BIOS, and diagnostics.", "https://pcsupport.lenovo.com/us/en/"],
        ["Acer", "Drivers and manuals for Aspire, Nitro, Predator, and TravelMate.", "https://www.acer.com/us-en/support/drivers-and-manuals"],
        ["ASUS", "Download Center for laptops, desktops, motherboards, and ROG products.", "https://www.asus.com/us/support/download-center/"],
        ["MSI", "Notebook, desktop, motherboard, and graphics drivers and utilities.", "https://www.msi.com/support/download"],
        ["Samsung", "Galaxy Book drivers, firmware, and Samsung software.", "https://www.samsung.com/us/support/downloads/"],
        ["Microsoft Surface", "Official Surface driver and firmware packages by model.", "https://support.microsoft.com/en-us/surface/<br/>drivers-firmware/download-drivers-and-firmware-for-surface"],
        ["Dynabook (Toshiba)", "Drivers and BIOS for current and legacy Dynabook/Toshiba laptops.", "https://support.dynabook.com/drivers"],
        ["Gigabyte", "Motherboard, graphics card, laptop, and monitor downloads.", "https://www.gigabyte.com/Support/Consumer/Download"],
        ["Razer", "Blade laptops, Synapse software, firmware, and support links.", "https://www.razer.com/"],
        ["LG", "LG Gram and desktop drivers and firmware.", "https://www.lg.com/us/support?popup=software"],
        ["Huawei", "MateBook drivers and PC Manager support.", "https://consumer.huawei.com/en/support/"],
        ["Apple", "macOS updates and downloads. Boot Camp drivers are for Intel Macs only.", "https://support.apple.com/en-us/docs"],
        ["Microsoft Update Catalog", "Manual Windows KB packages for offline installation.", "https://www.catalog.update.microsoft.com/"],
    ]
    data = [["Brand / source", "What you will find", "Official address"]] + [[r[0], r[1], url(r[2], small=True)] for r in rows]
    out.append(make_table(data, [86, 158, 280], font="TableTiny", first_col_bold=True, pad_v=2.7, pad_h=4.0,
                          col_styles={2: "TableTiny"}))
    out.append(side_by_side(
        sidebar_box("Full identifiers for lookup", [
            "Laptop: bottom label full model code (for example Aspire A515-56-xxxx), serial/service tag, and board silk-screen revision.",
            "Desktop: service tag/serial or motherboard model and revision printed between the PCIe slots.",
            "Surface: model number under the kickstand and UEFI/system model; firmware packages are model-specific.",
            "Apple: model identifier (MacBookPro18,3), Axxxx/EMC number, and macOS build for firmware/OS pairing.",
        ], "info", width=250, label="Exact identifiers"),
        sidebar_box("Firmware and driver integrity", [
            "Download only from the OEM domain; verify the published hash/signature where available.",
            "Record installed BIOS/EC/SSD firmware and driver versions before update; suspend BitLocker and connect stable AC for firmware.",
            "Do not cross-flash another model/revision firmware or force a downgrade without the vendor recovery path.",
            "Keep the official uninstaller for LAN/Wi-Fi/GPU/audio drivers and a working driver folder for offline installs.",
        ], "warning", width=250, label="Flash rules"),
        left_w=250, gap=24, space_before=3, space_after=2,
    ))

    # Page 2 — component drivers / tools
    out += [PageBreak(), S("Component drivers and trusted diagnostics", "driver_tools", size=19)]
    out.append(P("Use silicon-vendor drivers for chipset, GPU, Wi-Fi, and storage when the OEM package is stale or missing; keep OEM packages for laptops and OEM-specific keys, audio, card readers, and power management. The tools below are the standard bench baseline.", "Lead"))
    driver_rows = [
        ["Intel", "Chipset, graphics, Wi-Fi, and storage drivers. The assistant detects your hardware.", "https://www.intel.com/content/www/us/en/support/detect.html"],
        ["AMD", "Radeon graphics, Ryzen chipset, RAID, and Ryzen Master utilities.", "https://www.amd.com/en/support/download/drivers.html"],
        ["NVIDIA", "GeForce and RTX drivers. Choose Game Ready or Studio for your GPU.", "https://www.nvidia.com/en-us/drivers/"],
        ["Microsoft Update Catalog", "Search a KB number and download the exact .msu or .cab for your build.", "https://www.catalog.update.microsoft.com/"],
        ["PC or motherboard maker", "Laptops: use the maker portal above. Desktops: match the board model and revision.", "See the brand table on page " + pg(pages, "driver_brands")],
        ["Unknown device", "Device Manager > Properties > Details > Hardware Ids. Use the VEN_ and DEV_ IDs to identify it.", "Search the IDs, then download from the chip maker or PC maker."],
    ]
    ddata = [["Source", "Use it for", "Official address"]] + [[r[0], r[1], (url(r[2]) if r[2].startswith("http") else P(r[2], "TableTiny"))] for r in driver_rows]
    out.append(make_table(ddata, [100, 186, 238], font="TableTiny", first_col_bold=True, pad_v=2.7, pad_h=4.0))
    out.append(S("Diagnostic, backup, and rescue tools", size=13.5))
    tools = [
        ["MemTest86", "Bootable RAM test; run four full passes.", "https://www.memtest86.com/"],
        ["CrystalDiskInfo", "Read SMART health, temperature, and sector counts.", "https://crystalmark.info/en/software/crystaldiskinfo/"],
        ["HWiNFO64", "Sensors, temperatures, clocks, and battery data.", "https://www.hwinfo.com/"],
        ["SeaTools", "Seagate drive tests; long/short tests and firmware.", "https://www.seagate.com/support/downloads/seatools/"],
        ["Samsung Magician", "Samsung SSD health, firmware, and benchmark.", "https://www.samsung.com/us/support/downloads/"],
        ["Ventoy", "Create a multi-boot USB from several ISO files.", "https://www.ventoy.net/"],
        ["Rufus", "Write Windows or rescue ISO files to a USB drive.", "https://rufus.ie/"],
        ["Hiren's BootCD PE", "Windows PE rescue desktop with disk and password tools.", "https://www.hirensbootcd.org/"],
        ["Clonezilla", "Free disk-to-disk clone and disk image backup.", "https://clonezilla.org/"],
        ["TestDisk / PhotoRec", "Recover lost partitions and deleted files; write to another drive.", "https://www.cgsecurity.org/wiki/TestDisk"],
        ["Malwarebytes", "Second-opinion malware scan; download the free version only.", "https://www.malwarebytes.com/mwb-download"],
        ["Display Driver Uninstaller", "Clean GPU driver removal in Safe Mode before reinstalling.", "https://www.wagnardsoft.com/"],
        ["Windows 11 media", "Official ISO and Media Creation Tool from Microsoft.", "https://www.microsoft.com/en-us/software-download/windows11"],
    ]
    tdata = [["Tool", "Best use", "Official address"]] + [[r[0], r[1], url(r[2], small=True)] for r in tools]
    out.append(make_table(tdata, [108, 184, 232], font="TableTiny", first_col_bold=True, pad_v=2.3, pad_h=4.0))
    out.append(callout("Tools are only as good as the backup", "PhotoRec, TestDisk, Clonezilla, and firmware utilities can erase or overwrite the data you want. Read the tool's warning, work on a copy, and write recovered files to a different drive. For a clicking or heat-damaged drive with critical data, stop and use a cleanroom lab.", "warning", small=True, space_before=3, space_after=2))
    return out


# ---------------------------------------------------------------------------
# Chapter 13 — Worksheets and Checklists
# ---------------------------------------------------------------------------
def form_grid(rows, widths=(92, 170, 92, 170), *, pad_v=5.2, value_font="TableSmall"):
    data = []
    for row in rows:
        out_row = []
        for i, cell in enumerate(row):
            if i % 2 == 0:
                out_row.append(Paragraph(cell, st("TableBoldSmall")))
            else:
                out_row.append(Paragraph(cell if cell else "&nbsp;", st(value_font)))
        data.append(out_row)
    t = Table(data, colWidths=list(widths), hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v), ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("BACKGROUND", (0, 0), (0, -1), SKY_2), ("BACKGROUND", (2, 0), (2, -1), SKY_2),
        ("LINEBELOW", (0, 0), (-1, -1), 0.55, LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 2, BLUE_BRIGHT),
    ]
    # Underlines under value columns.
    for c in (1, 3):
        for r in range(len(data)):
            cmds.append(("LINEBELOW", (c, r), (c, r), 0.55, MUTED))
    t.setStyle(TableStyle(cmds))
    return t


def form_long(rows, widths=(112, 412), *, pad_v=6.0, value_font="BodySmall"):
    data = []
    for label, value in rows:
        data.append([Paragraph(label, st("TableBoldSmall")), Paragraph(value if value else "&nbsp;", st(value_font))])
    t = Table(data, colWidths=list(widths), hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v), ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("BACKGROUND", (0, 0), (0, -1), SKY_2),
        ("LINEBELOW", (0, 0), (-1, -1), 0.55, LINE),
        ("LINEBELOW", (1, 0), (1, -1), 0.55, MUTED),
        ("LINEBEFORE", (0, 0), (0, -1), 2, BLUE_BRIGHT),
    ]
    t.setStyle(TableStyle(cmds))
    return t


def chapter_worksheets(pages):
    out = [PageBreak(), ChapterHeader("15", "Worksheets and Checklists", "Print these pages for intake, repair notes, QC, and handover", "ch15")]

    # Page 1 — intake
    out += [S("Intake and diagnosis worksheet", "intake", size=21)]
    out.append(P("Complete this page with the customer present. Write “not provided” instead of guessing. Never write passwords in the job notes.", "BodySmall"))
    out.append(S("Customer and device", size=12.5))
    out.append(form_grid([
        ["Customer", "", "Phone", ""],
        ["Email", "", "Date in / promised", ""],
        ["Device type", "Laptop  /  Desktop  /  All-in-one  /  Mac", "Make and model", ""],
        ["Serial / service tag", "", "OS and build", ""],
        ["Accessories received", "Charger  /  Battery  /  Bag  /  Cable  /  Other:", "Physical damage?", "None  /  Dent  /  Crack  /  Liquid  /  Swelling"],
    ]))
    out.append(S("Complaint and history", size=12.5))
    out.append(form_long([
        ["Customer's exact words", ""],
        ["When it started / what changed", ""],
        ["Error text, stop code, or beep pattern", ""],
        ["Frequency and trigger", "Always  /  Sometimes  /  Only under load  /  After update  /  After sleep  /  After moving"],
    ], pad_v=5.6))
    out.append(S("Data, access, and authorisation", size=12.5))
    out.append(side_by_side(
        checklist([
            "Data backed up by customer. Where: ____________________",
            "No backup exists. Customer accepts the risk. Initials: ______",
            "BitLocker / FileVault key saved or provided.",
            "Customer account password verified in person.",
            "Permission to erase / reinstall if needed. Initials: ______",
            "Warranty or insurance claim? Policy / claim no.: ________",
        ], cols=1, width=332, style="BodySmall", space_before=0, space_after=0),
        sidebar_box("Intake photos", [
            "Overall front, back, and both sides.",
            "Every existing scratch, dent, crack, or missing screw.",
            "Screen on with a white image to show dead pixels or lines.",
            "Serial label, charger label, and any liquid indicator.",
        ], "info", width=172, label="Before it moves"),
        left_w=340, gap=12, space_before=0, space_after=3,
    ))
    out.append(S("First 60-second triage", size=12.5))
    out.append(checklist([
        "No power / no lights / no fan — page " + pg(pages, "no_power"),
        "Fan or LED runs, no image, beeps or blinks — page " + pg(pages, "post_fix"),
        "Boots to logo, BSOD, or Recovery — page " + pg(pages, "boot_classify"),
        "Drive noise, missing files, slow disk — page " + pg(pages, "drive_signs"),
        "Windows Update error — page " + pg(pages, "wu_strategy"),
        "Slow, popups, Wi-Fi, audio, printer — page " + pg(pages, "front_matrix"),
    ], cols=2, style="BodySmall", space_after=3))
    out.append(form_grid([
        ["Working diagnosis", "", "Assigned page(s)", ""],
        ["Technician initials", "", "Target completion", ""],
    ], pad_v=5.6))
    out.append(spacer(3))
    out.append(P("Customer signature:  ______________________________________     Date:  ______________     Technician:  ______________________", "BodySmall"))

    # Page 2 — repair log and backup checklist
    out += [PageBreak(), S("Repair plan, backup, and parts log", "repair_log", size=21)]
    out.append(P("Keep this sheet with the device. Record the tests and results, not just the parts you replaced.", "BodySmall"))
    out.append(S("Backup and safety checklist", size=12.5))
    out.append(checklist([
        "Important data copied and opened on another device to verify.",
        "BitLocker / FileVault key saved and tested. Recovery key ID: ________________",
        "AC power unplugged; battery disconnected before internal work.",
        "ESD strap used or bare metal touched before handling parts.",
        "Photos taken of cables, screws, jumpers, and connector routing.",
        "No swollen battery, burnt smell, or liquid corrosion left unchecked.",
        "Restore point created before driver, registry, or update changes.",
    ], cols=2, style="BodySmall", space_after=3))
    out.append(S("Diagnostic findings", size=12.5))
    out.append(make_table([
        ["Test", "Result / measurement", "Date", "Initials"],
        ["POST / beep / blink", "", "", ""],
        ["RAM test (membrane / MemTest)", "", "", ""],
        ["SMART / drive test", "", "", ""],
        ["Temps idle / load", "", "", ""],
        ["Battery design / full capacity", "", "", ""],
        ["SFC / DISM / chkdsk", "", "", ""],
        ["Network / Wi-Fi test", "", "", ""],
        ["Other:", "", "", ""],
    ], [146, 230, 80, 68], font="TableSmall", pad_v=6.5, pad_h=4.5, line_color=MUTED))
    out.append(S("Parts and labour", size=12.5))
    out.append(make_table([
        ["Part / service", "Source or serial", "Cost", "Replaced?"],
        ["", "", "", "Yes / No / Ordered"],
        ["", "", "", "Yes / No / Ordered"],
        ["", "", "", "Yes / No / Ordered"],
        ["Labour hours:", "", "Total estimate:", ""],
    ], [150, 194, 90, 90], font="TableSmall", pad_v=6.5, pad_h=4.5, line_color=MUTED))
    out.append(spacer(4))
    out.append(side_by_side(
        sidebar_box("Customer approval for extra work", [
            "I approve the additional repair described above and the revised estimate.",
            "Customer signature: __________________________",
            "Date: ______________   Revised total: $__________",
        ], "warning", width=250, label="Authorisation"),
        sidebar_box("Follow-up / ordered parts", [
            "Part ordered from: ____________________________",
            "Order number: ________________________________",
            "Expected arrival: ________________    Notify customer?  Y / N",
            "Notes: _______________________________________",
        ], "info", width=250, label="Next step"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 3 — QC checklist
    out += [PageBreak(), S("Repair QC and handover checklist", "qc", size=21)]
    out.append(P("Do not call the job done until the device passes the checks that matter to this customer. Tick every line or write “N/A”.", "BodySmall"))
    out.append(S("Before you close the job", size=12.5))
    out.append(checklist([
        "All screws fitted and correctly sized; no rattles; clips engaged.",
        "Battery health checked; no swelling; charging works at both ends.",
        "Power-on, restart, sleep, and wake tested at least twice.",
        "Display: brightness, dead pixels, flicker, hinges, touch (if fitted).",
        "Keyboard: every key and backlight; touchpad and buttons.",
        "Wi-Fi and Ethernet: connect, speed test, and internet access.",
        "Audio: speakers, headphone jack, microphone, and camera privacy.",
        "USB ports, SD reader, HDMI/DisplayPort, and charging ports.",
        "Fan runs, temperatures normal, no grinding or thermal shutdown.",
        "All original data present and readable; backup copy made if agreed.",
        "Windows Update, Defender, and activation checked; no yellow triangles.",
        "Customer apps and printers working; startup apps left sensible.",
        "Malware scan clean; browser extensions and startup items reviewed.",
        "Case cleaned inside and out; screen and keyboard wiped with correct cleaner.",
        "Old parts labelled and returned, or disposed/recycled per agreement.",
        "Job notes complete: tests, parts, serials, time, and remaining issues.",
    ], cols=2, style="BodySmall", space_after=3))
    out.append(S("Stress and stability tests", size=12.5))
    out.append(make_table([
        ["Test", "Result", "Test", "Result"],
        ["MemTest86 (4 passes) / WMD", "Pass / Fail / N/A", "CrystalDiskInfo / SMART", "Good / Caution / Bad"],
        ["CPU/GPU temp idle", "______ °C", "CPU/GPU temp load", "______ °C"],
        ["Battery design / full", "______ / ______ mWh", "Sleep + wake test", "Pass / Fail"],
        ["Wi-Fi speed / ping", "______ / ______ ms", "Restart / shutdown", "Pass / Fail"],
    ], [126, 136, 126, 136], font="TableSmall", pad_v=5.5, pad_h=4.2, line_color=MUTED))
    out.append(S("Handover and sign-off", size=12.5))
    out.append(form_long([
        ["Work performed", ""],
        ["Parts replaced", ""],
        ["Known remaining issue / advice", ""],
        ["Data location (if migrated)", ""],
        ["Warranty / return terms", ""],
    ], pad_v=8.0))
    out.append(spacer(5))
    out.append(P("Customer: I have received the device, tested the items above with the technician, and understand the notes and any remaining issues.", "BodySmall"))
    out.append(spacer(8))
    out.append(P("Customer signature:  ____________________________________     Date:  ____________", "BodySmall"))
    out.append(spacer(5))
    out.append(P("Technician signature:  ____________________________________     Job no.:  __________", "BodySmall"))

    # Page 4 — bench notes
    out += [PageBreak(), S("Bench notes and follow-up", "notes", size=22)]
    out.append(P("Use this page for model-specific quirks, screw maps, BIOS settings, customer preferences, or a follow-up call reminder.", "BodySmall"))
    # Ruled area drawn with a table of blank rows.
    line_rows = [[Paragraph("&nbsp;", st("Body"))] for _ in range(24)]
    ruled = Table(line_rows, colWidths=[CONTENT_W], rowHeights=[22] * 24, hAlign="LEFT")
    ruled.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0)]))
    out.append(ruled)
    out.append(spacer(6))
    out.append(side_by_side(
        sidebar_box("Follow-up", [
            "Customer contacted:  Date ________  Method ________",
            "Issue resolved?  Yes / No      Call back on __________",
            "Notes: _______________________________________",
        ], "tip", width=250, label="After handover"),
        sidebar_box("Warranty reminder", [
            "Record the warranty length for labour and parts on the invoice.",
            "Physical damage, liquid, and customer-installed software are usually excluded.",
            "Tell the customer what to back up and when to call back.",
        ], "info", width=250, label="Set expectations"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))
    return out
