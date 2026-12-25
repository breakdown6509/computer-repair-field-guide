"""Chapter 9 — Hardware Repair Playbook."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, checklist, make_table,
    side_by_side, sidebar_box, steps,
)
from content_start import S, pg


def chapter_hardware_repair(pages):
    out = [PageBreak(), ChapterHeader("10", "Hardware Repair Playbook", "Display, heat, liquid, battery, USB, motherboard, laptop mechanics, board work, and Mac", "ch10")]
    out += [
        P("Hardware repair is mostly isolation. Change one part or connection, test, and record the result. Stop before a cheap fault becomes an expensive one.", "Lead"),
        S("No display and graphics faults", "hw_display", size=19),
    ]
    display = [
        ["What you see", "What it tells you", "Next test"],
        ["Faint image visible with a flashlight", "The panel shows an image, but the backlight is off.", "Test an external display. Check brightness keys. Suspect the backlight, panel, cable, or backlight fuse."],
        ["Image only at an angle, lines, or flicker", "The display cable or panel connector is damaged.", "Reseat the cable at both ends. Test an external display. Replace the cable, then the panel if needed."],
        ["External monitor works; laptop is dark", "Panel, display cable, or backlight. The GPU and Windows are probably fine.", "Reseat the eDP/LVDS cable. Inspect the hinge area. Replace the cable or panel."],
        ["No image on external display either", "No POST, GPU, RAM, or board.", "Check POST codes and LEDs. Reseat RAM, clear CMOS, test integrated video."],
        ["Colored blocks or garbage at BIOS/POST", "GPU memory, panel, or cable hardware fault.", "Test another monitor or GPU in another PC. Reseat the GPU and check temperatures."],
        ["Artifacts only in Windows or games", "GPU driver, heat, overclock, or failing GPU under load.", "Watch GPU temps. Remove overclock. Clean-install the official driver. Stress-test and recheck."],
        ["Black screen after sleep or a driver update", "Driver or power-state failure, not a dead panel.", "Press Win+Ctrl+Shift+B. Update GPU/chipset drivers. Disable Fast Startup and test sleep."],
        ["Cursor on a black desktop", "Explorer or the user shell is not drawing; the display is fine.", "Ctrl+Shift+Esc > File > Run new task > explorer.exe. See shell repair on page " + pg(pages, "audio_printer") + "."],
    ]
    out.append(make_table(display, [134, 172, 218], font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(S("No display: test in this order", "hw_display_steps", size=13.5))
    out.append(steps([
        "<b>Verify power and POST.</b> Does the fan spin, LED light, or Caps Lock toggle? If there is no POST, stop and use Chapter 2. A display fault cannot explain a PC that never starts.",
        "<b>Test an external display.</b> Use the right input and a known-good cable. If Windows is running, press Win+P and choose Duplicate. On a desktop, connect the monitor to the graphics card, not the motherboard, when a GPU is installed.",
        "<b>Do the flashlight test on a laptop.</b> Shine a light at the panel at an angle. A faint image means the backlight path failed. No image at all points to the cable, panel, GPU, or board.",
        "<b>Check the simple controls.</b> Brightness keys, Fn lock, display output key, monitor input, and power-saving settings. Try booting into BIOS: a BIOS image proves the panel and GPU work before Windows loads.",
        "<b>Reseat RAM and clear CMOS.</b> No image plus a running fan is often RAM. Use one stick in the primary slot, clear CMOS, and test again before you open the display.",
        "<b>Inspect the display cable.</b> Power off, unplug, and disconnect the laptop battery. Reseat the eDP/LVDS connector at the board and panel. Look for a pinched cable near the hinge, corrosion, or a bent pin.",
        "<b>Clean-install or roll back the GPU driver.</b> Boot Safe Mode or use DDU, then install the official AMD, NVIDIA, or Intel driver. A driver fault usually starts after an update and does not show artifacts in BIOS.",
        "<b>Swap parts in a known-good system.</b> Test the GPU in another PC, the monitor on another PC, or a known-good panel/cable. Replace the confirmed bad part, not the whole assembly.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(callout("Do not replace a panel for a backlight fault", "A flashlight test, an external display, and a BIOS image separate the panel from the backlight and GPU. Old laptops may have a separate inverter or backlight fuse; LED-backlit models drive the LEDs from a boost circuit on the board or in the panel assembly. Replacing a good panel wastes money and adds risk.", "warning", small=True, space_before=0, space_after=2))

    # Page 2 — heat and liquid
    out += [PageBreak(), S("Overheating, fan noise, and thermal shutdown", "hw_heat", size=19)]
    out.append(P("Heat faults follow a path: dust blocks fins, the fan slows or fails, paste dries, and the CPU or GPU lowers speed or shuts the PC off to protect itself.", "Lead"))
    out.append(steps([
        "<b>Measure the temperatures.</b> Use HWiNFO64 or the BIOS health screen. Note idle and load temperatures. Many CPUs throttle around 95–100 °C; sudden shutdowns, burns, or smells are urgent.",
        "<b>Check the fan.</b> Does it spin at boot, change speed under load, or make grinding/rattling noises? Look for a fan error in BIOS. A failed fan is a replaceable part.",
        "<b>Clean the airflow path.</b> Power off. Brush dust from vents, heatsink fins, and fan blades; blow air through the fins outdoors or in a well-ventilated area. Hold the fan blades so they do not spin. Do not use a vacuum inside the case.",
        "<b>Re-paste the CPU and GPU.</b> Remove the cooler, clean old paste with 90%+ isopropyl and a lint-free cloth, apply a small even dot or line, and tighten screws in the maker's order. On laptops, replace thermal pads with the same thickness and softness.",
        "<b>Check cooler contact and airflow.</b> Confirm all cooler screws are fitted, heat pipes are not bent or cracked, vents are clear, and the laptop sits on a hard surface. A lap desk or blanket blocks the intake.",
        "<b>Reset performance settings.</b> Load BIOS defaults, turn off overclocking, and use the maker's Balanced profile while testing. Clean-installing GPU drivers can fix a fan stuck at full speed or zero speed.",
        "<b>Test power and battery under load.</b> Random shutdowns under load can be a weak PSU, a worn battery, or a failing power rail, not heat. Watch voltages with a meter or test a known-good PSU/battery.",
        "<b>Escalate if it still overheats.</b> High temperatures with a clean cooler, good paste, and a working fan point to a bad temperature sensor, voltage regulator, or board power delivery. Refer board-level work.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(S("Liquid spill: the first 15 minutes matter", "hw_liquid", size=14))
    out.append(steps([
        "<b>Power off and unplug immediately.</b> Hold the power button until it stays off. Do not shut down through Windows. Disconnect the battery if it is external or safely reachable.",
        "<b>Do not charge it, and do not turn it on to “see if it works”.</b> Do not put it in rice. Rice does not stop corrosion and leaves debris inside. Tilt it so liquid drains away from the battery and board.",
        "<b>Bring it to a repair shop fast.</b> Corrosion begins within hours. If you are trained, open it, disconnect the battery, and clean affected areas with 90%+ isopropyl and a soft brush. Otherwise stop and refer.",
        "<b>Inspect everything the liquid touched.</b> Keyboard, trackpad, connectors, charging port, display cable, fan, and battery. Liquid can travel along ribbon cables into another board.",
        "<b>Dry and replace damaged parts.</b> Use forced warm air only after cleaning. Replace corroded connectors or keyboard membranes. Heavy corrosion may need an ultrasonic bath and component-level repair.",
        "<b>Rescue the data first.</b> Remove the drive and copy files with an adapter. Do not power the wet board just to reach the files.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(callout("“It works now” is not fixed", "Sugary drinks and salt leave residue that corrodes traces weeks later. A laptop that powers on after a spill can still fail after the repair is closed. Clean it, back up the data, and tell the customer that follow-up damage is possible.", "warning", small=True, space_before=0, space_after=2))

    # Page 3 — battery, keyboard, touchpad, USB
    out += [PageBreak(), S("Battery, keyboard, touchpad, and USB faults", "hw_battery", size=19)]
    out.append(P("These faults are often mechanical or driver-related. Test them outside Windows where you can, then check the cable, the setting, the driver, and the part.", "Lead"))
    out.append(side_by_side(
        sidebar_box("Keyboard", [
            "Test in BIOS/Notepad, or use an online keyboard tester. If a whole row fails, suspect the ribbon or keyboard, not Windows.",
            "Check Fn lock, Num Lock, filter keys, and the on-screen keyboard. A stuck key can cause beeps or missed input.",
            "Liquid spills and crumbs kill keys. Shake out debris with air, never liquid.",
            "Reseat the keyboard ribbon after disconnecting the battery. A replacement keyboard must match the exact model and layout.",
            "If the keyboard is riveted into the top case, replace the top case or use the maker's service procedure.",
        ], "info", width=250, label="Keyboard"),
        sidebar_box("Touchpad", [
            "Press the touchpad toggle key (often Fn+F7, F10, or a dedicated key). Check Settings > Bluetooth & devices > Touchpad.",
            "Turn off “Leave touchpad on when a mouse is connected” if the cursor jumps while typing.",
            "In Device Manager, check for a yellow triangle and reinstall the official precision touchpad driver.",
            "No click or bulging touchpad? Stop: a swollen battery may be pushing from below.",
            "After a spill or back-cover repair, reseat the touchpad cable before replacing the pad.",
        ], "info", width=250, label="Touchpad"),
        left_w=250, gap=24, space_before=0, space_after=4,
    ))
    out.append(side_by_side(
        sidebar_box("USB ports and devices", [
            "Try a rear port, another cable, and another device. Use a cable known to carry data, not a charge-only cable.",
            "Open Device Manager. For “Unknown USB Device (Device Descriptor Request Failed)”, uninstall it, unplug, and rescan.",
            "In Device Manager > USB Root Hub > Power Management, untick “Allow the computer to turn off this device”. If it returns, re-enable it after testing.",
            "Install chipset and USB drivers from the PC maker; check BIOS for XHCI/legacy USB settings.",
            "Clean lint from USB-C ports with a plastic tool or gentle air. Bent pins or a cracked port need replacement.",
        ], "info", width=250, label="USB"),
        sidebar_box("Clock, CMOS, and power button", [
            "Clock resets to 2010 or BIOS says “CMOS battery low”: replace the CR2032 coin cell or the wired CMOS battery after unplugging AC.",
            "Desktop: unplug AC, hold power for 15 seconds, remove the cell, wait, fit a new one, and set the clock in BIOS.",
            "Laptop: a dead RTC battery may sit under the bottom cover or keyboard. Some modern laptops use the main battery, not a coin cell.",
            "Power button does nothing but the board responds to shorting the PWR_SW pins: replace the button or flex cable.",
            "A button that needs many presses may be dirty or worn, not a board fault.",
        ], "info", width=250, label="CMOS and button"),
        left_w=250, gap=24, space_before=0, space_after=3,
    ))
    out.append(S("Replacing a laptop keyboard: 6 safe steps", "hw_keyboard", size=14))
    out.append(steps([
        "Back up data. Power off, unplug AC, hold the power button for 15 seconds, and disconnect the internal battery.",
        "Find the exact service manual. Keyboards can be removed from the bottom, from the top after the bezel, or as part of the top case.",
        "Take photos and map the screws. Release the keyboard ribbon latch with a plastic tool; never pull on the ribbon itself.",
        "Transfer the backlight cable, brackets, and any rubber pads to the new keyboard in the same positions.",
        "Connect the ribbon, reconnect the battery, and test every key and the backlight before you clip the keyboard back in.",
        "Reassemble, check for bulging or uneven fit, and run a keyboard test in Windows.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(callout("Before you order a part", "Unplug the battery and reseat the ribbon. A large share of “dead keyboards” and “dead touchpads” are a loose ribbon, Fn lock, disabled device, or bad driver. Reseating costs nothing; a wrong part costs time and money.", "tip", small=True, space_before=0, space_after=2))

    # Page 4 — motherboard, PSU, GPU
    out += [PageBreak(), S("Motherboard, power supply, and graphics card", "hw_board", size=19)]
    out.append(P("Replace a board or PSU only after you isolate the fault. These are the most expensive parts in a desktop, and a missed standoff or loose cable can kill the new part.", "Lead"))
    psu_sizes = [
        ["Typical desktop", "Suggested PSU", "Notes"],
        ["Office PC, integrated graphics", "300–400 W", "Quality matters more than watts. Look for 80 PLUS Bronze or better from a known brand."],
        ["Entry gaming GPU (xx50/xx60 class)", "500–650 W", "Use the GPU maker's recommended minimum plus headroom for CPU and drives."],
        ["Mid-range to high-end GPU (xx70/xx80 class)", "750–850 W", "Check transient spikes and the required PCIe/12VHPWR connectors."],
        ["Halo GPU (xx90 class)", "1000–1200 W", "Use a quality ATX 3.x unit and seat the 12V-2x6/12VHPWR cable fully until it clicks."],
    ]
    out.append(make_table(psu_sizes, [180, 86, 258], font="TableSmall", first_col_bold=True, pad_v=2.8, pad_h=4.2))
    out.append(S("Motherboard replacement: 9 steps", "hw_motherboard", size=13.5))
    out.append(steps([
        "<b>Back up and record the key details.</b> Save the BitLocker key. Note the motherboard model, CPU socket, chipset, RAM generation, form factor (ATX, micro-ATX, mini-ITX), cooler clearance, and PSU connectors.",
        "<b>Prepare the bench.</b> Shut down, unplug AC, hold the power button, and wear an ESD strap. Photograph every connector, especially the front-panel pins and fan headers.",
        "<b>Remove the old board.</b> Take out the GPU, RAM, cooler, M.2 drives, and cables. Remove every screw. Support the board as you lift it; do not pry against standoffs.",
        "<b>Prepare the new board.</b> Install the CPU, cooler, RAM, and M.2 drive on the bench if it is easier. Check that the I/O shield is fitted and that every standoff matches a mounting hole.",
        "<b>Mount and connect.</b> Fit the 24-pin ATX, 8-pin CPU power, front-panel power/reset/LED leads, USB, audio, fan headers, SATA, and GPU PCIe power. Check that no cable is pinched under the board.",
        "<b>First boot with the minimum.</b> One RAM stick, no extra drives, no USB devices. Enter BIOS, confirm CPU/RAM/storage detection, set date/time, and enable XMP/EXPO only after it boots.",
        "<b>Expect a BitLocker prompt.</b> A board swap changes the TPM measurements. Enter the recovery key, then confirm Windows activation. A digital license usually follows the Microsoft account or hardware ID; use Settings > Activation > Troubleshoot.",
        "<b>Install drivers.</b> Chipset, LAN, audio, Wi-Fi, and GPU drivers from the board or PC maker. Run Windows Update, then test reboot, sleep, USB, and audio.",
        "<b>Stress-test and document.</b> Check idle/load temperatures, run a short stability test, and record the new board, BIOS version, and test results.",
    ], font_size="small", space_before=0, space_after=3))
    out.append(side_by_side(
        sidebar_box("GPU: no display or crashes", [
            "Connect the monitor to the GPU, not the motherboard. Check the monitor input.",
            "Reseat the GPU and both ends of every PCIe power cable. A loose 12VHPWR cable can melt.",
            "Test the GPU in another PC, or a known-good GPU in this PC.",
            "Boot Safe Mode and clean-install the official driver if Windows loads.",
            "Check temps and artifacts in BIOS. Artifacts before Windows loads mean hardware.",
            "Confirm the PSU wattage and quality. A weak PSU can crash only under 3D load.",
        ], "warning", width=250, label="Graphics isolation"),
        sidebar_box("When not to repair the board", [
            "Cracked PCB, burned VRM or socket, or a strong burnt smell: stop.",
            "Bent CPU socket pins: only a skilled tech should attempt a rescue.",
            "Heavy liquid corrosion across power rails: compare repair cost with a replacement board.",
            "A replacement board may need a BIOS chip or a service tag to keep vendor licensing and Windows activation.",
            "Always price the repair against a tested used/new board and the customer's budget.",
        ], "danger", width=250, label="Board-level limits"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 5 — laptop mechanical
    out += [PageBreak(), S("Laptop mechanical repairs", "hw_mechanical", size=19)]
    out.append(P("Laptops are assembled in a different order on every model. The service manual is not optional. Work slowly, and disconnect the battery before you touch any ribbon cable or screw near the board.", "Lead"))
    out.append(S("Ten teardown rules", size=13.5))
    out.append(checklist([
        "Get the exact model number from the bottom label, not the marketing name.",
        "Find the service manual or a reputable teardown for that exact revision.",
        "Power off, unplug, hold the power button, then disconnect the battery first.",
        "Remove SD cards, SIM trays, and any dongles before opening the case.",
        "Check rubber feet and stickers for hidden screws. Map every screw by length.",
        "Use plastic pry tools. Metal scratches traces, flex cables, and battery pouches.",
        "Lift ribbon latches before pulling the ribbon. Never pull by the cable.",
        "Keep one hand on the chassis when lifting the screen or bottom cover.",
        "Do not pry, bend, or puncture a lithium battery. Stop if it swells or tears.",
        "Test the repair before you clip the case closed, then check for leftover screws.",
    ], cols=2, style="BodySmall", space_after=3))
    jobs = [
        ["Job", "Key steps", "Watch out for"],
        ["RAM or SSD upgrade", "Open the correct cover, disconnect battery, fit SO-DIMM or M.2, reconnect, check BIOS.", "Hidden battery screws; M.2 length/key; BIOS RAM training on first boot."],
        ["Battery replacement", "Disconnect battery, remove screws, lift with plastic cards and maker pull tabs; fit the new pack.", "No metal tools. Do not bend or puncture a pouch cell. Recycle the old battery."],
        ["Fan cleaning or replacement", "Disconnect battery, unplug fan header, remove screws, clean fins, fit fan, reconnect.", "Do not spin the fan with compressed air. Check the heat sink is not clogged behind the fan."],
        ["Screen or hinge repair", "Disconnect battery, remove bezel, unplug eDP cable, remove hinges/panel, test before sealing.", "Hinge nuts seize and crack the case. Replace the hinge, not just the plastic."],
        ["Keyboard replacement", "Disconnect battery, release ribbon latch, transfer brackets/backlight, test before clipping.", "Keyboards can be part of the top case; check the manual before buying."],
        ["DC jack or USB-C port", "Inspect for bends and corrosion; reseat cable if it is a module; replace module.", "Jacks fixed to the board need board-level work. USB-C charging may use the same port for data and video."],
        ["Top case or hinge mounts", "Disconnect battery, move all parts to the new case, install new threaded inserts or hinges.", "Do not glue a cracked hinge mount and call it fixed; it will fail again."],
    ]
    out.append(make_table(jobs, [118, 220, 186], font="TableSmall", first_col_bold=True, pad_v=3.1, pad_h=4.2))
    out.append(side_by_side(
        sidebar_box("Screen replacement: 7 steps", [
            "Back up and shut down. Unplug AC and disconnect the internal battery.",
            "Remove the bezel screws and rubber covers. Pry the bezel with a plastic tool.",
            "Remove the panel screws and tilt the panel forward. Unplug the eDP cable and any Wi-Fi antenna wires.",
            "Transfer the brackets, camera, and cable to the new panel. Match the connector and pin count.",
            "Connect the cable, reconnect the battery, and test before the bezel goes back on.",
            "Fit the bezel evenly. Check for pressure spots or bright white patches after power-on.",
            "Run a dead-pixel and color test, then check the hinges and Wi-Fi.",
        ], "tip", width=250, label="Do it once"),
        sidebar_box("Hinge and adhesive cautions", [
            "A stiff hinge overloads the case nut. Repair the hinge before the mount cracks.",
            "Battery adhesive is strong. Use the maker's pull tabs and a small amount of isopropyl on the edges; never make a lever of the battery.",
            "Heat can loosen adhesive, but keep it below the maker's limit and never near the battery pouch.",
            "If the bottom cover flexes, a clip or screw is still engaged. Stop and find it.",
        ], "warning", width=250, label="Mechanical safety"),
        left_w=250, gap=24, space_before=3, space_after=2,
    ))

    # Page 6 — Mac repair
    out += [PageBreak(), S("Mac repair playbook", "mac_repair", size=22)]
    out.append(P("Macs use the same repair logic: power, diagnostics, storage, software, hardware. The tools and startup keys differ. Apple silicon models have RAM and storage fixed to the board, so data backup comes first.", "Lead"))
    keys = [
        ["Function", "Intel Mac", "Apple silicon Mac"],
        ["Apple Diagnostics", "Hold D while powering on.", "Hold the power button until startup options appear, release, then hold Command+D."],
        ["Startup Manager", "Hold Option at startup.", "Hold the power button until startup options appear, then choose a disk."],
        ["macOS Recovery", "Command+R at startup.", "Hold power > Options > Continue > Recovery."],
        ["Safe Mode", "Hold Shift at startup.", "Hold power > choose startup disk > hold Shift while clicking Continue in Safe Mode."],
        ["NVRAM reset", "Command+Option+P+R for 20 seconds.", "Not available. Restart or use recovery/DFU."],
        ["SMC reset", "Intel T2: Control+Option+Shift+Power 7 s, add Power 7 s. Older: Shift+Control+Option+Power 10 s.", "Not available. Restart; use DFU revive for serious firmware faults."],
    ]
    out.append(make_table(keys, [94, 186, 244], font="TableSmall", first_col_bold=True, pad_v=2.9, pad_h=4.2))
    out.append(S("Mac will not start: 8 steps", "mac_start", size=13.5))
    out.append(steps([
        "<b>Check power first.</b> Use the original charger and cable, try another outlet, and charge for 15–30 minutes. On a MagSafe Mac, check for a cracked cable, debris in the port, or a dead charger.",
        "<b>Run Apple Diagnostics.</b> Use the key combination in the table. Record the reference code (for example VDH002, PPF003, NDD001) and look it up in Apple's diagnostics reference.",
        "<b>Open Startup Options or Recovery.</b> If the internal disk is listed, try booting it. If no disk is listed, the SSD or logic board is suspect. Apple silicon storage is part of the logic board.",
        "<b>Run Disk Utility First Aid.</b> In Recovery, open Disk Utility, choose View > Show All Devices, select the top-level disk, and run First Aid. If First Aid cannot repair it, back up first and plan a reinstall or repair.",
        "<b>Try Safe Mode.</b> If Safe Mode works, remove login items and recently installed software, then restart normally.",
        "<b>Restore from Time Machine.</b> In Recovery, choose Restore from Time Machine and pick a backup from before the fault. This erases the current disk.",
        "<b>Reinstall macOS.</b> In Recovery, choose Reinstall macOS. It keeps user files in a normal reinstall, but you still need a backup. You need internet access.",
        "<b>DFU revive or restore.</b> Apple silicon firmware faults may need Apple Configurator on another Mac. Revive keeps data when it works; restore erases it. Use only with authorization and a backup. Apple service is the safe route for logic-board faults.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    syms = [
        ["Symptom", "Likely cause", "First move"],
        ["Folder with a question mark", "No bootable macOS or SSD not detected", "Recovery > Disk Utility; check the disk is listed. Reinstall macOS or replace the SSD on Intel models."],
        ["Prohibited sign", "Incompatible macOS version or hardware fault", "Boot Recovery, check Startup Security Utility, or reinstall the matching macOS."],
        ["Kernel panic / random restart", "Software conflict, RAM, logic board, heat", "Safe Mode, remove login items, run Diagnostics, check temps and backup."],
        ["Battery not charging / swollen", "Charger, battery, or trackpad pressure", "Try another charger. Swollen battery or lifting trackpad: stop and service."],
        ["Wi-Fi or Bluetooth missing", "Software, module, or antenna", "Check System Information > Network; restart; reset Bluetooth/Wi-Fi; service if hardware."],
    ]
    out.append(make_table(syms, [132, 174, 218], font="TableSmall", first_col_bold=True, pad_v=2.9, pad_h=4.2))
    out.append(callout("Apple silicon: back up before you troubleshoot", "RAM and SSD are fixed to the board, and Activation Lock can block a used or repaired Mac. Check that Find My is off and you have the Activation Lock password for any Mac you service. FileVault recovery keys are required for offline data access. A DFU restore erases the Mac.", "danger", small=True, space_before=3, space_after=2))
    return out
