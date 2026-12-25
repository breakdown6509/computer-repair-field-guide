"""Front matter, Chapter 1 (Hardware Essentials), Chapter 2 (Power & POST)."""
from reportlab.platypus import PageBreak, Spacer

from guide_config import INDEX_KEYS, TOC_ITEMS
from guide_lib import (AMBER_BG, Anchor, ChapterHeader, GREEN_BG, LINE, LINE_SOFT, P, PURPLE_BG,
    Paragraph, RED_BG, SKY, SKY_2, SectionTitle, Table, TableStyle, TocMarker, callout,
    checklist, codebox, compare_box, kpi_row, make_table, side_by_side, sidebar_box, spacer, st,
    steps,
)


def pg(pages, key):
    return str(pages.get(key, "--"))


def big_title(text, anchor=None, sub=None):
    out = [SectionTitle(text, anchor=anchor, size=23.0, space_before=0, space_after=3.5)]
    if sub:
        out.append(P(sub, "BodySmall"))
        out.append(spacer(2))
    return out


def toc_page(pages):
    rows = []
    for anchor, title, kind in TOC_ITEMS:
        num = "•" if kind == "FM" else kind
        rows.append([
            Paragraph(num, st("TocNum")),
            Paragraph(title, st("TocTitle")),
            Paragraph(pg(pages, anchor), st("TocPage")),
        ])
    left = Table(rows, colWidths=[28, 276, 30], hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 5.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
    ]
    for r in range(len(rows)):
        cmds.append(("LINEBELOW", (0, r), (-1, r), 0.55, LINE))
        if r == 0:
            cmds.append(("BACKGROUND", (0, r), (-1, r), SKY_2))
    left.setStyle(TableStyle(cmds))

    side1 = sidebar_box("Fault class", [
        f"<b>Dead board / no POST</b> — page {pg(pages, 'post_fix')}",
        f"<b>Bug check / crash dump</b> — page {pg(pages, 'bsod_read')}",
        f"<b>UEFI / boot repair</b> — page {pg(pages, 'uefi_repair')}",
        f"<b>Update servicing failure</b> — page {pg(pages, 'wu_advanced')}",
        f"<b>Drive errors / NVMe</b> — page {pg(pages, 'drive_diag')}",
        f"<b>Encrypted volume</b> — page {pg(pages, 'encrypted_drives')}",
        f"<b>Board-level fault</b> — page {pg(pages, 'board_schematic')}",
        f"<b>Mac firmware / DFU</b> — page {pg(pages, 'mac_firmware')}",
    ], "info", width=170, label="Fast route")
    side2 = sidebar_box("Risk labels", [
        "<b>SAFE</b> — read-only or no state change.",
        "<b>CAUTION</b> — changes state; verify target first.",
        "<b>DANGER</b> — destructive or boot-critical.",
        "<b>Expert note</b> — mechanism or trap.",
    ], "tip", width=170, label="Legend")
    right = Table([[side1], [Spacer(1, 7)], [side2]], colWidths=[170], hAlign="LEFT")
    right.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))

    body = side_by_side(left, right, left_w=338, gap=16, space_before=4, space_after=6)
    return [TocMarker("front_read")] + big_title("Contents", sub="13 chapters. Click any row to jump. Page numbers match the footer.") + [
        body,
        callout("How the book is built", "Chapters 1–3 cover POST and board power, memory-controller faults, and storage diagnostics with data recovery. Chapters 4–7 cover error codes: bug checks and WinDbg, UEFI/boot repair, Windows servicing, and the Error Code Vault. Chapter 8 is command reference and scripting. Chapter 9 is board-level and Mac logic-board repair. Chapter 10 is Mac firmware, DFU and the recovery command line. Chapter 11 covers security forensics, packet capture and performance tracing. Chapters 12–13 are parts, tools, suppliers and OEM portals.", "info"),
    ]


def quick_find_page(pages):
    per_page = 39
    chunks = [INDEX_KEYS[i:i + per_page] for i in range(0, len(INDEX_KEYS), per_page)]
    out = []

    def half(keys):
        data = [["Topic", "Page"]] + [[label, pg(pages, key)] for label, key in keys]
        return make_table(
            data, [192, 28], header=True, font="IndexTerm", header_font="TableHeaderSmall",
            col_styles={1: "IndexPage"}, aligns={1: "RIGHT"}, zebra=False, pad_v=3.3, pad_h=3.5,
            line_color=LINE_SOFT,
        )

    for idx, keys in enumerate(chunks):
        if idx:
            out.append(PageBreak())
        mid = (len(keys) + 1) // 2
        outer = side_by_side(half(keys[:mid]), half(keys[mid:]), left_w=238, gap=16, space_before=4, space_after=6)
        anchor = "front_quickfind" if idx == 0 else f"front_quickfind_{idx + 1}"
        title = "Quick Find Index" if idx == 0 else "Quick Find Index (continued)"
        out += [Anchor(anchor)] + big_title(
            title, sub="Click any row to jump. Page numbers point to the section opener; some procedures run onto the next page."
        ) + [outer]
    return out


def read_first_page(pages):
    kpi = kpi_row([
        ("Step 01", "ASK", "Model, serial, symptom, when it started, and what changed."),
        ("Step 02", "PROTECT", "Back up data, remove power, and prevent ESD and burns."),
        ("Step 03", "DIAGNOSE", "Use cheap, safe tests before you replace parts."),
        ("Step 04", "VERIFY", "Stress-test, reboot, confirm data, and document."),
    ])
    good = compare_box(
        "Bench habits that save jobs",
        ["Back up before every repair that touches storage or Windows.",
         "Test the cheapest cause first: cable, setting, reseat, then part.",
         "Change one thing at a time and retest after each change.",
         "Ask for the BitLocker key before BIOS, boot, or disk work.",
         "Photograph cable routing and screw locations before removal."],
        "Moves that create second faults",
        ["Running <b>chkdsk /r</b> or <b>diskpart clean</b> on a failing or wrong disk.",
         "Replacing the motherboard before testing RAM, PSU, and CMOS.",
         "Using a metal tool on a lithium battery or a live board.",
         "Installing random “driver packs” or registry cleaners.",
         "Returning a PC without testing sleep, Wi-Fi, sound, and data."],
    )
    safety_rows = [
        ["AC mains and PSU", "Unplug before service. Do not open a power supply; its capacitors can hold a lethal charge."],
        ["Batteries", "A swollen, hot, or damaged battery is a fire risk. Stop, isolate, and recycle it."],
        ["Static (ESD)", "Wear a strap or touch bare metal before handling RAM, drives, and boards."],
        ["Heat and glass", "Let it cool. Do not pry a screen or battery with metal. Wear eye protection when blowing dust."],
        ["Liquids", "Power off, do not charge, and do not power on a spilled laptop to “test” it."],
        ["Data", "A backup is part of the repair. Get permission in writing before risky work."],
    ]
    safety_tbl = make_table(safety_rows, [78, 212], header=False, font="TableSmall", first_col_bold=True,
                            zebra=True, pad_v=3.0, pad_h=4.5)
    legend_rows = [
        ["NOTE", "Background, context, or a better way."],
        ["CAUTION", "Risk of data loss or damage. Read before acting."],
        ["STOP", "Safety risk or a destructive command. Do not continue."],
        ["TIP", "A bench shortcut that saves time."],
        ["DO / AVOID", "Two columns: the right way and the common mistake."],
    ]
    legend_tbl = make_table(legend_rows, [66, 128], header=False, font="TableSmall", first_col_bold=True,
                            zebra=False, row_bgs={0: SKY, 2: AMBER_BG, 3: RED_BG, 4: GREEN_BG, 5: PURPLE_BG},
                            pad_v=3.0, pad_h=4.5)
    return [TocMarker("front_read")] + big_title(
        "Read This First", sub="A bench guide for laptops and desktops. Start with the symptom. Run the safe checks first. Change one thing at a time."
    ) + [
        kpi,
        S("Who this guide is for"),
        P("Use this guide on Windows 10 and Windows 11 PCs, Intel and AMD desktops, and most upgradeable laptops. Mac procedures are on page " + pg(pages, "mac_repair") + ". Some steps also help with Linux PCs, but Linux is not covered step by step."),
        good,
        side_by_side(
            [S("Safety rules that are not optional"), safety_tbl],
            [S("Labels used on every page"), legend_tbl],
            left_w=296, gap=14, space_before=2, space_after=4,
        ),
        callout("Scope and limits", "This guide covers common symptoms and mainstream hardware. Firmware menus, screws, connectors, and error codes change by model and revision. Always confirm a procedure in the maker's service manual. Nothing here replaces safe electrical practice or a proper insurance or warranty process.", "info"),
        P("Personal bench copy. Procedures, menus, and error codes vary by model, BIOS version, and OS release. Confirm model-specific steps in the maker's service manual.", "Caption"),
    ]


def S(text, anchor=None, size=13.5):
    return SectionTitle(text, anchor=anchor, size=size, space_before=6, space_after=3)


def triage_page(pages):
    routes = kpi_row([
        ("Route 01", "NO POWER", f"No LED, no fan, no sound. Start at the wall and adapter. Page {pg(pages, 'no_power')}."),
        ("Route 02", "NO POST", f"Fan or LED runs, but no image, beeps, or blinks. Page {pg(pages, 'post_fix')}."),
        ("Route 03", "WINDOWS FAILS", f"Logo, blue screen, or recovery screen. Page {pg(pages, 'boot_classify')}."),
        ("Route 04", "WORKS, BUT...", f"Slow, hot, noisy, or a device fails. Use the matrix on page {pg(pages, 'front_matrix')}."),
    ], widths=[126, 126, 136, 136])
    q_rows = [
        ["1. Does any light, fan, or sound start?", "Power is reaching part of the system. The fault is likely POST, display, or boot — not the wall.", f"p. {pg(pages, 'post_fix')}"],
        ["2. Does the fan spin or the power LED stay on?", "The board has some power. Do not replace the PSU yet. Look for a blink, beep, or debug LED.", f"p. {pg(pages, 'post_codes')}"],
        ["3. Any beep, blink, or debug light?", "Firmware found a hardware fault before the screen was ready. Decode the pattern first.", f"p. {pg(pages, 'post_codes')}"],
        ["4. Does a monitor show an image?", "If an external display works, test the laptop panel, cable, or backlight. If not, test RAM and video.", f"p. {pg(pages, 'hw_display')}"],
        ["5. Does the logo appear, then fail?", "POST passed. The fault is likely boot files, a driver, an update, storage, or RAM. Use Windows Recovery.", f"p. {pg(pages, 'boot_classify')}"],
        ["6. Does Windows load but a task fails?", "Use the blue screen, update, device, or software chapter. Note the exact error before changing anything.", f"p. {pg(pages, 'front_matrix')}"],
    ]
    q_tbl = make_table(q_rows, [158, 300, 66], header=False, font="TableSmall", first_col_bold=True,
                       aligns={2: "CENTER"}, pad_v=3.7, pad_h=5.0, col_styles={2: "TableBoldSmall"})
    return [TocMarker("front_triage")] + big_title(
        "The 60-Second Triage", sub="Six questions put every fault into a lane. Answer them in order, even if the customer already has a theory."
    ) + [
        routes,
        S("Ask these six questions first"),
        q_tbl,
        side_by_side(
            sidebar_box("Stop and isolate", [
                "Burning smell, smoke, sparks, or crackling.",
                "A swollen battery, a hot battery, or a laptop case that bulges.",
                "Liquid inside the machine that has not been cleaned.",
                "A drive that clicks, grinds, or beeps. Power it off before it destroys more data.",
            ], "danger", width=250, label="Stop now"),
            sidebar_box("Data emergency", [
                "Stop using the drive. Every write can overwrite the files you want.",
                "Do not run <b>chkdsk /r</b>, defragment, or “repair” on a clicking drive.",
                "Clone with a tool that skips bad sectors, or send it to a cleanroom lab for critical data.",
            ], "warning", width=250, label="Before you scan"),
            left_w=250, gap=24, space_before=4, space_after=2,
        ),
        callout("The customer's diagnosis is a clue, not a conclusion", "“It needs a new battery” may be an adapter, port, or charge circuit. “It has a virus” may be a failing drive or a dying hard drive causing popups and freezes. “The screen is broken” may be a backlight or a loose display cable. Test the symptom, then confirm the cause.", "tip", small=True, space_before=3, space_after=4),
        P("If the symptom does not fit a lane, go to the Symptom-to-Action Matrix on page " + pg(pages, "front_matrix") + ".", "Caption"),
    ]


def matrix_hardware_page(pages):
    rows = [
        ["No lights, no fan, no sound", "Outlet, power cord, adapter, PSU, power button, board", "Test the outlet with a lamp. Try the correct adapter. Drain flea power. Test the PSU or a known-good battery.", f"{pg(pages,'no_power')}"],
        ["Fan or LED runs, no image", "RAM, video cable, GPU, monitor, panel, BIOS", "Try an external monitor. Reseat RAM. Clear CMOS. Remove the GPU and test integrated video.", f"{pg(pages,'post_fix')}"],
        ["Beeps or amber/white blinks", "RAM, video, CPU, BIOS, CMOS, board", "Count one full pattern. Look up the BIOS or model code. Reseat RAM, then clear CMOS.", f"{pg(pages,'post_codes')}"],
        ["Laptop dark, fan runs; faint image with a flashlight", "Backlight, panel, display cable, GPU", "Shine a flashlight at the screen. Connect an external display. Reseat the display cable.", f"{pg(pages,'hw_display')}"],
        ["Shuts down under load or while gaming", "Dust, fan, thermal paste, PSU, battery", "Clean the cooling path. Watch temperatures. Test with a known-good PSU or battery.", f"{pg(pages,'hw_heat')}"],
        ["Random freezes in Windows", "RAM, storage, heat, PSU, driver", "Test RAM. Check SMART status. Watch temperatures. Undo recent driver or hardware changes.", f"{pg(pages,'ram_test')}"],
        ["Drive clicks, grinds, or beeps", "Mechanical HDD failure", "Stop using the drive. Back up or clone now. Replace the drive; do not run a repair scan.", f"{pg(pages,'drive_signs')}"],
        ["Slow drive, 100% active time, missing files", "Failing HDD/SSD, cable, low space, malware", "Back up first. Read SMART data. Run a read-only scan. Check free space and startup load.", f"{pg(pages,'drive_diag')}"],
        ["“No bootable device” or missing boot files", "Loose drive, boot order, failed drive, corrupt boot files", "Check BIOS drive detection. Reseat the drive. Try another boot entry. Use Startup Repair.", f"{pg(pages,'boot_classify')}"],
        ["Battery does not charge or the PC dies unplugged", "Adapter, port, battery, charge circuit", "Use the original adapter. Run a battery report. Test a known-good battery. Inspect the port.", f"{pg(pages,'laptop_power')}"],
        ["Case bulges; touchpad will not click", "Swollen lithium battery", "Stop charging. Power off. Do not press or puncture. Isolate and recycle the battery.", f"{pg(pages,'laptop_power')}"],
        ["Time and date reset at every boot", "CMOS coin cell, BIOS setting", "Set the time, save, and power off for 10 minutes. Replace the CR2032 or CMOS cell.", f"{pg(pages,'hw_board')}"],
        ["Loud fan, hot case, throttling", "Dust, failing fan, dry paste, blocked vents", "Clean vents and fan. Confirm the fan spins. Re-paste if temps stay high. Check power mode.", f"{pg(pages,'hw_heat')}"],
        ["Image tears, flickers, or shows colored blocks", "GPU, cable, panel, heat, driver", "Test another cable and display. Check temperatures. Reinstall the GPU driver cleanly.", f"{pg(pages,'hw_display')}"],
        ["USB device not recognized", "Port, cable, power, driver, device", "Try a rear port and another cable. Test the device on another PC. Check Device Manager.", f"{pg(pages,'audio_printer')}"],
        ["Wi-Fi or Bluetooth missing", "Hardware switch, driver, card, antenna", "Check Airplane mode and the keyboard switch. Check Device Manager. Reseat the card.", f"{pg(pages,'network')}"],
    ]
    data = [["Symptom", "Likely causes (check in this order)", "First actions", "Page"]] + rows
    t = make_table(data, [122, 136, 220, 34], header=True, font="TableSmall", aligns={3: "CENTER"},
                   col_styles={0: "TableBoldSmall", 3: "TableBoldSmall"}, pad_v=3.1, pad_h=4.2)
    return [TocMarker("front_matrix")] + big_title(
        "Symptom-to-Action Matrix", sub="Hardware and power symptoms. Use the first action as a test, not a guess. Page numbers point to the full procedure."
    ) + [
        t,
        callout("First, rule out the simple cause", "Test the wall outlet, cable, adapter, RAM seating, and BIOS setting before you replace a board, panel, or drive. Most “dead” machines are a power or connection fault.", "tip"),
    ]


def matrix_software_page(pages):
    rows = [
        ["Blue screen with a STOP code", "Driver, RAM, disk, update, heat", "Write down the stop code and what failed. Undo the latest change. Test RAM.", f"{pg(pages,'bsod_read')}"],
        ["Blue screen loop; cannot reach the desktop", "Failing update/driver, boot files, RAM, disk", "Enter Windows Recovery. Try Startup Repair, then uninstall the latest quality update.", f"{pg(pages,'bsod_fix')}"],
        ["Windows logo, spinning dots, then restart", "Boot files, storage, driver, update", "Enter WinRE. Run Startup Repair and check the boot log. Test the drive.", f"{pg(pages,'winre')}"],
        ["“BOOTMGR is missing” or 0xc000000e", "Boot entry, boot order, disk cable, partition", "Check BIOS boot order and disk detection. Rebuild BCD from WinRE. Test the drive.", f"{pg(pages,'boot_errors')}"],
        ["Automatic Repair loop or “Reset this PC” fails", "System files, disk space, recovery image", "Back up from WinRE. Try System Restore. If reset fails, use a Windows USB to repair or clean install.", f"{pg(pages,'reset_reinstall')}"],
        ["Windows Update fails with an error code", "Update cache, component store, network, space", "Sync time, free 20 GB, run the troubleshooter. Use the code table, then reset the cache.", f"{pg(pages,'wu_strategy')}"],
        ["Update installs to 99–100% then rolls back", "Driver, third-party AV, disk space, partition", "Update or roll back drivers. Remove third-party AV. Check the setup logs.", f"{pg(pages,'wu_feature')}"],
        ["Desktop icons, taskbar, or Start menu missing", "Explorer crash, update, malware, profile", "Restart Explorer. Check for updates. Scan for malware. Test a new user profile.", f"{pg(pages,'audio_printer')}"],
        ["Connected to Wi-Fi, but no internet", "DNS, IP, router, proxy, driver", "Run ipconfig, ping the gateway, flush DNS, forget and rejoin the network.", f"{pg(pages,'network')}"],
        ["No Wi-Fi adapter listed", "Driver, switch, card, Windows service", "Check Airplane mode and Device Manager. Reinstall the official wireless driver.", f"{pg(pages,'network')}"],
        ["No sound", "Wrong output, mute, driver, service", "Pick the right output. Check volume and mute. Restart Windows Audio. Reinstall audio driver.", f"{pg(pages,'audio_printer')}"],
        ["Printer offline or jobs stuck", "Power, queue, spooler, driver, network", "Clear the queue. Restart Print Spooler. Reconnect and reinstall the official driver.", f"{pg(pages,'audio_printer')}"],
        ["Popups, browser hijack, unknown toolbar", "Adware, extension, malware, notification spam", "Disconnect the network. Remove extensions. Scan offline. Reset browser settings.", f"{pg(pages,'malware')}"],
        ["PC is slow but healthy", "Startup apps, low RAM, HDD, heat, low disk", "Check Task Manager and SMART. Disable startup apps. Add RAM or an SSD if needed.", f"{pg(pages,'slow_pc')}"],
        ["App crashes or a game will not start", "Driver, runtime, corrupt files, heat, RAM", "Update GPU driver. Repair the app. Run SFC. Check temps and test RAM.", f"{pg(pages,'drivers_install')}"],
    ]
    data = [["Symptom", "Likely causes (check in this order)", "First actions", "Page"]] + rows
    t = make_table(data, [126, 132, 220, 34], header=True, font="TableSmall", aligns={3: "CENTER"},
                   col_styles={0: "TableBoldSmall", 3: "TableBoldSmall"}, pad_v=3.3, pad_h=4.2)
    return big_title(
        "Symptom-to-Action Matrix", sub="Windows, software, and network symptoms. Confirm the error text before you choose a fix."
    ) + [
        t,
        compare_box(
            "Good first moves",
            ["Write down the exact error and when it happens.", "Undo the last change: update, driver, app, or part.",
             "Restart once, then use the matching table.", "Back up data before any deep repair."],
            "Moves that hide the fault",
            ["Reinstalling Windows before copying files off.", "Running every “fix” at once, then wondering which one worked.",
             "Downloading drivers from an ad-heavy mirror.", "Ignoring a failing drive because Windows still boots."],
            space_before=3, space_after=2,
        ),
    ]


# ---------------------------------------------------------------------------
# Chapter 1 — Hardware Essentials
# ---------------------------------------------------------------------------
def chapter_hardware(pages):
    out = [PageBreak(), ChapterHeader("01", "Hardware Essentials", "What each part does, how the PC boots, and how to open it safely", "ch01")]
    out += [
        P("You do not need to know electronics to repair most computers. You need to know what each part does, which part the symptoms point to, and the order to test them.", "Lead"),
        S("Desktop and laptop: what each part does", "hw_anatomy"),
    ]
    parts = [
        ["Motherboard", "Connects every part; routes power and data; holds firmware (BIOS/UEFI).", "No POST, dead USB/audio, swollen capacitors, burn marks."],
        ["Processor (CPU)", "Runs instructions. Many CPUs also include graphics.", "Beeps, crashes under load, bent socket pins."],
        ["Memory (RAM)", "Fast temporary workspace. Loses content when power is off.", "Blue screens, random corruption, no-POST beeps."],
        ["Storage", "Keeps Windows and files: hard drive (HDD), SATA SSD, or NVMe SSD.", "Clicking, extreme slowness, missing boot device, SMART warnings."],
        ["Graphics (GPU)", "Renders the image. Integrated in the CPU or a separate card.", "Artifacts, no display, video-driver blue screens."],
        ["Power supply / adapter", "Turns mains or adapter power into DC rails for the board.", "No power, resets under load, shutdowns during gaming."],
        ["Battery", "Powers a laptop when unplugged; charged by the adapter.", "Swelling, not charging, sudden shutdown, dead at 30%."],
        ["Display and cable", "Panel, backlight, and the eDP/LVDS cable that carries the image.", "Dark screen, flicker, lines, faint image with a flashlight."],
        ["Cooling", "Heat sink, heat pipes, fan, vents, and thermal paste.", "Thermal shutdowns, loud fan, throttling, hot case."],
        ["Wireless, CMOS, buttons", "Wi-Fi/Bluetooth card, coin-cell battery, power button, embedded controller.", "Missing Wi-Fi, clock resets, no response to the power button."],
    ]
    out.append(make_table([["Part", "What it does", "Typical fault clues"]] + parts, [92, 206, 226],
                          first_col_bold=True, pad_v=3.2, pad_h=5))
    out.append(S("The boot path in plain English", "hw_boot"))
    out.append(P("Follow the chain from power to login. The first stage that fails tells you what to test.", "BodySmall"))
    boot_steps = [
        "<b>Power good.</b> The PSU or adapter supplies stable 3.3 V, 5 V, and 12 V rails. The embedded controller checks the power button and charger.",
        "<b>CPU starts.</b> Reset is released. The CPU fetches firmware from the SPI flash chip on the board.",
        "<b>POST.</b> Firmware tests CPU, RAM, and video. Beeps, blink patterns, or Q-LEDs report a failure before the screen works.",
        "<b>Boot device.</b> Firmware reads the boot order and finds a drive or network boot entry in UEFI or legacy mode.",
        "<b>Bootloader.</b> Windows Boot Manager loads <font name='Mono' size='8'>winload.efi</font> and early drivers. Missing files give boot errors.",
        "<b>Kernel.</b> Windows starts drivers and services. Bad drivers, RAM, or disk faults cause blue screens here.",
        "<b>Session.</b> Logon, shell, and startup apps load. Faults here look like freezes, black desktop, or app crashes.",
        "<b>Record.</b> The last stage that worked is your boundary. Test the next stage, not the whole machine.",
    ]
    out.append(steps(boot_steps, two_col=True, font_size="small", space_after=3))
    out.append(callout("The black-screen trap", "A black screen is not always a bad screen. Test power, RAM, video output, and the display cable before replacing the panel or GPU. Use the triage on page " + pg(pages, "front_triage") + ".", "warning"))

    # Page B — safety and tools
    out += [PageBreak(), S("Open it safely: before, during, and after", "hw_safety", size=19)]
    out.append(P("Most repair damage is avoidable. It comes from static, a live circuit, a lost screw, or a battery bent during removal. Slow down for the first five minutes.", "Lead"))
    out.append(checklist([
        "Get written permission and back up important data first.",
        "Ask what changed: update, spill, drop, new part, or power cut.",
        "Shut down fully. Unplug AC and remove an external battery if the maker allows it.",
        "Hold the power button for 15–20 seconds to drain residual power.",
        "Wear an ESD strap, or touch bare unpainted metal before handling parts.",
        "Use a hard, clean, non-carpeted surface. No socks on carpet.",
        "Photograph cable routing and screw locations before removal.",
        "Keep liquids away. Never clean dust with your mouth or a wet cloth.",
        "Hold RAM by its ends, drives by the sides, and cards by the cooler or bracket.",
        "Stop for swelling, burning smell, smoke, cracks, or a popped capacitor.",
        "Use the maker's service manual for hidden screws, clips, and battery screws.",
        "Before closing, check that every connector is seated and no screw is left inside.",
    ], cols=2, style="BodySmall"))
    out.append(compare_box(
        "ESD-safe and burn-safe",
        ["Strap clipped to bare metal or a grounded mat.", "Disconnect power and drain the power button first.",
         "Lift latches straight up; do not rock a card violently.", "Keep screws mapped by length and location."],
        "Risky bench moves",
        ["Handling RAM or a drive after walking on carpet.", "Prying near a live board or a lithium battery with metal.",
         "Using the wrong AC adapter “just to test it”.", "Forcing a connector that does not fit."],
        space_before=2, space_after=4,
    ))
    out.append(S("Tools that earn their space", "hw_tools"))
    tools = [
        ["Tool", "Best use", "Tool", "Best use"],
        ["Precision Phillips #0/#1", "Laptop screws; use the right size", "Plastic pry tool / suction cup", "Clips, screens, and sealed batteries"],
        ["Anti-static wrist strap", "Stops ESD damage", "90%+ isopropyl alcohol", "Cleaning electrical contacts"],
        ["Soft brush + air blower", "Dust, fans, and vents", "Digital multimeter", "PSU rails, fuses, continuity"],
        ["Thermal paste + wipes", "CPU/GPU heat-sink jobs", "USB drive + rescue media", "Booting and repairing Windows"],
        ["External backup drive", "Copy data before repair", "Magnetic screw mat / tape", "Mapping and holding screws"],
        ["Flashlight + magnifier", "Liquid damage and fine pins", "Small parts boxes", "Keeping jobs organised"],
    ]
    out.append(make_table(tools, [108, 152, 116, 148], font="TableSmall", pad_v=2.9, pad_h=4.2))
    out.append(callout("Lithium batteries and power supplies", "Do not open a power supply; its capacitors can hold a lethal charge after unplugging. If a battery is swelling, hot, hissing, or smoking, stop. Disconnect AC if it is safe. Move the device away from anything that can burn. Do not charge, press, or puncture it. Call 911 for fire or smoke, and recycle the battery at a hazardous-waste site.", "danger"))
    return out


# ---------------------------------------------------------------------------
# Chapter 2 — Power & POST
# ---------------------------------------------------------------------------
def chapter_power(pages):
    out = [PageBreak(), ChapterHeader("02", "Power, POST and Charging", "No power, beep and blink codes, no-POST tests, laptop charging, and PSU tests", "ch02")]
    out += [
        P("Power faults are tests, not guesses. Prove the outlet, adapter, battery, and button before you condemn a board. Once the fan spins or the LED lights, you are in POST territory.", "Lead"),
        S("No power: find the fault in 8 steps", "no_power"),
    ]
    out.append(steps([
        "<b>Confirm the symptom.</b> No LEDs, no fan, no sound. Test the outlet with a lamp or another device. On a desktop, check the rear PSU switch and the 115/230 V voltage selector if one exists.",
        "<b>Use the correct adapter or power cord.</b> Laptops need the rated wattage (common: 45 W, 65 W, 90 W, 135 W, 230 W) and the right barrel size or USB-C PD profile. Check the brick LED and look for a broken cord. Desktops: test another IEC cord.",
        "<b>Drain residual power.</b> Unplug AC. Hold the power button for 20–30 seconds. Reconnect and try again. This clears a latched embedded controller on many laptops.",
        "<b>Remove everything external.</b> Docks, USB drives, SD cards, monitors, and printers. If the power button is dead, check that it is not blocked or broken. Use only documented pinhole reset steps for that model.",
        "<b>Test the desktop PSU.</b> Confirm the rear switch and input voltage. If you use the paperclip test, remove the PSU from every component first. A spinning fan does not prove the rails are in spec: measure +12 V, +5 V, +3.3 V, and 5 V standby, or swap a known-good PSU of equal or higher quality.",
        "<b>Trace laptop power.</b> Inspect the DC jack or USB-C port for damage. Try a known-good adapter and, if removable, a known-good battery. A charging LED that is off with a known-good adapter points to the port, cable, battery, or charge circuit.",
        "<b>Go minimal.</b> Board + CPU + cooler + one RAM stick + PSU (and no GPU if the CPU has integrated graphics). Reseat RAM, clear CMOS, and try to start with the power-button pins. If it starts, add one part at a time.",
        "<b>Stop at board level.</b> No response with a known-good adapter or battery usually means the DC-in jack, fuse, charger IC, embedded controller, or board. Check the power button and CMOS first; then refer board-level repair to a qualified tech.",
    ], space_before=0, space_after=2))
    out.append(callout("Paperclip test: read before you try", "Only for a standard ATX PSU that is already removed from the computer. Connect the green PS_ON wire to any black ground wire. Do not short other pins. Never do this on a laptop brick, a proprietary PSU, or an installed PSU. Sparking, smoke, or a burning smell means stop and replace the PSU. A fan spin is not a pass; only voltage measurements under proper testing prove a PSU.", "warning"))
    out.append(callout("If the fan runs but the screen stays dark", "You have power but not a completed POST. Go to the beep and blink tables, then the no-POST playbook. Do not buy a power supply until you test RAM and video.", "info"))

    # Page 2 — Beep codes
    out += [PageBreak(), S("Beep and blink codes: legacy BIOS", "post_codes", size=19)]
    out.append(P("A beep pattern is firmware telling you where POST stopped. Count long and short beeps, pauses, and repeats. Record one full cycle before you look it up.", "Lead"))
    out.append(callout("Codes are not universal", "The same pattern can mean different faults on different BIOS versions. Use these tables for older AMI, Award, and Phoenix systems. For any branded PC or laptop, confirm the pattern in that model's service manual. Many modern UEFI systems do not beep at all.", "warning", space_before=0, space_after=5))
    ami = [
        ["AMI pattern", "Meaning"],
        ["1 short", "Memory refresh timer error • reseat/test RAM"],
        ["2 short", "Memory parity error"],
        ["3 short", "Base 64 KB memory failure"],
        ["4 short", "System timer failure • board"],
        ["5 short", "Processor error"],
        ["6 short", "Keyboard controller / Gate A20 error"],
        ["7 short", "Processor exception error"],
        ["8 short", "Display memory read/write failure • GPU/RAM"],
        ["9 short", "ROM BIOS checksum error"],
        ["10 short", "CMOS shutdown register read/write error"],
        ["11 short", "Cache memory error • CPU/board"],
        ["Continuous", "Memory or video fault (board-specific)"],
    ]
    award = [
        ["Award pattern", "Meaning"],
        ["1 short", "POST passed (normal)"],
        ["1 long, 2 short", "Video adapter or monitor fault"],
        ["1 long, 3 short", "Memory or keyboard (varies by board)"],
        ["Repeating short", "Power fault"],
        ["High-low siren", "CPU damaged, hot, or not seated"],
    ]
    phoenix = [
        ["Phoenix pattern", "Meaning (legacy)"],
        ["1-1-2", "CPU test failure"],
        ["1-1-3", "CMOS read/write error"],
        ["1-1-4", "BIOS ROM checksum error"],
        ["1-2-1", "Programmable timer failure"],
        ["1-2-2", "DMA controller failure"],
        ["1-3-1", "RAM refresh failure"],
        ["1-3-3", "First 64 KB RAM failure"],
    ]
    left_tbl = make_table(ami, [62, 178], font="TableSmall", pad_v=2.8, pad_h=4.2, first_col_bold=True)
    award_tbl = make_table(award, [76, 164], font="TableSmall", pad_v=2.8, pad_h=4.2, first_col_bold=True)
    phoenix_tbl = make_table(phoenix, [66, 174], font="TableSmall", pad_v=2.7, pad_h=4.2, first_col_bold=True)
    right_col = [award_tbl, Spacer(1, 8), phoenix_tbl]
    out.append(side_by_side(left_tbl, right_col, left_w=250, gap=24, space_before=0, space_after=5))
    out.append(callout("A single beep is usually good news", "On Award and most modern systems, one short beep at power-on means POST passed. On some legacy AMI boards, one short beep can mean a memory refresh error. If the PC boots normally, ignore it. If the screen stays blank, test RAM. Three or more beeps, or a repeated pattern, is a fault code.", "tip", space_before=0, space_after=3))
    out.append(S("If you hear a fault pattern", size=13.5))
    out.append(steps([
        "<b>Write down one full cycle.</b> Note long versus short beeps, the pauses, and how many times the cycle repeats. Film it with a phone if the timing is hard to hear.",
        "<b>Match the BIOS, not just the symptom.</b> AMI, Award, Phoenix, Dell, HP, and Lenovo use different patterns. Use the model's manual for a branded PC.",
        "<b>Try the two low-risk fixes.</b> Strip external devices, reseat each RAM stick, and clear CMOS. Retest after each change so you know what helped.",
        "<b>Escalate by pattern.</b> A RAM pattern that survives known-good RAM and CMOS points to the slot, CPU memory controller, or board. A video pattern with no image on two displays points to the GPU, cable, or board.",
    ], two_col=True, font_size="small", space_before=0, space_after=2))

    # Page 3 — vendor codes
    out += [PageBreak(), S("Beep and blink codes: major brands", "post_codes_vendor", size=19)]
    out.append(P("Dell, HP, and Lenovo use their own schemes on many models. Modern machines often use a power LED that blinks amber and white, or a two-part red/white blink code.", "Lead"))
    dell = [
        ["Dell amber, white", "Meaning"],
        ["2-1", "CPU failure"],
        ["2-2", "BIOS / ROM or system board failure"],
        ["2-3", "No memory (RAM) detected"],
        ["2-4", "Memory / RAM failure"],
        ["2-5", "Invalid memory installed"],
        ["2-6", "Chipset / system board error"],
        ["2-7", "LCD failure (model-dependent)"],
        ["3-1", "CMOS battery failure"],
        ["3-2", "PCI or video card/chip failure"],
        ["3-3", "BIOS recovery image not found"],
        ["3-4", "BIOS recovery image invalid"],
        ["3-5", "Power rail failure"],
        ["3-6", "BIOS flash corruption"],
        ["3-7", "Intel Management Engine error"],
        ["4-2", "CPU power cable connection issue"],
    ]
    hp = [
        ["HP red, white", "Meaning"],
        ["2.2", "BIOS corrupted; no recovery image"],
        ["3.2", "Memory initialization timeout"],
        ["3.3", "Graphics initialization timeout"],
        ["3.4", "System board power failure"],
        ["3.5", "Processor not detected"],
        ["3.6", "CPU lacks a required feature"],
        ["4.2", "Processor over-temperature"],
        ["4.3", "Ambient over-temperature"],
    ]
    lenovo = [
        ["Lenovo pattern", "Meaning (model-dependent)"],
        ["1 long, 2 short", "ThinkPad video or system board fault"],
        ["1-3-3-1", "ThinkPad memory or system board fault"],
        ["3-1-1-3", "ThinkPad PCI resource problem"],
        ["5 short", "ThinkPad system board fault"],
        ["3 short + 1 long", "ThinkCentre: memory not detected"],
        ["2 long + 3 short", "ThinkCentre: graphics not detected"],
    ]
    dell_tbl = make_table(dell, [72, 168], font="TableSmall", pad_v=2.35, pad_h=4.2, first_col_bold=True)
    hp_tbl = make_table(hp, [58, 182], font="TableSmall", pad_v=2.35, pad_h=4.2, first_col_bold=True)
    lenovo_tbl = make_table(lenovo, [82, 158], font="TableSmall", pad_v=2.35, pad_h=4.2, first_col_bold=True)
    out.append(side_by_side(dell_tbl, [hp_tbl, Spacer(1, 7), lenovo_tbl], left_w=250, gap=24, space_before=0, space_after=4))
    out.append(callout("How to count a blink code", "Dell and many laptops: count amber blinks, wait for the pause, then count white blinks. HP business desktops: long red blinks are the major code; short white blinks are the minor code. A pattern such as “2.3” means 2 long red, then 3 short white. Repeat the full cycle twice before you trust the count.", "info", small=True, space_before=0, space_after=4))
    out.append(side_by_side(
        sidebar_box("Modern board debug lights", [
            "<b>CPU</b> (red): CPU, socket, or power to CPU.",
            "<b>DRAM</b> (yellow/orange): RAM missing, loose, or failed.",
            "<b>VGA</b> (white/red): GPU, cable, or monitor.",
            "<b>BOOT</b> (green/yellow): no bootable device found.",
        ], "purple", width=250, label="Q-LED / EZ Debug"),
        sidebar_box("No beep does not mean no fault", [
            "Most modern laptops and many desktops are silent at POST.",
            "Use the power LED, charging LED, Caps Lock blink, debug LEDs, or a POST code display.",
            "Numeric POST displays (for example 00, 15, 32, 55) are board-specific. Look up the code in the motherboard manual.",
        ], "info", width=250, label="Silent POST"),
        left_w=250, gap=24, space_before=0, space_after=4,
    ))
    out.append(side_by_side(
        sidebar_box("Use a POST card on a desktop", [
            "A POST card fits a PCIe or PCI slot, or the board's LPC header. It shows a two-digit hex code when POST stops.",
            "Power the board with the minimum build. Read the code at the hang; a fast changing display is normal before the stop.",
            "Look up the code in the exact motherboard manual. Codes differ by BIOS vendor and board model.",
            "A steady 00 or FF often means the CPU has not started. Recheck CPU power and seating first.",
        ], "purple", width=250, label="POST card"),
        sidebar_box("When the pattern is not listed", [
            "Open the service manual for the exact model. A beep table for another model can send you to the wrong part.",
            "Count one full cycle, including pauses, then repeat it. A pattern that repeats is a fault code, not a random noise.",
            "Search the vendor knowledge base for the model plus the pattern. BIOS updates can change what a code means.",
            "No speaker or buzzer? Follow the LED, debug lights, or the no-POST steps on page " + pg(pages, "post_fix") + ".",
        ], "info", width=250, label="Pattern not listed"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 4 — no-POST playbook
    out += [PageBreak(), S("No POST: the step-by-step playbook", "post_fix", size=19)]
    out.append(P("No POST means the PC receives power but fails its power-on self-test. The screen stays blank, even though fans or LEDs may run. Work from the cheapest test to the most invasive.", "Lead"))
    out.append(steps([
        "<b>Capture the pattern and strip the PC.</b> Write down the beep, blink, or debug code, LED color, and what changed. Unplug USB devices, docks, printers, SD cards, and extra monitors. A faulty USB device can stop POST.",
        "<b>Clear CMOS.</b> Unplug AC. Remove the coin cell for five minutes, or short the clear-CMOS header as the manual shows. Refit and boot. This wipes BIOS settings, clock, and RAID/AHCI mode. Get the BitLocker key first if the drive is encrypted.",
        "<b>Test minimum RAM.</b> Use one stick in the slot the manual names for single-stick boot. Try each stick alone, then a known-good stick. Clean the contacts with isopropyl and reseat firmly. No erasers, no pencil graphite.",
        "<b>Check the video path.</b> With a graphics card installed, connect the monitor to the card, not the motherboard. Try another cable or display. Remove the GPU and test integrated video if the CPU supports it. Reseat the GPU and its PCIe power cables.",
        "<b>Bench the minimum build.</b> Put the board outside the case on a non-conductive box: CPU + cooler, one RAM stick, PSU, and power button. Add the GPU, then one drive, then USB devices, testing after each step.",
        "<b>Check CPU and cooler.</b> The CPU must sit flat; the cooler must be tight; the fan must be on CPU_FAN and a pump must have power. Bent pins, a cracked die, or burn marks mean stop and repair or replace.",
        "<b>Try a known-good PSU.</b> A paperclip fan spin does not prove the 12 V, 5 V, and 3.3 V rails are in range. Measure with a multimeter or swap in a known-good PSU of equal or greater quality.",
        "<b>Recover the BIOS only if the board supports it.</b> Use the maker's method (ASUS CrashFree, Gigabyte Q-Flash Plus, MSI Flash BIOS Button, Dell/HP/Lenovo recovery). Exact model file, FAT32 USB, stable AC power. Never interrupt a flash.",
        "<b>Decide: board, CPU, or socket.</b> Still dead after a known-good PSU, RAM, video, CMOS clear, and BIOS recovery? Check for burns, cracked socket, or swollen capacitors. Refer board-level work before replacing parts at random.",
    ], space_before=0, space_after=3))
    out.append(callout("Laptop no-POST shortcut", "Run the built-in diagnostics before you open the machine: Dell ePSA (F12 at boot), HP PC Hardware Diagnostics (F2), Lenovo Diagnostics (F10), or the maker's recovery key. They test RAM, storage, battery, and fans without Windows. If the screen is dead but an external monitor works, jump to the display playbook on page " + pg(pages, "hw_display") + ".", "tip", small=True, space_before=0, space_after=4))
    out.append(side_by_side(
        sidebar_box("The minimum bench build", [
            "Motherboard on a non-conductive box, outside the case.",
            "CPU + cooler fitted, fan on CPU_FAN, pump powered.",
            "One RAM stick in the primary slot.",
            "PSU with 24-pin and 8-pin CPU power; monitor on integrated video or the only GPU.",
            "Power button pins bridged briefly with a screwdriver tip. No drives, no USB, no extra cards.",
        ], "tip", width=250, label="Strip it down"),
        sidebar_box("If it still does not POST", [
            "Known-good PSU, one known-good RAM stick, CPU seated, CMOS cleared, BIOS recovery attempted.",
            "No beep and no debug LED can still be a silent board; check the CPU, DRAM, VGA, and BOOT LEDs.",
            "Inspect for burnt VRM parts, swollen capacitors, a cracked socket, or bent pins.",
            "At this point, test CPU/board with known-good parts or refer to a board-level technician. Do not keep buying parts.",
        ], "warning", width=250, label="Stop and decide"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 5 — laptop charging
    out += [PageBreak(), S("Laptop charging and battery faults", "laptop_power", size=19)]
    out.append(P("Charging faults sit between three parts: the adapter, the battery, and the board. Test them in that order. A swollen battery is a safety emergency, not a repair step.", "Lead"))
    charge_rows = [
        ["Symptom", "Likely causes", "First test"],
        ["No charge LED, no power", "Outlet, cord, brick, DC jack, USB-C port, fuse", "Test outlet with a lamp; try a known-good adapter of the same rating."],
        ["Plugged in, not charging", "Battery charge limit, adapter wattage, age, charge IC", "Check maker's battery-care setting in BIOS or vendor app. Run a battery report."],
        ["Stuck at 0–5% or drops suddenly", "Failed cell, weak battery, adapter", "Battery report; test a known-good battery."],
        ["Shuts down when unplugged", "Battery worn below load, power rail", "Battery report; check for swelling and heat."],
        ["Drains while powered off", "Wake devices, failing battery, short on board", "Remove peripherals; check wake settings; test battery."],
        ["Gets hot while charging", "Wrong charger, old battery, blocked vents", "Use the maker's adapter; clean vents; stop if the battery is hot or swollen."],
        ["Case bulges or touchpad lifts", "Swollen lithium battery", "Stop. Power off, do not charge, and replace the battery safely."],
    ]
    out.append(make_table(charge_rows, [122, 182, 220], font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(S("Diagnose in 8 steps", size=13.5, anchor="laptop_power_steps"))
    charge_steps = [
        "<b>Use the maker's adapter</b> or a USB-C PD charger rated for the laptop. Check the brick LED and cable.",
        "<b>Test the outlet</b> and a known-good adapter of the same voltage and current.",
        "<b>Inspect the port</b> for bends, debris, heat marks, or a loose cable. Do not wiggle a damaged jack.",
        "<b>Reseat an external battery.</b> On a sealed laptop, do not pry out the battery unless you have the guide and tools.",
        "<b>Run the battery report.</b> Compare Design Capacity with Full Charge Capacity. Under about 50% with early shutdowns means replace.",
        "<b>Check BIOS/UEFI</b> for battery health, charge limit, and adapter recognition. Update BIOS only on AC power.",
        "<b>Still no charge with known-good parts?</b> Test the DC-in board, fuse, charger IC, and battery connector. Refer board-level work.",
        "<b>Stop for swelling, hissing, heat, or a burning smell.</b> Isolate the laptop and recycle the battery.",
    ]
    out.append(steps(charge_steps, two_col=True, font_size="small", space_after=3))
    out.append(codebox(['powercfg /batteryreport /output "C:\\battery-report.html"'], "Battery report • Command Prompt (admin) • then open the HTML file"))
    out.append(callout("Battery care without the myths", "Lithium-ion batteries age fastest when they are hot or held at 100% all day. Use the maker's charge-limit feature (often 60–80%) when the laptop lives on a desk. Modern batteries do not need a full discharge to “calibrate”. Charge to 100% occasionally only if the maker asks for it.", "tip", small=True, space_before=0, space_after=2))
    return out
