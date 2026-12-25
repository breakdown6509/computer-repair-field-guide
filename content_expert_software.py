"""Chapter 11 — Advanced Software, Network and Security (expert pages)."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, codebox, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S


def software_expert_chapter(pages):
    out = [PageBreak(), ChapterHeader("11", "Advanced Software, Network & Security",
                                      "UEFI bootkits, packet capture, ETW/WPR tracing, driver/pool faults, and deep forensics",
                                      "ch11")]

    # ------------------------------------------------------------------
    # Page 1 — UEFI bootkits, rootkits, deep security forensics
    # ------------------------------------------------------------------
    out += [
        S("UEFI bootkits, rootkits, and deep security forensics", "security_deep", size=18.5),
        P("A bootkit owns the firmware or boot chain before Windows starts; a rootkit hides in kernel, drivers, or "
          "firmware. Verify trust from firmware to Winlogon, enumerate persistence offline, preserve evidence, "
          "and rebuild when the chain or kernel is compromised.", "Lead"),
    ]

    boot_rows = [
        ["Check", "Command / tool", "Evidence of compromise"],
        ["Secure Boot and boot policy", "msinfo32; Confirm-SecureBootUEFI; bcdedit /enum \"{current}\"", "Secure Boot off or setup mode; nointegritychecks or testsigning Yes; unsigned bootmgfw/winload."],
        ["EFI System Partition", "mountvol S: /S; dir /a S:\\EFI\\Microsoft\\Boot", "Extra .efi loaders, unusual folders, wrong bootmgfw hash, altered BCD."],
        ["NVRAM boot entries", "bcdedit /enum firmware; UEFI shell; efibootmgr", "Unknown entry first, BootNext changed, injected loader path."],
        ["SPI / firmware state", "Vendor verify/reflash or known-good SPI dump and hash", "Unexpected version or downgrade, modified region, missing ME/EC update."],
    ]
    out.append(make_table([["Check", "Command / tool", "Evidence of compromise"]] + boot_rows[1:], [96, 160, 256],
                          font="TableSmall", first_col_bold=True, pad_v=2.15, pad_h=4.0))

    persist_rows = [
        ["Location", "Inspect", "Notes"],
        ["Run / RunOnce (HKLM, HKCU, Wow6432Node)", "Autoruns; reg query", "User-writable path hidden by PATH or quotes."],
        ["Services and kernel drivers", "sc query type= service; Autoruns; Event 7045/4697", "Unsigned or user-path driver; recently installed service."],
        ["WMI EventSubscription", "Get-CimInstance -Namespace root\\subscription -ClassName __EventFilter; Get-CimInstance -Namespace root\\subscription -ClassName CommandLineEventConsumer", "Fileless trigger at logon or interval; none on a clean endpoint."],
        ["Scheduled tasks", "schtasks /query /fo csv /v; Get-ScheduledTask", "Hidden SYSTEM task, encoded PowerShell, user-dir binary."],
        ["COM hijack", "Autoruns; InprocServer32 / LocalServer32 orphans", "Missing CLSID or CLSID pointing into AppData or Temp."],
        ["Winlogon, IFEO, AppInit", "Winlogon key; IFEO Debugger values", "Changed Shell/Userinit; AppInit_DLLs; Debugger on a system binary."],
        ["LSA, print, shell extensions", "Control\\Lsa; Get-PrinterDriver; shell handlers", "Malicious SSP, print processor DLL, extension in user path."],
    ]
    out.append(make_table([["Location", "Inspect", "Notes"]] + persist_rows[1:], [132, 234, 146],
                          font="TableSmall", first_col_bold=True, pad_v=2.15, pad_h=4.0))

    out.append(steps([
        "<b>Preserve evidence.</b> Photograph the screen, export event logs, and image the disk for incidents. Do not boot the original install repeatedly or let tools overwrite logs.",
        "<b>Boot clean media.</b> Scan offline with Defender Offline or WinPE/Linux; compare the mounted ESP and system files against a known-good hash baseline.",
        "<b>Audit the boot chain.</b> Check Secure Boot, DB/DBX/KEK/PK where available, firmware version, boot order, BCD, ESP contents, and boot-file signatures.",
        "<b>Enumerate persistence.</b> Load SOFTWARE and SYSTEM hives offline with Autoruns, or verify signer and parent process live. Pull Security events 4624/4625/4672/4688/4697/4720/4732/1102 and System 7045.",
        "<b>Verify drivers.</b> sigcheck -h -e -s -nobanner over System32\\drivers; inspect load order. Use Driver Verifier only on a suspect set, never all drivers on a production PC.",
        "<b>Clean or rebuild, then restore trust.</b> Remove confirmed persistence, reset policies and browser extensions, rotate credentials from a clean device. On bootkit, unsigned kernel driver, unknown SSP, or altered firmware: reflash BIOS/EC, restore vendor keys, rebuild ESP with bcdboot, re-enable BitLocker with a new escrowed key.",
    ], two_col=True, font_size="small", space_before=2, space_after=2))

    out.append(codebox([
        "Confirm-SecureBootUEFI ; bcdedit /enum \"{current}\"",
        "Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4624,4625,4672,4688,4697,4720,4732,1102} -MaxEvents 2000",
        "sigcheck -h -e -s -nobanner C:\\Windows\\System32\\drivers",
    ], "Boot-chain and log triage (admin PowerShell / WinPE)", small=True, space_before=2, space_after=2))


    # ------------------------------------------------------------------
    # Page 2 — Packet capture and TLS diagnostics
    # ------------------------------------------------------------------
    out += [
        PageBreak(),
        S("Packet capture and TLS diagnostics: pktmon, netsh trace, Wireshark", "network_capture", size=18.5),
        P("Capture at the narrowest point that still sees the failure. pktmon is built into Windows and captures "
          "at the NIC and protocol layers; netsh trace adds providers and scenarios. Convert ETL to pcapng, then "
          "let Wireshark prove retransmits, resets, DNS failures, or TLS alerts instead of guessing from ping.", "Lead"),
    ]
    out.append(codebox([
        "pktmon list",
        "pktmon filter remove",
        "pktmon filter add -p 443",
        "pktmon start --capture --pkt-size 128 --file-name C:\\capture.etl",
        "pktmon stop",
        "pktmon etl2pcap C:\\capture.etl -o C:\\capture.pcapng",
        "netsh trace start capture=yes scenario=netconnection tracefile=C:\\netsh.etl maxsize=512 filemode=circular overwrite=yes",
        "netsh trace stop",
        "curl.exe -vk --tlsv1.2 https://host.example/ -o NUL",
        "echo Q | openssl s_client -connect host.example:443 -servername host.example -showcerts -brief",
        "Resolve-DnsName host.example -Type A -DnsOnly -Server 1.1.1.1",
    ], "pktmon, netsh trace, and TLS probes (admin Command Prompt / PowerShell)", small=True, space_before=0, space_after=3))

    cap_steps = [
        "<b>Define one flow.</b> Get the local IP, server IP, port, and exact time from the user. Add a pktmon filter for the server port or address so the ETL stays small; remove old filters first.",
        "<b>Capture both ends when possible.</b> A capture on the client and on the server or gateway separates loss on the LAN/WAN from a server-side reset. On Wi-Fi, also check signal, band, and retry rate.",
        "<b>Read TCP evidence.</b> In Wireshark filter on <b>tcp.analysis.retransmission</b>, <b>tcp.analysis.duplicate_ack</b>, <b>tcp.flags.reset == 1</b>, and <b>tcp.analysis.zero_window</b>. Resets from the client point to a local app or filter; resets from the server point to the service, LB, or middlebox.",
        "<b>Check DNS and path.</b> Compare <b>Resolve-DnsName</b> against a public resolver with <b>-Server</b>. Filter <b>dns.flags.rcode != 0</b>; check VPN split DNS, hosts file, and DoH bypassing local DNS. Test MTU with <b>ping -f -l 1472</b>; a PMTUD black hole stalls large TLS handshakes after ClientHello.",
        "<b>Diagnose TLS.</b> Match ClientHello and ServerHello (SNI, ALPN, version, cipher), then inspect Certificate, ServerHelloDone, alerts. <b>openssl s_client</b> and <b>curl.exe -vk</b> show the chain and alert first-hand. A correct chain from the client but an alert from a middlebox points to TLS inspection, captive portal, or proxy.",
        "<b>Check SChannel and WLAN logs.</b> Event IDs 36871, 36874, and 36888 in System show credential/TLS fatal errors and alert codes. <b>netsh wlan show interfaces</b> shows signal, receive rate, and channel; <b>netsh wlan show wlanreport</b> writes a session report. Reset only after the capture proves no hardware or path fault.",
    ]
    out.append(steps(cap_steps, space_before=1, space_after=2))

    diag_rows = [
        ["Symptom", "Capture evidence", "Likely cause and next test"],
        ["TLS handshake stalls during server flight", "Repeated ClientHello retransmits or missing large ServerHello/Certificate segments; small pings pass, ICMP frag-needed absent", "MTU/PMTUD black hole, proxy, or broken middlebox. Confirm with ping -f -l; test TCP 443 with openssl s_client."],
        ["Browser TLS error on one site only", "TLS alert (handshake_failure, protocol_version, unknown_ca) in ServerHello", "Server chain/cipher, expired cert, or local TLS policy. Check date, SChannel events, and openssl chain; test another network."],
        ["TLS fails on every HTTPS site", "Client sends ClientHello; local reset or immediate alert", "Proxy/PAC, TLS-inspecting AV, Winsock LSP, or clock. Check netsh winhttp show proxy, hosts, date/time, and Winsock catalog."],
        ["Slow transfer, no errors in apps", "Retransmissions, duplicate ACKs, zero window, reduced TCP window", "Loss, duplex mismatch, Wi-Fi retries, or receiver bottleneck. Test wired, check switch port errors and NIC offload/checksum settings."],
        ["Intermittent DNS failures", "NXDOMAIN/SERVFAIL, no response to resolver", "VPN split DNS, stale cache, forwarder, or DoH conflict. Test Resolve-DnsName with -Server; flush cache and compare DNS servers."],
        ["Port or socket errors under load", "Many TIME_WAIT or CLOSE_WAIT, failed binds, ephemeral port range exhausted", "App connection leak or short dynamic port range. Check Get-NetTCPConnection -State TimeWait and netsh int ipv4 show dynamicport tcp."],
    ]
    out.append(make_table([["Symptom", "Capture evidence", "Likely cause and next test"]] + diag_rows[1:], [104, 152, 256],
                          font="TableSmall", first_col_bold=True, pad_v=2.15, pad_h=4.0))
    out.append(callout("Wireshark filters worth keeping", "<b>tls.handshake.extensions_server_name</b> finds SNI; <b>tls.alert_message</b> shows fatal alerts; <b>dns.flags.rcode != 0</b> finds DNS errors; <b>icmp.type == 3 && icmp.code == 4</b> shows fragmentation-needed; <b>tcp.port == 443 && tcp.len > 0</b> hides pure ACKs. Save the pcapng and the exact local/remote addresses with the job notes.", "tip", small=True, space_before=2, space_after=2))

    # ------------------------------------------------------------------
    # Page 3 — Performance tracing
    # ------------------------------------------------------------------
    out += [
        PageBreak(),
        S("Performance tracing: WPR/WPA, ETW, pool leaks and DPC/ISR", "performance_deep", size=19),
        P("Use ETW when Task Manager cannot name the cause. Capture a short trace that reproduces the fault, check "
          "for lost events, and correlate CPU, disk, pool, power, and driver latency on one timeline. WPR profiles "
          "keep the trace bounded; a narrow provider set gives cleaner data than an all-provider capture.", "Lead"),
    ]
    out.append(codebox([
        "wpr -cancel",
        "wpr -start CPU -start DiskIO -start FileIO -start Pool -filemode",
        "wpr -stop C:\\perf\\trace.etl",
        "wpa C:\\perf\\trace.etl",
        "logman create trace NetTrace -p Microsoft-Windows-NDIS-PacketCapture -o C:\\perf\\net.etl -ets",
        "logman stop NetTrace -ets",
        "tracerpt C:\\perf\\net.etl -o C:\\perf\\net.csv -of CSV",
        "powercfg /energy /duration 60 /output C:\\perf\\energy.html",
        "powercfg /sleepstudy /output C:\\perf\\sleepstudy.html",
        "poolmon -b",
    ], "WPR, ETW and power traces (admin Command Prompt; WPA from ADK)", small=True, space_before=0, space_after=3))

    perf_rows = [
        ["Metric or symptom", "Tool / log", "What to prove"],
        ["DPC / ISR latency, audio or input stutter", "LatencyMon; WPR CPU; WPA DPC/ISR Duration", "Named driver with longest DPC/ISR routine. Update, roll back, or disable the device; do not tune latency by registry guesswork."],
        ["CPU saturation or throttling", "WPR CPU; WPA CPU Usage (Sampled); HWiNFO64 log", "Per-core load, frequency, ready threads, thermal/power limit. Separate real CPU demand from one spinning thread or core parking."],
        ["Disk latency or stalls", "WPR DiskIO + FileIO; WPA; Resource Monitor; perf counters", "disk sec/read, sec/write, queue length, per-file latency, StorPort resets. Check SSD firmware, write cache, power state, and cable/slot."],
        ["Pool leak or growing nonpaged pool", "Poolmon; WPR Pool; WPA Pool; WinDbg !poolused", "One tag growing under load; map with strings + WDK pooltag.txt; Special Pool or Driver Verifier targets the suspect."],
        ["Memory pressure or cache growth", "RAMMap; WPA VirtualAllocation + ResidentSet; Resource Monitor", "Commit charge vs working set vs standby/modified list. Standby cache is not a leak; check hard faults, paging, and compression."],
        ["Modern Standby drain or bad sleep", "powercfg /sleepstudy; powercfg /requests; powercfg /lastwake", "Top activators, device energy usage, session duration, and wake source. Check NIC, audio, USB, and firmware power settings."],
    ]
    out.append(make_table([["Metric or symptom", "Tool / log", "What to prove"]] + perf_rows[1:], [118, 150, 244],
                          font="TableSmall", first_col_bold=True, pad_v=2.15, pad_h=4.0))

    perf_steps = [
        "<b>Baseline and reproduce.</b> Record idle values, then run the exact workload that fails. A trace without the reproducer only shows normal behavior. Note the clock time when the symptom starts.",
        "<b>Start clean.</b> Run <b>wpr -cancel</b> first. Use WPR profiles in memory mode for short captures; add <b>-filemode</b> for long traces or boot. Disable high-volume providers (packet capture, verbose NDIS) unless network is the subject.",
        "<b>Check trace health.</b> In WPA, inspect lost events and dropped buffers before trusting gaps. If events were lost, shorten the capture, remove extra providers, or add buffers with logman (<b>-nb 16 256</b>).",
        "<b>Correlate the stack.</b> Load CPU, DiskIO, and Pool on one timeline, zoom to the stall, and read the stack under the spike. Cross-check System/Application events (WHEA, StorPort, NDIS, Kernel-Power, disk).",
        "<b>Attack the dominant wait.</b> Driver DPC: update/roll back that driver or test a known-good device. Disk: firmware, slot, cable, power state. Pool: target the owning tag with Driver Verifier Special Pool, then <b>verifier /reset</b> from WinRE if boot fails.",
        "<b>Verify with the same workload.</b> Repeat the capture under identical conditions. You need the spike, queue, or leak to disappear; a task-manager graph that looks faster is not proof.",
    ]
    out.append(steps(perf_steps, space_before=2, space_after=2))

    out.append(side_by_side(
        sidebar_box("Pool tag to driver", [
            "Use <b>poolmon -b</b> (matching Windows Driver Kit build) or WPR Pool. Sort by bytes and watch one tag grow during the reproducer.",
            "Pool tags are four characters, not always stored as plain text. Use <b>strings</b> on the suspect .sys with the WDK <b>pooltag.txt</b>, or WinDbg <b>!poolused 4</b> / <b>!poolused 2</b> on a dump.",
            "Confirmation: Driver Verifier with Special Pool and Pool Tracking on one suspect driver. Do not enable all drivers on a customer PC.",
            "If boot fails after Verifier, run <b>verifier /reset</b> or <b>verifier /bootmode resetonbootfail</b> from WinRE.",
        ], "info", width=250, label="Pool leaks"),
        sidebar_box("ETW discipline", [
            "ETW is buffered per CPU. Lost events appear in WPA event statistics; a starved buffer looks like a gap, not a fix.",
            "Capture to local disk, not a slow USB stick or network share. Leave enough free space for the ETL.",
            "Close other capture tools (Procmon, Wireshark, pktmon) unless they are the subject; overlapping providers add noise.",
            "Keep the ETL, the WPA profile, and a short note of the workload and timestamps in the job record.",
        ], "warning", width=250, label="Capture quality"),
        left_w=250, gap=24, space_before=2, space_after=2,
    ))

    return out
