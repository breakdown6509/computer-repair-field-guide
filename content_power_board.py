"""Deeper power, charging, board-level, and Mac repair pages for Chapters 2 and 10."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S


# ---------------------------------------------------------------------------
# Chapter 2 extras — PSU testing, laptop charging, and board power checks
# ---------------------------------------------------------------------------
def power_extra_pages(pages):
    out = []

    # ATX pinout
    out += [PageBreak(), S("Test a desktop PSU: ATX pinout and rails", "psu_testing", size=19)]
    out.append(P("The PSU is the most replaced part that is not always the fault. Measure first. Remove the PSU from the PC, unplug it, and use a multimeter. Never open the PSU case: its capacitors can hold a lethal charge after it is unplugged.", "Lead"))
    pins = [
        ["1", "Orange", "+3.3 V", "3.14–3.47 V"],
        ["2", "Orange", "+3.3 V", "3.14–3.47 V"],
        ["3", "Black", "Ground (COM)", "0 V reference"],
        ["4", "Red", "+5 V", "4.75–5.25 V"],
        ["5", "Black", "Ground (COM)", "0 V reference"],
        ["6", "Red", "+5 V", "4.75–5.25 V"],
        ["7", "Black", "Ground (COM)", "0 V reference"],
        ["8", "Grey", "PWR_OK (power good)", "High (~3–6 V) when rails are in spec"],
        ["9", "Purple", "+5 VSB standby", "4.75–5.25 V whenever AC is plugged in"],
        ["10", "Yellow", "+12 V", "11.40–12.60 V"],
        ["11", "Yellow", "+12 V", "11.40–12.60 V"],
        ["12", "Orange", "+3.3 V", "3.14–3.47 V"],
        ["13", "Orange", "+3.3 V", "3.14–3.47 V"],
        ["14", "Blue", "-12 V", "-10.8 to -13.2 V"],
        ["15", "Black", "Ground (COM)", "0 V reference"],
        ["16", "Green", "PS_ON (active low)", "0 V when PSU is on"],
        ["17", "Black", "Ground (COM)", "0 V reference"],
        ["18", "Black", "Ground (COM)", "0 V reference"],
        ["19", "Black", "Ground (COM)", "0 V reference"],
        ["20", "White", "-5 V (old ATX only)", "Often no wire on modern PSUs"],
        ["21", "Red", "+5 V", "4.75–5.25 V"],
        ["22", "Red", "+5 V", "4.75–5.25 V"],
        ["23", "Red", "+5 V", "4.75–5.25 V"],
        ["24", "Black", "Ground (COM)", "0 V reference"],
    ]
    out.append(make_table([["Pin", "Wire color", "Signal", "Expected at idle / test"] ] + pins,
                          [34, 72, 180, 238], font="TableSmall", col_styles={0: "TableCodeSmall"},
                          pad_v=1.55, pad_h=3.6))
    out.append(callout("Other PSU connectors", "4-pin/8-pin EPS (yellow/black) feeds the CPU with +12 V and ground. PCIe 6-pin/8-pin is +12 V and ground and must not be mixed with EPS. SATA power is +12 V, +5 V, +3.3 V, and ground. 12VHPWR/12V-2x6 on newer GPUs needs a fully seated connector and the cable made for that PSU. A loose 12VHPWR plug can overheat.", "info", small=True, space_before=3, space_after=2))

    # Test procedure and sizing
    out += [PageBreak(), S("Test a PSU under load: rails, transients and connectors", None, size=19)]
    out.append(P("An unloaded PSU can spin and still fail when a GPU or CPU steps current. Measure standby, enable, static rails, then loaded +12 V and connector integrity before replacing a board or GPU.", "Lead"))
    out.append(steps([
        "<b>Remove and inspect.</b> Unplug AC. Remove the PSU from the PC. Look for burned connectors, melted 12VHPWR plugs, swollen capacitors, or a burnt smell. If any are present, replace it; do not test it.",
        "<b>Check standby first.</b> Plug in AC only. Measure pin 9 (+5VSB, purple) to ground. It must be about +5 V. If it is 0 V, the PSU standby circuit or AC input is dead; replace the PSU.",
        "<b>Start the PSU on the bench.</b> Connect only the 24-pin. Briefly bridge pin 16 (green PS_ON) to any ground pin (black) with a paperclip or jumper. This is only for an ATX PSU removed from the PC. Never do it on a proprietary PSU or laptop brick.",
        "<b>Measure every rail.</b> Measure +3.3 V, +5 V, +12 V, and -12 V to ground. Use the tolerance table below. Check PWR_OK (grey) is high after start. A rail out of range by more than 5% means replace.",
        "<b>Test under load if you can.</b> Use a known-good PC, a PSU tester with a real load, or a controlled electronic load. Measure while the system boots and runs a stress test. Voltage that drops or ripple that becomes unstable under load is a bad PSU even if idle numbers look fine.",
        "<b>Do not rely on a paperclip fan test.</b> A spinning fan proves only that the fan circuit works. It does not prove the 12 V rail, protection circuits, or cables.",
        "<b>Check the cables and connectors.</b> Inspect the 8-pin CPU, PCIe, and SATA cables for scorching or bent pins. Use the cables that came with the PSU. Never mix cables from another modular PSU; pinouts differ and can destroy drives or boards.",
        "<b>Check high-current connectors and transient response.</b> Inspect 12VHPWR/12V-2x6 and PCIe/EPS terminals for discoloration, melted plastic, or recessed pins. Measure +12 V at the connector under combined CPU/GPU load; if the rail droops near tolerance, recovers slowly, or trips protection, substitute a known-good unit. Size replacements by continuous +12 V amperage, transient headroom, and connector count, not label wattage.",
    ], space_before=0, space_after=3))
    tol = [
        ["Rail", "Nominal", "Acceptable range", "Failure clue"],
        ["+3.3 V", "+3.3 V", "3.14–3.47 V", "Low/high at idle; unstable with drives."],
        ["+5 V", "+5 V", "4.75–5.25 V", "Low under USB load; resets."],
        ["+12 V", "+12 V", "11.40–12.60 V", "Drops under GPU load; random shutdowns."],
        ["-12 V", "-12 V", "-10.8 to -13.2 V", "Rarely used on modern boards."],
        ["+5 VSB", "+5 V", "4.75–5.25 V", "PC will not power on at all."],
    ]
    out.append(make_table(tol, [62, 70, 150, 242], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.4, pad_h=4.0))
    out.append(callout("What a multimeter cannot tell you", "Ripple, transient response, and protection behavior need an oscilloscope and a real load. If a PSU causes shutdowns under load, has high hours, or is a no-name unit, substitute a known-good PSU from a quality brand. A cheap PSU that fails can take the motherboard, GPU, and drives with it.", "warning", small=True, space_before=3, space_after=2))

    # Laptop charging circuit
    out += [PageBreak(), S("Laptop charging circuit: adapter, jack, battery, and charger IC", "charging_circuit", size=18.5)]
    out.append(P("A laptop that will not charge has a short chain of suspects: adapter, cable, DC jack or USB-C port, input protection, charger IC, battery, and embedded controller (EC). Test from the wall toward the board. Do not replace the motherboard first.", "Lead"))
    out.append(steps([
        "<b>Verify the adapter and cable.</b> Read the label: voltage, current, wattage, barrel polarity, or USB-C PD profile. Measure the output with no load. A 19 V adapter that shows 5 V or 0 V is bad or has a broken cable. Check the barrel is straight and the inner pin is not bent.",
        "<b>Use a known-good adapter of equal or greater rating.</b> Some laptops need the maker's center pin ID signal to deliver full power. A generic USB-C PD supply must support the laptop's requested profile. Under-wattage chargers cause slow charging, not a charging fault.",
        "<b>Inspect the DC jack or USB-C port.</b> Look for a loose jack, cracked plastic, bent tongue, pocket lint, or a worn cable. Wiggle the plug gently while watching for a charging LED change. A port that is physically loose needs a new DC jack or sub-board; refer board-level jack replacement.",
        "<b>Check the input path.</b> With the battery disconnected, measure the adapter voltage at the DC jack's input pins. If voltage reaches the jack but stops before the charger IC, suspect a blown fuse, shorted input MOSFET, or damaged protection diode.",
        "<b>Test with a known-good battery.</b> If the laptop works on the adapter with the battery removed, the battery or its BMS/fuel gauge may be at fault. A swollen battery is a fire risk: stop and replace it.",
        "<b>Read the embedded controller status.</b> Check BIOS for AC adapter recognized and battery health. A BIOS battery care limit (60–80%) can make the battery stop charging on purpose. Reset the EC with the maker's pinhole reset or by disconnecting power and holding the power button 20–30 seconds.",
        "<b>Measure the battery connector.</b> With the adapter connected, the charging rail should rise to the battery voltage or a little above. If the charger IC receives input but produces no output and the EC enables charging, suspect the charger IC, its MOSFET, or a short on the battery rail.",
        "<b>Decide repair or replacement.</b> Replace the adapter, DC jack/sub-board, or battery first. Charger IC and fuse replacement is board-level work; refer it to a qualified tech. Stop if there is a burnt board, liquid damage, or a shorted main rail.",
    ], space_before=0, space_after=3))
    chg = [
        ["Symptom", "Likely cause", "First test"],
        ["No charge LED with a known adapter", "Adapter/cable, DC jack, input fuse, EC", "Measure adapter output; inspect and measure the jack; try EC reset."],
        ["Charges only with the plug held at an angle", "Loose or broken DC jack / USB-C port", "Wiggle test with no battery; inspect the jack and port; replace jack/sub-board."],
        ["Charging LED blinks or reports 0%", "Battery BMS fault, age, or charger ID", "Check BIOS battery report; try known-good battery/adapter."],
        ["Plugged in, not charging at 95–100%", "Battery care limit or normal end-of-charge", "Check maker's battery-care setting in BIOS/vendor app."],
        ["Battery works but AC alone does not boot", "Charger IC or input FET/fuse fault", "Measure input at jack and charger; inspect fuse and MOSFET."],
        ["Turns on only when battery is removed", "Battery short/swelling or BMS lock", "Inspect battery for swelling; test with known-good battery only."],
    ]
    out.append(make_table(chg, [150, 160, 214], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.4, pad_h=4.0))
    out.append(callout("Parts are cheap; board work is not", "Replace the adapter, DC jack, USB-C charging sub-board, and battery before you quote board-level work. Use an OEM or reputable compatible battery with a warranty, and check for swelling on arrival. Charger IC or fuse replacement needs board-level tools and a schematic; refer it. If the board is a unibody or under warranty, do not attempt it.", "tip", small=True, space_before=3, space_after=2))

    # Board power checks
    out += [PageBreak(), S("Board power checks: fuses, rails, and charger IC", "board_power_checks", size=18.5)]
    out.append(P("Use this when the adapter and battery are known good but the board does not start. Work with a schematic or boardview when available. A multimeter in diode mode and a current-limited bench supply find more faults than a visual guess.", "Lead"))
    out.append(steps([
        "<b>Inspect first.</b> Look for corrosion, burnt components, cracked inductors, and shorted capacitors. A shiny brown spot or a lifted coil is a stop sign. Photograph the board before cleaning or probing.",
        "<b>Check the input fuse.</b> Power off and unplug the battery and adapter. In continuity mode, a good fuse reads near 0 ohms. A blown fuse reads open. Fuse replacement is board-level work; refer it. Never fit a larger fuse because it is a fire risk.",
        "<b>Measure diode mode on main rails.</b> With power off, place the black probe on ground and the red probe on the rail: +3.3 V, +5 V, and battery/charger input. A near-zero reading (under about 0.010 V) on a main rail suggests a short. Readings vary by board; compare with a known-good board or schematic.",
        "<b>Use a limited bench supply.</b> Feed the board at the rated voltage with current limit set low (for example 0.5–1 A). Watch for current draw before pressing power. High current with no power button press points to a short. Never feed 19 V into a 12 V rail.",
        "<b>Follow the power sequence.</b> Adapter/battery → input protection → charger IC → +3.3 V always-on → EC reset → power button → S0 rails and CPU/GPU. Find where the sequence stops, then test that circuit.",
        "<b>Find a short with freeze spray or a thermal camera.</b> Apply current-limited power and look for the component that heats first. Freeze spray that melts immediately on one small capacitor or IC is a clue. Mark that component and refer the replacement to a board-level tech.",
        "<b>Reset the EC and CMOS.</b> Unplug all power, hold the power button 20–30 seconds, and remove the CMOS coin cell or short the clear-CMOS pads. On laptops, disconnect the battery and check the RTC coin cell or rechargeable RTC battery.",
        "<b>Know when to stop.</b> No standby 3.3 V, a short on a main rail, or a dead EC means board-level work. If you lack a schematic, board-level training, or a current-limited supply, send the board to a qualified board-level tech. Do not attempt board-level repair as a guess.",
    ], space_before=0, space_after=3))
    tbl = [
        ["Test point", "Power off · diode mode", "Power on · expected", "If wrong"],
        ["Adapter input at DC jack", "Higher drop than ground (no short)", "Matches adapter (for example 19 V)", "Replace adapter/jack; check fuse and input FET."],
        ["Main input after fuse", "Continuity through fuse", "Same as adapter input", "Blown fuse or open trace; find the short before replacing."],
        ["+3.3 V always-on", "Not near 0 V (no dead short)", "3.14–3.47 V after adapter or battery", "Check regulator, EC, and standby circuit."],
        ["+5 V / +3.3 V S0 rails", "Not near 0 V", "Present only when power button pressed", "EC, power button, or regulator fault."],
        ["Battery connector", "No dead short on battery pins", "Charging rail rises when charging", "Battery, charger IC, or BMS fault."],
    ]
    out.append(make_table(tbl, [122, 136, 122, 144], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.4, pad_h=3.8))
    out.append(callout("Live measurement safety", "Use a fine probe tip and short ground return; never bridge adjacent pins or probe powered high-speed differential lanes. Tape nearby parts, keep clear of the supply and heat sink, and observe node voltage limits. A slip can destroy a regulator or the CPU. Measure voltage only at schematic-defined nodes; diode and continuity checks require power removed and bulk capacitors discharged.", "warning", small=True, space_before=3, space_after=2))
    return out


# ---------------------------------------------------------------------------
# Chapter 9 extras — board-level repair, liquid, BIOS, display, Mac
# ---------------------------------------------------------------------------
def board_extra_pages(pages):
    out = [PageBreak(), ChapterHeader("09", "Board-Level & Mac Logic Board Repair", "Boardview workflow, buses, liquid damage, BIOS/EC, display/GPU, and Mac logic boards", "ch09")]

    # Board-level repair method
    out += [S("Board-level repair: measure before you replace", "board_repair", size=19)]
    out.append(P("Board repair is fault isolation against a schematic or boardview. Every measurement should identify a node, rail, or component; without those references, limit work to mechanical, cleaning, and module-level repairs. Refer any component replacement to a qualified board-level tech.", "Lead"))
    out.append(side_by_side(
        sidebar_box("Reference data you need", [
            "Boardview/schematic matching the exact board revision, plus a donor board or known-good diode map for comparison.",
            "Rail list with nominal voltages, current limits, and enable order; mark the first missing rail.",
            "Current-limited bench supply with voltage/current readout and logging; fine-tip meter probes.",
            "Thermal camera or freeze spray for current-limited short localization.",
            "Microscope or magnifier, anti-static mat, and a heat-safe work surface for inspection.",
        ], "info", width=250, label="Before you probe"),
        sidebar_box("When to stop and refer", [
            "Liquid damage across a CPU/GPU or under a chip.",
            "Cracked board, burnt PCB, or a multilayer rail short that will not isolate.",
            "No schematic/boardview and no qualified board-level tech for the suspected part.",
            "Unescrowed data or encryption key: image or recover data before destructive board work.",
            "Warranty seal intact or repair cost above a tested replacement board.",
        ], "warning", width=250, label="Stop signs"),
        left_w=250, gap=24, space_before=0, space_after=4,
    ))
    out.append(S("The board-level fault-finding loop"))
    out.append(steps([
        "<b>Capture the bench baseline.</b> Record adapter/battery current, standby rails, EC reset state, and whether the power button asserts PWR_BTN; note the last working state and prior repairs.",
        "<b>Inspect at magnification.</b> Check for corrosion, cracked joints, burnt vias, missing components, bent pins, and prior repairs. Compare against a known-good board photo; record suspect nets.",
        "<b>Test with power off first.</b> Continuity on fuses and inductors; diode mode on main rails and data lines. A short to ground on a power rail is the most useful finding.",
        "<b>Apply current-limited power.</b> Set voltage to the rail rating and current limit low. Clamp the voltage if the board tries to draw too much. Watch for heat with a thermal camera or freeze spray.",
        "<b>Isolate the short.</b> Remove or disconnect removable loads (battery, fan, or sub-board) and use service jumpers to split the rail; or inject low voltage into the shorted rail while measuring voltage drop. Stop when the current rises too fast.",
        "<b>Refer and verify.</b> A qualified tech fits the same value and voltage rating. Afterward, recheck diode mode, bring up on a current-limited supply watching standby current, then confirm the repair under load and with the case closed.",
        "<b>Record what you found.</b> Write the shorted rail, failed part, and source of the fault (liquid, overvoltage, bad charger, or debris). That prevents the same failure from returning.",
    ], space_before=0, space_after=3, pad_v=12.0))
    # Liquid damage deep clean
    out += [PageBreak(), S("Liquid damage: full teardown and corrosion repair", "liquid_damage_deep", size=19)]
    out.append(P("Liquid damage gets worse with time. Power and charging drive corrosion across traces. The repair begins with power removal, then a full teardown and a careful clean. Do not power the board on to test it before it is clean and dry.", "Lead"))
    out.append(steps([
        "<b>Remove all power immediately.</b> Unplug AC, disconnect the battery, and drain residual charge through the power button only after the pack is isolated. Do not charge, swap adapters, or test-boot before cleaning and drying.",
        "<b>Disassemble fully.</b> Remove the bottom cover, battery, SSD, RAM, Wi-Fi card, fans, heat sink, keyboard, and any sub-boards exposed to liquid. Remove only shields or covers that are clipped or screwed; leave fixed shields in place and refer. Photograph screw and cable locations as you go.",
        "<b>Clean with 99% isopropyl alcohol.</b> Use a soft brush and lint-free swabs. Work from the clean side toward the corroded side so you do not spread salts. Lifting shield cans is better than flooding the board blindly.",
        "<b>Remove corrosion.</b> Green or white crust can be brushed away with IPA. If a pad or trace is eaten through, mark it for board-level referral. Do not scrape the protective coating off undamaged areas.",
        "<b>Use an ultrasonic cleaner with care.</b> Only a board with all connectors, speakers, batteries, microphones, and displays removed. Use distilled water or a proper board cleaner, then rinse with IPA and dry completely. Ultrasonic cleaning can destroy some MEMS microphones, camera modules, and connectors.",
        "<b>Dry fully.</b> Dry at 60–70 °C in a vented drying oven or with filtered warm air for several hours; verify hidden cavities and under shields. Stay within connector/plastic temperature limits; incomplete drying drives corrosion under chips and shields.",
        "<b>Inspect before power.</b> Look for corrosion under chips, missing pads, and bridges between pins. Check the keyboard, trackpad, speakers, and display connector for residue. Replace damaged consumables; keyboards and trackpads are often not worth cleaning after a spill.",
        "<b>Test with limited power.</b> First check standby current with a bench supply or known-good battery. If current draws high before power-on, find the short before you connect the battery. Image user data to a known-good disk after the first clean boot, before extended testing or reassembly.",
        "<b>Tell the owner the risk.</b> Liquid damage can return weeks later. Clean the whole board, test all functions, and document that corrosion damage may recur. Never promise a permanent repair on a heavily corroded board.",
    ], space_before=0, space_after=6, pad_v=14.4))
    out.append(callout("Failure mechanics that change the clean", "Corrosion is conductive before it is visible and continues under shields and chips. Do not power a corroded board to test it. Ultrasonic cleaning destroys MEMS microphones, camera modules, and some connectors; strip them first and never expose a battery to IPA, ultrasonic, or elevated drying heat. Do not use tap water or dish soap unless the board is fully stripped and IPA-rinsed; minerals remain under chips. Drying heat must stay within component limits.", "danger", small=True, space_before=6, space_after=2))

    # BIOS, EC, firmware recovery
    out += [PageBreak(), S("BIOS, EC, and firmware recovery", "bios_recovery_deep", size=19)]
    out.append(P("BIOS/UEFI firmware and EC power sequencing are both no-POST suspects: a corrupt flash, interrupted update, or dead RTC/CMOS rail can stop POST before any PCIe or video init. Use the maker's recovery path first; chip-level flashing is a last resort.", "Lead"))
    out.append(S("Corrupt BIOS signs and first moves"))
    out.append(P("Signs: no POST after an interrupted update, fan full speed or dead, power LED on with black screen, recovery mode message, or checksum Beep/BIOS code. With all power removed, clear CMOS and disconnect the CMOS coin cell or RTC battery, then retry POST. Use the maker's built-in recovery before touching the chip.", "BodySmall"))
    btools = [
        ["Maker / method", "How it works on many models", "Rule"],
        ["ASUS CrashFree BIOS 3", "Insert a USB with the BIOS file renamed by the manual; BIOS searches for it when main BIOS fails.", "Exact model file, FAT32 USB, stable AC power. Some boards use BIOS FlashBack with a dedicated button and port."],
        ["Gigabyte Q-Flash Plus", "Put the BIOS file on a FAT32 USB in the correct port, then press the Q-Flash Plus button with the board powered only by the 24-pin.", "Rename the file as the manual states. Do not interrupt power."],
        ["MSI Flash BIOS Button", "Place the BIOS file on a FAT32 USB in the marked port and press the Flash BIOS button for several seconds.", "Use the exact board model file. Wait for the LED to stop before power on."],
        ["Dell / HP / Lenovo recovery", "Hold the maker's recovery key or follow the service manual USB recovery procedure.", "Model-specific. Do not use another model's BIOS."],
        ["SPI chip external flash (CH341A)", "Read the SPI flash chip with a SOIC-8 clip or a pre-attached header, save a full dump, then write a known-good image.", "Dangerous. Verify 3.3 V vs 1.8 V before powering. Backup first, match board revision, and do not write a clean image without the ME region."],
    ]
    out.append(make_table(btools, [116, 210, 198], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.4, pad_h=3.8))
    out.append(steps([
        "<b>Back up the original dump.</b> Read the chip twice and compare the files. If the two reads differ, the clip is loose or the voltage is wrong. Save at least one full copy marked with the board model and revision.",
        "<b>Match the board revision.</b> BIOS files for a different revision may boot but lose RAM slots, ports, or fan control. Check the silk-screen model, revision, and BIOS chip label.",
        "<b>Do not strip the ME region.</b> Desktop BIOS images include Intel Management Engine regions and board-specific data. Cleaning the ME can stop boot, break network, or make the board unstable. Use a vendor image or a dump from an identical board.",
        "<b>Check voltage adapters.</b> Most SPI chips use 3.3 V. Some laptop/mini-PC chips use 1.8 V. Use the proper level adapter; 3.3 V on a 1.8 V chip can damage it. Many programmers need the 3.3 V modification checked before use.",
        "<b>Clear the EC after flashing.</b> Disconnect all power, hold the power button 20–30 seconds, and reset CMOS. If the board has a Nuvoton/ITE EC, follow the model's EC reset pin/pad procedure only if documented.",
    ], space_before=3, space_after=3))
    out.append(callout("Firmware flash power limits", "An interrupted SPI erase/write corrupts the flash or ME region. On a laptop, disconnect the battery and run from a stable bench supply at the rated voltage; never flash on a failing adapter or unstable AC. Never interrupt erase/write; if the customer's data matters, image the drive first—BIOS recovery does not touch the disk, but mistakes can. Refer chip flashing without a verified second programmer and a full read.", "warning", small=True, space_before=3, space_after=2))

    # Display and GPU deep
    out += [PageBreak(), S("Display and GPU repair: backlight, panel, and artifacts", "display_gpu_deep", size=19)]
    out.append(P("Separate the four layers: signal, backlight, driver board, and panel. A dark screen with a faint image under a flashlight is a backlight fault, not a dead GPU. Artifacts only in Windows or games usually point to driver or heat, not a broken panel.", "Lead"))
    disp = [
        ["Symptom", "Likely layer", "Next test"],
        ["Black screen, faint image with flashlight", "Backlight LED strip, backlight fuse, or inverter (older CCFL LCDs)", "Test external monitor; measure backlight fuse; check LED driver voltage."],
        ["No image, external monitor works", "Panel, eDP/LVDS cable, or backlight", "Inspect cable/connector and hinge area for cracks or pin damage; seat the connector fully; substitute a known-good panel/cable."],
        ["White screen or washed out", "Panel/TCON or eDP cable", "Reseat cable; inspect pins; test another panel."],
        ["Touch does not work", "Digitizer cable/board or panel", "Reseat touch cable; check USB/HID; replace digitizer if cracked."],
        ["Artifacts in BIOS too", "GPU/VRAM, panel cable, or monitor", "Test another output; cool GPU; inspect VRAM cooling; test GPU in another PC."],
        ["Artifacts only in Windows/games", "Driver, heat, overclock, VRAM under load", "DDU and official driver; check clocks/temps; reduce VRAM OC; stress test."],
    ]
    out.append(make_table(disp, [156, 180, 188], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.4, pad_h=4.0))
    out.append(steps([
        "<b>Use an external monitor.</b> If the external display is clean, focus on the panel, cable, backlight, and eDP path. If both outputs fail, test the GPU/driver and panel.",
        "<b>Identify the panel before ordering.</b> Remove the bezel and read the label on the back of the panel. Match size, resolution, connector (eDP 30/40-pin, LVDS), mounting tabs, touch, and brightness. A 30-pin panel will not work in a 40-pin slot and vice versa.",
        "<b>Reseat the eDP/LVDS cable.</b> Power off, disconnect the battery, unlatch the connector, inspect for bent pins, and reseat. Route the cable away from hinges. Replace the cable if the image flickers when the lid moves.",
        "<b>Check the backlight fuse.</b> A blown backlight fuse gives a dark screen with an image. Find the fuse near the LCD connector on the board and check continuity. Do not replace it with a wire jumper; a shorted LED strip will blow it again.",
        "<b>GPU artifacts and heat.</b> Check GPU core and VRAM temperatures with HWiNFO64. Replace dried thermal pads with pads of the correct thickness; too thick a pad bends the board, too thin leaves a gap. Confirm the fan and heat pipes heat evenly.",
        "<b>Driver vs hardware.</b> In Safe Mode, artifacts often disappear if the GPU driver is the cause. If they remain in BIOS/Safe Mode or appear on another PC, the GPU/VRAM or board is failing. For a desktop card, replace the card or send it to a specialist.",
    ], space_before=3, space_after=3, pad_v=18.0))
    out.append(callout("Backlight and panel limits", "LED strings run at boosted voltage (typically tens of volts) from the LED driver; CCFL models use a higher-voltage inverter. Discharge before probing. A blown backlight fuse usually means a shorted LED string or driver; replace the fault, not the fuse with a jumper. Cracked glass, pressure marks, and internal panel lines are not repairable; replace the panel. Match eDP lane count, connector, and pinout before ordering.", "warning", small=True, space_before=3, space_after=2))

    # Mac deep repair
    out += [PageBreak(), S("Mac deep repair: Intel and Apple silicon", "mac_deep", size=19)]
    out.append(P("Identify the Mac architecture, firmware class, and board number before applying any recovery key sequence. Intel pre-T2, Intel T2, and Apple silicon use different recovery, DFU, and boot-policy paths; exact-model Apple service procedures override generic key combinations. Treat data as at risk before any revive, restore, or erase.", "Lead"))
    keys = [
        ["Action", "Intel Mac", "Apple silicon Mac"],
        ["Apple Diagnostics", "Hold D at startup (or Option+D for internet test).", "Hold Power until startup options appear, then press Command+D."],
        ["Recovery", "Command+R (local) or Option+Command+R (internet) at startup.", "Hold Power until startup options, then choose Options > Continue, or use another Mac with DFU."],
        ["Startup Manager", "Hold Option at startup.", "Hold Power until startup options appear."],
        ["NVRAM reset", "Option+Command+P+R at startup for about 20 seconds.", "Not user-resettable; NVRAM is managed by firmware."],
        ["SMC reset", "T2: hold Power 10 s; if needed hold left Control+left Option+right Shift 7 s, add Power 7 s. Older Intel: Shift+Control+Option+Power 10 s.", "SMC resets automatically on restart/power cycle; no key combo. DFU revive/restore only for firmware failure."],
        ["Target Disk Mode", "Hold T at startup; T2 models require allowing external boot in Startup Security Utility.", "Not available. Use Mac Sharing Mode or another Mac with DFU."],
        ["DFU firmware repair", "Some T2 Macs can use Apple Configurator DFU.", "Apple Configurator 2 on another Mac; revive keeps data if it succeeds, restore erases it."],
    ]
    out.append(make_table(keys, [94, 216, 214], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.35, pad_h=3.8))
    out.append(steps([
        "<b>Protect data before firmware or erase work.</b> On a working Mac take a Time Machine snapshot. On a dead Intel Mac, remove the SSD if removable or use Target Disk Mode (T2 restrictions apply). Most Apple silicon models have fixed NAND; some use modular SSD modules. Recovery requires a bootable board/DFU path or board-level NAND work by a specialist.",
        "<b>Run Apple Diagnostics and read the code.</b> Record the reference code. Code families differ by model, so look up the exact code and model on Apple's support site. Treat the code as a clue and verify with known-good parts before replacing a board.",
        "<b>Rule out OS corruption before board repair.</b> Use Recovery to run First Aid on the volume, reinstall macOS, and erase only as a last resort. A macOS reinstall keeps user data in a normal reinstall; an erase wipes it. Check FileVault first.",
        "<b>Know FileVault and Activation Lock.</b> FileVault needs the user's password or recovery key. Activation Lock needs the owner's Apple account. Do not try to bypass either; ask the owner to remove Find My and Activation Lock with proof of ownership. Apple service also requires proof of purchase for account locks.",
        "<b>Battery and display jobs.</b> Apple silicon and glued Intel batteries use adhesive; use the correct solvent, plastic cards, and do not pry with metal. Swollen batteries are a fire risk. Displays are laminated; a cracked or pressure-marked panel is replaced as a unit.",
        "<b>Liquid damage.</b> Disconnect the battery first. Clean with 99% IPA and inspect under magnification. Apple logic boards are dense; board-level repair needs schematics and experience. Refer board repair when corrosion reaches the CPU/SSD area.",
        "<b>Parts and service.</b> Use Apple Self Service Repair, iFixit, OWC/MacSales, or a reputable used-parts seller. Verify the exact model number (Axxxx) and EMC number. Keep screws mapped; they are different lengths and can destroy a board.",
    ], space_before=3, space_after=3))
    out.append(callout("Apple silicon firmware", "DFU revive can restore firmware and keep data when it succeeds. DFU restore erases the Mac. Use a supported USB-C cable, Apple Configurator 2, and the exact Apple procedure. Verify the exact button sequence for the model against Apple's service documentation before connecting.", "warning", small=True, space_before=2, space_after=2))
    return out
