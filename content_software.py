"""Chapter 10 — Software, Network and Security."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, kpi_row, make_table, side_by_side,
    sidebar_box, steps,
)
from content_start import S


def chapter_software(pages):
    out = [PageBreak(), ChapterHeader("11", "Software, Network and Security", "Malware removal, tune-ups, connectivity, devices, drivers, clean installs, and backups", "ch11")]
    out += [
        P("Software faults follow the same rule as hardware: change one thing, test, and keep the user's data safe. A fast repair that loses files is a failed repair.", "Lead"),
        S("Malware removal: the safe order", "malware", size=19),
    ]
    out.append(steps([
        "<b>Disconnect the network.</b> Turn Wi-Fi off and unplug Ethernet. Do not sign in to banking, email, or password managers from the infected PC until it is clean.",
        "<b>Triage and protect the data.</b> Note whether you see popups, browser changes, fake security alerts, or a ransomware note with file extensions changed. Copy important documents and photos to an external drive. Do not copy programs. For ransomware, keep backups disconnected until the PC is wiped.",
        "<b>Clean the browser.</b> Remove every extension you do not recognise, reset settings, clear notifications, and check the proxy and startup pages. Allow notifications only from sites you trust.",
        "<b>Use Safe Mode if popups block you.</b> Hold Shift while choosing Restart > Troubleshoot > Advanced options > Startup Settings > Restart > 5 or F5. If Safe Mode will not help, go straight to the offline scan.",
        "<b>Run Microsoft Defender Offline.</b> Windows Security > Virus & threat protection > Scan options > Microsoft Defender Antivirus (offline scan) > Scan now. The PC restarts and scans outside Windows. It can take 15 minutes or more.",
        "<b>Run a full scan, then a second opinion.</b> In Windows Security, choose Full scan. Then install Malwarebytes Free only from <b>malwarebytes.com</b>, update it, and run a scan. Quarantine detections and restart. You can uninstall the second-opinion tool later if you do not want it.",
        "<b>Check what restarts the infection.</b> Review installed apps, Task Manager > Startup apps, scheduled tasks, browser extensions, proxy settings, DNS servers, and the hosts file. For a stubborn infection, use Microsoft Sysinternals Autoruns to inspect startup entries.",
        "<b>Patch and lock down.</b> Run Windows Update, update the browser and plug-ins, turn Defender real-time protection and the firewall back on, and use a standard account for daily work. Enable two-factor authentication on important accounts.",
        "<b>Change passwords from a clean device.</b> After the clean scan, use your phone or another trusted PC to change email, bank, and shopping passwords. Enable 2FA. If a keylogger or banking trojan was suspected, do not type passwords on the PC until Windows is clean-installed.",
        "<b>Reinstall when trust is gone.</b> Ransomware, rootkits, disabled security tools, or repeated reinfection are good reasons to back up data, clean-install Windows, and restore only documents and media. Do not pay the ransom. Report crime at ic3.gov (US) and use the No More Ransom project for known decryptors.",
    ], font_size="small", space_before=0, space_after=3))
    out.append(side_by_side(
        sidebar_box("Fake “call Microsoft/Apple” popup", [
            "It is a webpage pretending to be a virus alert. Do not call the number or install remote-access software.",
            "Close the browser with Alt+F4 or Task Manager (Ctrl+Shift+Esc). Do not click inside the page.",
            "If it returns, clear the browser's site notifications and reset the browser.",
            "Run a Defender Offline scan to be safe, then keep the browser updated.",
        ], "warning", width=250, label="Scam alert"),
        sidebar_box("When a clean install is safer", [
            "Ransomware encrypted files or a note demands payment.",
            "Defender is disabled, missing, or cannot stay on.",
            "Popups and redirects return after a clean scan and browser reset.",
            "A banking trojan or keylogger is confirmed.",
            "The user cannot tell what was installed before the trouble started.",
        ], "danger", width=250, label="Do not trust it"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 2 — slow PC
    out += [PageBreak(), S("Slow PC: diagnose before you clean", "slow_pc", size=19)]
    out.append(P("Slow is a symptom, not a diagnosis. Find the resource that is at 100%, then fix that. Most slow machines are limited by an old hard drive, low memory, startup apps, malware, heat, or a nearly full disk.", "Lead"))
    bottleneck = [
        ["What Task Manager shows", "Likely bottleneck", "Fix first"],
        ["Disk at 100% with low transfer speed, old HDD", "Failing or simply slow hard drive", "Back up, check SMART, replace with an SSD. The biggest single upgrade for an old PC."],
        ["Memory at 90%+ with paging or stutter", "Too little RAM or too many apps", "Close heavy tabs/apps, scan for malware, add RAM if slots exist. 16 GB is comfortable for Windows 11."],
        ["CPU at 100% from one app or Windows Update", "Background task, scan, malware, or weak CPU", "Identify the process, let updates finish, pause sync, scan offline. Check temps and power mode."],
        ["GPU at 100% only in games", "Normal GPU limit", "Lower game settings or resolution; update the GPU driver; check temperatures before blaming hardware."],
        ["Network high in idle", "Cloud sync, update, backup, or malware", "Identify the process; pause OneDrive or backups temporarily; scan the PC; check startup apps."],
        ["Long boot, desktop slow to load", "Startup apps, services, old HDD, profile", "Disable startup apps, migrate HDD to SSD, test a new user profile."],
    ]
    out.append(make_table(bottleneck, [160, 146, 218], font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(S("The tune-up in 8 steps", "slow_tuneup", size=13.5))
    out.append(steps([
        "<b>Record a baseline.</b> Open Task Manager (Ctrl+Shift+Esc) > Performance, then Processes. Note CPU, memory, disk, and GPU use at idle and during the slow task. This points to the fix.",
        "<b>Check storage.</b> Read SMART, check free space, and keep 15–20% of the drive empty. An HDD at 100% with no work being done should be cloned to an SSD. Never defragment an SSD; use Optimize-Volume with TRIM.",
        "<b>Check memory.</b> Open Task Manager > Performance > Memory. If the PC is near full while doing normal work and the RAM is upgradeable, add a matched module. On-board RAM can only be managed by closing heavy apps.",
        "<b>Cut startup load.</b> Task Manager > Startup apps. Disable updaters, chat, game launchers, and RGB tools. Keep security, audio, touchpad, and input-method services. Restart and time the boot again.",
        "<b>Scan for malware.</b> Run a Defender Offline scan and a full scan. Adware and coin miners often show up as constant CPU or GPU use even when the desktop is idle.",
        "<b>Update Windows and drivers.</b> Install quality updates, then install the official chipset and GPU driver. Check Device Manager for unknown devices. Do not rely on “driver updater” apps.",
        "<b>Lower the heat.</b> Clean dust, confirm the fan runs, and check idle/load temperatures. Set the power mode to Balanced or High performance while plugged in. A thermal-throttled CPU can lose half its speed.",
        "<b>Isolate the rest.</b> Use a clean boot (msconfig) to test background services. Create a new user profile to test profile corruption. Reset the browser and uninstall unused apps. If the PC is still slow with a healthy SSD and enough RAM, compare against a clean Windows install.",
    ], font_size="small", space_before=0, space_after=3))
    out.append(callout("Do not use these “fixes”", "Registry cleaners, “game boosters”, RAM downloaders, disabling the page file, randomly disabling Windows services, and defragmenting an SSD do not make a healthy PC faster. They can break updates, search, audio, or the boot process. If an app promises “300% faster”, close the tab.", "warning", small=True, space_before=0, space_after=2))

    # Page 3 — network / Wi-Fi
    out += [PageBreak(), S("Wi-Fi and network faults", "network", size=19)]
    out.append(P("Work from the PC outward: switch and adapter, driver, IP address, DNS, router, then internet provider. Test one layer at a time so you know which one failed.", "Lead"))
    rows = [
        ["Symptom", "Likely cause", "First tests"],
        ["No Wi-Fi networks listed", "Airplane mode, Wi-Fi off, adapter disabled, card/antenna", "Toggle Airplane mode and Wi-Fi; press the Wi-Fi/Fn key; restart; check Device Manager."],
        ["Wi-Fi adapter missing from Device Manager", "Disabled device, missing driver, loose card, hardware switch", "Show hidden devices; check WLAN AutoConfig service; reinstall the official driver; reseat the card if it still fails."],
        ["Connected, no internet", "DHCP, DNS, router, proxy, VPN", "ipconfig /all; ping gateway; ping 1.1.1.1; ping a domain; flush DNS; forget and rejoin."],
        ["“Limited” or 169.254.x.x address", "DHCP failed or wrong static IP", "Check adapter IPv4 is automatic; restart router; try another network; update driver."],
        ["Wi-Fi slow on one device only", "Signal, band, channel congestion, adapter power saving", "Move closer; use 5 GHz if available; test another device; disable adapter power saving; update driver."],
        ["Wi-Fi drops after sleep", "Power management, driver, router roaming", "Device Manager > Wi-Fi > Power Management > untick “Allow the computer to turn off this device”."],
        ["Ethernet does not work", "Cable, port, adapter, router", "Check link LEDs; try another known-good cable and router port; check Device Manager; run ipconfig."],
        ["Websites fail but apps work", "DNS, proxy, hosts file, browser", "nslookup microsoft.com; check DNS and proxy settings; run netsh winhttp reset proxy; try another browser."],
        ["Bluetooth missing or drops", "Driver, service, interference, disabled", "Check Device Manager and Bluetooth Support Service; remove and re-pair; update driver; test wired/USB."],
    ]
    out.append(make_table(rows, [130, 150, 244], font="TableSmall", first_col_bold=True, pad_v=2.8, pad_h=4.2))
    out.append(S("Connected, no internet: 8 checks", "network_steps", size=13.5))
    out.append(steps([
        "Restart the PC and the router/modem. Test another device on the same Wi-Fi. If every device is down, the fault is the router or provider.",
        "Run <b>ipconfig /all</b>. Confirm a valid IPv4 address, a Default Gateway, and DNS servers. A 169.254.x.x address means DHCP failed.",
        "Ping <b>127.0.0.1</b>, then the Default Gateway, then <b>1.1.1.1</b>, then <b>microsoft.com</b>. Stop at the first test that fails.",
        "If the gateway and IP answers work but names fail, flush DNS and check DNS settings. Temporarily set a trusted DNS such as 1.1.1.1 or 8.8.8.8 on your own network.",
        "Turn off VPN, proxy software, and browser extensions that change routing. Run <b>netsh winhttp reset proxy</b> in an admin prompt.",
        "Update or roll back the Wi-Fi/Ethernet driver from the PC maker. In Device Manager, uninstall the adapter without deleting the driver and scan for hardware changes.",
        "If only this PC is affected and the adapter is stuck, run <b>netsh winsock reset</b> and <b>netsh int ip reset</b>, then restart. Recheck VPN software afterward.",
        "If the adapter still disappears, test a USB Wi-Fi adapter or a Linux live USB. If Linux also fails, the internal card, antenna, or slot is suspect.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    out.append(callout("Slow Wi-Fi but fast Ethernet", "Wi-Fi is shared radio space. Test 5 GHz versus 2.4 GHz, move closer, and check for interference from microwaves, cordless phones, and thick walls. A USB Wi-Fi adapter is a cheap fix for an old laptop. For a desktop, wired Ethernet is faster and more stable.", "tip", small=True, space_before=0, space_after=2))

    # Page 4 — audio / printer / USB / camera / shell
    out += [PageBreak(), S("Audio, printer, USB, camera, and shell faults", "audio_printer", size=19)]
    out.append(P("These are mostly configuration or driver faults. Test with a simple app, check the default device, then reinstall the official driver. Replace hardware only after the software checks fail.", "Lead"))
    out.append(side_by_side(
        sidebar_box("No sound", [
            "Check the volume icon, mute, and the output device in Quick Settings. Pick the speakers, headphones, or monitor you actually use.",
            "Open Volume Mixer and confirm the app is not muted or at zero.",
            "Test with another app and another output. HDMI/DisplayPort audio goes to the monitor or TV, not the laptop speakers.",
            "In services.msc, start Windows Audio and Windows Audio Endpoint Builder; set both to Automatic.",
            "In Device Manager, check Sound, video and game controllers for yellow marks. Reinstall the official Realtek, Intel, or vendor audio driver.",
            "For headsets, check the jack/mute switch and test on another device.",
        ], "info", width=250, label="Audio"),
        sidebar_box("Printer offline or stuck", [
            "Power-cycle the printer and confirm it is on the same Wi-Fi or USB port.",
            "Open Settings > Bluetooth & devices > Printers & scanners > open print queue. Cancel stuck jobs. Power-cycle the printer to clear its memory.",
            "Restart the Print Spooler service: services.msc > Print Spooler > Restart. If jobs will not clear, stop the service, clear the queue, then start it.",
            "Set the correct printer as default and turn off “Let Windows manage my default printer” if it keeps switching.",
            "Reinstall the full driver and software package from the printer maker, not a generic driver.",
            "For a network printer, print a configuration page and check its IP address; reserve that IP in the router.",
        ], "info", width=250, label="Printer"),
        left_w=250, gap=24, space_before=0, space_after=4,
    ))
    out.append(side_by_side(
        sidebar_box("USB device not recognised", [
            "Try a rear USB port on a desktop, another cable, and another device. Use a data cable, not a charge-only cable.",
            "Open Device Manager. Uninstall “Unknown USB Device (Device Descriptor Request Failed)”, unplug, then Scan for hardware changes.",
            "In USB Root Hub > Power Management, untick “Allow the computer to turn off this device” for the test.",
            "Install chipset and USB drivers from the PC maker. A powered USB hub helps bus-powered drives.",
            "Clean lint from USB-C ports with a plastic tool. Bent pins or a cracked port need replacement.",
        ], "tip", width=250, label="USB"),
        sidebar_box("Camera and microphone", [
            "Check the physical privacy shutter and the keyboard mic-mute key.",
            "Settings > Privacy & security > Camera or Microphone: turn access on for the device and for the app.",
            "In Device Manager, check Cameras / Imaging devices and Audio inputs for yellow marks or disabled devices.",
            "Reinstall the official camera/audio driver. In BIOS, check that the camera is not disabled.",
            "Test with the Camera app and Sound Settings > Input. A headset mic must be selected as the input.",
        ], "tip", width=250, label="Camera / mic"),
        left_w=250, gap=24, space_before=0, space_after=4,
    ))
    out.append(side_by_side(
        sidebar_box("Black desktop or dead Start menu", [
            "Press Ctrl+Shift+Esc > File > Run new task, type <b>explorer.exe</b>, press Enter.",
            "If the desktop returns, restart Explorer in Task Manager or reboot. If it recurs, run SFC and DISM.",
            "Uninstall the latest update or display driver if the problem began after a change.",
            "Create a new user account and test. If the new profile works, move files to it; the old profile is corrupt.",
            "Scan for malware if the taskbar, search, or default apps keep breaking.",
        ], "warning", width=250, label="Windows shell"),
        sidebar_box("Bluetooth missing or pairing fails", [
            "Check Airplane mode and the Bluetooth toggle. Remove the device from Settings and pair it again.",
            "Run services.msc and confirm Bluetooth Support Service is running and set to Manual or Automatic.",
            "In Device Manager, check Bluetooth for yellow marks. Reinstall the official combo Wi-Fi/Bluetooth driver.",
            "Remove other nearby Bluetooth devices during pairing. USB 3.0 hubs and 2.4 GHz receivers can cause interference.",
            "If the radio is missing in BIOS and Windows, the combo card or antenna may be loose.",
        ], "info", width=250, label="Bluetooth"),
        left_w=250, gap=24, space_before=0, space_after=3,
    ))
    out.append(callout("One change at a time", "If you reset the spooler, reinstall the driver, and delete the printer all at once, you will not know which step fixed it. Write down the result of each change in the repair log.", "tip", small=True, space_before=0, space_after=2))

    # Page 5 — drivers
    out += [PageBreak(), S("Install, update, and roll back drivers", "drivers_install", size=19)]
    out.append(P("A driver is the translator between Windows and a device. Get it from the PC maker for laptops and from the component maker for custom desktops. Driver packs and “updater” tools are a common source of faults.", "Lead"))
    out.append(S("The safe driver order after a clean install", "driver_order", size=13.5))
    out.append(steps([
        "<b>Identify the machine.</b> Run <b>winver</b> and <b>msinfo32</b>. Note the model, Windows edition/build, architecture (x64 or ARM64), and BIOS version. For a laptop, use the serial number on the maker's support page.",
        "<b>Install the chipset and management drivers first.</b> For Intel, this is the Chipset Device Software, Management Engine, Serial I/O, and HID/Serial IO. For AMD, install the chipset package. These provide the device IDs later drivers expect.",
        "<b>Install storage and input drivers.</b> Intel RST/VMD or AMD RAID only if the machine uses RAID/RST mode. Install touchpad, card reader, and chipset GPIO drivers. Do not switch storage mode after Windows is installed without the BitLocker key and a plan.",
        "<b>Install network drivers.</b> LAN, Wi-Fi, and Bluetooth from the PC maker. If Wi-Fi is missing after setup, use a USB Ethernet adapter or another PC to download the driver first.",
        "<b>Install audio, camera, and graphics.</b> Audio from the PC maker for laptops; GPU from AMD, NVIDIA, or Intel. During a GPU change or after artifacts, use DDU in Safe Mode, then install the official driver.",
        "<b>Update BIOS/firmware last.</b> Suspend BitLocker, connect AC power, and use the maker's exact file. Do not flash from a battery or over a remote desktop. Never interrupt a BIOS update.",
        "<b>Confirm in Device Manager.</b> No yellow triangles or “Other devices”. Open <b>dxdiag</b> to verify GPU and audio drivers. Check Event Viewer for device errors, then test sleep, sound, Wi-Fi, and graphics.",
        "<b>Keep a known-good version.</b> Note the driver version that works. If a game or app breaks after an update, roll back and wait for the next vendor release.",
    ], font_size="small", space_before=0, space_after=3))
    sources = [
        ["Device", "Where to get the driver", "Note"],
        ["Laptop chipset, Wi-Fi, audio, touchpad, camera", "Laptop maker's support page (Dell, HP, Lenovo, Acer, ASUS, MSI, Samsung, etc.)", "Use the exact model/serial and Windows version. Install chipset first."],
        ["Desktop motherboard chipset, LAN, audio, Wi-Fi", "Motherboard maker's support page", "Match the board revision, not just the model name."],
        ["AMD graphics", "amd.com/en/support/download/drivers.html", "Choose the exact GPU or APU; use the WHQL/Recommended release for stability."],
        ["NVIDIA graphics", "nvidia.com/en-us/drivers/", "Use Game Ready or Studio. Use DDU when switching drivers or fixing artifacts."],
        ["Intel graphics and chipset", "intel.com/content/www/us/en/support/detect.html", "The automatic tool works on Windows; you can also download by device name."],
        ["Printers and scanners", "Printer maker's support page", "Install the full package for scanning and fax features, not only the basic driver."],
        ["Unknown device", "Device Manager > Properties > Details > Hardware Ids (VEN_ and DEV_)", "Search the vendor and device IDs; do not install random drivers from aggregator sites."],
    ]
    out.append(make_table(sources, [148, 220, 156], font="TableSmall", first_col_bold=True, pad_v=2.8, pad_h=4.2))
    out.append(side_by_side(
        sidebar_box("Roll back a bad driver", [
            "Device Manager > right-click the device > Properties > Driver > Roll Back Driver. This works if Windows kept the old driver.",
            "If Roll Back is greyed out: Uninstall device (keep the driver files if offered), restart, and install the known-good package from the maker.",
            "For GPUs, DDU in Safe Mode removes leftover AMD/NVIDIA/Intel files before a clean install.",
            "Create a restore point before major driver work, and note the version number in the job sheet.",
        ], "tip", width=250, label="Undo a driver"),
        sidebar_box("Do not install driver packs", [
            "Bundled “driver updaters” often install the wrong device IDs, bundled adware, or generic drivers that break sleep and audio.",
            "Windows Update is fine for most devices, but for a problem device prefer the PC or chip maker's official package.",
            "A missing driver is usually a chipset or unknown-device ID problem, not a reason to reinstall Windows.",
            "Never download drivers from a pop-up ad or a file-sharing mirror.",
        ], "danger", width=250),
        left_w=250, gap=24, space_before=3, space_after=2,
    ))

    # Page 6 — clean install
    out += [PageBreak(), S("Clean install Windows: 12 steps", "clean_install", size=19)]
    out.append(P("A clean install erases the system drive and builds a fresh Windows. It is the right fix for deep corruption, malware, or a new SSD. It is a bad first step when the only problem is a driver or a boot file.", "Lead"))
    out.append(steps([
        "<b>Back up and verify.</b> Copy Desktop, Documents, Downloads, Pictures, videos, browser bookmarks/passwords, and app license keys to an external drive. Open a few copied files on another PC. Save the BitLocker recovery key.",
        "<b>Make a list of apps and settings.</b> Check installed programs, email accounts, Wi-Fi names/passwords, printer names, and any custom settings. Sync browsers to a trusted account if you use that feature.",
        "<b>Create the Windows USB.</b> Use Microsoft's Media Creation Tool or the official Windows 11 ISO with Rufus (rufus.ie). Use an empty 8 GB or larger USB drive. The tool erases it.",
        "<b>Pre-download the essentials.</b> Save the Wi-Fi, chipset, storage, and GPU drivers on a second USB drive or a folder on the backup drive. Windows setup may not include your Wi-Fi driver.",
        "<b>Set the BIOS/UEFI.</b> Back up the BitLocker key. Boot mode should be UEFI for Windows 11; Secure Boot on. If you need a USB boot, enter the boot menu (often F12, F11, F9, or Esc) and choose the UEFI USB entry.",
        "<b>Start Setup.</b> Choose language and keyboard, click Install now, and skip the product key if Windows was already licensed. Select the correct edition (Home or Pro) and accept the license.",
        "<b>Choose Custom.</b> Delete only partitions on the target disk. For a clean install on that disk, remove its Windows, recovery, and data partitions until it is unallocated. Never delete another disk by mistake.",
        "<b>Install and restart.</b> Setup copies files and restarts several times. Remove the USB when asked so you do not boot back into Setup.",
        "<b>Finish the out-of-box setup.</b> Connect to Wi-Fi, sign in, or choose an offline/limited account if you prefer and your edition allows it. Name the PC clearly.",
        "<b>Install drivers and updates.</b> Install chipset, Wi-Fi, audio, and GPU drivers, then run Windows Update repeatedly until no more updates appear. Confirm Device Manager is clean.",
        "<b>Restore data and apps.</b> Install apps from official sources, restore files into the new user folders, and reconnect cloud sync and printers. Do not copy an old Windows folder or registry hive back.",
        "<b>Secure and verify.</b> Turn on BitLocker if appropriate and save the key. Check activation, sleep, audio, Wi-Fi, camera, temps, and a full restart. Then wipe or keep the old drive as agreed.",
    ], font_size="small", space_before=0, space_after=3))
    out.append(side_by_side(
        sidebar_box("Windows 11 minimums", [
            "64-bit processor, 2+ cores, 1 GHz or faster, on Microsoft's supported CPU list.",
            "4 GB RAM, 64 GB storage, UEFI with Secure Boot, TPM 2.0.",
            "DirectX 12 / WDDM 2.0 graphics and a 9-inch, 720p display.",
            "Internet access is needed for first setup on most editions. Check Microsoft's current requirements before promising an upgrade.",
        ], "info", width=250, label="Before you start"),
        sidebar_box("Activation after a clean install", [
            "If the PC had a digital license, Setup usually reactivates when it sees the hardware and signs in with the linked Microsoft account.",
            "Use a valid Windows 10/11 key if you have one. Old Windows 7/8 keys may not activate Windows 11.",
            "If activation fails after a motherboard change, use Settings > Activation > Troubleshoot.",
            "Do not use key generators or cracked activators; they are malware.",
        ], "warning", width=250, label="Licensing"),
        left_w=250, gap=24, space_before=0, space_after=2,
    ))

    # Page 7 — backup and maintenance
    out += [PageBreak(), S("Backups, recovery, and preventive care", "backup", size=19)]
    out.append(P("A repair is not finished until the data is safe and the customer knows how to keep it that way. The best backup is automatic, tested, and offline from the PC.", "Lead"))
    out.append(kpi_row([
        ("Rule 01", "3 COPIES", "Keep the original plus two backups of important data."),
        ("Rule 02", "2 MEDIA", "Use two different types: for example, an external drive and cloud storage."),
        ("Rule 03", "1 OFF-SITE", "Keep one copy away from the building, or offline from ransomware."),
    ], widths=[160, 160, 204]))
    backup_methods = [
        ["Method", "Good for", "Watch out for"],
        ["External drive + File History or Windows Backup", "Automatic file versions, simple home use", "Ransomware can encrypt a connected drive. Disconnect it after backup."],
        ["Disk image (Macrium, Acronis, Clonezilla)", "Full system restore after disk failure", "Image must be tested. Keep the rescue USB and password."],
        ["OneDrive, Google Drive, Dropbox", "Sync and quick access across devices", "Sync is not a true backup. Deleted or encrypted files sync too, unless version history saves you."],
        ["Cloud backup service", "Off-site, versioned, ransomware-resistant", "Subscription cost. Initial upload can take days."],
        ["NAS with snapshots", "Home/office multiple PCs", "Needs setup and protection. Snapshots are not a substitute for off-site."],
    ]
    out.append(make_table(backup_methods, [168, 150, 206], font="TableSmall", first_col_bold=True, pad_v=2.9, pad_h=4.2))
    out.append(S("Make a backup you can actually restore: 6 steps", size=13.5))
    out.append(steps([
        "Choose the data by value: documents, photos, finances, project files, browser bookmarks, and app license keys. Skip the whole Windows folder.",
        "Use an external drive at least twice the size of the data. Format it exFAT for Windows/Mac sharing, or NTFS for Windows only.",
        "Run the backup with File History, Windows Backup, or a disk-image tool. Keep the first backup disconnected when it finishes.",
        "Open several random files from the backup on a different PC. A backup you have never restored is only a hope.",
        "Schedule automatic backups and check the last-success date weekly. Keep one copy off-site or offline.",
        "Before a repair, make a fresh copy. After the repair, confirm the original data is intact before you delete any copy.",
    ], two_col=True, font_size="small", space_before=0, space_after=3))
    schedule = [
        ["When", "Preventive task"],
        ["Weekly", "Check backup success; run a quick malware scan; clear dust from vents; review startup apps."],
        ["Monthly", "Install Windows and driver updates; clean temporary files; check SMART health and free space; test a restore."],
        ["Every 3–6 months", "Open the case and clean dust; check fans and temperatures; verify battery health on laptops; review installed apps."],
        ["Yearly", "Test the UPS/surge protector; replace old thermal paste if temps are high; plan an SSD or RAM upgrade for aging machines."],
        ["Before any repair", "Back up data, record the BitLocker key, note the symptom, and take photos of the setup."],
    ]
    out.append(make_table([["When", "Preventive task"]] + schedule, [94, 430], font="TableSmall", first_col_bold=True, pad_v=3.0, pad_h=4.2))
    out.append(callout("Data recovery: first response", "Deleted or formatted drive on a healthy disk: stop using it and recover to a different drive with Recuva, PhotoRec, or TestDisk. Clicking, not detected, or physically damaged drive: power off and use a lab. Ransomware: disconnect the backup and do not pay. For any case where the data is worth more than the repair, a professional evaluation is the cheapest safe step.", "warning", small=True, space_before=3, space_after=2))
    return out
