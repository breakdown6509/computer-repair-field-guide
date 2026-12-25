"""Deeper malware, network, stress-test, and intermittent-fault pages for Chapter 11."""
from guide_lib import (P, PageBreak, callout, codebox, make_table, side_by_side, sidebar_box,
    steps,
)
from content_start import S


def software_extra_pages(pages):
    out = []

    # Page 1 — deep malware removal
    out += [PageBreak(), S("Deep malware removal: browsers, services, and rootkits", "malware_deep", size=19)]
    out.append(P("Fast removal leaves scheduled tasks, WMI subscriptions, browser policies, filter drivers, or boot-chain tampering behind. Treat it as incident response: capture persistence evidence, decide whether trust can be restored, and reimage when kernel or identity compromise is present.", "Lead"))
    out.append(steps([
        "<b>Capture and contain.</b> Record autoruns, services/drivers, scheduled tasks, WMI subscriptions, browser extensions/PAC, proxy/WinHTTP, hosts/NRPT, TCP connections, and DNS cache. Isolate the NIC/Wi-Fi; image the disk when ransomware, legal, or forensic review is possible. Do not clean in place if domain credentials or admin sessions may be exposed.",
        "<b>Scan from an offline boot path.</b> Use Defender Offline or clean WinPE/rescue media; for bootkits verify UEFI Secure Boot/DBX, ESP contents, and firmware integrity. Scanning from the compromised OS cannot be trusted after kernel-level code executes.",
        "<b>Audit persistence mechanically.</b> Autoruns (logon, services, drivers, scheduled tasks, WMI subscriptions, AppInit/DLLs, shell extensions, print monitors, LSP), Task Scheduler XML, service/driver signatures, WMI __EventFilter/__EventConsumer bindings, IFEO/AppInit keys, and startup folders. Remove by exact path/hash, not by name.",
        "<b>Audit identity and network controls.</b> Check local users/SID/group membership, LSA secrets/SSP, SSH authorized_keys, RDP/remote tools, SMB shares, certificate stores (Root/My), browser policies/extensions, and DNS/proxy configuration. Reset credentials from a clean device and revoke sessions/tokens for cloud or business accounts.",
        "<b>Decide trust and rebuild.</b> Kernel rootkit, boot-chain tamper, SSP modification, or confirmed credential theft means wipe ESP/OS and reinstall from official media; restore data only after offline scanning. For user-mode adware/PUP, targeted removal is valid only after persistence is gone and Defender/updates stay healthy across reboots and reconnects.",
    ], space_before=0, space_after=6, pad_v=17.8))
    out.append(side_by_side(
        sidebar_box("Ransomware containment", [
            "Disconnect NIC/Wi-Fi and removable/synced storage; do not shut down if memory capture is needed, unless encryption is still spreading.",
            "Image the drive before cleanup; keep the original for decryptor evolution or legal/insurance review.",
            "Restore only from an offline, verified backup after rebuilding the OS and closing the initial-access vector.",
            "Do not pay; engage an incident responder for business, medical, or regulated data and preserve chain of custody.",
        ], "danger", width=250, label="Containment", pad_v=24),
        sidebar_box("Trust restoration gates", [
            "Secure Boot/DBX and ESP match a known-good baseline; firmware is updated from OEM media.",
            "No unknown drivers, services, scheduled tasks, WMI consumers, LSPs, or browser policies remain after reboot.",
            "Defender/EDR updates and full offline scan pass; no re-infection across reconnect and reboot.",
            "Credentials rotated, 2FA enforced, exposed sessions revoked from a clean device.",
        ], "tip", width=250, label="Before reconnect", pad_v=24),
        left_w=250, gap=24, space_before=6, space_after=6,
    ))
    out.append(callout("Proof of clean", "Two independent offline/online scans, a persistence diff against the captured baseline, clean UEFI/ESP state, and a reboot + reconnect with no returning indicators. Recurrence after clean boot or any kernel/SSP anomaly is grounds for reimage, not another cleanup pass.", "info", small=True, space_before=6, space_after=2, pad_v=15))

    # Page 2 — network diagnostics
    out += [PageBreak(), S("Network diagnostics: adapter, path, DNS, MTU and Wi-Fi", "network_deep", size=18.5)]
    out.append(P("Separate layer-1/2 faults from IP, DNS, and transport faults with measurements. Record adapter link speed/duplex, route metrics, resolver answers, and MTU behavior before resetting any stack; a reset erases evidence and can break VPN/filter drivers.", "Lead"))
    out.append(codebox([
        "Get-NetAdapter | Format-Table Name,InterfaceDescription,Status,LinkSpeed,DriverVersion",
        "Get-NetIPConfiguration -Detailed; Get-NetRoute -AddressFamily IPv4 | Sort RouteMetric",
        "Get-NetAdapterStatistics; Get-NetAdapterAdvancedProperty -DisplayName '*Offload*','*RSC*','*Checksum*' ",
        "Resolve-DnsName host.example -Type A -DnsOnly; Resolve-DnsName host.example -Server 1.1.1.1",
        "ping -f -l 1472 -n 4 host.example",
        "netsh wlan show interfaces; netsh wlan show networks mode=bssid",
        "netsh int tcp show global; netsh int ipv4 show dynamicport tcp",
    ], label="Adapter, route, DNS and MTU evidence (admin PowerShell/Command Prompt)", small=True, space_before=12, space_after=6))
    out.append(steps([
        "<b>Link layer first.</b> For Ethernet, confirm 1/2.5/10 Gbps negotiation and full duplex; 100 Mbps on a gigabit link points to a bad pair, cable category, or port. Check switch port errors/counters and replace patch cords before touching TCP settings.",
        "<b>Adapter and driver plane.</b> Compare NIC driver/firmware versions, power management (EEE, Green Ethernet, selective suspend), offload settings (LSO, RSC, checksum), and PCIe slot/link. Disable offloads only as a controlled test; record which setting changed the behavior.",
        "<b>IP and routing.</b> Two adapters with overlapping subnets, VPN routes, or a lower-metric virtual adapter can black-hole traffic. Check Get-NetRoute, IPv4 interface metrics, duplicate IP conflicts, DHCP vs static configuration, and whether the default gateway is reachable on the intended interface.",
        "<b>DNS path.</b> Compare resolver answers from the adapter DNS and a public resolver; check NRPT, split DNS over VPN, hosts file, DoH settings, and DNS cache. NXDOMAIN/SERVFAIL on one resolver but not the other isolates DNS rather than internet reachability.",
        "<b>MTU and TCP behavior.</b> A DF-bit ping with 1472 bytes of payload (1500-byte packet minus 28-byte IP/ICMP headers) exposes PMTUD black holes; test 1464/1452 for PPPoE/VPN overhead. Check TCP global settings, receive window scaling, autotuning level, and ephemeral port exhaustion under load.",
        "<b>Wi-Fi radio.</b> Read signal/noise, channel width, band, BSSID, retry and receive rates from netsh wlan show interfaces. Overlapping APs/BSSs on the same channel, 2.4 GHz congestion, DFS events, or band steering explain drops that Ethernet does not reproduce. Check AP logs or a Wi-Fi analyzer before changing the adapter.",
        "<b>Reset only with proof.</b> After capture and logs show the OS stack or a filter driver is the fault, run netsh winsock reset / int ip reset and reboot. Reinstall or roll back the NIC driver and check VPN/firewall LSPs; never reset as the first diagnostic step.",
    ], space_before=6, space_after=6, pad_v=13.9))
    out.append(callout("Cabling and physical-layer rules", "A link light only proves continuity on the active pair set. A cable with an open/short pair can negotiate 100 Mbps or pass short pings and fail under load. Verify with a cable tester/TDR, confirm T568A/B termination and bend radius, keep data cables away from power runs, and confirm PoE budget if the switch powers a phone/AP/camera.", "info", small=True, space_before=6, space_after=2))

    # Page 3 — stress test and burn-in
    out += [PageBreak(), S("Stress test and burn-in after a repair", "stress_testing", size=19)]
    out.append(P("A boot is not validation. Run a workload that stresses the planes you touched, log clocks, temperatures, voltages and errors, and compare against the model's limits. Stop at the first WHEA event, shutdown, driver reset, or thermal limit; do not push through an error to finish a test.", "Lead"))
    tests = [
        ["Subsystem", "Tool", "What a pass looks like"],
        ["CPU and cooling", "Prime95 Small FFTs or OCCT CPU for 15–30 minutes", "No errors, no shutdowns, no throttling below expected all-core clocks. CPU package temperature below about 90–95 °C; lower is better."],
        ["Memory", "MemTest86 (bootable) 4 passes, or Windows Memory Diagnostic", "Zero errors. Four passes of MemTest86 is the baseline; run longer if errors are suspected. Test one stick at a time when faults appear."],
        ["GPU and VRAM", "FurMark, OCCT 3D, or a game loop for 15–30 minutes", "No artifacts, driver resets, or crashes. GPU hotspot stays within the model's vendor limit (log it; do not assume one threshold); fans ramp normally."],
        ["Storage", "CrystalDiskMark plus a full surface/error scan (HD Tune or vendor tool) on HDD", "Read/write speeds near the model spec, SMART clean, full surface scan with no bad blocks. Do not run destructive write tests on the owner's data drive."],
        ["PSU and power", "HWiNFO64 logging while CPU+GPU load together; switch sleep/wake", "Rails stable, no random resets, no coil whine change, wakes from sleep. If it resets under combined load, test a known-good PSU."],
        ["Battery and display", "Battery report, charge/discharge, dead-pixel test, Wi-Fi throughput", "Battery report matches measured runtime (design vs full-charge capacity, cycle count); display has no lines/stuck pixels; Wi-Fi sustains throughput without drops."],
    ]
    out.append(make_table(tests, [92, 158, 274], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=10.0, pad_h=3.9))
    out.append(steps([
        "<b>Log the baseline.</b> Record idle/load temperatures, clocks, fan speeds, and voltage rails with HWiNFO64; resolve Device Manager error codes before starting.",
        "<b>Exercise one plane at a time.</b> CPU, then memory, then GPU/VRAM, then combined load. Separate tests isolate the failing plane; combined load is only final validation with adequate cooling.",
        "<b>Log errors, not only temperatures.</b> Any WHEA event, bug check, TDR, or benchmark failure fails the repair even if video stays up. Record the exact test, timestamp, and event ID.",
        "<b>Exercise power transitions.</b> Cycle sleep/wake, reboot, lid close/open, AC attach/remove, Wi-Fi reconnect, and audio. These hit driver and firmware paths that stress tests miss.",
        "<b>Finish with data and cleanup.</b> Confirm all user files open, remove your tools and test files, restore the BIOS/OC profile to the customer baseline, and document parts and tests.",
    ], space_before=6, space_after=6, pad_v=12.0))
    out.append(callout("Stress envelope", "A stress test must stay inside the platform's design envelope: CPU/GPU power limits, VRM capability, cooling capacity, and PSU transient headroom. On a stock low-wattage office PC, skip long dual-load burn-ins; use a realistic workload plus power-transition tests and SMART/PCIe error checks. Pushing past design limits creates failures instead of revealing them.", "tip", small=True, space_before=6, space_after=2))

    # Page 4 — intermittent faults
    out += [PageBreak(), S("Intermittent faults: isolate by trigger", "intermittent_faults", size=19)]
    out.append(P("An intermittent fault needs a reproducible trigger or a measured state at failure. Classify by power state, load, thermal state, mechanical flex, or one driver/device, change one variable per test, and keep a timestamped log that includes the last change and any event IDs.", "Lead"))
    inter = [
        ["Trigger or pattern", "Most likely causes", "Tests in order"],
        ["Fails only on cold boot, then works after retry", "Power supply, cold board joint, failing battery/CMOS cell, RAM seating", "Drain power and test with known-good PSU/adapter; reseat RAM; check CMOS coin cell; warm/cold test; inspect DC jack."],
        ["Shuts down under gaming or heavy load", "PSU, GPU power cable/12VHPWR, heat, overclock, VRAM", "Check temps/fan curve; reseat PSU/GPU cables; load test with known-good PSU; undo OC; test GPU in another PC."],
        ["Blue screens after sleep or wake", "GPU/chipset/network driver, Fast Startup, USB device", "Update drivers; powercfg /lastwake; disable Fast Startup; unplug USB devices; disable Wake-on-LAN."],
        ["Freezes at random, fan loud, no blue screen", "Overheating, SSD firmware, RAM, loose cable, power", "Watch HWiNFO64 log; check SMART/firmware; test RAM; reseat connectors; test PSU."],
        ["Fails when moved or lid flexes", "DC jack or its board connection, display cable, loose SSD/RAM, hinge cable", "Wiggle test while watching power/image; open lid; inspect cable; reseat connectors; check jack and board contacts."],
        ["Wi-Fi drops only on one network or room", "Signal/channel, power saving, driver, router", "Try another band/AP; disable adapter power saving; update driver; test wired; Wi-Fi analyzer."],
        ["USB devices disconnect/reconnect", "Port/cable, power saving, hub, driver, front-panel wiring", "Try rear port/direct connection; disable selective suspend; test another cable; check motherboard USB header."],
        ["Crashes in one game or app only", "GPU driver, game/anti-cheat, RAM/OC instability, VRAM", "Verify game files; clean-install GPU driver; undo OC; test another game; run MemTest86 and GPU stress."],
    ]
    out.append(make_table(inter, [128, 160, 236], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=12.0, pad_h=3.8))
    out.append(callout("Capture crash evidence, not a screenshot", "Set CrashControl AutoReboot=0 and CrashDumpEnabled=2 or 7; size the pagefile or set a dedicated DumpFile. Confirm Event 1001 records the dump path, then correlate its timestamp with System events. For live hangs, copy C:\\Windows\\LiveKernelReports\\*.dmp (including subfolders) before overwrite.", "info", small=True, space_before=12, space_after=2))
    out.append(side_by_side(
        sidebar_box("Structured fault log", [
            "Timestamp, uptime, ambient temperature, and power source.",
            "Trigger: cold boot, load, sleep/wake, lid flex, specific device/app.",
            "Measured state at failure: rail/current, temperature, event IDs.",
            "Last change: driver, update, part, BIOS, or liquid exposure.",
            "Result of each single-variable test; keep one line per event.",
        ], "info", width=250, label="Fault log"),
        sidebar_box("Substitute by measured plane", [
            "Power: known-good PSU/adapter and battery; measure rails under load.",
            "Memory: one known-good module in control slot; rerun MemTest86.",
            "Storage: boot rescue media; check SMART/NVMe logs before swap.",
            "Video/board: alternate output or slot after rail and link checks.",
            "Change one plane per test; a fault that follows the part is confirmed.",
        ], "tip", width=250, label="Isolation plan"),
        left_w=250, gap=24, space_before=10, space_after=3,
    ))
    return out
