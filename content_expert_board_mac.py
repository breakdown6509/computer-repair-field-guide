"""Expert board-level repair pages and Mac firmware/CLI/hardware chapter."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S


# ---------------------------------------------------------------------------
# Board-level advanced pages for the board repair chapter
# ---------------------------------------------------------------------------
def board_advanced_pages(pages):
    out = []

    # Page 1 — schematic/boardview and power sequencing
    out += [PageBreak(), S("Schematic and boardview workflow: power sequencing and short isolation", "board_schematic", size=18.5)]
    out.append(P("Use the schematic for topology and the boardview for physical location. Confirm rail names, enable order, and component values on the exact board revision before you probe. A no-power, no-POST, or no-enable fault is isolated by finding the first missing rail or control signal, not by replacing the charger IC or PMIC first.", "Lead"))
    fault = [
        ["Fault class", "Decisive measurements", "First isolation move"],
        ["No standby; adapter or battery current near zero", "Input voltage at DC jack / USB-C VBUS; input fuse continuity; main input rail after protection FET", "Diode mode on main input rail; check fuse, input FET, protection IC, and adapter/PD contract."],
        ["Standby present; power button does nothing", "3V3_ALW and 5V_ALW present? EC_RST, RSMRST, PWR_BTN level change, EC supply and clock", "Confirm EC standby, reset release, and button logic. Check EC firmware/SPI, power-button flex, and shorted always-on rail."],
        ["Power button triggers; no S0 rails", "PWR_BTN at EC, PMIC enable/VR_ON, S5/S3/S0 state, 3V3/5V S0 rails, PROCHOT", "Trace enable sequence from EC/PMIC to regulators. Check a shorted S0 rail or missing PWRGD before replacing PMIC."],
        ["S0 rails present; no POST", "CPU/SoC core, VCCIN, VDDQ, VCCCORE, 1.8V/1.2V rails, SPI activity, reset, clock", "Measure all rails, check reset release, SPI CS/CLK traffic, and BIOS image. Treat a missing rail as a regulator/load fault."],
        ["Rail shorted to ground", "Diode-mode drop on rail; resistance to ground on coils; current draw on limited supply", "Isolate loads on that rail (coils/jumpers/disable pins); inject low voltage and find the heating component."],
    ]
    out.append(make_table(fault, [118, 196, 210], font="TableTiny", first_col_bold=True, pad_v=2.15, pad_h=3.8))
    out.append(S("Power rail and control signal reference", None, size=13.0))
    rails = [
        ["Rail / signal", "Where to measure", "Power-off reference", "Powered behavior / fault clue"],
        ["Main input (19 V / VBUS)", "DC jack, input fuse, first input FET", "Diode mode: no dead short. Fuse near 0 ohm.", "Matches adapter after fuse. Missing after fuse = blown fuse/open trace or protection latch."],
        ["+5 V / +3.3 V always-on", "Buck output coils near EC/standby regulator", "Not a dead short to ground", "3.14-3.47 V / 4.75-5.25 V whenever adapter or battery is present. Missing = standby regulator/EC/short."],
        ["Battery / charger rail", "Battery connector positive pins, charger output", "No short on battery pins", "Rises toward battery voltage with adapter. Short or no rise = BMS, charger IC, FET, or rail short."],
        ["EC / PMIC standby signals", "EC pins, PMIC enable pads, power-button test pads", "Do not inject voltage into logic signals", "EC_RST released high; RSMRST high; PWR_BTN pulses low then releases; VR_ON/PMIC enable follows."],
        ["S0 / S3 system rails", "3V3/5V coils, DDR rails, CPU/SoC core, VCCIN", "Compare to known-good board; coils read low ohms normally", "S0 rails appear only after power-on. Missing enable = EC/PMIC sequence; collapsed rail with heat = shorted load."],
        ["CPU/SoC and GPU core", "Core inductors and output capacitors", "Very low resistance is normal; compare all phases", "0.5-1.3 V depending on platform. A single hot phase, uneven coil temperature, or zero voltage after enable = regulator/load."],
        ["PWRGD / PROCHOT / reset", "PMIC/EC outputs, CPU/SoC reset and PROCHOT pins", "No continuity to ground", "PWRGD high after rails; PROCHOT not stuck low; reset releases after power good. Stuck low blocks POST."],
    ]
    out.append(make_table(rails, [102, 134, 124, 164], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=2.0, pad_h=3.6))
    out.append(S("Short isolation protocol", None, size=13.0))
    out.append(steps([
        "<b>Verify the short with power removed.</b> Discharge main capacitors, then measure diode mode from rail to ground at several points on the same rail, plus low-ohm resistance on the lowest scale. Near-zero (a few millivolts in diode mode or milliohms) is a real short; compare with a known-good board because coils and CPU/SoC core read low normally.",
        "<b>Map and separate loads.</b> Use the schematic to mark each coil/load domain. Use removable sub-boards, cables, and service jumpers to separate loads where allowed; isolate the battery and fan. Recheck the rail after each separation before probing farther.",
        "<b>Inject with a current-limited supply.</b> Use the rail rating or lower; 0.8-1.0 V at 1-3 A limit is a common start on low-voltage core rails. Never feed 19 V into a low-voltage rail. Raise current slowly and locate the heating load with a thermal camera, freeze spray, or millivolt-drop probing; a shorted MLCC often heats before the IC.",
        "<b>Refer and verify in stages.</b> A qualified tech fits the same value/voltage rating. Afterward, recheck diode mode, bring up on a current-limited supply and watch standby current before connecting battery or adapter, then confirm every rail and enable returns.",
    ], two_col=True, font_size="small", space_before=0, space_after=2))
    out.append(callout("Schematic discipline and limits", "Match the exact board revision; a different boardview revision can map a test point to another net. Write the schematic net name on the boardview pad before probing, tape nearby parts, and use fine tips with a ground spring. Without a boardview, isolate known loads first and use a current-limited supply plus thermal camera. Stop at underfilled packages or burnt multilayer areas without documentation or board-level support. Record diode/coil readings before and after; compare phases of the same rail.", "info", small=True, space_before=2, space_after=2))

    # Page 2 — buses and interfaces
    out += [PageBreak(), S("Board buses and interfaces: SPI, I2C/SMBus, eDP, PCIe, USB-C PD, EC", "board_buses", size=19)]
    out.append(P("Measure protocol signals only after supply, ground, and reset are correct. A missing clock, stuck data line, bad pull-up, or damaged port controller looks like a dead subsystem; check the bus before replacing the device. Use a high-impedance scope or logic analyzer and keep probe ground leads short.", "Lead"))
    buses = [
        ["Bus", "Signal lines and levels", "Check points / measurements", "Fault signature"],
        ["SPI flash (BIOS/EC)", "CS#, CLK, MOSI, MISO; 3.3 V or 1.8 V; active-low CS", "Check VCC, standby CS high, clock and data activity during reset or boot; verify with clip/programmer. Confirm 1.8 V vs 3.3 V before attaching.", "No POST after flash fault; missing standby; fan full or dead; checksum/corruption. Wrong voltage on 1.8 V chip damages it."],
        ["I2C / SMBus", "SDA, SCL; open-drain with pull-ups to 3.3 V or 1.8 V", "Check pull-up voltage, clock activity, ACK bit after address byte; scope for stuck low; verify slave address and segment isolation.", "Charger not detected, battery/BMS missing, EC/PMIC communication error, touchpad/SMBus device missing. Stuck bus blocks all devices."],
        ["eDP / LVDS display", "eDP: lanes, AUX, HPD, BL_EN, PWM; LVDS: data/clock pairs, BL_EN, PWM; backlight rail; panel 3.3 V or 5 V supply", "Panel supply, backlight enable/PWM, connector seating, backlight fuse and boost rail; eDP HPD/AUX only on eDP; test known-good panel/cable.", "Dark screen with faint image = backlight circuit; no image/ext works = panel, cable, GPU; lines/flicker = cable/connector or panel."],
        ["PCIe (NVMe, GPU, Wi-Fi)", "TX/RX lanes, REFCLK, PERST#, power rails; link width/speed", "3.3 V/1.8 V rails, REFCLK, PERST# release, link width and speed in BIOS/OS; inspect slot/pins; try another slot/lane.", "Drive or GPU missing; link trains at x1/x2 or Gen1; AER/WHEA errors; slot power missing or PERST# stuck."],
        ["USB-C PD", "CC1/CC2 (BMC), VBUS 5/9/15/20 V, D+/D-, USB2, SuperSpeed pairs; port controller", "Negotiate with known-good charger and USB-C meter; inspect CC pins, port FPC, mux and PD controller; check 5 V then contract voltage.", "No charge, 5 V only, no display/alternate mode, or port dead. Bent CC/VBUS pins and damaged port controller are common."],
        ["JTAG / SWD / UART", "TCK/TMS/TDI/TDO, SWDIO/SWCLK, UART TX/RX; 1.8 V or 3.3 V logic", "Ground, reference voltage, clock activity, reset release; use level-matched probe. UART needs correct baud and crossover TX/RX.", "Bricked SoC/EC, no boot log, EC debug, chip recovery. Wrong voltage or contention on debug lines can damage the target."],
    ]
    out.append(make_table(buses, [92, 148, 146, 138], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=2.1, pad_h=3.7))
    out.append(S("USB-C PD and subsystem bring-up", None, size=13.0))
    pd = [
        ["Stage", "Expected behavior", "If it fails"],
        ["Attach and 5 V", "TCPC/port controller sees attach on CC1/CC2; VBUS rises to 5 V with current limit", "Check port/connector, CC lines, dead-short on VBUS, port controller supply and FPC."],
        ["PD negotiation", "BMC messages on CC exchange source/sink capabilities and a contract; source and sink agree on 9/15/20 V and current", "5 V only, no 20 V, or repeated attach/detach: inspect CC pins, cable, mux, PD firmware/config, and input protection."],
        ["Input path to charger", "Input FETs enable; adapter voltage reaches charger IC; ACOK/ACIN asserted to EC", "Voltage at jack but not at charger = blown fuse/FET/protection; check short on input rail before replacing."],
        ["Charger and battery", "Charger produces battery rail; EC enables charging; battery data/SMBus responds", "Known-good battery and adapter; check BMS data lines, charger enable, and battery connector pins."],
        ["System rails", "Always-on rails first, then EC/PMIC power-on handshake and S0 rails", "Work back from the first missing enable or PWRGD; isolate shorted branch before replacing a regulator."],
    ]
    out.append(make_table(pd, [104, 208, 212], font="TableSmall", first_col_bold=True, pad_v=2.3, pad_h=3.9))
    out.append(steps([
        "<b>Check the physical layer first.</b> Cracked connector joints, bent pins, corroded FPC pads, and open series resistors cause more bus faults than dead controllers. Measure continuity from the connector to the first component on the boardview.",
        "<b>Confirm levels and pull-ups.</b> An I2C/SMBus line that idles low or a 1.8 V bus with 3.3 V pull-ups causes intermittent or blocked traffic. Check the schematic for the correct rail before connecting a probe or programmer.",
        "<b>Use the scope to qualify.</b> Trigger on CS#, HPD, PERST#, or a PD BMC burst. Check rise time, clock frequency, and whether the line is held low by a short or by an active device. Do not assume a bus is idle because software sees no device.",
        "<b>Watch for bus contention.</b> Isolate devices on the bus by removing jumpers or sub-boards. One shorted slave can pull SDA/SCL low and take down every device on that segment; a split bus or ground short can mimic a bad controller.",
    ], two_col=True, font_size="small", space_before=2, space_after=2))
    out.append(callout("Boardview and scope cautions", "Do not use a logic probe or low-impedance meter on high-speed differential lanes (PCIe, eDP, SuperSpeed) while the board is powered; a shorted probe can damage the lane or SoC. For USB-C, use a USB-C power meter to verify the contract before blaming the board. PD negotiation is BMC on CC, not a resistive voltage divider; damaged CC pins or a liquid-damaged port controller often leave the board at 5 V only.", "warning", small=True, space_before=2, space_after=2))

    return out


# ---------------------------------------------------------------------------
# Chapter 10 — Mac firmware, DFU, command line, and hardware service
# ---------------------------------------------------------------------------
def mac_expert_pages(pages):
    out = [PageBreak(), ChapterHeader("10", "Mac Firmware, DFU & Command Line", "Apple silicon/T2 recovery, DFU revive vs restore, APFS/FileVault, and macOS diagnostics", "ch10")]

    # Page 1 — firmware and DFU
    out.append(S("Mac firmware and DFU: T2, Apple silicon, revive, restore", "mac_firmware", size=19))
    out.append(P("Identify the platform before choosing a recovery path: Intel without T2, Intel with T2, or Apple silicon. T2 Macs use bridgeOS and the Secure Enclave; Apple silicon uses a different boot chain, signed system volume, and paired firmware. Do not treat Intel startup-key habits as equivalent on Apple silicon.", "Lead"))
    models = [
        ["Class", "Recovery / diagnostics entry", "Firmware and reset model", "DFU path"],
        ["Intel, no T2", "Command+R local / Option+Command+R internet recovery; D diagnostics; Option startup manager", "NVRAM Option+Command+P+R; SMC Shift+Control+Option+Power; T Target Disk Mode", "Not a DFU/bridgeOS platform; repair via Recovery/Internet Recovery."],
        ["Intel with T2", "Command+R recovery; D diagnostics; Option startup manager", "Secure Enclave, encrypted SSD, camera, audio, Touch ID via T2. SMC: Power 10 s; then left Control+left Option+right Shift 7 s, add Power 7 s (desktop: AC off 15 s).", "Apple Configurator 2 DFU on a host Mac: revive or restore bridgeOS/T2 firmware."],
        ["Apple silicon", "Hold Power to startup options; Options > Continue = Recovery; Command+D = Diagnostics; Startup Security Utility in Recovery", "SMC auto-resets on restart; secure boot/Local Policy in Startup Security Utility; DFU for firmware.", "Apple Configurator 2 DFU on host Mac with Apple's model sequence; revive keeps data, restore erases."],
    ]
    out.append(make_table(models, [82, 170, 158, 114], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=2.0, pad_h=3.6))
    out.append(S("Revive and restore semantics", None, size=13.0))
    rv = [
        ["Operation", "What it does", "Data and limits"],
        ["Revive firmware", "Recovers/reinstalls firmware and bridgeOS (T2) or system firmware (Apple silicon) without intentionally erasing storage; Apple silicon needs a host Mac via DFU and may update paired firmware.", "Preserves data if it succeeds, not a data-recovery guarantee. Dead NAND, shorted rail, or PMIC fault still fails."],
        ["Restore firmware", "Erases and reinstalls firmware/storage; Apple silicon DFU restore or T2 bridgeOS/Mac restore to factory state.", "Erases all data. Require owner authorization and a verified backup or approved recovery plan."],
        ["Recovery reinstall / erase", "Recovery reinstall keeps user files in a normal reinstall; Disk Utility/Erase All Content erases. Startup Security Utility sets Secure Boot and external-boot policy.", "Reinstall needs network/space; erase is destructive and Activation Lock/MDM must be cleared. Record and restore lowered security policy."],
    ]
    out.append(make_table(rv, [104, 238, 182], font="TableTiny", first_col_bold=True, pad_v=2.1, pad_h=3.7))
    out.append(S("DFU / revive workflow", None, size=13.0))
    out.append(steps([
        "<b>Identify the exact model and platform.</b> Confirm Apple silicon vs T2 vs pre-T2 and use Apple's DFU key sequence/port and host requirements for that model. Do not borrow a sequence from another model.",
        "<b>Prepare host and enter DFU.</b> Use a supported Mac with current macOS and Apple Configurator; connect the target directly by data-capable USB-C to the required port, no hubs/docks, on AC power where required. Follow Apple's sequence and confirm DFU state in Configurator, not just USB enumeration. If absent, recheck cable, port, host version, and power before repeating.",
        "<b>Revive before restore; watch output.</b> Revive first when data matters; restore only with owner authorization or secured data. Record the exact Configurator error and step. Short rail, dead NAND, damaged USB-C/DFU path, or PMIC fault makes revive fail repeatedly; stop and diagnose hardware.",
        "<b>Verify after boot.</b> Confirm unlock, iOS/macOS boot, firmware/OS version, Activation Lock/MDM, and parts pairing state. Restore Startup Security/FileVault settings; test sleep/wake, Wi-Fi, audio, display, charging.",
    ], two_col=True, font_size="small", space_before=2, space_after=2))
    out.append(side_by_side(
        sidebar_box("Diagnostics and locks", [
            "Apple Diagnostics codes (ADP, NDD, PPF, VDH, etc.) are model-dependent: look up the exact code with the model identifier in Apple service docs and verify with measurements/known-good parts.",
            "FileVault needs the owner's key; Secure Enclave/T2 does not expose data through DFU. Activation Lock/MDM persist until owner/IT removes them; no bypass. Most Apple silicon models have fixed NAND: failed storage is board-level/Apple service.",
        ], "warning", width=250, label="Do not promise"),
        sidebar_box("What DFU does not fix", [
            "DFU repairs firmware, not PMIC/rails, dead NAND, cracked board, liquid corrosion, display/backlight, or Activation Lock.",
            "Abnormal rail/current draw or repeated DFU errors means hardware: stop repeating restore and diagnose the board.",
        ], "info", width=250, label="Limits"),
        left_w=250, gap=24, space_before=2, space_after=2,
    ))

    # Page 2 — macOS recovery command line
    out += [PageBreak(), S("macOS recovery command line: APFS, FileVault, startup and installers", "mac_cli", size=19)]
    out.append(P("Run hardware/volume operations from Recovery or from a known-good startup disk, not from the volume being repaired. Confirm disk identifiers with diskutil before any verb; disk numbers change with every boot. Sealed system volumes and Apple silicon security policy limit some commands, so verify what the current OS allows before promising a result.", "Lead"))
    cli = [
        ["Task", "Command examples", "Expert notes"],
        ["List and inspect volumes", "diskutil list<br/>diskutil apfs list<br/>diskutil info diskXsY", "Use BSD disk numbers (disk0, disk1s1), not /dev/disk by path guesses. Identify the APFS container, system volume, Data volume, VM, Preboot, Recovery, and any external disks."],
        ["Verify/repair APFS", "diskutil verifyVolume diskXsY<br/>diskutil repairVolume diskXsY<br/>diskutil verifyVolume diskX", "In Recovery, unmount the volume first when the tool requires it. Run verify on the container too. Never repair the volume you are booted from. Back up or image first if the volume mounts read-only or dismounts unexpectedly."],
        ["Unlock FileVault volume", "diskutil apfs list<br/>diskutil apfs unlockVolume diskXsY<br/>diskutil apfs unlockVolume diskXsY -stdinpassphrase", "Interactive prompt, -passphrase VALUE, or -stdinpassphrase. Use the owner's passphrase/recovery key. Locked volume shows Encryption: Locked; unlocking enables data rescue, not hardware repair."],
        ["APFS snapshots / Time Machine", "diskutil apfs listSnapshots diskXsY<br/>tmutil listlocalsnapshots /<br/>tmutil listbackups<br/>tmutil destinationinfo<br/>tmutil startbackup --block<br/>tmutil restore &lt;source&gt; &lt;destination&gt;", "Snapshots are not backups on the same failing disk. Mount/restore from another disk. tmutil restore writes to a destination; never restore over the only copy of data."],
        ["Disk images and restore", "hdiutil create -size 20g -type SPARSE -fs APFS -volname Test ~/test.sparseimage<br/>hdiutil attach -readonly -nobrowse file.dmg<br/>hdiutil convert -format UDRW -o out image.dmg<br/>asr restore --source &lt;src&gt; --target &lt;dst&gt; --erase", "Check asr help for your macOS version; Apple silicon restore/DFU behavior differs from Intel. hdiutil attach -readonly is for recovery; never write to a suspect image."],
        ["Startup / boot policy", "nvram -p<br/>csrutil status<br/>csrutil authenticated-root status<br/>spctl --status<br/>bless --mount /Volumes/Macintosh\\ HD --setBoot", "Apple silicon boot policy is set in Startup Security Utility/Recovery, not by legacy NVRAM tricks. bless is mainly Intel firmware startup selection. Record and restore security settings after service."],
        ["Installers / OS update", "softwareupdate --list<br/>softwareupdate --fetch-full-installer --full-installer-version &lt;version&gt;<br/>softwareupdate --install --all --restart", "Needs network and free space. Fetch installer to a working volume; normal Recovery reinstall keeps user data, erase/restore does not. Check compatibility before installing an OS on a customer Mac."],
        ["Power, sleep, and logs", "pmset -g<br/>pmset -g assertions<br/>pmset -g log<br/>system_profiler SPPowerDataType<br/>log show --last 30m --predicate 'process == \"kernel\"' --style compact<br/>log stream --predicate 'eventMessage CONTAINS \"panic\"'", "pmset assertions/logs show wake blockers and sleep/wake history. log show reads unified logs; collect sysdiagnose before rebooting if you need a full bundle."],
        ["Kernel and diagnosis bundle", "kmutil showloaded<br/>sysdiagnose -f ~/Desktop<br/>kextstat 2>/dev/null | head", "kmutil is the modern kext list; third-party kexts and system extensions can cause panics/audio/storage faults. sysdiagnose collects logs and configuration for deeper analysis."],
    ]
    out.append(make_table(cli, [92, 200, 212], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=1.4, pad_h=3.6))
    out.append(side_by_side(
        sidebar_box("APFS / FileVault rescue rules", [
            "An APFS container holds multiple volumes. Repairing the container is not the same as repairing one volume; inspect the whole container and all roles first.",
            "If First Aid reports a checksum/crypto error or keeps failing, stop. Image the unlocked volume to a known-good external disk and recover files before more writes.",
            "FileVault volume unlock needs the password or recovery key. A repair cannot bypass the Secure Enclave/T2 or recover lost keys.",
        ], "warning", width=250, label="Volume work"),
        sidebar_box("Firmware-mode traps", [
            "On Apple silicon, csrutil/bless/nvram behavior is not the same as Intel. Use Startup Security Utility and the DFU process when the boot policy or firmware is wrong.",
            "A macOS installer must match the Mac model and secure boot policy; an unsupported or unsigned installer may fail after download without explaining why.",
            "Recovery may mount the Data volume read-only or show the system as a sealed snapshot; do not assume the whole disk is writable.",
        ], "info", width=250, label="Apple silicon vs Intel"),
        left_w=250, gap=24, space_before=2, space_after=2,
    ))
    out.append(callout("fsck_apfs and raw-device commands", "Use diskutil verifyVolume/repairVolume first. Raw-device fsck_apfs is a last resort: target only an unmounted volume; a wrong identifier or write can destroy the file system. With pending hardware errors, image first, repair only the copy, and recover to a third disk.", "danger", small=True, space_before=2, space_after=2))

    # Page 3 — Mac hardware service
    out += [PageBreak(), S("Mac hardware service: power, display, battery, storage, locks", "mac_hardware", size=19)]
    out.append(P("Macs share PC fault-finding on denser boards with tighter part pairing. Identify the exact model/board, measure first, and treat locks and firmware as repair state; Apple silicon integrates CPU and RAM, and many models use fixed NAND.", "Lead"))
    hw = [
        ["Subsystem", "Failure signature", "Checks, mechanism and fix"],
        ["Power delivery / USB-C", "No boot, no charge, 5 V only, or reboot under load", "Measure USB-C PD contract with a known-good charger and USB-C meter: 5 V attach, then 9/15/20 V contract where supported. Check port/connector, CC pins, input protection, charger/PMIC rails and current-limited board supply. On Apple silicon, verify DFU/revive current behavior against a known-good board when available."],
        ["Battery and BMS", "Not charging, early shutdown, swelling, battery not recognized", "Use system_profiler SPPowerDataType (cycle count, condition, full-charge vs design capacity, charging state). Check battery connector, BMS data/SMBus lines, charger output, and gas-gauge communication. Install only a matched battery with the correct connector; stop for swollen cells and disconnect the battery before board work."],
        ["Display and backlight", "Dark image with faint image, flicker, lines, no backlight", "Confirm external display/HDMI behavior where available. For eDP/Intel and Apple silicon display paths, inspect panel connector/FPC, hinge area, backlight fuse, LED driver/boost enable and PWM. Test a known-good panel/cable; display assemblies and flex cables can be serialized/pairing-sensitive, so keep original parts and verify with Apple service tools."],
        ["Storage / NAND", "Question-mark folder, missing disk, slow or read-only volume", "Intel removable SSD models can be tested/replaced directly; most Apple silicon and many T2-era Macs use fixed NAND. Run Recovery Disk Utility and diskutil info, and use DFU revive/restore for firmware. Missing NAND/controller with good rails is a board-level or Apple service repair."],
        ["T2 / bridgeOS", "Boot loop, panic, Touch ID/Touch Bar/audio/camera failures after update", "T2 manages bridgeOS, encrypted SSD, camera, audio, and Touch ID. Record the panic/log, try supported Recovery, then DFU revive (restore erases). Check the host/cable/DFU sequence against Apple documentation; a hardware fault can make revive fail repeatedly."],
        ["Activation Lock / MDM", "Setup Assistant asks for Apple ID/password or remote management", "Owner must sign out of Find My/Activation Lock before service and remove MDM enrollment if the Mac leaves an organization. Check enrollment/profile state in Recovery/System Settings where accessible. Do not attempt bypass or serial spoofing; require the owner's proof and credentials."],
        ["Parts pairing / calibration", "Warning after display, battery, Touch ID, or camera replacement; missing features", "Newer Macs may require Apple System Configuration/Service Toolkit, calibration, or paired serialized parts for full function. Preserve original flexes/sensors/Touch ID boards, check the exact model's service guide, and disclose any non-genuine or unpaired part limitations."],
        ["Thermal / liquid / board damage", "Throttling, kernel panics, random shutdown, corrosion", "Inspect hinges, vents, fan (where fitted), heatsink contact, and battery swelling. Liquid damage: disconnect battery, remove shields, clean with 99% IPA/board cleaner, and inspect under magnification; corrosion under chips, PMIC, or NAND is often terminal. Underfilled packages need board-level service or board replacement."],
        ["Data and ownership", "No backup, FileVault/Activation Lock, business Mac", "Before any erase/restore, get the FileVault recovery key/password and an owner-authorized plan. A firmware restore is not data recovery; Apple silicon with dead NAND needs board-level recovery or specialized data-recovery service. Return the Mac with locks/security settings restored."],
    ]
    out.append(make_table(hw, [88, 140, 276], font="TableTiny", col_styles={0: "TableBoldSmall"}, pad_v=1.95, pad_h=3.6))
    out.append(steps([
        "<b>Verify model and firmware first.</b> Record model identifier/EMC or Apple silicon chip, OS version and last change. Check Recovery, Apple Diagnostics where available, and DFU state before opening; many boot faults are firmware or locks, not hardware.",
        "<b>Measure power in order.</b> Confirm PD contract at the port, then adapter/input rail, always-on supplies and PMIC rails. Use a current-limited supply for board work; never inject adapter voltage into a low-voltage rail. Compare diode readings with a known-good board or schematic.",
        "<b>Clear locks, then test everything before assembly.</b> Confirm Find My/Activation Lock is off and MDM is removed with owner/IT authorization. After display, battery or board work, test boot, charge/discharge, sleep/wake, Wi-Fi, Bluetooth, audio, camera, Touch ID, brightness/True Tone, all ports and thermals. Keep the battery disconnected during board isolation and use plastic cards/solvent on glued packs.",
    ], font_size="small", space_before=2, space_after=2))
    out.append(callout("Activation Lock, MDM, and parts pairing are not hardware faults", "Activation Lock is not fixed by a new board, DFU restore or serial change; the owner must remove Find My/Activation Lock and MDM. Replacing displays, batteries, Touch ID boards or cameras on newer Macs may require Apple calibration/pairing; disclose which features may be limited and document it. Stop and escalate for board warp, cracked PCB/substrate, burnt multilayer rails, heavy corrosion under chips, NAND, or PMIC, or data-critical failed NAND without a backup.", "warning", small=True, space_before=2, space_after=2))
    return out
