"""More Windows Update and setup error pages for Chapter 7."""
from guide_lib import (P, PageBreak, callout, codebox, make_table, steps,
)
from content_start import S


def update_extra_pages(pages):
    out = []
    out += [PageBreak(), S("More update, setup, and servicing codes", "update_more", size=19)]
    out.append(P("These codes extend the main reference. Treat 0x8007... as Win32 errors surfaced by the update agent, 0x800F... as CBS/store failures, and 0x8024.../0x80072... as agent or HTTP/TLS path faults; read Setup/CBS events before acting.", "Lead"))
    rows = [
        ["0x8007001F", "A device or component is not functioning (general failure).", "1 Check Device Manager for error-code devices (Problem 10/43). 2 Reinstall chipset/storage drivers. 3 Unplug USB devices. 4 SFC and DISM. 5 Retry the update."],
        ["0x80070017", "Data error (cyclic redundancy check).", "1 Check the download and network. 2 Reset the update cache. 3 Run chkdsk /scan and check SMART. 4 Install the KB manually from the Catalog. 5 Test/replace the drive."],
        ["0x80070032", "The request is not supported.", "1 Confirm the update matches the Windows version and architecture. 2 Update BIOS/chipset. 3 SFC and DISM. 4 Install the correct KB manually. 5 Repair install."],
        ["0x800700B7", "Cannot create a file when that file already exists.", "1 Check destination/file lock and update cache. 2 Reset the update cache. 3 Remove stale pending files or conflicting package. 4 SFC and DISM. 5 Install the KB manually."],
        ["0x80070570", "The file or directory is corrupted and unreadable.", "1 Back up data. 2 chkdsk /scan and check SMART. 3 Reset the update cache. 4 SFC and DISM. 5 Re-download the KB; replace the drive if SMART warns."],
        ["0x800705AA", "Insufficient system resources to complete the operation.", "1 Restart and close heavy apps. 2 Free disk space. 3 Check RAM and page file. 4 Reset the update cache. 5 Retry after a clean boot."],
        ["0x8007045D", "The request could not be performed because of an I/O device error.", "1 Check drive cables and SMART. 2 Run chkdsk /scan. 3 Update storage firmware/driver. 4 Remove external drives. 5 Test the drive in another PC."],
        ["0x80070652", "Another installation is already in progress.", "1 Wait for the other install to finish. 2 Restart. 3 Stop pending msiexec tasks only after restart fails. 4 Check Windows Update is not still installing. 5 Retry."],
        ["0x800706BA", "The RPC server is unavailable.", "1 Start RPC and dependent services. 2 Check firewall/network. 3 Reset the update cache. 4 SFC and DISM. 5 Retry after confirming RPC dependencies."],
        ["0x800706BE", "The remote procedure call failed.", "1 Restart the Windows Update and BITS services. 2 Reset the update cache. 3 SFC and DISM. 4 Check RPC service dependencies. 5 Retry or install manually."],
        ["0x80096004", "A certificate signature failed verification.", "1 Sync date and time. 2 Update root certificates and Windows. 3 Check proxy/TLS inspection. 4 Remove third-party antivirus HTTPS scan for the test. 5 Install the KB from the Catalog."],
        ["0x80096010", "The signature of a file or image is invalid.", "1 Re-download the KB from Microsoft. 2 Check date/time and root certificates. 3 Reset the update cache. 4 SFC and DISM. 5 Install the KB manually."],
        ["0x80240017", "The update is not applicable to this computer.", "1 Confirm edition, build, and architecture. 2 Install prerequisite updates first. 3 Do not force the wrong KB. 4 Get the right package from the Catalog. 5 Check for a newer cumulative update."],
        ["0x80244019", "The update server returned HTTP 404 (not found).", "1 Check proxy/WSUS URL and endpoint. 2 Check DNS/route to update server. 3 Reset the update cache. 4 Verify the KB/package matches build and architecture. 5 On a managed PC check WSUS/WUfB policy."],
        ["0x80244021", "The update server returned HTTP 502 (bad gateway).", "1 Wait and retry. 2 Try another network. 3 Check proxy/VPN/firewall. 4 Reset the update cache. 5 On a domain PC ask IT."],
        ["0x80072EE7", "The server name or address could not be resolved.", "1 Check internet and DNS. 2 Run ipconfig /flushdns. 3 Try another DNS server. 4 Disable VPN/proxy. 5 Check hosts file for blocks."],
        ["0x80072EFD", "A connection with the server could not be established.", "1 Try another network. 2 Disable VPN/proxy. 3 Check firewall/AV. 4 Reset WinHTTP proxy with netsh winhttp reset proxy. 5 Retry."],
        ["0x800F0954", "Optional content could not be found on the update server (often WSUS policy).", "1 On a domain PC ask IT for the feature source. 2 Use a matching Windows ISO and DISM /Source for optional features. 3 Check WSUS GPO. 4 Install from internet on a non-managed PC. 5 Retry."],
        ["0xC1900208", "The compatibility scan found a blocker for the upgrade.", "1 Read the exact blocker in the upgrade window. 2 Remove or update that app/driver. 3 Unplug old devices. 4 Run SetupDiag. 5 Retry with a clean boot."],
        ["0xC1900200", "This PC is not compatible with the target Windows version.", "1 Check CPU, TPM 2.0, Secure Boot, RAM, and disk. 2 Enable TPM/Secure Boot in BIOS. 3 Update BIOS. 4 Remove incompatible software. 5 Use supported hardware or stay on a supported version."],
    ]
    out.append(make_table([["Code", "What it means", "Why it happens and fix in order"]] + rows,
                          [78, 152, 294], font="TableSmall", col_styles={0: "TableCodeSmall"}, pad_v=2.35, pad_h=4.0))
    out.append(callout("Decode the family before resetting anything", "<b>0x8007...</b> is a Win32 error (net helpmsg with the decimal low word, or err with the hex NTSTATUS); <b>0x800F...</b> is CBS/store; <b>0x8024.../0x802A...</b> is agent/server; <b>0x80072...</b> is WinHTTP/TLS; <b>0xC1900101-0x...</b> is setup rollback. Correlate the failing phase in Setup/CBS logs before catalog download or agent reset.", "tip", small=True, space_before=3, space_after=2))

    out += [PageBreak(), S("Read setup logs and fix feature-update rollbacks", "update_logs", size=19)]
    out.append(P("A feature-update rollback records the failing phase and blocker in Panther logs before Setup exits. Read setuperr.log first, then correlate setupact.log, SetupDiagResult.log, and the extended 0xC1900101 code before retrying.", "Lead"))
    out.append(steps([
        "<b>Pin the failed attempt.</b> Record target build, extended 0xC1900101 code, and the last Setup event timestamp; run winver and check Update history. The base code is generic; logs name the blocker.",
        "<b>Copy Panther evidence before retry.</b> Copy C:\\$WINDOWS.~BT\\Sources\\Panther, C:\\Windows\\Panther, and $WINDOWS.~BT\\Sources\\Rollback to the job drive. Preserve setuperr.log and SetupDiagResult.log.",
        "<b>Run SetupDiag against the failed session.</b> Use the matching SetupDiag build; SetupDiagResult.log names the failing phase, driver, appraiser, or rollback reason.",
        "<b>Clear kernel-mode blockers.</b> Remove third-party AV/EDR, disk filters, old VPN clients, virtual audio/RGB/fan tools, and stale RAID/SATA drivers. Disable only non-Microsoft services/startup entries for the test.",
        "<b>Update the migration stack.</b> Update BIOS/EC (suspend BitLocker first), chipset, storage/NVMe firmware, GPU, NIC, audio, and card-reader drivers; remove stale vendor utilities that install filter drivers.",
        "<b>Verify preconditions.</b> Keep 30–40 GB free, disconnect docks/printers/capture/USB storage, keep input/display/AC; run SFC and DISM /RestoreHealth; suspend BitLocker and save the key before retry.",
    ], space_before=6, space_after=12, pad_v=9.5))
    log_rows = [
        ["setupact.log", "Operation order and migration context.", "Search Error/Warning and the last phase before rollback; read the tail first."],
        ["setuperr.log", "Filtered errors and warnings only.", "Primary failure line; names the component, driver, or appraiser."],
        ["SetupDiagResult.log", "SetupDiag phase/rollback diagnosis.", "Start here for 0xC1900101; maps the extended code to the blocker."],
        ["C:\\Windows\\Panther\\setuperr.log", "Errors from the previous upgrade attempt.", "Use when the $WINDOWS.~BT folder was already removed."],
        ["$WINDOWS.~BT\\Sources\\Rollback", "Logs from the rollback pass.", "Keep until the root cause is confirmed."],
        ["WindowsUpdate.log", "Update agent and download activity.", "Run Get-WindowsUpdateLog in PowerShell to decode the ETL."],
        ["CBS.log", "Component-store servicing.", "Search the failing package/HRESULT after DISM/SFC failures."],
    ]
    out.append(make_table([["Log or folder", "What it shows", "How to read it"]] + log_rows,
                          [150, 152, 222], font="TableSmall", col_styles={0: "TableCodeSmall"}, pad_v=5.4, pad_h=4.0))
    out.append(codebox([
        "Get-WindowsUpdateLog -LogPath \"$env:USERPROFILE\\Desktop\\WindowsUpdate.log\"",
        "SetupDiag.exe /Output:\"$env:USERPROFILE\\Desktop\\SetupDiagResult.log\"",
        "Get-WinEvent -LogName System -MaxEvents 80 | Where-Object Id -in 41,1001,7000,7001",
    ], label="Collect update and boot logs", space_before=12, space_after=6))
    out.append(callout("0xC1900101: the extended code names the phase", "The extended code (for example 0xC1900101-0x40017 or -0x20003) maps to the setup phase where the rollback occurred. Use SetupDiag, setuperr.log, and the last driver/device line in setupact.log to name the blocker; do not delete Panther folders or registry keys from a forum.", "warning", small=True, space_before=6, space_after=2))
    return out
