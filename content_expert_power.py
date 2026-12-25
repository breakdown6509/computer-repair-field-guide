"""Chapter 01 - Power, POST & Board Power (expert edition)."""
from guide_lib import (ChapterHeader, P, PageBreak, Spacer, callout, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S, pg


def expert_power_chapter(pages):
    out = [PageBreak(), ChapterHeader(
        "01", "Power, POST & Board Power",
        "No-POST enable chain, POST code decoding, ATX rails, charging path and board power sequencing",
        "ch01"
    )]

    # Page 1 - no-POST bench sequence
    out.append(S("No-POST bench sequence: enable chain and isolation", "post_fix", size=18.5))
    out.append(P("Separate a dead board from a POST failure before probing. A board that never releases reset has a different fault path from one that trains memory or stops at the GPU. Measure the enable chain in order and write down the first missing rail or signal.", "Lead"))
    rows = [
        ["No standby LED, no 3V3/5V ALW", "Adapter/USB-C PD contract; DC jack or input fuse; ALW regulator; short on 3V3_ALW or 5V_ALW; EC.", "Measure adapter at jack and after fuse. Current-limited supply: high draw before power button = short. No short and no ALW = regulator, EC, or open input path."],
        ["Standby present, button does nothing", "PWR_BTN not reaching EC; EC in reset (RSMRST low); EC/BIOS corrupt; button flex.", "Scope or meter PWR_BTN: should move from pull-up to ground for 50-300 ms. Check RSMRST/PWRGD, EC reset, button flex, SPI activity at boot."],
        ["No S0 rails after PWR_BTN", "SLP_S3/S4/S5 not released; PMIC/VR_ON missing; short on a switched rail; charger IC or EC.", "Check SLP signals at EC/PMIC, then VR_ON and each rail enable. Current-limit and look for heat. No VR_ON = EC/PMIC/BIOS; VR_ON but no rail = regulator or short."],
        ["S0 rails present, no POST", "CPU reset not released; missing VCCIN/VCCCORE/VCCSA/VDDQ; SPI/BIOS; DIMM training; CPU/board.", "Verify CPU power rails and reset. Use POST card/debug LED. Check SPI chip-select activity. Try known-good RAM and BIOS recovery; inspect socket pins."],
        ["Fan runs or debug LED on, no image", "RAM training/slot; GPU or IGP; eDP panel/cable/backlight; BIOS.", "Decode beep/blink/debug LED first. Test external display, one DIMM in control slot, CMOS clear, GPU reseat; then panel/cable if POST completes."],
        ["Cold no-POST only, works after retry", "EC/charger start-up, ALW/VRM cold joint, chip-joint fault on RAM/GPU, RTC/CMOS cell, BIOS corruption.", "Thermal/mechanical stress with current logging. Check VREG feedback, RTC, EC reset timing, and DIMM contacts; refer board-level repair if a joint is suspect."],
        ["Desktop: no power", "ATX PSU standby/PS_ON/PWR_OK/rails; EPS/24-pin; AC input; board short; power button.", "Measure +5VSB, PS_ON low, PWR_OK high, +12/+5/+3.3/-12 under load. Bench minimum build. A green-started fan proves nothing without loaded rails."],
        ["Desktop: spins, no POST or beeps", "RAM/slots, JEDEC training, CPU socket pins, GPU/UEFI video, BIOS, board.", "One DIMM in A2, clear CMOS, known-good PSU, integrated video. Read debug LED/POST card; look up exact BIOS/board code; recover BIOS if flash failed."],
    ]
    out.append(make_table([["Symptom / state", "Fault plane", "Measurement and next test"]] + rows, [128, 160, 236],
                          font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=1.55, pad_h=3.8))
    out.append(side_by_side(
        sidebar_box("Minimum bench build (desktop)", [
            "Bare board on a non-conductive surface; CPU, cooler fan on CPU_FAN, one DIMM in the manual's single-DIMM slot.",
            "ATX 24-pin and EPS 8-pin; no SATA/M.2, no USB, no front-panel audio.",
            "Power button shorted briefly at PWR_SW header; monitor on the only video output.",
            "As each stage appears, add a part one at a time and retest: GPU, drive, USB, front panel.",
            "Clear CMOS with AC unplugged; verify the reset jumper/header state before adding hardware.",
        ], "info", width=248, label="Isolation"),
        sidebar_box("Cold-board checks before power", [
            "Diode mode on 3V3_ALW, 5V_ALW, VCCIN, VDDQ and 3V3/5V S0 rails; compare with a known-good board or schematic.",
            "Continuity on input fuse, current-sense resistors, inductor windings, and charger/EC power pins.",
            "Look for blob shorts under chips, cracked inductors, damaged USB-C port or connector, lifted pads, and corrosion under shields.",
            "Check current-sense resistor connections and thin voltage-feedback traces; open feedback can run a rail high and kill the load.",
        ], "purple", width=248, label="Diode map"),
        left_w=248, gap=20, space_before=3, space_after=2
    ))
    out.append(callout("The enable chain comes before POST", "No POST is an expected result when a rail, clock, reset, or power-good signal is missing. Do not spend time on BIOS reflashing until input, ALW, S0 enables, CPU rails, and reset have been measured. Use the ATX tables on page " + pg(pages, "psu_testing") + ", charger path on page " + pg(pages, "charging_circuit") + ", and board sequence on page " + pg(pages, "board_power_checks") + ".", "warning", small=True, space_before=2, space_after=1))

    # Page 2 - legacy beep codes
    out += [PageBreak(), S("POST beep and blink codes: legacy BIOS", "post_codes", size=19)]
    out.append(P("Legacy BIOS beep patterns are deterministic for a given BIOS core and board, but the same pattern can map differently across revisions. Record long/short counts, pause length, and total repeats before lookup; film it at high frame rate if needed.", "Lead"))
    out.append(callout("Pattern decoding rules", "AMI, Award, and Phoenix tables below apply to older boards with a piezoelectric or chassis speaker. Many UEFI boards silent-boot unless a speaker is fitted; absence of beeps is not a pass or a fault. On branded systems use the exact model's service manual: Dell/HP/Lenovo blink patterns differ from these legacy tables.", "warning", space_before=0, space_after=5))
    ami = [
        ["AMI pattern", "Meaning"],
        ["1 short", "Memory refresh timer error • DRAM/slot/IMC"],
        ["2 short", "Memory parity error"],
        ["3 short", "Base 64 KB memory failure"],
        ["4 short", "System timer failure • board/PCH"],
        ["5 short", "Processor error"],
        ["6 short", "Keyboard controller / Gate A20 error"],
        ["7 short", "Processor exception error"],
        ["8 short", "Display memory read/write failure • GPU/DRAM"],
        ["9 short", "ROM BIOS checksum error"],
        ["10 short", "CMOS shutdown register read/write error"],
        ["11 short", "Cache memory error • CPU/board"],
        ["Continuous", "Memory or video fault (board-specific)"],
    ]
    award = [
        ["Award pattern", "Meaning"],
        ["1 short", "POST passed (normal)"],
        ["1 long, 2 short", "Video adapter or monitor fault"],
        ["1 long, 3 short", "Video or keyboard error (BIOS revision-dependent)"],
        ["Repeating short", "Memory or power fault (Award revision-dependent)"],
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
    out.append(S("Fault-pattern isolation", size=13.5))
    out.append(steps([
        "<b>Capture one full cycle.</b> Count long versus short beeps, inter-group pauses, and repeats. Distinguish continuous from repeating patterns; a repeating pattern with a gap is a code, not a power-rail oscillator.",
        "<b>Match BIOS core and board revision.</b> AMI/Award/Phoenix patterns are not interchangeable. On a branded machine, firmware may use a blink code instead of a beep code; use the model's service manual.",
        "<b>Isolate the named subsystem.</b> RAM pattern: one known-good DIMM in the control slot, clean contacts, clear CMOS, JEDEC clocks. Video pattern: external display direct to board, known-good GPU or IGP, check PEG power. ROM/checksum: recover BIOS with the vendor method.",
        "<b>Escalate when the code persists.</b> A RAM pattern that survives known-good DIMM and CMOS points to slot/CPU IMC/board. A video pattern with no output on two displays points to GPU, cable, or board. A ROM checksum error after a failed flash needs SPI/BIOS recovery.",
    ], two_col=True, font_size="small", space_before=0, space_after=2))

    # Page 3 - vendor codes
    out += [PageBreak(), S("Vendor beep, blink and debug codes", "post_codes_vendor", size=19)]
    out.append(P("Modern OEM firmware rarely uses beep-only codes. Dell uses amber/white power-LED blink sequences; HP business desktops use long red and short white patterns; Lenovo uses blink/beep combinations; desktops and gaming boards expose Q-LEDs, hex POST displays, or a POST card header. Always confirm the sequence against the exact model/revision manual.", "Lead"))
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
    out.append(callout("Counting blink codes", "Dell: count amber blinks, wait for the pause, then count white blinks (for example 2 amber then 4 white = 2-4). HP: long red blinks are the major code, short white the minor code; 3.2 means 3 long red then 2 short white. Repeat the full cycle twice and verify the model's LED legend, because some BIOS updates change code assignments.", "info", small=True, space_before=0, space_after=4))
    out.append(side_by_side(
        sidebar_box("Debug LEDs, hex displays and POST cards", [
            "<b>Q-LED/EZ Debug:</b> CPU, DRAM, VGA, BOOT. An LED that stays lit after POST begins names the stalled stage; an LED that flashes briefly and moves on is normal.",
            "<b>Hex POST display:</b> two-digit BIOS checkpoint codes are board/firmware-specific. Look up the exact board revision and BIOS vendor; steady 00/FF often means CPU not executing.",
            "<b>POST card:</b> PCIe/LPC POST card or board diagnostic header. Capture the last code before hang; a rapidly cycling display is normal early POST.",
            "<b>OEM diagnostics:</b> Dell ePSA (F12), HP PC Hardware Diagnostics (F2), Lenovo Diagnostics (F10) run firmware-level RAM/storage/battery tests without Windows.",
        ], "purple", width=250, label="Modern boards"),
        sidebar_box("When no code is produced", [
            "No speaker, no debug LED, and black screen is a silent no-POST. Measure rails/reset before assuming BIOS or GPU.",
            "Caps Lock/NumLock LED toggling is an early sign the CPU/EC is executing; it does not prove RAM or video.",
            "A POST card requires LPC/PCIe support; many laptops have an embedded controller diagnostic port or UART header documented in service manuals.",
            "Do not clear NVRAM/TPM or reflash BIOS before saving BitLocker keys and checking for board revision-specific firmware.",
        ], "info", width=250, label="Silent board"),
        left_w=250, gap=24, space_before=0, space_after=2
    ))
    return out
