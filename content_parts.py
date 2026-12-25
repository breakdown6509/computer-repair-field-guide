"""Chapter 13 — Parts, Tools and Suppliers: where to buy, how to match parts, and labs."""
from reportlab.lib.styles import ParagraphStyle
from guide_lib import (BLUE, ChapterHeader, P, PageBreak, Paragraph, callout, make_table,
    side_by_side, sidebar_box, steps,
)
from content_start import S

URL_STYLE = ParagraphStyle("URLStyle", fontName="Mono", fontSize=6.4, leading=8.1, textColor=BLUE, wordWrap="CJK")
URL_SMALL = ParagraphStyle("URLSmall", parent=URL_STYLE, fontSize=6.1, leading=7.8)


def url(text, small=False):
    return Paragraph(text, URL_SMALL if small else URL_STYLE)


def chapter_parts(pages):
    out = [PageBreak(), ChapterHeader("12", "Parts, Tools and Suppliers", "Part-number cross-reference, distributors, OEM sources, used parts, bench gear, and recovery labs", "ch12")]
    out.append(P("A cheap part that does not fit costs more than a good part with a warranty. Identify the machine and the exact part number first, then compare seller, warranty, and return shipping. For customer jobs, keep the invoice attached to the job record.", "Lead"))

    # Page 1 — matching parts
    out.append(S("Part-number cross-reference and fitment", "parts_buying"))
    out.append(steps([
        "<b>Anchor the identity.</b> Use service tag/serial, full model code, and board silk-screen revision. Read the old part label: panel sticker (eDP/LVDS lanes, connector, touch), battery model/voltage/cell config/BMS, charger voltage/current/barrel/polarity or USB-C PD profile, SSD key/length/PCIe generation, DIMM rank/voltage.",
        "<b>Cross-reference the OEM part number.</b> Use the maker's parts lookup, service manual, or the label on the failed part. Confirm connector type, pin count, mounting tabs, cable length/routing, and board revision. Same-size parts can differ in connector, pinout, or touch layer.",
        "<b>Validate electrically before ordering.</b> Panel backlight voltage/connector and eDP lane count; battery connector polarity/BMS protocol; SSD M-key/B+M and single/double-sided clearance; RAM rank/voltage/ECC; board BIOS/EC and TPM/firmware revision; GPU power connectors and cooler dimensions.",
        "<b>Control supply-chain risk.</b> Choose OEM/refurbished original for boards and connectors. For compatible batteries, chargers, and panels require a real warranty, valid certification, and exact specs. Avoid relabeled/counterfeit SSDs and flash, unknown 12VHPWR adapters, and used batteries with unknown storage state. Confirm DOA/return terms and core charges.",
        "<b>Verify on arrival and record traceability.</b> Inspect and test inside the return window (SMART/firmware for SSDs, capacity test for flash, BMS/cycle data for batteries, artifact/VRAM test for GPUs, MemTest86 for used DIMMs). Log part number, serial, seller, invoice, and warranty expiry in the job record.",
    ], space_before=0, space_after=3))
    compat = [
        ["Part", "Must match", "Common mistake"],
        ["Laptop screen", "Panel size, resolution, connector (eDP 30/40-pin or LVDS), touch/digitizer, mounting tabs, brightness", "Ordering by laptop name only; 30-pin vs 40-pin; glossy vs matte is cosmetic but touch is not."],
        ["Battery", "Model code, voltage, capacity, cell type, connector position, EU/US shape", "No-name “compatible” packs with false capacity or no protection board; swollen stock."],
        ["AC adapter", "Voltage, current, wattage, barrel size and polarity, USB-C PD profile", "Wrong polarity destroys the board; under-wattage charger throttles or refuses to charge."],
        ["SSD", "Form factor (2.5-inch, M.2 2230/2242/2280), key (M/B), interface (SATA/NVMe/PCIe gen), single/double-sided", "Buying a PCIe 4/5 drive for a PCIe 3 slot is fine; wrong key or length is not. Some slots are SATA-only."],
        ["RAM", "DDR generation, DIMM/SO-DIMM, speed, voltage, ECC/non-ECC, rank, height clearance", "Mixing DDR4 with DDR5, buffered with unbuffered, or a tall heatspreader that blocks a cooler."],
        ["Motherboard", "Chipset, CPU socket, BIOS version, board revision, power connectors, form factor", "Same chipset but different board layout; proprietary Dell/HP/Lenovo PSU and front-panel connectors."],
        ["Charger/DC jack", "Barrel diameter and pin, harness length, sub-board shape, screw holes", "Buying a universal DC jack for a model that needs a specific sub-board or USB-C port board."],
        ["Keyboard/trackpad", "Model code, backlight, layout/language, cable connector, palm-rest shape", "Layout mismatch or different ribbon cable length; riveted keyboards need a full assembly."],
    ]
    out.append(make_table(compat, [86, 224, 214], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=2.35, pad_h=3.9))
    out.append(callout("Label data beats fitment charts", "Read the failed part label and board number before ordering: panel sticker, adapter voltage/current, SSD key/length, battery model, motherboard part number/revision. Verify connector, pinout, and revision against the service manual or distributor lookup, and keep the old part until the replacement passes qualification.", "tip", small=True, space_before=3, space_after=2))

    # Page 2 — new parts retailers
    out += [PageBreak(), S("Retailers for new parts and supplies", "parts_new")]
    out.append(P("Buy new stock from established distributors with traceable invoices and returns. Marketplace listings require seller identity, exact part number, condition grade, and warranty; prices far below market are a counterfeit or relabeled-stock risk. Check seller and shipper, not just the storefront.", "BodySmall"))
    stores = [
        ["Amazon", "First-party retail and marketplace; verify seller, shipper, and warranty.", url("https://www.amazon.com/")],
        ["Newegg", "PC components, drives, PSUs, GPUs, cases, and refurbished parts.", url("https://www.newegg.com")],
        ["B&amp;H Photo Video", "Storage, RAM, PSUs, GPUs, cables, and cameras; good packing.", url("https://www.bhphotovideo.com")],
        ["Best Buy", "Local pickup, SSDs, RAM, chargers, and accessories.", url("https://www.bestbuy.com/")],
        ["Micro Center", "Local pickup for CPUs, boards, drives, RAM, and tools in the US.", url("https://www.microcenter.com")],
        ["Walmart", "Marketplace/retail for accessories and some components; verify seller and returns.", url("https://www.walmart.com")],
        ["Adorama", "Storage, RAM, and components with established warranty support.", url("https://www.adorama.com")],
        ["Monoprice", "Cables, HDMI/DisplayPort, Ethernet, adapters, and mounts.", url("https://www.monoprice.com")],
        ["StarTech.com", "Adapters, docks, USB/network tools, and niche cables.", url("https://www.startech.com/en-us")],
        ["Cable Matters", "Long-length and specialty cables, USB-C, Ethernet, and video.", url("https://www.cablematters.com")],
        ["Crucial", "OEM-grade memory and SSDs by exact model/part lookup.", url("https://www.crucial.com")],
        ["Kingston", "OEM/validated memory, SSDs, and flash storage.", url("https://www.kingston.com")],
    ]
    out.append(make_table([["Store", "Best for", "Official address"]] + stores, [92, 242, 190], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=3.0, pad_h=3.9))
    out.append(callout("Counterfeit and grey-market risk", "Capacity/relabel fraud is common on flash and SSD listings. Verify flash true capacity/write speed with H2testw or f3; verify SSD model, firmware, DRAM/HMB design, SMART, and vendor-tool identity. Source GPUs from sellers with return rights and test VRAM, hotspot temperature, and board/VBIOS match; treat ex-mining stock as unqualified until tested.", "warning", small=True, space_before=3, space_after=2))
    out.append(side_by_side(
        sidebar_box("Detect counterfeit and relabeled stock", [
            "Flash: verify true capacity and write speed with H2testw or f3; fake controllers report false capacity and corrupt data after wraparound.",
            "SSD: check model string, firmware, DRAM/HMB design, SMART power-on hours, and vendor tool output. Relabeled SATA drives often show generic firmware.",
            "Batteries/chargers: verify cell voltage, BMS data, certification marks, and connector pinout. Refuse swollen packs or chargers with no real power rating.",
            "GPUs: match board serial, VBIOS, and physical PCB; test VRAM, hotspot temperature, and fan behavior under load within the return window.",
        ], "warning", width=250, label="Counterfeit checks"),
        sidebar_box("Marketplace risk controls", [
            "Confirm seller and shipper; third-party marketplace stock can have mixed revisions and warranty paths.",
            "Require the exact part number/photo and full condition grade; 'fits most models' is not a valid cross-reference for a customer job.",
            "Keep listing copy and invoice until burn-in, sleep/wake, and thermal tests pass.",
            "Use local stock for same-day PSU, SSD, RAM, and cables; use exact OEM/parts distributors for panels, batteries, and boards.",
        ], "info", width=250, label="Sourcing controls"),
        left_w=250, gap=24, space_before=3, space_after=3,
    ))

    # Page 3 — OEM and specialist sources
    out += [PageBreak(), S("OEM, manufacturer, and specialist parts", "parts_oem")]
    out.append(P("Manufacturer parts are the safest match for connectors, boards, batteries, and screens. Specialist laptop-parts sellers carry panels, glue strips, hinges, and keyboards that general stores do not stock. Confirm the part number and warranty before ordering.", "BodySmall"))
    oem = [
        ["Dell Parts People", "Dell/ Alienware parts by Service Tag: batteries, chargers, panels, fans, boards (authorized parts seller).", url("https://www.parts-people.com")],
        ["HP Parts Store", "HP genuine parts, batteries, adapters, and service kits by model or part number.", url("https://parts.hp.com/hpparts/Default.aspx?cc=US&amp;lang=EN")],
        ["Lenovo Parts Lookup", "Lenovo/ThinkPad FRU and model parts lookup; then buy through Lenovo or a parts seller.", url("https://support.lenovo.com/us/en/parts-lookup")],
        ["Apple Self Service Repair", "Genuine Apple parts, tools, and manuals for many recent iPhone/Mac models.", url("https://selfservicerepair.com")],
        ["iFixit Store", "Repair tools, adhesive, batteries, screens, and guides; strong warranty.", url("https://www.ifixit.com/Store")],
        ["Framework Marketplace", "Framework laptops: batteries, displays, keyboards, boards, and expansion cards.", url("https://frame.work/marketplace")],
        ["OWC / MacSales", "Mac upgrades, SSDs, batteries, adapters, and used Mac parts.", url("https://eshop.macsales.com")],
        ["LaptopScreen.com", "Laptop panels by model, with connector and resolution matching help.", url("https://www.laptopscreen.com")],
        ["Screen Country", "Replacement laptop screens, inverters, and cables.", url("https://www.screencountry.com")],
        ["Batteries Plus", "Retail battery testing and replacement for laptops, UPS, and power tools (US).", url("https://www.batteriesplus.com")],
        ["iFixit Guides", "Free teardown and repair guides to identify parts before you order.", url("https://www.ifixit.com/Guide")],
        ["Maker support sites", "Dell, HP, Lenovo, Acer, ASUS, MSI, Samsung, Microsoft, Apple: use the exact model to find service manuals and part numbers.", url("https://support.microsoft.com/en-us/")],
    ]
    out.append(make_table([["Source", "What it is good for", "Official address"]] + oem, [110, 232, 182], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=12.4, pad_h=3.9))
    out.append(callout("Apple and Microsoft notes", "Apple self-service parts are serialized on some models and may need Apple's System Configuration step after install. On Surface devices, many parts are glued; use the Microsoft service guide and heat mat. For business machines, check the warranty and accidental-damage plan before you order a paid part.", "info", small=True, space_before=12, space_after=2, pad_v=15))

    # Page 4 — used and refurbished
    out += [PageBreak(), S("Used, refurbished, and marketplace parts", "parts_used")]
    out.append(P("Used/refurbished stock is valid for legacy hardware when new parts are unavailable, but it requires qualification. Require condition grade, photos of the actual item, serial/part match, warranty/return window, and an on-arrival test plan before customer deployment.", "BodySmall"))
    used = [
        ["eBay", "Hard-to-find laptop boards, screens, hinges, chargers, and used CPUs. Check seller feedback, actual photos, and returns.", url("https://www.ebay.com")],
        ["Back Market", "Refurbished phones, tablets, and some laptops with a warranty.", url("https://www.backmarket.com/en-us")],
        ["Swappa", "Clean used phones, tablets, and MacBooks with IMEI/activation checks.", url("https://swappa.com")],
        ["ServerPartDeals", "Refurbished enterprise HDDs and SSDs with warranty; good for NAS/backups, not for a customer's only copy.", url("https://serverpartdeals.com")],
        ["Amazon Renewed", "Refurbished devices and parts with Amazon returns; check the seller.", url("https://www.amazon.com/b?node=12653393011")],
        ["Newegg Refurbished", "Refurbished components, GPUs, and laptops; read the condition and warranty.", url("https://www.newegg.com/Newegg-Refreshed/EventSaleStore/ID-10007")],
        ["Gazelle", "Used and certified pre-owned MacBooks, phones, and tablets.", url("https://buy.gazelle.com/")],
        ["Facebook Marketplace / Craigslist", "Local used parts or whole machines; inspect, match serials, and test before payment.", url("https://www.facebook.com/marketplace")],
        ["AliExpress", "Low-cost cables, connectors, and replacement parts; verify pinout, gauge, certification, and seller terms.", url("https://www.aliexpress.us/")],
    ]
    out.append(make_table([["Source", "Best for", "Official address"]] + used, [102, 244, 178], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=11.4, pad_h=3.9))
    out.append(callout("Used-part qualification", "Check used batteries for swelling, cell balance, cycle count, and BMS state before charging. Test used SSDs with SMART, a full read scan, and a sample write/verify before customer data touches them. For used GPUs, log VRAM errors, hotspot temperature, fan behavior, and artifacts under load. Inspect boards under magnification for liquid residue, corrosion, and missing shields. Record condition and warranty terms.", "warning", small=True, space_before=12, space_after=6, pad_v=15))
    out.append(side_by_side(
        sidebar_box("Inspect on arrival", [
            "Match the serial/model to the listing. Photograph the label and any damage before opening a dispute.",
            "Look for bent pins, corrosion, missing screws, cracked plastic, or swollen batteries.",
            "Screens: test for cracks, pressure marks, dead pixels, and touch before removing the protective film.",
            "Keep the anti-static bag and box until the part passes testing.",
        ], "info", width=250, label="Used-part check", pad_v=20),
        sidebar_box("Test before you install", [
            "RAM: run MemTest86 four passes on the used stick alone.",
            "SSD/HDD: check SMART power-on hours, reallocated sectors, and run a full read scan.",
            "GPU: check temps, fan noise, and artifacts in a stress test.",
            "Laptop battery: check design vs full charge capacity and charge/discharge once.",
            "Document the result. Return a used part that fails; do not pass the risk to the owner.",
        ], "tip", width=250, label="Test plan", pad_v=20),
        left_w=250, gap=24, space_before=6, space_after=3,
    ))

    # Page 5 — parts by category
    out += [PageBreak(), S("Parts by category: what to buy and where", "parts_components")]
    out.append(P("Use maker portals for exact model, firmware, and warranty data; use component vendor links for validated replacements. Match revision, connector, electrical rating, and certification. Reject no-name PSUs, chargers, and batteries without traceable warranty and protection circuitry.", "BodySmall"))

    def links(items):
        pairs = [f"{items[i]} - {items[i + 1]}" for i in range(0, len(items), 2)]
        return Paragraph("<br/>".join(pairs), URL_SMALL)

    comp = [
        ["Category", "What to buy", "Brand and source links"],
        ["SSD and HDD", "Samsung, Crucial, WD, Seagate, Kingston; NVMe for speed, SATA for older slots; CMR HDDs for NAS, not SMR.", links(["Samsung", "https://www.samsung.com/us/memory-storage/ssd/", "Crucial", "https://www.crucial.com", "WD", "https://www.westerndigital.com", "Seagate", "https://www.seagate.com", "Kingston", "https://www.kingston.com"])],
        ["Memory (RAM)", "Match DDR generation, speed, voltage, and form factor. Use the Crucial or Kingston finder for exact model matches.", links(["Crucial", "https://www.crucial.com", "Kingston", "https://www.kingston.com", "Corsair", "https://www.corsair.com/us/en", "G.Skill", "https://www.gskill.com"])],
        ["Power supplies", "Quality brand, 80 Plus Bronze or better, enough +12 V amps, correct GPU/CPU connectors. Never open a PSU.", links(["Seasonic", "https://seasonic.com", "Corsair", "https://www.corsair.com/us/en", "be quiet!", "https://www.bequiet.com/en-us", "Cooler Master", "https://www.coolermaster.com/en-us"])],
        ["Cooling and thermal", "CPU coolers, case fans, thermal paste, and correct-thickness thermal pads. Replace dried paste after a heatsink removal.", links(["Noctua", "https://www.noctua.at/en", "Arctic", "https://www.arctic.de/us", "Thermal Grizzly", "https://www.thermal-grizzly.com"])],
        ["Motherboards and GPUs", "Match chipset, socket, BIOS, form factor, and PSU connectors. Check board revision and GPU length clearance.", links(["ASUS", "https://www.asus.com", "MSI", "https://www.msi.com", "Gigabyte", "https://www.gigabyte.com", "ASRock", "https://www.asrock.com", "NVIDIA", "https://www.nvidia.com/en-us/", "AMD", "https://www.amd.com/en.html"])],
        ["Laptop screens and batteries", "Match panel sticker, connector, resolution, touch; match battery model, voltage, and connector. Buy from a seller with a warranty against swelling.", links(["LaptopScreen", "https://www.laptopscreen.com", "Screen Country", "https://www.screencountry.com", "iFixit", "https://www.ifixit.com/Store", "Parts People", "https://www.parts-people.com"])],
        ["Chargers, DC jacks, keyboards", "Use OEM or quality charger with the exact barrel/polarity/PD rating. Match DC jack harness/sub-board and keyboard layout/backlight.", links(["Parts People", "https://www.parts-people.com", "HP Parts", "https://parts.hp.com/hpparts/Default.aspx?cc=US&amp;lang=EN", "iFixit", "https://www.ifixit.com/Store", "Amazon", "https://www.amazon.com/"])],
        ["Cables, adapters, UPS", "Certified HDMI/DisplayPort/USB-C/Thunderbolt cables; Cat6/Cat6a patch cables; a quality surge protector or UPS for customer desktops/NAS.", links(["Monoprice", "https://www.monoprice.com", "StarTech.com", "https://www.startech.com/en-us", "Cable Matters", "https://www.cablematters.com", "APC", "https://www.apc.com", "CyberPower", "https://www.cyberpowersystems.com/"])],
    ]
    out.append(make_table(comp, [96, 214, 214], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=13.25, pad_h=3.8))
    out.append(callout("Known-good test baselines", "A reputable brand can still be the wrong part; verify label, key, length, voltage, pinout, and board revision on every order. Maintain known-good baselines for PSU, DDR4/DDR5 DIMMs, SATA/M.2 SSDs, chargers, and a reference monitor.", "tip", small=True, space_before=12, space_after=2, pad_v=15))

    # Page 6 — bench tools and test gear
    out += [PageBreak(), S("Bench tools and test gear: capabilities and sources", "parts_tools")]
    out.append(P("Select instruments by measurement need. A trusted meter with fine probes, known-good PSU/DIMM/SSD baselines, and a current-limited bench supply are the core bench tools. Add a microscope, thermal camera, and SPI programmer as board-level diagnosis justifies them.", "BodySmall"))
    tools = [
        ["Tool or test gear", "Use and buying notes", "Brands and links"],
        ["Digital multimeter", "Continuity, diode mode, DC voltage/current. CAT II/III rating, fused inputs, fine probes; verify low-ohm/diode accuracy and auto-range latency.", links(["Fluke", "https://www.fluke.com", "Klein Tools", "https://www.kleintools.com", "UNI-T", "https://www.uni-trend.com"])],
        ["ESD protection", "Wrist strap plus grounded mat and anti-static storage; verify the 1 MΩ resistor path and ground continuity.", links(["iFixit", "https://www.ifixit.com/Store", "Amazon", "https://www.amazon.com/", "Monoprice", "https://www.monoprice.com"])],
        ["Precision tool kit", "Phillips/Torx/security bits, plastic pry tools, suction cup, magnetic mat, spudgers; bit fit and hardness matter more than bit count.", links(["iFixit", "https://www.ifixit.com/Store", "Wera", "https://www.wera.de/en", "Klein Tools", "https://www.kleintools.com"])],
        ["Bench power supply", "Current-limited DC supply with voltage/current readout and logging; single-channel 0–30 V/5 A covers most laptop rails. Check OCP behavior and transient recovery.", links(["Rigol", "https://www.rigolna.com/", "BK Precision", "https://www.bkprecision.com", "Korad", "https://www.koradtechnology.com"])],
        ["Thermal camera / freeze spray", "Finds shorted parts and hot spots. Freeze spray is cheap; a thermal camera is faster and safer for boards.", links(["FLIR", "https://www.flir.com", "Seek Thermal", "https://www.thermal.com", "Amazon", "https://www.amazon.com/"])],
        ["Microscope and magnification", "Inspection of tiny components, traces, and corrosion. A stereo microscope or USB microscope plus a head magnifier.", links(["AmScope", "https://amscope.com/", "Amazon", "https://www.amazon.com/"])],
        ["Drive adapters and docks", "USB-SATA/NVMe docks, M.2 enclosures, SATA cables, and a known-good PSU. Prefer direct SATA/NVMe for long clones.", links(["StarTech.com", "https://www.startech.com/en-us", "OWC", "https://eshop.macsales.com", "Sabrent", "https://sabrent.com/"])],
        ["Bootable USB and software", "Ventoy, Rufus, MemTest86, HWiNFO64, CrystalDiskInfo, DDU, Hiren's BootCD PE. Keep a clean rescue USB.", links(["Ventoy", "https://www.ventoy.net/", "Rufus", "https://rufus.ie/", "MemTest86", "https://www.memtest86.com/", "HWiNFO", "https://www.hwinfo.com/", "CrystalDiskInfo", "https://crystalmark.info/en/software/crystaldiskinfo/"])],
        ["Cable and port testers", "Ethernet cable tester, USB tester, and known-good HDMI/DisplayPort/USB-C cables. One known-good cable of each type prevents false diagnoses.", links(["Monoprice", "https://www.monoprice.com", "StarTech.com", "https://www.startech.com/en-us", "Cable Matters", "https://www.cablematters.com"])],
    ]
    out.append(make_table(tools, [108, 204, 212], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=17.4, pad_h=3.8))

    # Page 7 — data recovery labs
    out += [PageBreak(), S("Data recovery labs and when to call them", "parts_recovery_labs")]
    out.append(P("Refer to a cleanroom lab for physical damage, no detection, firmware/translator failure, encrypted media without keys, RAID reconstruction, or business/legal data. Do not open, freeze, or repeatedly power the drive; a software-only shop is not a cleanroom lab.", "BodySmall"))
    labs = [
        ["DriveSavers", "Full-service cleanroom recovery, phones, SSDs, RAID, and enterprise drives.", url("https://drivesaversdatarecovery.com/")],
        ["Ontrack", "Global cleanroom labs, RAID, virtual machines, and forensics; often used by businesses.", url("https://www.ontrack.com/en-us/")],
        ["Gillware", "Cleanroom data recovery for HDD, SSD, RAID, and phones; free evaluation.", url("https://www.gillware.com")],
        ["$300 Data Recovery", "Lower-cost cleanroom HDD/SSD recovery in the US; published pricing and no-recovery/no-fee options.", url("https://www.300dollardatarecovery.com")],
        ["Secure Data Recovery", "Cleanroom recovery, certified labs, and business/legal chain of custody.", url("https://www.securedatarecovery.com")],
        ["ACE Lab (PC-3000)", "Professional data-recovery hardware/software and training; for labs and serious specialists, not a consumer lab.", url("https://www.acelab.io")],
        ["DeepSpar / Atola", "Professional imaging and recovery hardware for failing drives and SSDs.", url("https://www.deepspar.com")],
    ]
    out.append(make_table([["Lab", "Known for", "Official address"]] + labs, [112, 226, 186], font="TableSmall", col_styles={0: "TableBoldSmall"}, pad_v=11.8, pad_h=3.9))
    out.append(steps([
        "<b>Document the failure mode and prior actions.</b> Record impact/liquid/power event, prior power-ons, SMART/imaging attempts, encryption status, and whether the drive was opened or frozen. Wrong history changes the donor strategy and quote.",
        "<b>Match media and scope.</b> Provide exact model, controller, RAID/encryption layout, and whether recovery is logical, firmware, or physical. Do not keep powering a failing drive; store it in anti-static packaging and ship immediately.",
        "<b>Set commercial and custody terms.</b> Require a written quote, cleanroom class, no-recovery/no-fee policy, turnaround, chain-of-custody for legal/business data, and return of the original drive.",
        "<b>Verify the transfer.</b> Receive a file list/hash where possible, confirm key files open, copy to a new drive, and approve secure transfer only; confirm deletion of the lab copy in writing.",
    ], space_before=6, space_after=6, pad_v=14.5))
    out.append(callout("Data recovery is not a repair", "A lab recovers data; it usually does not repair the drive for reuse. Never put customer data on a drive that failed. Replace the drive, restore the data, and keep a backup. For ransomware or legal cases, ask the lab about chain of custody and do not pay the attacker without advice.", "warning", small=True, space_before=6, space_after=2, pad_v=13))
    return out
