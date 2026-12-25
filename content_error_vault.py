"""Chapter 8 — Error Code Vault: Device Manager, Win32/NTSTATUS, apps, printers, network, and decoding."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, codebox, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S


def _vault_table(rows, widths, code_style="TableCodeSmall", font="TableSmall", header=None, pad_v=2.35):
    if header is None:
        header = ["Code or error", "What it means", "Why it happens and fix in order"]
    return make_table([header] + rows, widths, font=font, col_styles={0: code_style},
                      pad_v=pad_v, pad_h=4.0)


def chapter_error_vault(pages):
    out = [PageBreak(), ChapterHeader("07", "Error Code Vault", "Device Manager, Windows, app, printer, network, and activation codes, plus code lookup", "ch07")]
    out.append(P("Use the symptom and the exact code together. The same number can mean different things in different parts of Windows, so note where the code appeared: Device Manager, Windows Update, an installer, a printer dialog, a browser, or a blue screen.", "Lead"))

    # Page 1 — Device Manager, part 1
    out.append(S("Device Manager error codes (1 of 2)", "devmgr_codes"))
    out.append(P("Read the Code from Device Properties and the matching SetupAPI/Event log record, plus the Hardware IDs (VEN_/DEV_/SUBSYS_) and driver INF/service state. Separate INF/driver-package faults from firmware, resource conflicts, and failed hardware before changing parts.", "BodySmall"))
    dm1 = [
        ["Code 1", "This device is not configured correctly.", "BIOS/ACPI resource problem or wrong driver. 1 Remove the device and rescan. 2 Load BIOS defaults. 3 Install the chipset and device driver. 4 Update BIOS. 5 Reinstall Windows only as a last resort."],
        ["Code 3", "The driver is corrupt or the system is low on memory or other resources.", "Driver conflict, bad memory, or resource conflict. 1 Restart. 2 Reinstall or roll back the driver. 3 Update BIOS/chipset. 4 Reseat RAM and test it. 5 Remove other cards."],
        ["Code 10", "This device cannot start.", "Driver, firmware, or failed hardware. 1 Uninstall the device and rescan. 2 Install the maker's driver. 3 Roll back the driver. 4 Check BIOS and try another slot/port. 5 Test the device in another PC."],
        ["Code 12", "This device cannot find enough free resources that it can use.", "Resource conflict (memory range, I/O, IRQ). 1 Load BIOS defaults. 2 Disable unused devices (serial, parallel, Wi-Fi). 3 Reseat cards/RAM. 4 Update BIOS/chipset. 5 Reinstall Windows."],
        ["Code 14", "This device cannot work properly until you restart the computer.", "Driver install needs a reboot. 1 Restart. 2 If it returns, uninstall device and driver. 3 Rescan and reinstall the official driver. 4 Check BIOS. 5 Test hardware."],
        ["Code 16", "Windows cannot identify all the resources this device uses.", "Resources are not fully described by BIOS or driver. 1 Load BIOS defaults. 2 Update BIOS/chipset. 3 Reinstall the device driver. 4 Set resources manually only if the manual gives safe values. 5 Test another slot."],
        ["Code 18", "Reinstall the drivers for this device.", "Driver files are missing or corrupt. 1 Uninstall the device and remove old software. 2 Install the latest driver from the maker. 3 Restart. 4 Windows Update optional driver only if it is the right one. 5 Rescan."],
        ["Code 19", "Windows cannot start this hardware because its registry configuration is incomplete or damaged.", "Bad driver install or registry damage. 1 Uninstall the device. 2 Restart and rescan. 3 Reinstall the driver. 4 SFC and DISM. 5 System Restore if it began after a change."],
        ["Code 21", "Windows is removing this device.", "The device is being removed or ejected. 1 Wait for removal to finish. 2 Restart. 3 Rescan hardware if the device is still attached. 4 Check USB port/cable. 5 Reinstall the device."],
        ["Code 22", "This device is disabled.", "Disabled in Device Manager, BIOS, or maker software. 1 Right-click the device and choose Enable. 2 Check BIOS settings (Wi-Fi, camera, Bluetooth, touchpad). 3 Check maker software/hotkeys. 4 Restart. 5 Reinstall driver."],
        ["Code 24", "This device is not present, is not working properly, or does not have all its drivers installed.", "Device missing, unseated, or removed. 1 Reconnect/reseat. 2 Scan for hardware changes. 3 Install the driver. 4 Check BIOS detection. 5 Test another port/slot."],
        ["Code 28", "The drivers for this device are not installed.", "Windows has no driver for the device. 1 Find Hardware IDs in Properties > Details. 2 Install the exact vendor driver. 3 Run Windows Update optional drivers. 4 Use the maker's driver utility. 5 Avoid unofficial driver packs."],
    ]
    out.append(_vault_table(dm1, [44, 152, 328], code_style="TableBoldSmall"))
    out.append(callout("Driver-store and hardware isolation", "Remove the exact INF package with pnputil /delete-driver oemNN.inf /uninstall only when the package is corrupt or wrong-version; rescan, install the vendor package, then verify service start and problem code. Hardware IDs identify the silicon for lookup. A device that fails in every slot and another PC is failed hardware; one that works elsewhere points to slot, cable, BIOS/ACPI, filter driver, or image state.", "tip", small=True, space_before=3, space_after=2))

    # Page 2 — Device Manager, part 2
    out += [PageBreak(), S("Device Manager error codes (2 of 2)", None)]
    out.append(P("Codes 29–52 usually point to firmware, driver loading, or a hardware fault. Read the code, then use the same order: driver, firmware, connection, hardware.", "BodySmall"))
    dm2 = [
        ["Code 29", "The device firmware did not provide the resources it needs.", "BIOS/device firmware mismatch. 1 Update BIOS and device firmware. 2 Load BIOS defaults. 3 Reinstall driver. 4 Try another slot/port. 5 Replace the device."],
        ["Code 31", "Windows cannot load the drivers required for this device.", "Driver service failed to load. 1 Reinstall the driver. 2 Disable Fast Startup and restart. 3 Check the driver service in services.msc. 4 Roll back the driver. 5 Remove conflicting software."],
        ["Code 32", "A driver (service) for this device is disabled.", "Driver service start is disabled in registry/policy. 1 Reinstall the driver. 2 Check services.msc for the device service. 3 Check maker power utility. 4 Reset Windows service defaults. 5 System Restore."],
        ["Code 37", "Windows cannot initialize the device driver.", "Driver initialization failed; often wrong/old driver or hardware. 1 Reinstall/roll back driver. 2 Load BIOS defaults. 3 Remove overclock. 4 Try another slot/port. 5 Test hardware in another PC."],
        ["Code 38", "Windows cannot load the driver because a previous instance is still in memory.", "Driver did not unload on restart. 1 Restart the PC fully (not sleep). 2 Uninstall device and driver. 3 Reinstall driver. 4 Check maker utility. 5 Update BIOS/chipset."],
        ["Code 39", "Windows cannot load the device driver; the driver is corrupt or missing.", "Corrupt driver file or disk. 1 Reinstall the driver. 2 SFC and DISM. 3 Run chkdsk /scan. 4 Test RAM. 5 Restore or reinstall Windows."],
        ["Code 41", "Windows loaded the driver but cannot find the hardware device.", "Device disconnected, unseated, or hidden by BIOS. 1 Restart. 2 Reseat/reconnect. 3 Check BIOS detection. 4 Scan for hardware changes. 5 Try another port/slot or PC."],
        ["Code 43", "Windows stopped this device because it reported a problem.", "Common on GPU, USB, battery, touchpad, and Wi-Fi. 1 Power off and drain. 2 Update/roll back driver. 3 Update device firmware/BIOS. 4 Remove overclock. 5 Test in another PC."],
        ["Code 45", "This device is not connected to the computer right now.", "Phantom entry for a device that was removed. 1 Connect the device. 2 Rescan. 3 Remove old entries only after showing hidden devices. 4 Reinstall driver. 5 No action if it is an old unused device."],
        ["Code 48", "The software for this device was blocked because it is known to have problems.", "Windows blocked a known bad driver. 1 Update the driver from the maker. 2 Run Windows Update. 3 Remove the old driver package. 4 Check Microsoft's blocked-driver list. 5 Use a supported OS version."],
        ["Code 52", "Windows cannot verify the digital signature for the driver.", "Unsigned driver, Secure Boot, or bad clock. 1 Sync date/time. 2 Install the official signed driver. 3 Update BIOS. 4 Check Secure Boot and test-signing policy. 5 Remove unsigned software; do not disable signature checks permanently."],
        ["Code 56", "Windows is still setting up the class configuration for this device.", "Driver install is incomplete. 1 Restart. 2 Finish Windows Update. 3 Reinstall the driver. 4 Check Event Viewer for install errors. 5 System Restore if it repeats."],
    ]
    out.append(_vault_table(dm2, [44, 152, 328], code_style="TableBoldSmall"))
    out.append(side_by_side(
        sidebar_box("Unknown device? Read the Hardware IDs", [
            "Properties > Details > Property: Hardware Ids. Copy the first VEN_ and DEV_ lines.",
            "Search the IDs with the vendor name to identify the device, then install the matching driver.",
            "For USB problems, check the port and cable first. For PCI devices, check BIOS detection and seating.",
        ], "info", width=250, label="Hardware IDs"),
        sidebar_box("Commands worth knowing", [
            "<b>devmgmt.msc</b> opens Device Manager. <b>msinfo32</b> shows system model, BIOS, and devices.",
            "<b>pnputil /enum-drivers</b> lists third-party driver packages. <b>pnputil /add-driver file.inf /install</b> adds one.",
            "<b>sfc /scannow</b> and <b>DISM /Online /Cleanup-Image /RestoreHealth</b> repair Windows files.",
        ], "tip", width=250, label="Bench commands"),
        left_w=250, gap=24, space_before=3, space_after=2,
    ))

    # Pages 3 and 4 — Windows, NTSTATUS, and Win32 codes
    out += [PageBreak(), S("Windows, NTSTATUS, and Win32 error codes (1 of 2)", "win32_codes")]
    out.append(P("These codes appear in Event Viewer, installers, Windows Update, and command output. 0x8007… codes are Win32 errors with the high bit set; 0xC… codes are NTSTATUS values. Read the last four or eight digits, then match the table.", "BodySmall"))
    win1 = [
        ["0x80070005", "Access is denied.", "Permissions, antivirus, or a locked file. 1 Run as administrator. 2 Check file/folder ACLs. 3 Pause third-party AV. 4 Clean boot. 5 Test a new admin account."],
        ["0x80070002", "The system cannot find the file specified.", "Missing or moved file, bad shortcut, or corrupt install. 1 Check the path. 2 SFC and DISM. 3 Reinstall the app. 4 System Restore. 5 Check disk."],
        ["0x80070003", "The system cannot find the path specified.", "Missing folder or drive, or bad environment variable. 1 Check the path and drive letter. 2 Reconnect network/external drive. 3 SFC/DISM. 4 Reinstall the app. 5 Check registry path only with a backup."],
        ["0x8007000D", "The data is invalid.", "Corrupt file, download, or registry metadata. 1 Re-download the file. 2 SFC and DISM. 3 Run chkdsk /scan. 4 Reset the app or Store cache. 5 Repair install."],
        ["0x8007000E", "Not enough memory or resources.", "RAM, commit charge, or handle leak. 1 Close programs and restart. 2 Check Task Manager memory. 3 Increase page file or free disk. 4 Update drivers/apps. 5 Test RAM."],
        ["0x80070013", "The media is write protected.", "Locked SD card, USB switch, disk policy, or BitLocker. 1 Check the lock switch/adapter. 2 Diskpart: attributes disk clear readonly. 3 Check BitLocker. 4 Check group policy. 5 Replace the media."],
        ["0x80070015", "The device is not ready.", "No media, disconnected drive, or controller not ready. 1 Insert media/reconnect drive. 2 Check Device Manager. 3 Reseat cable. 4 Update driver. 5 Test on another port/PC."],
        ["0x80070017", "Data error (cyclic redundancy check).", "Bad cable, media, download, or disk sector. 1 Re-download or clean the media. 2 Reseat/replace cable. 3 Check SMART and chkdsk. 4 Try another drive. 5 Replace failing hardware."],
        ["0x8007001F", "A device attached to the system is not functioning.", "Driver or hardware failure, often USB or storage. 1 Reconnect to another port. 2 Reinstall driver. 3 Check Device Manager. 4 Test another device. 5 Check chipset/BIOS."],
        ["0x80070020", "The process cannot access the file because it is being used by another process.", "File lock or sharing violation. 1 Close the program using it. 2 Restart. 3 Find the handle in Resource Monitor. 4 Add a safe AV exception if it is a false block. 5 Reinstall the app."],
        ["0x80070021", "The process cannot access the file because another process has locked part of it.", "Database or app lock. 1 Close the app/database. 2 Restart. 3 Stop the backup/sync client. 4 Check permissions. 5 Repair the app/database."],
        ["0x80070032", "The request is not supported.", "Unsupported format, feature, or OS version. 1 Confirm Windows version and architecture. 2 Update the app/driver. 3 Use a supported file system/format. 4 Run as administrator. 5 Reinstall the app."],
        ["0x80070057", "The parameter is incorrect.", "Bad input, corrupt settings, or damaged file. 1 Reset the app/settings. 2 Check the path/name. 3 SFC and DISM. 4 chkdsk /scan. 5 Repair install."],
        ["0x80070070", "There is not enough space on the disk.", "Disk full or quota reached. 1 Free space. 2 Clear temp files and Storage Sense. 3 Check quota. 4 Move data to another drive. 5 Expand the volume."],
        ["0x800700B7", "Cannot create a file when that file already exists.", "Existing file, folder, or registry key. 1 Check the destination. 2 Rename/remove the old file. 3 Reinstall the app. 4 Uninstall the old version first. 5 Restore then retry."],
        ["0x80070006", "The handle is invalid.", "A program used a closed or invalid handle. 1 Restart the program. 2 Update/reinstall it. 3 Check for corrupt temp files. 4 SFC and DISM. 5 Use System Restore."],
        ["0x8007007E", "The specified module could not be found.", "Missing DLL or runtime dependency. 1 Install Visual C++ redistributables and .NET. 2 SFC and DISM. 3 Reinstall the app. 4 Check PATH. 5 Repair install."],
        ["0x80070422", "The service cannot be started because it is disabled or has no enabled devices.", "A required service is disabled. 1 Inspect sc qc &lt;service&gt; and dependency tree. 2 Restore the expected start type from the baseline/policy. 3 Start it. 4 Check Event 7000/7001/7023/7031 for the failing dependency. 5 Reapply policy and retry."],
        ["0x8007045D", "The request could not be performed because of an I/O device error.", "Bad drive, cable, port, or media. 1 Back up data. 2 Reconnect/reseat. 3 Check SMART and chkdsk. 4 Update firmware/driver. 5 Replace the device if errors remain."],
        ["0x80070490", "Element not found.", "Missing component, device, or database entry. 1 SFC and DISM. 2 Reinstall the app/feature. 3 Reset Store/update cache. 4 Re-register the app. 5 Repair install."],
    ]
    out.append(_vault_table(win1, [78, 142, 304]))

    out += [PageBreak(), S("Windows, NTSTATUS, and Win32 error codes (2 of 2)", None)]
    out.append(P("These are common runtime, application, certificate, and network failures. Search the code and the failing module name together; the code alone rarely names the faulty file.", "BodySmall"))
    win2 = [
        ["0x80070570", "The file or directory is corrupted and unreadable.", "Bad disk, file system, or download. 1 Back up data. 2 chkdsk /scan. 3 Check SMART. 4 Re-download/reinstall. 5 Replace the drive if SMART warns."],
        ["0x800705AA", "Insufficient system resources exist to complete the requested service.", "Out of memory, handles, or disk resources. 1 Restart. 2 Close heavy apps. 3 Check commit charge and disk. 4 Update drivers with leaks. 5 Test RAM."],
        ["0x80070652", "Another installation is already in progress.", "Windows Installer or update is busy. 1 Wait or restart. 2 Stop leftover msiexec after restart. 3 Let pending updates finish. 4 Retry. 5 Reset the installer service."],
        ["0x800706BA", "The RPC server is unavailable.", "RPC service, firewall, or network failure. 1 Check RPC/RPCSS and dependent services. 2 Check firewall/ports. 3 Verify name resolution and route. 4 SFC and DISM. 5 Retry after dependencies start."],
        ["0x800706BE", "The remote procedure call failed.", "RPC service crashed or dependency missing. 1 Restart RPC and dependent services. 2 SFC and DISM. 3 Check Event Viewer. 4 Repair the app. 5 Repair install."],
        ["0x80004005", "Unspecified error (E_FAIL).", "Generic COM or app failure. 1 Read the event log for the failing module. 2 SFC and DISM. 3 Update/reinstall the app. 4 Check permissions. 5 System Restore."],
        ["0x80004002", "No such interface supported (E_NOINTERFACE).", "Old/broken COM registration or app version. 1 Reinstall the app. 2 Update Windows. 3 Re-register the app's DLLs. 4 SFC and DISM. 5 Repair install."],
        ["0x80040154", "Class not registered.", "Missing COM component or runtime. 1 Reinstall the app/runtime. 2 Install Visual C++/.NET. 3 SFC and DISM. 4 re-register the DLL if documented. 5 Repair install."],
        ["0xC0000005", "Access violation.", "Bad app, driver, or RAM. 1 Update/reinstall the app. 2 Update drivers. 3 SFC and DISM. 4 Test RAM. 5 Clean boot to isolate."],
        ["0xC00000FD", "Stack overflow.", "Runaway recursion in an app or driver. 1 Update/reinstall the app. 2 Update drivers. 3 SFC and DISM. 4 Clean boot. 5 Test RAM."],
        ["0xC0000409", "Stack buffer overrun / fail-fast.", "Security check or corrupt app/driver. 1 Update Windows. 2 SFC and DISM. 3 Update/reinstall the app. 4 Scan for malware. 5 Clean boot."],
        ["0xC0000135", "A required DLL was not found.", "Missing runtime or game dependency. 1 Install Visual C++/.NET/DirectX. 2 Reinstall the app/game. 3 Check the app folder. 4 SFC and DISM. 5 Repair install."],
        ["0xC0000142", "A DLL failed to initialize.", "Incompatible DLL, runtime, or app conflict. 1 Reinstall the app/runtime. 2 Clean boot. 3 SFC and DISM. 4 Check locale/region settings. 5 System Restore."],
        ["0xC0000374", "Heap corruption.", "RAM, driver, or app memory bug. 1 Test RAM. 2 Update/roll back recent driver. 3 SFC and DISM. 4 Scan for malware. 5 Use Verifier on suspect drivers."],
        ["0x800B0109", "A certificate chain is not trusted.", "Clock, root certificate, proxy, or TLS inspection. 1 Sync time. 2 Update root certificates and Windows. 3 Check proxy/AV HTTPS scan. 4 Install the vendor root cert. 5 Retry."],
        ["0x800B0101", "A required certificate is not valid at this time.", "Expired certificate or wrong clock. 1 Sync date/time/time zone. 2 Update the app/OS. 3 Get a new certificate. 4 Check BIOS clock. 5 Retry."],
        ["0x80090326", "The TLS handshake failed (unexpected message).", "TLS version, cipher, proxy, or AV mismatch. 1 Enable TLS 1.2/1.3. 2 Update OS/app. 3 Temporarily disable HTTPS inspection to test. 4 Reset WinHTTP proxy. 5 Retry."],
        ["0x80072EE2", "The connection timed out.", "Network, server, proxy, or firewall. 1 Check internet. 2 Disable VPN/proxy. 3 Check firewall. 4 Try another network. 5 Retry."],
        ["0x80072EFD", "A connection with the server could not be established.", "DNS, proxy, firewall, or server down. 1 Check internet/DNS. 2 Disable VPN/proxy. 3 Check firewall/AV. 4 Try another network. 5 Retry later."],
        ["0x80072EE7", "The server name or address could not be resolved.", "DNS failure. 1 ipconfig /flushdns. 2 Test nslookup. 3 Try another DNS server. 4 Disable VPN/proxy. 5 Check the hosts file."],
    ]
    out.append(_vault_table(win2, [78, 142, 304]))
    out.append(callout("How to look up a code yourself", "In an admin prompt run net helpmsg 5 for Win32 number 5. For hex errors use certutil -error 0x80070005. For a bug check, open the minidump in WinDbg and run !analyze -v. In PowerShell, Get-WinEvent reads the event log with the timestamp, process, and failing module that the short code omits.", "info", small=True, space_before=3, space_after=2))

    # Page 5 — Store, app, and installer codes
    out += [PageBreak(), S("Store, app, and installer error codes", "app_store_codes")]
    out.append(P("For AppX/Store deployment failures, capture the HRESULT, AppXDeployment-Server events, and exact package/dependency state before touching the Store. For classic installers, read the MSI log and check pending installs, permissions, and prerequisite runtimes.", "BodySmall"))
    apps = [
        ["0x80073CF0", "The package could not be opened or deployed.", "Corrupt download or package. 1 Reset Store cache (wsreset). 2 Re-download the app. 3 Update Windows. 4 Re-register the app. 5 Check disk and SFC."],
        ["0x80073CF3", "The package failed because a dependency or resource failed.", "Missing dependency or conflict. 1 Install pending Windows updates. 2 Install VC++/Xbox dependencies. 3 Reset Store. 4 Re-register. 5 New user profile as a test."],
        ["0x80073CF6", "The package could not be registered.", "Broken app registration or profile. 1 Re-register with PowerShell. 2 Reset Store. 3 SFC and DISM. 4 Test a new user account. 5 Repair install."],
        ["0x80073CF9", "Install failed (AppX deployment).", "Store cache, permissions, or disk issue. 1 Check free space. 2 wsreset. 3 Re-register the app. 4 Check WindowsApps service/permissions only with expert help. 5 SFC/DISM."],
        ["0x80073D05", "The app could not be removed.", "Package in use or corrupted registration. 1 Restart. 2 Remove with Remove-AppxPackage in PowerShell. 3 Re-register then remove. 4 New user test. 5 Repair install."],
        ["0x80073D02", "The package could not be modified because it is in use.", "App or background task is still running. 1 Close the app and background tasks. 2 Restart. 3 Reset the app. 4 Re-register. 5 Retry."],
        ["0x80070490", "Element not found (Store database or app entry).", "Store database corruption. 1 wsreset. 2 Reset Store app in Settings. 3 Reinstall Store via PowerShell only with current guidance. 4 SFC/DISM. 5 New user test."],
        ["0x80072EFD", "Cannot connect to the Store service.", "Network, proxy, DNS, or date/time. 1 Check internet. 2 Sync date/time. 3 Disable VPN/proxy. 4 Try another network. 5 Reset Store cache."],
        ["0x8007000E", "Not enough memory or resources.", "Low RAM or disk. 1 Close apps and restart. 2 Free disk space. 3 Check page file. 4 Retry. 5 Test RAM."],
        ["0x80070005", "Access denied during app install.", "Permissions, Controlled Folder Access, or AV. 1 Run Store as admin only for the test. 2 Check Defender ransomware protection. 3 Pause AV. 4 Reset Store. 5 New user profile."],
        ["0x80246007", "Store update or required file has not downloaded.", "Pending update or cache. 1 Restart. 2 Check Windows Update. 3 Reset Store cache. 4 Reset Windows Update cache. 5 Retry."],
        ["0x80240017", "The app/update is not applicable to this device.", "Wrong build, architecture, or region. 1 Update Windows. 2 Check x64/ARM64. 3 Check region. 4 Use the web/desktop installer. 5 Skip unsupported app."],
        ["0x80240438", "The update/Store endpoint is unreachable.", "Policy, proxy, VPN, or firewall. 1 Disable VPN/proxy. 2 Try another network. 3 Check work/school policy. 4 Check hosts/DNS. 5 Reset Store cache."],
        ["0x800F081F", "Source files for .NET or an optional feature are missing.", "Feature needs internet or install media. 1 Connect internet. 2 Enable the feature in Windows Features. 3 Use matching ISO with DISM /Source. 4 Check WSUS policy. 5 Retry."],
        ["0x800F0954", "Optional feature source is blocked by WSUS/policy.", "Managed network blocks Windows Update content. 1 On a work PC ask IT. 2 Use a matching ISO with DISM /Source. 3 Check GPO. 4 Install from internet on a personal PC. 5 Retry."],
        ["0x800F0950", "COM exception while installing an optional feature.", "Component store or policy fault. 1 SFC and DISM. 2 Reset update cache. 3 Check GPO/WSUS. 4 Use ISO source with DISM. 5 Repair install."],
        ["1603", "Fatal error during installation (Windows Installer).", "Permissions, old version, AV, or missing prerequisites. 1 Reboot. 2 Read the MSI log with /l*v. 3 Uninstall old version. 4 Pause AV. 5 Install as admin."],
        ["1618", "Another installation is already in progress.", "Windows Installer is busy. 1 Wait/restart. 2 Stop leftover msiexec after restart. 3 Finish Windows Update. 4 Retry. 5 Reset installer service."],
        ["1619", "The installation package could not be opened.", "Corrupt download or no permission. 1 Re-download. 2 Copy to local disk. 3 Check file permissions/zone. 4 Verify hash. 5 Run as admin."],
        ["1638", "Another version of this product is already installed.", "Old version remains registered. 1 Uninstall old version. 2 Use the matching arch/language. 3 Remove leftover app from Settings. 4 Reboot. 5 Install again."],
        ["3010", "Restart required (success, not a failure).", "Install finished but files are locked. 1 Save work. 2 Restart Windows. 3 Confirm the app runs. 4 If it still fails, repair the app. 5 Check the MSI log."],
    ]
    out.append(_vault_table(apps, [84, 146, 294]))
    out.append(callout("Package repair path", "Read Get-AppxLog/AppXDeployment events for the failing dependency. Repair or reset one package via Settings > Installed apps > Advanced options, or Reset-AppxPackage in current PowerShell. wsreset.exe clears the Store cache; Add-AppxPackage -Register on an exact manifest is a last step after backing up package data. Never take ownership of WindowsApps.", "info", small=True, space_before=3, space_after=2))

    # Page 6 — Printer and spooler codes
    out += [PageBreak(), S("Printer, spooler, and scan error codes", "printer_codes")]
    out.append(P("Map the error to the print path: spooler service, queue/job, port monitor, driver/print processor, or network/RPC. Read the exact HRESULT plus PrintService/Spooler event logs before clearing the queue; a generic class driver may print but fail duplex, colour, or scan functions.", "BodySmall"))
    prn = [
        ["0x0000011b", "The RPC server is unavailable while printing to a shared printer.", "Windows security hardening blocks some old LAN print shares. 1 Update Windows and the printer/NAS firmware. 2 Re-add the printer by hostname. 3 On the print server, update drivers; use IPP or a direct network port if possible. 4 The RpcAuthnLevelPrivacyEnabled registry workaround lowers security: use it only on a trusted LAN and document it."],
        ["0x00000709", "Default printer cannot be set.", "Duplicate printer entries, old driver, or policy. 1 Remove duplicate printers. 2 Set default in Settings. 3 Restart spooler. 4 Re-add the printer. 5 Check group policy."],
        ["0x00000bc4", "No printers were found.", "Spooler stopped, discovery blocked, or driver missing. 1 Start Print Spooler. 2 Check Wi-Fi/network discovery. 3 Add by IP address. 4 Install maker driver. 5 Check Windows Firewall for printer sharing."],
        ["0x00000002", "The printer cannot be found.", "Wrong port/name, printer off, or offline. 1 Check printer power and network. 2 Ping its IP/name. 3 Check port in Printer Properties. 4 Re-add the printer. 5 Update firmware."],
        ["0x00000005", "Access is denied to the printer.", "Share or NTFS permission issue. 1 Use an account with print rights. 2 Check share and security permissions. 3 Reconnect with credentials. 4 Check print server policy. 5 Use a local IPP queue."],
        ["0x00000006", "The handle is invalid (printer/spooler).", "Stuck spooler or port. 1 Cancel all jobs. 2 Restart Print Spooler. 3 Clear the PRINTERS folder. 4 Re-add printer. 5 Restart Windows."],
        ["0x80070005", "Access denied when installing a printer driver.", "Driver install permission or security software. 1 Install as admin. 2 Use the maker's signed driver. 3 Allow driver installation in policy. 4 Pause AV. 5 Restart and retry."],
        ["0x80070002", "The system cannot find the file (printer driver/port).", "Missing driver file or port. 1 Remove the printer. 2 Install the full maker driver. 3 Re-add printer on the correct port. 4 Restart spooler. 5 Use another USB port/network."],
        ["0x8007007E", "A required module or DLL was not found (printer driver).", "Incomplete or wrong-architecture driver. 1 Uninstall printer and driver package. 2 Install the full x64/ARM64 driver from the maker. 3 Restart spooler. 4 Re-add printer. 5 Check Event Viewer for the missing DLL."],
        ["Printer status: Error", "The printer or queue is in an error state.", "Paper, jam, toner, cover, cable, or spooler. 1 Clear the physical fault. 2 Clear the queue. 3 Restart spooler. 4 Reconnect USB/network. 5 Reinstall maker driver."],
        ["Driver is unavailable", "Windows cannot load the selected driver.", "Wrong or corrupt driver for this OS/architecture. 1 Remove printer. 2 Uninstall driver package. 3 Install the maker's full driver for this Windows version. 4 Re-add printer. 5 Restart spooler."],
    ]
    out.append(_vault_table(prn, [88, 142, 294]))
    out.append(codebox([
        "net stop spooler",
        "del /Q /F C:\\Windows\\System32\\spool\\PRINTERS\\*",
        "net start spooler",
    ], label="Clear a stuck print queue (admin; cancels all jobs)"))
    out.append(callout("Printer repair order", "1 Check power, paper, toner, and the display on the printer. 2 Print a built-in test page from the printer menu. If that fails, the printer is the fault. 3 Restart the spooler and clear the queue. 4 Re-add the printer by IP or USB with the maker's driver. 5 Update printer firmware. 6 Check the network or USB cable last.", "tip", small=True, space_before=2, space_after=2))

    # Page 7 — Network shares, TLS, and Windows activation
    out += [PageBreak(), S("Network share, TLS, and Windows activation codes", "net_tls_codes")]
    out.append(P("Read the layer first. A share error is a name, permission, or protocol problem. A TLS error is a clock, certificate, or proxy problem. An activation error is a license, key, or KMS problem; it is not a hardware fault.", "BodySmall"))
    net = [
        ["0x80070035", "The network path was not found.", "Wrong name, share offline, firewall, or SMB disabled. 1 Ping the host. 2 Check the share name and permissions. 3 Enable File and Printer Sharing. 4 Update NAS/printer firmware; SMB1 is unsafe and usually off. 5 Use IP or IPP."],
        ["0x80070043", "The network name cannot be found.", "DNS/NetBIOS name does not resolve. 1 Ping by IP. 2 Check DNS and router. 3 Use the IP or FQDN. 4 Check VPN/subnet. 5 Reconnect the mapped drive."],
        ["0x800704CF", "The network location cannot be reached.", "Network stack, VPN, credential, or adapter fault. 1 Disable/enable the adapter. 2 Disconnect VPN. 3 Check Credential Manager. 4 netsh winsock reset and restart. 5 Try another network."],
        ["0x800705B4", "This operation returned because the timeout period expired.", "Server or network did not answer. 1 Ping the host. 2 Check firewall. 3 Try another cable/Wi-Fi band. 4 Restart the router/NAS. 5 Check DNS and IP conflict."],
        ["0x80072EFE", "The connection was aborted (interrupted).", "TLS inspection, proxy, VPN, or unstable link. 1 Try another network. 2 Disable VPN/proxy. 3 Update network driver. 4 Pause HTTPS scanning. 5 Reset winsock."],
        ["0x800C0005", "The system cannot locate the resource specified.", "URL/DNS/proxy failure in Windows network APIs. 1 Check internet/DNS. 2 Disable proxy/VPN. 3 ipconfig /flushdns. 4 Reset winsock. 5 Try another network."],
        ["0x8007232B", "DNS name does not exist (KMS activation).", "The PC cannot find a KMS server. 1 Check DNS and network. 2 Point KMS client to the correct host. 3 Port 1688 must be open. 4 Use a digital license/MAK if this is not a KMS environment. 5 Ask the org admin."],
        ["0xC004F074", "No Key Management Service (KMS) server could be contacted.", "KMS host unreachable, DNS wrong, or clock off. 1 Check network/DNS and port 1688. 2 Sync time. 3 Set the KMS server name. 4 Use MAK/digital license if allowed. 5 Ask IT."],
        ["0xC004F211", "Windows detected a hardware change and cannot reactivate.", "Major hardware change, BIOS update, or replaced board. 1 Sign in with the Microsoft account linked to the license. 2 Run activation troubleshooter. 3 Re-enter the key. 4 Phone activation for a retail key. 5 Ask support; do not use key sellers."],
        ["0xC004F213", "No product key was found on this device.", "Firmware key missing or wrong edition installed. 1 Install the edition that matches the firmware key. 2 Read the key with the maker's tool only if licensed. 3 Use digital license account. 4 Enter a valid key. 5 Contact support."],
        ["0xC004C003", "The product key is blocked or invalid.", "Lost, stolen, grey-market, or wrong-edition key. 1 Use a valid retail/OEM key. 2 Sign in with the licensed Microsoft account. 3 Contact the seller or Microsoft. 4 Reinstall the correct edition. 5 Do not run random KMS scripts."],
        ["0x803F7001", "No license was found for this device.", "No digital license or key installed. 1 Sign in with the account that owns the license. 2 Run the activation troubleshooter. 3 Enter a valid key. 4 Check edition. 5 Contact support with proof of purchase."],
    ]
    out.append(_vault_table(net, [78, 152, 294]))
    out.append(callout("Network and activation limits", "Do not use KMS activator scripts, crack tools, or grey-market keys on a customer PC. They are malware risk and a licensing violation. If a customer has no valid licence, tell them the repair options before you spend time on activation. For network shares, prefer IPP printing and SMB2/3; do not re-enable SMB1 to make an old device work.", "warning", small=True, space_before=3, space_after=2))

    # Page 8 — Decode any error code
    out += [PageBreak(), S("Decode any error code in six steps", "decode_any_code")]
    out.append(P("Every error has a layer: hardware, firmware, boot, driver, file system, network, app, or licence. The same hex number can appear in different layers, so capture where it came from before you search.", "BodySmall"))
    out.append(steps([
        "<b>Capture the source.</b> Photograph the screen and note the app, dialog, or log. Write whether it is a stop code, Device Manager Code, Windows Update code, installer code, or print code.",
        "<b>Record the exact text.</b> Write the code, the named file or driver, the KB number, the operation, and what changed just before it failed.",
        "<b>Find the layer.</b> Use the code tables in this book. 0xC000… and 0x100000… are usually boot; 0x8007… are Win32; 0x800F… are component store; 0x8024… are Update Agent; Code 10/43 are Device Manager.",
        "<b>Add a second clue.</b> Event Viewer, Reliability Monitor, minidump, Update history, CBS.log, or setupact.log will name a driver, file, or phase that the short code hides.",
        "<b>Test one change.</b> Undo the latest change, then test RAM/disk, repair files, or swap a known-good part. Retest after each step.",
        "<b>Log the result.</b> Write the fix and the model so the next identical job is faster. If two clean tests disagree, stop and recheck the test setup.",
    ], two_col=True, font_size="small", space_before=5, space_after=12, pad_v=16.5))
    ev = [
        ["41", "Kernel-Power", "Unexpected shutdown or power loss. Look for heat, PSU, battery, or a hard lock."],
        ["1001", "BugCheck", "A blue screen was written. The event contains the stop code and dump path."],
        ["6008", "EventLog", "The previous shutdown was unexpected. Pair it with Event 41 and the clock."],
        ["4101", "Display", "The display driver stopped responding and recovered (TDR). Check GPU, driver, heat, power."],
        ["7 / 11 / 51 / 129 / 153", "Disk / storport / Ntfs", "Disk I/O errors or resets. Check cables, SMART, firmware, and drive."],
        ["7000 / 7001 / 7026", "Service Control Manager", "A service failed to start or a dependency is missing. Check the named service."],
        ["1000 / 1001", "Application Error", "An app crashed. The event names the faulting module and exception code."],
        ["10016", "DCOM", "Permission warning; often harmless noise. Fix only if paired with a real fault."],
    ]
    out.append(make_table([["Event ID", "Source", "What it tells you"]] + ev, [72, 116, 336], font="TableSmall", col_styles={0: "TableCodeSmall"}, pad_v=12.0, pad_h=4.0))
    out.append(codebox([
        "net helpmsg 5",
        "certutil -error 0x80070005",
        "wevtutil qe System /c:20 /rd:true /f:text",
        "Get-WinEvent -FilterHashtable @{LogName='System'; Id=41} -MaxEvents 5",
        "winget install Microsoft.WinDbg",
    ], label="Lookup and log commands", small=True, space_before=12, space_after=2))
    return out
