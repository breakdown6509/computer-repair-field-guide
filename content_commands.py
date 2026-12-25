"""Chapter 08 - Command Reference & Scripting (expert edition)."""
from guide_lib import (ChapterHeader, P, PageBreak, callout, codebox, make_table, side_by_side,
)
from content_start import S, pg


def chapter_commands(pages):
    out = [PageBreak(), ChapterHeader(
        "08", "Command Reference & Scripting",
        "Disk, boot, BitLocker, network, event, CIM and cross-platform rescue commands with risk labels",
        "ch08"
    )]

    # Page 1 - disk and file system
    out.append(S("Disk, file system and image commands", "cmd_disk", size=18.5))
    out.append(P("Quote exact command output in the job record. Drive letters change in WinRE and WinPE; resolve volumes with diskpart > list volume or Get-Volume before any write. The Risk column is for the command as written, not for a dry run.", "Lead"))
    rows = [
        ["chkdsk C: /scan", "Online NTFS scan; no repair. Event 26226 or Wininit 1001 reports the result.", "SAFE"],
        ["chkdsk C: /spotfix", "Online repair of the $SpotFix queue; briefly dismounts the volume. Run /scan first.", "CAUTION"],
        ["chkdsk C: /offlinescanandfix", "Takes the volume offline, scans every sector, and repairs. Hours on large HDDs.", "CAUTION"],
        ["chkdsk C: /f  |  /r", "WinRE/recovery use. /r rescans every sector; never run on a failing drive with unique data.", "DANGER"],
        ["sfc /verifyonly", "Read-only integrity check of protected system files. Log: CBS.log.", "SAFE"],
        ["sfc /scannow", "Repairs protected files from the local component store. Use /scanfile=C:\\path for one file.", "CAUTION"],
        ["DISM /Online /Cleanup-Image /CheckHealth", "Reads the component-store corruption flag. Fast; no changes.", "SAFE"],
        ["DISM /Online /Cleanup-Image /ScanHealth", "Full component-store scan; 10-30 minutes. /RestoreHealth repairs from Windows Update or /Source.", "CAUTION"],
        ["DISM /Online /Cleanup-Image /AnalyzeComponentStore", "Reports WinSxS reclaimable space and component-store cleanup recommendation.", "SAFE"],
        ["DISM /Online /Cleanup-Image /StartComponentCleanup", "Removes superseded components. Add /ResetBase to make existing updates non-removable.", "CAUTION"],
        ["fsutil dirty query C:", "Shows whether the volume dirty bit is set. Use fsutil dirty set C: only in WinRE with data safe.", "SAFE"],
        ["fsutil behavior query DisableDeleteNotify", "TRIM state: 0 enabled, 1 disabled. set DisableDeleteNotify 0 re-enables it.", "SAFE"],
        ["diskpart", "Interactive: list disk, select disk N, detail disk, list partition, list volume. Verify model/size before writes.", "CAUTION"],
        ["diskpart > clean", "Erases partition table and boot sectors on the selected disk. No undo.", "DANGER"],
        ["create partition efi size=260", "diskpart: creates an ESP on a GPT disk. Format fs=fat32 quick; assign letter=S; then bcdboot.", "CAUTION"],
        ["robocopy SRC DST /E /COPY:DAT /DCOPY:T /R:2 /W:2 /XJ", "Data copy with retries and junction exclusion. /MIR mirrors and deletes extra files in DST.", "CAUTION"],
        ["wbadmin start backup -backupTarget:E: -include:C: -allCritical", "Block-level Windows backup to E:. Check free space and BitLocker state first.", "CAUTION"],
        ["wbadmin start sysrecovery -version:MM/DD/YYYY-HH:MM", "WinRE system recovery from a Windows Backup image. Replaces the system volume.", "DANGER"],
    ]
    out.append(make_table([["Command", "Action and rule", "Risk"]] + rows, [168, 248, 68],
                          font="TableTiny", col_styles={0: "TableCodeSmall", 2: "TableBoldSmall"},
                          aligns={2: "CENTER"}, pad_v=2.35, pad_h=3.9))
    out.append(callout("Two commands that destroy data without a prompt", "<b>diskpart clean</b> and <b>wbadmin start sysrecovery</b> act immediately once committed. <b>chkdsk /r</b> on a failing drive can consume the remaining readable sectors. Confirm the model and capacity, image first when the data matters, and never run disk commands from a script that selects a disk by number without checking the model.", "danger", small=True, space_before=3, space_after=2))

    # Page 2 - boot, recovery, encryption
    out += [PageBreak(), S("Boot, recovery, BitLocker and imaging commands", "cmd_boot", size=18.5)]
    out.append(P("Match the firmware mode before writing boot files. UEFI uses GPT plus a FAT32 ESP and bootmgfw.efi; legacy uses MBR plus the active partition. A single bcdboot or bootsect command with the wrong mode makes the install unbootable.", "Lead"))
    rows = [
        ["bcdedit /enum all", "Lists real BCD entries, including winload/winresume and recovery entries. /enum firmware lists UEFI NVRAM entries (admin).", "SAFE"],
        ["bcdedit /store S:\\EFI\\Microsoft\\Boot\\BCD /enum all", "Inspect the ESP BCD store directly from WinRE. Use /export S:\\BCD-backup before edits.", "SAFE"],
        ["bcdedit /store S:\\...\\BCD /set {default} path \\Windows\\system32\\winload.efi", "Repairs a wrong loader path. Prefer rebuilding with bcdboot.", "CAUTION"],
        ["bcdboot D:\\Windows /s S: /f UEFI /l en-us", "Rebuilds UEFI boot files on ESP S: from Windows on D:. For legacy use /f BIOS on the active partition.", "CAUTION"],
        ["bootrec /scanos  |  bootrec /rebuildbcd", "WinRE BCD scan and rebuild as separate commands. Rebuildbcd can add duplicate entries; inspect with bcdedit /enum.", "CAUTION"],
        ["bootrec /fixmbr  |  bootrec /fixboot", "Legacy MBR only, run as separate operations: writes MBR code, then boot sector to the system volume. /fixboot can fail on UEFI.", "CAUTION"],
        ["bootsect /nt60 SYS /mbr", "Legacy only: writes boot code for NTFS/BOOTMGR. Do not use on UEFI GPT disks.", "CAUTION"],
        ["reagentc /info | /disable | /enable | /boottore", "Inspect, stage, re-register, or boot into WinRE. /disable moves Winre.wim to System32\\Recovery.", "CAUTION"],
        ["manage-bde -status C:", "Encryption percentage, protection status, lock state, and key protectors.", "SAFE"],
        ["manage-bde -protectors -get C:", "Numerical password ID and TPM protector details. Save the 48-digit key before firmware work.", "SAFE"],
        ["manage-bde -protectors -disable C: -rebootcount 1", "Suspends BitLocker for one reboot before BIOS, TPM, boot-order, or hardware changes.", "CAUTION"],
        ["manage-bde -unlock C: -RecoveryPassword &lt;48-digit-key&gt;", "Unlocks a locked volume from WinRE. Follow with -lock C: or -protectors -enable C: as appropriate.", "CAUTION"],
        ["manage-bde -off C:", "Decrypts the volume and removes BitLocker protection. Long operation; exposes data at rest.", "DANGER"],
        ["vssadmin list shadows  /  list writers", "Lists shadow copies and VSS writer state. Check writers before imaging or backup.", "SAFE"],
        ["vssadmin delete shadows /for=C: /oldest", "Deletes shadow copies. /all deletes every restore point and shadow; recovery points are lost.", "DANGER"],
        ["pnputil /enum-drivers", "Lists third-party INF packages in the driver store, including oemNN.inf names.", "SAFE"],
        ["pnputil /add-driver X:\\drv\\*.inf /install /subdirs", "Stages and installs drivers. Works in WinPE and Windows; check publisher and architecture first.", "CAUTION"],
        ["pnputil /delete-driver oemNN.inf /uninstall /force", "Removes a driver package and attempts to unbind devices. /force can remove a boot-critical driver.", "DANGER"],
        ["verifier /standard /driver drv.sys", "Enables targeted Driver Verifier flags for one third-party driver. Run verifier /reset from WinRE if boot fails.", "CAUTION"],
    ]
    out.append(make_table([["Command", "Action and rule", "Risk"]] + rows, [184, 232, 68],
                          font="TableTiny", col_styles={0: "TableCodeSmall", 2: "TableBoldSmall"},
                          aligns={2: "CENTER"}, pad_v=1.55, pad_h=3.7))
    out.append(codebox([
        "bcdboot D:\\Windows /s S: /f UEFI /l en-us",
        "bcdedit /store S:\\EFI\\Microsoft\\Boot\\BCD /enum all",
        "manage-bde -protectors -disable C: -rebootcount 1",
        "vssadmin list shadows",
        "verifier /reset",
    ], "WinRE / admin Command Prompt - verify drive letters with diskpart first", small=True, space_before=2, space_after=1))

    # Page 3 - network and capture
    out += [PageBreak(), S("Network, DNS, TLS and packet capture commands", "cmd_net", size=18.5)]
    out.append(P("Work outward from the stack: local interface, gateway, IP routing, DNS, TCP/TLS, then the service. Capture at the narrowest point and keep a time-correlated log so the event can be matched to Windows event timestamps.", "Lead"))
    rows = [
        ["ipconfig /all  |  /flushdns  |  /displaydns", "Adapter, DNS, DHCP, and MAC details; clear or inspect the resolver cache.", "SAFE"],
        ["ipconfig /release  |  /renew", "Drops and renews the DHCP lease. Brief loss of connectivity.", "SAFE"],
        ["ping -f -l 1472 host", "DF-bit MTU probe (1500-byte packet with 28-byte IP/ICMP headers). A failure points to MTU/PMTUD.", "SAFE"],
        ["tracert -d host  |  pathping host", "Hop path and per-hop loss/latency. pathping runs longer and reports loss per hop.", "SAFE"],
        ["nslookup -type=SRV _ldap._tcp.domain  |  Resolve-DnsName host -Type A", "DNS record lookup. Compare against the adapter's configured DNS server.", "SAFE"],
        ["Test-NetConnection host -Port 443 -TraceRoute", "PowerShell TCP port test and route. Use -InformationLevel Detailed for source interface.", "SAFE"],
        ["curl.exe -vk --max-time 10 https://host/", "Verbose TLS handshake, certificate chain, headers, and HTTP status. -k ignores trust only for diagnosis.", "SAFE"],
        ["openssl s_client -connect host:443 -servername host -showcerts", "Live TLS handshake, negotiated version/cipher, and server chain. Verify SNI and expiry.", "SAFE"],
        ["netsh wlan show interfaces  |  networks mode=bssid", "Per-interface radio, signal, channel, and BSSID details; scan nearby APs with bands/channels.", "SAFE"],
        ["netsh wlan show profiles name=\"SSID\" key=clear", "Shows a saved profile and cleartext PSK. Protect the output as a credential.", "SENSITIVE"],
        ["netsh winhttp show proxy  |  reset proxy", "WinHTTP proxy used by services and Windows Update; reset removes static/managed proxy.", "CAUTION"],
        ["netsh winsock reset  |  netsh int ip reset", "Rebuilds Winsock catalog or TCP/IP stack. Restart required; may affect VPN/LSP/firewall drivers.", "CAUTION"],
        ["netstat -ano  |  Get-NetTCPConnection", "Connections, listening ports, state, and owning PID. Match PID with Get-Process.", "SAFE"],
        ["arp -a  |  route print  |  Get-NetRoute", "Neighbor cache, routing table, interface metrics, and next hop.", "SAFE"],
        ["netsh trace start capture=yes tracefile=C:\\trace.etl maxsize=512", "Built-in packet/ETW capture. Stop with netsh trace stop; convert ETL for Wireshark.", "SAFE"],
        ["pktmon filter add -p 443", "Adds a packet filter. Then pktmon start --capture --comp nics -f C:\\cap.etl; pktmon etl2pcap cap.etl -o cap.pcapng.", "SAFE"],
        ["Get-WinEvent -LogName System -ProviderName Schannel -MaxEvents 50", "TLS handshake failures (36871/36874/36888) and certificate errors, with process and remote endpoint.", "SAFE"],
    ]
    out.append(make_table([["Command", "Use and rule", "Risk"]] + rows, [196, 232, 56],
                          font="TableTiny", col_styles={0: "TableCodeSmall", 2: "TableBoldSmall"},
                          aligns={2: "CENTER"}, pad_v=1.75, pad_h=3.8))
    out.append(codebox([
        "pktmon filter remove",
        "pktmon filter add -p 443",
        "pktmon start --capture --comp nics --comp tp --pkt-size 128 -f C:\\cap.etl",
        "pktmon stop",
        "pktmon etl2pcap C:\\cap.etl -o C:\\cap.pcapng",
    ], "pktmon capture -> Wireshark / pktmon pcapng (admin)", small=True, space_before=2, space_after=1))

    # Page 4 - health, events, drivers, Defender
    out += [PageBreak(), S("Events, firmware, power and security commands", "cmd_health", size=18.5)]
    out.append(P("Collect facts before changing state. Event IDs and provider names are more reliable than a UI summary; save the raw event XML when a failure becomes a warranty or customer dispute.", "Lead"))
    rows = [
        ["wevtutil qe System /q:\"*[System[(EventID=1001)]]\" /rd:true /c:10 /f:text", "Last ten BugCheck events with dump path. Replace the filter with EventID=41, 19, or 129 as needed."],
        ["Get-WinEvent -FilterHashtable @{LogName='System'; Id=41,1001; StartTime=(Get-Date).AddDays(-7)}", "Filters by log, ID, and time. Add ProviderName; export with Export-Clixml or ConvertTo-Json."],
        ["Get-WinEvent -LogName 'Microsoft-Windows-WHEA-Logger/Operational' -MaxEvents 20", "WHEA error records. If the operational log is absent, use the System log with ProviderName='Microsoft-Windows-WHEA-Logger'."],
        ["Get-WinEvent -LogName Setup -MaxEvents 40", "Windows setup/update failures with error codes and phase; pair with setupact/setuperr.log."],
        ["powercfg /batteryreport /output C:\\battery.html", "Design vs full-charge capacity, cycle count, and recent drain history for the installed battery."],
        ["powercfg /sleepstudy /output C:\\sleep.html", "Modern Standby session analysis: blockers, drains, wake sources, and device activity per session."],
        ["powercfg /energy /output C:\\energy.html", "60-second trace of devices/drivers blocking sleep or wasting power. Run as admin and compare AC vs battery; a battery-only run flags normal wake/device behavior."],
        ["powercfg /requests  |  /lastwake  |  /devicequery wake_armed", "Active power requests, last wake source, and devices allowed to wake the system."],
        ["tpmtool getdeviceinformation  |  Get-Tpm", "TPM presence, ready/owned state, version, hierarchy, and PCR policy baseline. Do not clear without the BitLocker key."],
        ["Confirm-SecureBootUEFI  |  msinfo32", "PowerShell reports True/False or an error on legacy BIOS. msinfo32 shows Secure Boot State and BIOS mode."],
        ["slmgr /dlv  |  slmgr /xpr", "License channel, activation ID, remaining KMS grace, and activation status. Licensing, not hardware."],
        ["Get-MpComputerStatus  |  Get-MpThreatDetection", "Defender engine/platform version, signature age, tamper protection, scan state, and detection history."],
        ["MpCmdRun.exe -Scan -ScanType 2", "Defender full scan from the CLI (path: ProgramData\\Microsoft\\Windows Defender\\Platform\\...\\MpCmdRun.exe). Use -ScanType 1 for quick."],
        ["sc query &lt;name&gt;  |  sc qc &lt;name&gt;  |  Get-Service", "Service state, binary path, start type, and dependencies. Check binary path for hijacked service entries."],
        ["Get-AuthenticodeSignature C:\\path\\file.sys", "Signature status and signer. Unsigned or mismatched boot-critical drivers are a fault indicator, not automatically malware."],
        ["Get-CimInstance Win32_BIOS  |  Get-CimInstance Win32_BaseBoard", "SMBIOS BIOS version/date and board serial/model/revision for firmware lookup and parts ordering."],
    ]
    out.append(make_table([["Command", "Use"]] + rows, [234, 250], font="TableTiny",
                          col_styles={0: "TableCodeSmall"}, pad_v=2.25, pad_h=4.0))
    out.append(codebox([
        "Get-WinEvent -FilterHashtable @{LogName='System'; Id=41,1001} -MaxEvents 10 | Format-List TimeCreated,Id,ProviderName,Message",
        "Get-WinEvent -LogName System -ProviderName 'Microsoft-Windows-WHEA-Logger' -MaxEvents 20 | Format-List TimeCreated,Id,Message",
        "Get-WinEvent -LogName Setup -MaxEvents 20 | Format-List TimeCreated,Id,Message",
    ], "Event collection examples (admin PowerShell)", small=True, space_before=2, space_after=2))

    # Page 5 - PowerShell / CIM / automation
    out += [PageBreak(), S("PowerShell, CIM and automation for bench work", "cmd_powershell", size=18.5)]
    out.append(P("Use CIM cmdlets rather than legacy WMI or wmic (wmic is removed from current Windows 11 builds). Prefer structured objects, explicit error handling, and a transcript for any script that changes a customer system.", "Lead"))
    ps = [
        ["Inventory", "Get-CimInstance Win32_OperatingSystem, Win32_ComputerSystem, Win32_BIOS, Win32_BaseBoard, Win32_Processor, Win32_PhysicalMemory, Win32_DiskDrive, Win32_PnPEntity."],
        ["Pipeline", "Where-Object, Select-Object, Sort-Object, Group-Object, Measure-Object, ForEach-Object, Format-Table/-List, ConvertTo-Json/Csv, Export-Csv."],
        ["Search", "Get-Content file -ReadCount 0; Select-String -Pattern 'error|failed' -Path C:\\Windows\\Logs\\CBS\\CBS.log; Get-ChildItem -Recurse."],
        ["WMI/CIM namespaces", "Get-CimClass -Namespace root\\wmi; Get-CimInstance -Namespace root\\wmi -ClassName MSAcpi_ThermalZoneTemperature; root\\StandardCimv2 for MSFT_Net*; root\\Microsoft\\Windows\\Defender."],
        ["Storage", "Get-Disk, Get-PhysicalDisk, Get-Partition, Get-Volume, Get-StorageReliabilityCounter, Get-FileHash -Algorithm SHA256, Optimize-Volume -ReTrim."],
        ["Drivers/packages", "Get-WindowsDriver -Online -All; Get-WindowsPackage -Online; Get-AppxPackage -AllUsers; Get-AppxProvisionedPackage -Online; Get-PnpDevice -Status Error."],
        ["Security", "Get-MpComputerStatus; Get-NetFirewallProfile; Get-NetConnectionProfile; Get-LocalUser; Get-LocalGroupMember Administrators; Get-BitLockerVolume."],
        ["Remote", "Invoke-Command -ComputerName PC -ScriptBlock {...} -Credential; New-PSSession; Enter-PSSession; Copy-Item -ToSession."],
        ["Sessions/logs", "Start-Transcript -Path C:\\job.txt; Stop-Transcript. $ErrorActionPreference='Stop'; try { } catch { $_ | Format-List * -Force }."],
        ["WMI repository", "winmgmt /verifyrepository; winmgmt /salvagerepository (salvage usable parts); winmgmt /resetrepository (WinPE only; rebuilds repo)."],
        ["Scheduling", "Register-ScheduledTask / New-ScheduledTaskAction / New-ScheduledTaskTrigger; schtasks /query /fo LIST /v; Get-ScheduledTask | Where State -ne Ready."],
        ["Signing/execution", "Get-ExecutionPolicy -List; Set-ExecutionPolicy -Scope Process Bypass; Get-AuthenticodeSignature; Set-AuthenticodeSignature with a code-signing cert."],
    ]
    out.append(make_table([["Area", "Cmdlets and classes"]] + ps, [96, 388], font="TableTiny",
                          first_col_bold=True, pad_v=2.65, pad_h=4.0))
    out.append(codebox([
        "# Read-only system report to CSV on the bench USB",
        "$out = 'E:\\jobs\\' + $env:COMPUTERNAME + '-' + (Get-Date -Format yyyyMMdd-HHmm) + '.csv'",
        "$row = [pscustomobject]@{",
        "  Model = (Get-CimInstance Win32_ComputerSystem).Model",
        "  BIOS = (Get-CimInstance Win32_BIOS).SMBIOSBIOSVersion",
        "  OS = (Get-CimInstance Win32_OperatingSystem).Caption",
        "  Build = (Get-CimInstance Win32_OperatingSystem).BuildNumber",
        "  RAM_GB = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)",
        "  DiskErrors = @(Get-WinEvent -FilterHashtable @{LogName='System';Id=7,11,51,129,153} -ErrorAction SilentlyContinue).Count",
        "}",
        "$row | Export-Csv -NoTypeInformation -Path $out",
        "# Bad-device audit",
        "Get-PnpDevice -Status Error |",
        "  Select-Object Class,FriendlyName,InstanceId,Problem |",
        "  Export-Csv -NoTypeInformation E:\\jobs\\pnp-errors.csv",
    ], "Inventory and error-audit script (admin PowerShell; adjust the E: path)", small=True, space_before=2, space_after=1))

    # Page 6 - Linux, WinPE, macOS commands
    out += [PageBreak(), S("Linux, WinPE and macOS rescue command line", "cmd_mac", size=18.5)]
    out.append(P("Know which tool owns the filesystem before you touch it. Linux and WinPE create their own device or volume names; macOS diskutil uses disk/container/volume identifiers. Read the identifier and capacity, not a guessed drive letter.", "Lead"))
    rows = [
        ["lsblk -o NAME,SIZE,MODEL,SERIAL,TRAN  |  blkid", "Linux: block devices, model, serial, transport, and filesystem UUIDs. Confirm patient vs destination."],
        ["fdisk -l /dev/sdX  |  sgdisk -v /dev/sdX  |  sgdisk -e /dev/sdX", "MBR/GPT inspection. -v verifies GPT; -e moves the backup header to the end of the disk. Image before editing GPT."],
        ["smartctl -a /dev/sdX  |  smartctl -x /dev/sdX  |  -t long", "ATA SMART full data (including transport/device statistics). NVMe: nvme smart-log /dev/nvme0; nvme error-log."],
        ["ddrescue -f -n /dev/sdX /dev/sdY mapfile  |  -r3 -d second pass", "Failing-drive image/clone with map file; low-stress first pass, then retries. Never guess device letters."],
        ["dd if=/dev/sdX of=/mnt/out.img bs=4M status=progress conv=noerror,sync", "Raw image with bad-block padding. Prefer ddrescue on failing media; verify the image before use."],
        ["sha256sum file  |  Get-FileHash file -Algorithm SHA256", "Checksum for ISO, image, or firmware verification. Compare against the vendor hash."],
        ["mount -o ro,loop,offset=$((2048*512)) image.img /mnt/rescue", "Read-only loop mount at a partition offset (sector size 512 assumed). Use losetup -fP for multi-partition images."],
        ["dmesg -T  |  lspci -vv  |  lsusb -t", "Kernel log with timestamps, PCIe link state/AER, USB topology and driver binding."],
        ["copype amd64 C:\\WinPE_amd64  |  MakeWinPEMedia /ISO C:\\WinPE_amd64 C:\\WinPE.iso", "Windows ADK: build a custom WinPE ISO. Add DISM packages/drivers before MakeWinPEMedia."],
        ["wpeinit  |  drvload X:\\drv\\x.inf  |  wpeutil reboot  |  wpeutil shutdown", "WinPE initialization, load a storage/network driver for that session, reboot/shutdown."],
        ["dism /Add-Driver /Image:C:\\mnt /Driver:X:\\drv /Recurse", "Offline driver injection into a mounted Windows image. Match architecture and signer."],
        ["diskutil list  |  diskutil info disk2s1", "macOS: volumes, APFS containers, roles (System/Data/VM/Preboot/Recovery), and mount state."],
        ["diskutil verifyVolume disk3s5  |  diskutil apfs repairVolume disk3s5", "APFS verify/repair on a specific volume. Unmount first when required; never repair a mounted volume from another OS."],
        ["diskutil apfs unlockVolume disk3s5 -passphrase &lt;passphrase&gt;  |  -recoverykey &lt;key&gt;", "Unlock a FileVault APFS volume; prompt interactively or pass the passphrase/recovery key. Use -nomount for imaging or repair access."],
        ["asr restore --source /Volumes/MacHD --target /Volumes/New --erase", "Apple Software Restore block copy. Erases target; Apple silicon requires an additional signature/boot step via Apple tools."],
        ["bless --mount /Volumes/EFI --setBoot  |  nvram -p", "Set the boot volume/EFI boot file and inspect NVRAM variables. On Apple silicon use startup security/bputil."],
        ["csrutil status  |  spctl --status  |  bputil -d", "SIP, Gatekeeper, and Apple silicon Local Policy status. Disabling SIP weakens security; restore after repair."],
        ["softwareupdate --list  |  --fetch-full-installer --full-installer-version 15.x", "List updates or fetch a full macOS installer for offline Recovery installs."],
        ["tmutil listbackups  |  tmutil startbackup  |  log show --last 10m --predicate 'eventMessage CONTAINS \"panic\"'", "Time Machine backups and unified log search for panics, I/O, and boot errors."],
    ]
    out.append(make_table([["Command", "Use"]] + rows, [204, 280], font="TableTiny",
                          col_styles={0: "TableCodeSmall"}, pad_v=1.7, pad_h=3.8))
    out.append(callout("Identifier discipline", "Rufus, Ventoy, and WinPE assign different volume letters on every boot. Linux device names can swap between USB and PCIe enumerations; macOS disk numbers change when the internal SSD drops off the bus. Always re-enumerate and match model, serial, or capacity before a destructive command.", "warning", small=True, space_before=2, space_after=1))

    # Page 7 - cheat sheet
    out += [PageBreak(), S("One-page command sheet", "cmd_cheat", size=23)]
    out.append(P("Admin Command Prompt or PowerShell unless marked WinRE/PE/Linux/macOS. Confirm target identifiers before any command.", "BodySmall"))
    left = [
        codebox([
            "chkdsk C: /scan",
            "chkdsk C: /spotfix",
            "chkdsk C: /f",
            "sfc /verifyonly",
            "sfc /scannow",
            "DISM /Online /Cleanup-Image /CheckHealth",
            "DISM /Online /Cleanup-Image /ScanHealth",
            "DISM /Online /Cleanup-Image /RestoreHealth",
            "DISM /Online /Cleanup-Image /StartComponentCleanup",
            "fsutil behavior query DisableDeleteNotify",
            "Get-PhysicalDisk | Get-StorageReliabilityCounter",
            "pnputil /enum-drivers",
        ], "System, filesystem, drivers", width=250, small=True, space_before=0, space_after=4),
        codebox([
            "bcdedit /enum all",
            "bcdedit /export S:\\bcd-backup",
            "bcdboot D:\\Windows /s S: /f UEFI",
            "bootrec /scanos",
            "bootrec /rebuildbcd",
            "reagentc /info",
            "manage-bde -status",
            "manage-bde -protectors -get C:",
            "manage-bde -protectors -disable C: -rebootcount 1",
            "vssadmin list shadows",
            "wbadmin get versions",
            "verifier /reset",
        ], "WinRE: boot, recovery, BitLocker", width=250, small=True, space_before=0, space_after=4),
        codebox([
            "diskpart",
            "  list volume",
            "  select volume N",
            "  detail volume",
            "  exit",
            "# Linux / rescue",
            "lsblk -o NAME,SIZE,MODEL,SERIAL",
            "smartctl -a /dev/sdX",
            "nvme smart-log /dev/nvme0",
            "ddrescue -f -n /dev/sdX /dev/sdY map",
            "sha256sum image.iso",
            "mount -o ro,loop,offset=<bytes> img /mnt",
        ], "Volumes and imaging", width=250, small=True, space_before=0, space_after=1),
    ]
    right = [
        codebox([
            "ipconfig /all",
            "ipconfig /flushdns",
            "ping -f -l 1472 1.1.1.1",
            "tracert 1.1.1.1",
            "nslookup host 1.1.1.1",
            "Resolve-DnsName host",
            "Test-NetConnection host -Port 443",
            "curl.exe -vk https://host/",
            "openssl s_client -connect host:443",
            "netstat -ano",
            "netsh winsock reset",
            "pktmon start --capture --comp nics",
        ], "Network, DNS, TLS, capture", width=250, small=True, space_before=0, space_after=4),
        codebox([
            "wevtutil qe System /rd:true /c:20 /f:text",
            "Get-WinEvent -FilterHashtable @{LogName='System';Id=1001}",
            "Get-WinEvent -LogName Setup -MaxEvents 20",
            "Get-CimInstance Win32_PhysicalMemory",
            "Get-CimInstance Win32_DiskDrive",
            "Get-CimInstance Win32_PnPEntity | ? Status -ne 'OK'",
            "powercfg /batteryreport",
            "powercfg /sleepstudy",
            "powercfg /energy",
            "tpmtool getdeviceinformation",
            "Confirm-SecureBootUEFI",
            "Get-MpComputerStatus",
        ], "Events, inventory, power, security", width=250, small=True, space_before=0, space_after=4),
        codebox([
            "# macOS",
            "diskutil list",
            "diskutil verifyVolume disk3s5",
            "diskutil apfs unlockVolume disk3s5",
            "diskutil apfs repairVolume disk3s5",
            "bless --mount /Volumes/EFI --setBoot",
            "nvram -p",
            "csrutil status",
            "softwareupdate --list",
            "tmutil listbackups",
            "log show --predicate 'eventMessage CONTAINS \"panic\"'",
        ], "macOS Recovery / admin", width=250, small=True, space_before=0, space_after=1),
    ]
    out.append(side_by_side(left, right, left_w=250, gap=24, space_before=0, space_after=2))
    out.append(P("WinRE/WinPE: X: is the PE ramdisk; confirm Windows and ESP letters with diskpart > list volume. diskpart clean, bcdboot, bootsect, vssadmin delete, and manage-bde -off are destructive or boot-critical; read the matching table on page " + pg(pages, "cmd_disk") + ".", "Caption"))
    return out
