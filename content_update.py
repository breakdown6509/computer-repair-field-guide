"""Chapter 6 - Windows Servicing & Update Errors (expert edition)."""
from guide_lib import (Anchor, ChapterHeader, P, PageBreak, callout, codebox, make_table,
    side_by_side, sidebar_box, steps,
)
from content_start import S, pg


def chapter_update(pages):
    out = [PageBreak(), ChapterHeader("06", "Windows Servicing & Update Errors", "CBS and update-agent diagnostics, error-code tables, setup logs, rollback analysis, and manual package surgery", "ch06")]
    out += [
        P("Classify before changing services or caches: component store/CBS, pending transaction, agent state, endpoint/TLS/policy, driver rollback, or package applicability. The code prefix narrows the plane; CBS.log, Get-Packages, event logs, and SetupDiag name the failure.", "Lead"),
        S("Servicing stack diagnostics: logs, packages and component store", "wu_advanced", size=18.5),
    ]
    out.append(steps([
        "<b>Pin the exact baseline.</b> Record edition/build/UBR (winver), KB number and failure phase from Update history, and the exact error code. Export the last Setup and System events before any retry so timestamps line up with CBS/DISM logs.",
        "<b>Read the logs, not the dialog.</b> Check <b>CBS.log</b> for the failing package identity and HRESULT, <b>dism.log</b> for source/store errors, and Windows Update events in <b>Setup</b>/<b>System</b> (0x8024 agent, 0x80072 endpoint, 0x800F store, 0xC1900101 rollback). Run <b>Get-WindowsUpdateLog</b> when agent traces are needed.",
        "<b>Check component-store health.</b> Run <b>DISM /Online /Cleanup-Image /CheckHealth</b>, then <b>/ScanHealth</b> and <b>/RestoreHealth</b>. If online repair fails, mount matching install.wim/ESD and use <b>/Source:wim:X:\\sources\\install.wim:INDEX /LimitAccess</b> with the edition index from <b>DISM /Get-WimInfo</b>. Finish with <b>sfc /scannow</b> and clear the CBS corruption flag only by a successful repair.",
        "<b>Inspect pending transactions.</b> <b>dism /Online /Get-Packages /Format:Table</b> and <b>Get-WindowsPackage -Online</b> show Install/Uninstall Pending and Superseded states. Match the package in CBS.log before removal. Stuck transactions may need offline <b>/Cleanup-Image /RevertPendingActions</b> from WinRE; never delete pending.xml blindly.",
        "<b>Check servicing-stack and policy state.</b> A servicing stack older than the cumulative update causes 0x800F errors; install the latest SSU prerequisite first. Check WSUS/Intune/MDM policies (<b>UseWUServer</b>, WUServer URL, DoNotConnectToWindowsUpdateInternetLocations), Delivery Optimization, and service start types for wuauserv, bits, cryptsvc, TrustedInstaller, DoSvc, and WaaSMedicSvc.",
        "<b>Reset the agent only after preserving logs.</b> Stop dependent services, rename <b>SoftwareDistribution</b> and <b>catroot2</b>, restore start types, clear WinHTTP proxy/DNS only if the endpoint is faulty, and let the agent rebuild its datastore. This fixes agent/database corruption, not a corrupt store or driver rollback.",
        "<b>Install the exact package manually when the agent is broken.</b> Download the matching .msu/.cab from the Microsoft Update Catalog for architecture/build, install SSU first if required, then <b>DISM /Online /Add-Package /PackagePath:</b>. Verify with <b>Get-HotFix</b>/winver and check setup events for 0x800F/0x8007.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    ev = [
        ["Artifact", "Location", "What to extract"],
        ["CBS.log / DISM.log", "C:\\Windows\\Logs\\CBS, C:\\Windows\\Logs\\DISM", "Failing package identity, HRESULT, missing source, component store corruption, SSU errors."],
        ["Update events", "Event Viewer: Setup / System; Get-WinEvent; Get-WindowsUpdateLog", "Agent error code, endpoint/proxy/TLS failure, download/install phase, correlation timestamp."],
        ["Setup logs", "C:\\$WINDOWS.~BT\\Sources\\Panther, C:\\Windows\\Panther", "setupact.log, setuperr.log, SetupDiagResult.log for feature-upgrade rollback and driver/device blockers."],
        ["Package state", "dism /Online /Get-Packages; Get-WindowsPackage -Online", "Install/Uninstall Pending, Superseded, staging failure, package identity for removal."],
        ["Policy/MDM", "gpresult /h, registry WindowsUpdate key, dsregcmd /status", "WSUS/WUfB/Intune conflict, disabled services, metered or proxy policy, update ring deferrals."],
        ["Pending state", "C:\\Windows\\WinSxS\\pending.xml, PendingFileRenameOperations", "Stuck servicing or installer transaction. Inspect before any revert."],
    ]
    out.append(make_table([["Log / state", "Location / command", "What to read"]] + ev, [90, 176, 248], font="TableTiny",
                          col_styles={0: "TableBoldSmall"}, pad_v=1.9, pad_h=4.0))
    out.append(callout("Code-prefix routing before the tables", "<b>0x8007...</b> system/Win32 error (permissions, missing file, disk, service). <b>0x800F...</b> CBS/component store or optional-feature source. <b>0x8024.../0x802A...</b> Update agent/database/server. <b>0x80072...</b> WinHTTP/DNS/proxy/TLS/time. <b>0xC1900101-0x...</b> feature-update rollback; suffix narrows the setup phase. <b>0x80070643</b> installer/RECOVERY/WinRE partition update failure, not a generic Windows failure.", "info", small=True, space_before=2, space_after=2))

    # Page 2 — 0x8007 codes
    out += [PageBreak(), S("Update code reference: 0x8007… errors", "wu_codes1", size=19)]
    out.append(P("These are Windows system errors passed through Windows Update. Fix them in the order shown. “Repair install” means the in-place upgrade on page " + pg(pages, "wu_feature") + ".", "Lead"))
    rows = [
        ["0x80070002", "The update file is missing or a previous update left the system inconsistent.", "1 SFC and DISM. 2 Reset the update cache. 3 Install the KB manually from the Microsoft Update Catalog. 4 Check Setup/System events for the failing package. 5 Repair install."],
        ["0x80070003", "A file or path the update needs cannot be found.", "1 Check free space and run chkdsk /scan. 2 SFC and DISM. 3 Reset the update cache. 4 Install the KB manually. 5 Repair install."],
        ["0x80070005", "Access denied. Permissions, security software, or a locked component blocked the install.", "1 Confirm you are an administrator. 2 Pause third-party antivirus. 3 Reset the update components as admin. 4 Test a new admin account. 5 Repair install."],
        ["0x8007000D", "The data is invalid. Update metadata or a downloaded package is corrupt.", "1 SFC and DISM. 2 Reset the update cache. 3 Download the KB again from the Catalog. 4 Repair install."],
        ["0x8007000E", "Not enough memory or system resources to finish the update.", "1 Check commit charge, page file, and handles; close heavy apps. 2 Verify disk space and RAM stability. 3 SFC and DISM. 4 Retry."],
        ["0x80070020", "Another process is using a file the update needs.", "1 Restart. 2 Pause antivirus or backup software. 3 Clean boot with msconfig. 4 Reset the update cache. 5 Retry."],
        ["0x80070057", "Invalid parameter. Update files or registry/component settings are inconsistent.", "1 SFC and DISM. 2 Reset the update cache. 3 Check date, time, and region. 4 Install the KB manually. 5 Repair install."],
        ["0x80070070", "There is not enough disk space to download or extract the update.", "1 Verify free space (20 GB; 30-40 GB feature update); extend volume or move data. 2 Clear temp/superseded components. 3 Check quota and disk health. 4 Retry."],
        ["0x80070422", "A required service is disabled or its start type blocks the update (ERROR_SERVICE_DISABLED).", "1 Read the failing dependency and check sc qc. 2 Restore build-default start types (wuauserv Manual/Trigger Start; bits Manual; cryptsvc Automatic; do not force DoSvc Automatic). 3 Start dependencies and service. 4 Reset cache if agent state is bad. 5 Retry."],
        ["0x80070490", "Windows could not find an element the update needs; update database or component issue.", "1 SFC and DISM. 2 Reset the update cache. 3 Install the KB manually. 4 Repair install."],
        ["0x800705B4", "The update timed out or was interrupted.", "1 Retry on a different network. 2 Check clock, proxy, and VPN. 3 Clean boot. 4 Reset the cache. 5 Install the KB manually."],
        ["0x80070643", "The installer failed. Common with .NET updates and some WinRE security updates.", "1 Check disk and recovery-partition size. 2 Check Setup/CBS for .NET or component failure. 3 Repair .NET and Windows features. 4 For a WinRE KB, follow its exact recovery-partition procedure. 5 Repair install."],
    ]
    data = [["Error code", "What it means", "Fix in order"]] + rows
    out.append(make_table(data, [62, 154, 308], font="TableSmall", col_styles={0: "TableCodeSmall"}, pad_v=9.5, pad_h=4.2))
    out.append(callout("0x80070643 and the recovery partition", "Some WinRE security updates fail when the recovery partition is too small. Do not use unsupported scripts to shrink or move partitions. Find the exact KB number in Update history, open Microsoft's KB page, and follow its current recovery-partition guidance. Back up and save the BitLocker key before any partition work.", "warning", small=True, space_before=12, space_after=2))

    # Page 3 — servicing codes
    out += [PageBreak(), S("Update code reference: servicing and upgrades", "wu_codes2", size=19)]
    out.append(P("0x800F errors mean the component store cannot supply or install the update. 0xC1900101 means a feature update rolled back, usually because of a driver or device.", "Lead"))
    rows = [
        ["0x80073712", "The component store is corrupt or inconsistent (ERROR_SXS_COMPONENT_STORE_CORRUPT).", "1 Run DISM /Online /Cleanup-Image /RestoreHealth. 2 Run SFC. 3 Reset the update cache. 4 Retry, then install the KB manually. 5 Repair install."],
        ["0x80073701", "An assembly required by the update is missing from the component store.", "1 DISM ScanHealth, then RestoreHealth. 2 SFC. 3 Retry the KB from the Catalog. 4 Repair install."],
        ["0x800F081F", "The source files needed to repair the component store are missing.", "1 DISM /RestoreHealth. 2 If it fails, mount a matching Windows ISO and use /Source:wim:X:\\sources\\install.wim:INDEX /LimitAccess with the edition index from DISM /Get-WimInfo. 3 SFC. 4 Retry."],
        ["0x800F0831", "The component-based servicing (CBS) store is corrupted.", "1 DISM /RestoreHealth. 2 SFC. 3 Reset the update cache. 4 Check CBS.log for the failing package. 5 Repair install."],
        ["0x800F0906", "Windows cannot download the source files for an optional feature such as .NET Framework 3.5.", "1 Connect to the internet and retry. 2 Use Windows Features > .NET Framework 3.5. 3 Point to a matching Windows ISO \\sources\\sxs folder with DISM /Source. 4 Check WSUS policy on a work PC."],
        ["0x800F0922", "The update could not install. Often low disk space, a small system/recovery partition, .NET, or a blocked installer.", "1 Check free space and System Reserved/recovery partition size. 2 Read Setup/CBS for the failing package. 3 Check AV/filter drivers. 4 Repair .NET/features. 5 Repair install."],
        ["0x800F0988", "The component store cannot stage the update; PSFX/component corruption.", "1 DISM RestoreHealth. 2 SFC. 3 Reset the update cache. 4 Retry. 5 Repair install."],
        ["0x80246007", "The update or a required file is missing from the download cache.", "1 Reset the update cache. 2 Clear the Microsoft Store cache with wsreset if it is a Store-linked update. 3 Retry. 4 Install the KB manually."],
        ["0xC1900101", "A feature update rolled back because of a driver, device, or service. The last digits show the rollback phase.", "1 Unplug USB devices (keep mouse/keyboard/AC). 2 Update BIOS, chipset, GPU, network, audio drivers. 3 Remove third-party AV and tuning tools. 4 Clean boot and retry. 5 Read setupact.log and setuperr.log. 6 Use the ISO for an in-place upgrade."],
    ]
    data = [["Error code", "What it means", "Fix in order"]] + rows
    out.append(make_table(data, [70, 156, 298], font="Table", col_styles={0: "TableCode"}, pad_v=12.0, pad_h=4.2))
    out.append(side_by_side(
        sidebar_box("Read the CBS log", [
            "Open <b>C:\\Windows\\Logs\\CBS\\CBS.log</b> in Notepad, or run <b>findstr /c:\"error\" C:\\Windows\\Logs\\CBS\\CBS.log</b>.",
            "Search near the timestamp of the failure for “error”, “failed”, or the KB number.",
            "Setup events (Event Viewer or Get-WinEvent -LogName Setup) give the failing package and install phase.",
        ], "info", width=250, label="Where to look"),
        sidebar_box("DISM source, done right", [
            "The source must match the installed Windows version, edition, language, and architecture.",
            "Mount the ISO, then point DISM to <b>sources\\install.wim</b> or <b>install.esd</b> using the edition index from <b>DISM /Get-WimInfo</b> (index 1 is not always the installed edition).",
            "Run DISM from an admin prompt, then run SFC again. Never use a “DISM replacement” from a download site.",
        ], "tip", width=250, label="Repair source"),
        left_w=250, gap=24, space_before=12, space_after=2,
    ))

    # Page 4 — network / agent codes
    out += [PageBreak(), S("Update code reference: network, TLS, agent", "wu_codes3", size=19)]
    out.append(P("If the code starts with 0x8024 or 0x80072, Windows cannot talk to the update service reliably. Test the network path before you reset Windows.", "Lead"))
    rows = [
        ["0x80240034", "The update process is stuck, incomplete, or the download did not finish.", "1 Restart the PC. 2 Reset the update cache. 3 Check free space and network. 4 Retry. 5 Install the KB manually."],
        ["0x80240438", "The update service is blocked or not reachable on this network (policy, proxy, firewall).", "1 Try another network or hotspot. 2 Disconnect VPN. 3 Check proxy and firewall. 4 On a work PC, contact IT; WSUS may manage it."],
        ["0x8024402C", "The proxy or update server name could not be resolved (WinHTTP name not resolved).", "1 Check Wi-Fi/Ethernet and DNS. 2 netsh winhttp reset proxy. 3 Disable VPN. 4 ipconfig /flushdns. 5 Try a public DNS. 6 On WSUS, check the server name."],
        ["0x8024401C", "The update request timed out (HTTP 408) before the server answered.", "1 Check proxy/firewall and retry with backoff. 2 Verify endpoint DNS/TCP/TLS to Windows Update. 3 Reset WinHTTP proxy if misconfigured. 4 Install the KB manually."],
        ["0x80244022", "The update server returned HTTP 503: the service is busy or temporarily unavailable.", "1 Check proxy/firewall and retry with backoff. 2 Verify endpoint connectivity to Windows Update. 3 Reset WinHTTP proxy if misconfigured. 4 Install the KB manually."],
        ["0x80248007", "The requested update metadata is not in the data store, often after a partial scan or corrupt cache.", "1 Confirm the last scan success in WindowsUpdate.log. 2 Stop update services. 3 Rename SoftwareDistribution and catroot2. 4 Restart services and rescan. 5 Retry the update."],
        ["0x80072EE2", "The connection timed out before the update server answered.", "1 Check network stability. 2 Disable VPN or proxy. 3 Reset WinHTTP proxy and DNS. 4 Try another network. 5 Retry."],
        ["0x80072EFE", "The connection was interrupted or reset, often proxy, firewall, or TLS inspection.", "1 Try another network without proxy or VPN. 2 netsh winhttp reset proxy. 3 Update network driver. 4 Check TLS and date/time. 5 Retry."],
        ["0x80072F8F", "The date/time is wrong or a security library/TLS setting is missing.", "1 Sync time and time zone. 2 Check the BIOS clock. 3 Enable automatic root certificate updates. 4 Reset proxy. 5 Retry updates."],
        ["0x800B0109", "A certificate chain is not trusted, often a wrong clock, proxy, or missing root certificate.", "1 Fix date/time. 2 Remove TLS-inspecting proxy or VPN for the test. 3 Check root certificate updates. 4 On a domain PC, contact IT."],
    ]
    data = [["Error code", "What it means", "Fix in order"]] + rows
    out.append(make_table(data, [64, 160, 300], font="TableSmall", col_styles={0: "TableCodeSmall"}, pad_v=10.7, pad_h=4.2))
    out.append(codebox([
        "netsh winhttp reset proxy",
        "ipconfig /flushdns",
        "ping 1.1.1.1",
        "nslookup download.windowsupdate.com",
        "w32tm /resync",
    ], "Admin Command Prompt • network and time checks", space_before=12, space_after=6))
    out.append(callout("If ping by IP works but names fail", "The internet path is up, but DNS is not resolving. Run ipconfig /all, check the DNS servers, and try a trusted public DNS on the test network. On a company PC or one managed by school software, Windows Update may be pointed at WSUS or Intune; local resets will not fix a server-side block.", "tip", small=True, space_before=6, space_after=2))

    # Page 5 — reset cache, SFC, DISM, manual
    out += [PageBreak(), S("Reset the update cache, then repair Windows", "wu_reset", size=19)]
    out.append(Anchor("wu_manual"))
    out.append(P("Use this only for agent/database corruption after preserving CBS/WindowsUpdate logs. Renaming the cache rebuilds the agent datastore; it does not repair a corrupt component store, stuck package transaction, blocked endpoint, or driver rollback. Verify service start types and policy before restarting Windows Update.", "Lead"))
    out.append(steps([
        "<b>Preserve evidence and set recovery.</b> Copy CBS.log, DISM.log, and WindowsUpdate.log to the job folder; create a restore point if the desktop loads. Record current service start types with <b>sc qc wuauserv</b> and related services.",
        "<b>Stop the update chain.</b> In an elevated prompt stop <b>wuauserv</b>, <b>bits</b>, <b>cryptsvc</b>, <b>usosvc</b> and <b>TrustedInstaller</b> if running. Do not disable services or change startup type permanently to force an update.",
        "<b>Rename cache and database, not WinSxS.</b> Rename <b>C:\\Windows\\SoftwareDistribution</b> and <b>C:\\Windows\\System32\\catroot2</b> with a timestamped suffix. Keep them until the job passes; rollback is renaming them back.",
        "<b>Restore and verify services.</b> Start the stopped services and restore each to its build-default start type (compare with a known-good build using sc qc; typically wuauserv Manual/Trigger Start, bits Manual, cryptsvc Automatic; do not force DoSvc Automatic). Check Event Viewer for service-start failures (7000/7001/7023/7031/7034).",
        "<b>Check endpoint and policy planes.</b> Only if logs show endpoint faults, run <b>netsh winhttp reset proxy</b>, <b>ipconfig /flushdns</b>, and verify trusted time with <b>w32tm /resync</b>. Audit WSUS/Intune/MDM policy and Delivery Optimization; a managed PC may be blocked server-side.",
        "<b>Verify and retry one update.</b> Confirm at least 20 GB free (30-40 GB for a feature update). Start one update, then correlate the result with the same logs. If the code repeats, go to the code table and then component-store/package surgery.",
    ], font_size="small", space_before=6, space_after=3, pad_v=12.75))
    out.append(codebox([
        "net stop wuauserv",
        "net stop bits",
        "net stop cryptsvc",
        "ren C:\\Windows\\SoftwareDistribution SoftwareDistribution.old",
        "ren C:\\Windows\\System32\\catroot2 catroot2.old",
        "net start wuauserv",
        "net start bits",
        "net start cryptsvc",
        "sfc /scannow",
        "DISM /Online /Cleanup-Image /ScanHealth",
        "DISM /Online /Cleanup-Image /RestoreHealth",
    ], "Command Prompt (admin) • update cache reset and system-file repair", space_before=9, space_after=6))
    out.append(side_by_side(
        sidebar_box("Manual update from the Catalog", [
            "Go to <b>catalog.update.microsoft.com</b> and search the KB number.",
            "Match Windows version, edition, architecture, and build. Download the .msu or .cab.",
            "Install the .msu with WUSA or double-click; install a .cab with <b>DISM /Online /Add-Package /PackagePath:\"C:\\Updates\\file.cab\"</b>.",
            "Restart, then confirm the new build with <b>winver</b> and in Update history.",
        ], "tip", width=250, label="Last safe software fix"),
        sidebar_box("What NOT to delete", [
            "Do not delete <b>C:\\Windows\\WinSxS</b>. It is the component store and cannot be rebuilt by hand.",
            "Do not take ownership of system folders or disable Windows Update permanently.",
            "Do not use third-party “update fixers” or registry cleaners.",
            "If DISM cannot repair the image, do an in-place repair install instead of more surgery.",
        ], "danger", width=250, label="Keep the install alive"),
        left_w=250, gap=24, space_before=6, space_after=2,
    ))

    # Page 6 — feature updates
    out += [PageBreak(), S("Feature updates that fail or roll back", "wu_feature", size=19)]
    out.append(P("A feature update rolls back when compatibility, migration, driver installation, or second-boot initialization fails. 0xC1900101 is the generic rollback envelope; the extended code, SetupDiagResult.log, setuperr.log, and the last driver/device entry in setupact.log identify the blocker. Do not retry the same package without reading logs.", "Lead"))
    out.append(steps([
        "<b>Run SetupDiag against the failed session.</b> Copy <b>C:\\$WINDOWS.~BT\\Sources\\Panther</b> and <b>C:\\Windows\\Panther</b> first. SetupDiagResult.log names the failing phase, rollback reason, driver, or appraiser block; correlate with the extended 0xC1900101-0xXXXXX code.",
        "<b>Read setuperr.log before setupact.log.</b> setuperr.log lists the actual error lines; setupact.log provides the preceding operation and device/driver install context. Look for third-party .sys/INF files, storage/network/GPU driver migration failures, and rollback phase markers.",
        "<b>Update the boot-critical stack.</b> Install current BIOS/EC (suspend BitLocker first), chipset, storage/NVMe firmware, GPU, NIC, audio, and card-reader drivers from the OEM. Remove stale vendor utilities that install kernel filter drivers or old RAID/SATA stacks.",
        "<b>Remove kernel-hooking blockers.</b> Use the vendor uninstall tool for third-party AV/EDR, disk encryption filters, virtual audio/RGB/fan tools, and old VPN clients. Disable non-Microsoft services and startup entries for the test, then restore after success.",
        "<b>Reduce hardware and free space.</b> Disconnect printers, docks, capture cards, USB storage, Bluetooth and serial dongles; keep only input, display, and AC. Verify 30-40 GB free on the system volume and exclude BitLocker lock/TPM/VMD mode changes during the upgrade.",
        "<b>Clear incompatible appraiser blocks.</b> Match the SetupDiag/appraiser blocker to the installed app or driver. Remove or update that exact component; do not delete AppraiserData or CompatibilityScan registry keys to bypass an unsupported CPU/TPM/Secure Boot requirement on a customer system.",
        "<b>Use the matching ISO for an in-place upgrade.</b> Mount the official ISO with the same edition, language, and architecture, run setup.exe, and choose Keep personal files and apps. This still writes full Panther logs; use it when Windows Update download/agent fails but the build is supported.",
        "<b>Stop when the blocker is hardware or firmware.</b> If a fixed build fails on clean supported hardware after BIOS/driver updates, report the specific failing BLOCKER and test with the next release. Repeated forced retries consume the customer's time and warranty window.",
    ], two_col=True, font_size="small", space_before=6, space_after=12, pad_v=6.4))
    artifacts = [
        ["Artifact", "Why it matters"],
        ["SetupDiagResult.log", "Summarizes failure phase, rollback reason, failing driver/app, and compatibility block. Start here."],
        ["setuperr.log", "Short list of real errors — source for the .sys/INF, device, locale, or servicing error."],
        ["setupact.log", "Operation order and migration context. Search around the last error line for the failing component."],
        ["$WINDOWS.~BT\\Sources\\<br/>Rollback", "Logs from the rollback pass; do not delete until the root cause is identified."],
        ["Panther / MigLog", "Migration engine details for user profile, app, and driver migration failures."],
        ["Compatibility/appraiser", "Blocked apps, drivers, TPM/Secure Boot/CPU/RAM/disk checks, and language/edition mismatches."],
    ]
    out.append(make_table([["Log or source", "Reading it"]] + artifacts, [122, 392], font="TableTiny",
                          col_styles={0: "TableCodeSmall"}, pad_v=4.8, pad_h=4.0))
    out.append(codebox([
        "SetupDiag.exe /Output:C:\\Users\\Public\\SetupDiagResult.log",
        "Get-Content 'C:\\$WINDOWS.~BT\\Sources\\Panther\\setuperr.log' -Tail 80",
        "Select-String -Path 'C:\\$WINDOWS.~BT\\Sources\\Panther\\setupact.log' -Pattern 'Error|Failed|Rollback' | Select-Object -Last 40",
        "Get-WinEvent -LogName Setup -MaxEvents 30 | Format-List TimeCreated,Id,Message",
    ], "Feature-upgrade triage (after copying Panther logs; SetupDiag from Microsoft)", small=True, space_before=12, space_after=6))
    out.append(callout("Supported hardware is a precondition, not a wizard setting", "Windows 11 requires UEFI + Secure Boot-capable firmware, TPM 2.0, a supported CPU, 4 GB RAM, and 64 GB storage; check the exact build's requirements. Registry bypasses and third-party bypass scripts leave an unsupported, unpatched state and can break BitLocker, driver updates, and future upgrades. If the hardware is unsupported, present the supported options instead of forcing the build.", "warning", small=True, space_before=6, space_after=1))
    return out
