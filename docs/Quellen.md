# Open Nexus S2 · Herkunft und Lizenzen

Open Source Miners · Hardware R1 · 22. Dezember 2026 · [CERN-OHL-S-2.0](../LICENSE)

Open Nexus S2 ist eine eigenständige Trägerplatine nach dem Vorbild des Nexus Miner S1-2 v1.0. Gerätefotos, Abmessungen und Betriebsdaten mit OSM-OS dienten als Referenz. Die Innenlagen, die Leiterbahnführung und die Schaltpläne wurden für diese Hardware ausgearbeitet.

**Hardware** · [CERN Open Hardware Licence Version 2 – Strongly Reciprocal](../LICENSE). Open Nexus S2 baut auf [Open Nexus S1 A1.1](https://github.com/opensourceminers/Open-Nexus-S1) von Open Source Miners auf. R1 führt zwei ASICs in Reihe, die Hilfsspannungen des zweiten Bereichs, vier analoge Pegelkanäle, geänderte Kupferflächen und einen gemeinsamen Kühlerraum ein. Platine, symbolische Darstellung, Netze, Platzierung und Routing sind für R1 bearbeitet. Die vollständigen editierbaren KiCad-Daten liegen unter [hardware](../hardware/). Das Paket enthält keine CAD-Datei des Referenzgeräts.

### Abgeleitete Hardware und Vergleiche

- **Q7** · [NerdQAxe++ Rev. 7](https://github.com/benjamin-wilson/qaxe/tree/ec925d5f1e137ed8518ab215bc977450eb104147/nerdqaxe%2B%2B/nerdqaxe%2B%2B) von benjamin-wilson und Mitwirkenden, auf Basis von [shufps/qaxe](https://github.com/shufps/qaxe). [CERN-OHL-S-2.0](https://github.com/benjamin-wilson/qaxe/blob/ec925d5f1e137ed8518ab215bc977450eb104147/LICENSE). LQFN40-CLIP und SLC1175-271MEC_COC lieferten über Open Nexus S1 die Padgeometrie für LQFN40 und L_SLC. Beschriftung und Umriss wurden neu angelegt. Die durchkontaktierten LQFN40-Pads wurden angepasst. Die Geometriebezeichnung ist unabhängig vom ausgewählten Induktivitätswert. Die Referenz diente auch zum Vergleich von Lochbild, zweiphasiger Versorgung und Hilfsreglern.
- **ND** · [Bitaxe Naja Duo, Rev. 1201](https://github.com/bitaxeorg/naja-duo/tree/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9) von bitaxeorg und Mitwirkenden. [CERN-OHL-S-2.0](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/LICENSE). Die [Padvorlage BM1340](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/bitaxe.pretty/BM1340.kicad_mod) ist über Open Nexus S1 in BM1373CC eingeflossen. Durchkontaktierungen und Kupferflächen wurden für R1 auf Platinenebene bearbeitet. Die Modusrollen folgen den Pads und Netzen von A1 und A2 in [BitaxeNajaDuo.kicad_pcb](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/BitaxeNajaDuo.kicad_pcb). [ASIC-Schaltung](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/ASIC.kicad_sch) und [Pegelwandler](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/level_shifter.kicad_sch) lieferten die Vergleichstopologie. R1 verwendet SGM8304 an AUX5 mit eigenen Widerstandswerten anstelle von TLV3544.
- **Gaia** · [NerdAxe Gaia](https://github.com/BitMaker-hub/NerdAxe/tree/3fe000c11dbfa1c48797d55d4b8cdd4344b1d06a) als Schaltungsvergleich aus dem Einchipprojekt. Gehäusemaße nach den [BM1373-Zeichnungen im BS-1-Projekt](https://github.com/liaojinguu/bitfortun-BS-1/tree/d98f1c2bc836b0d5e0146e6e842bc1b5660ecae7/BM1373%20Specifications).
- **Eigene Unterlagen** · Das Referenzgerät ist in den [Auslegungsgrundlagen](Referenz.md) beschrieben. Die [Dauerlaufdaten](Referenzmessung.csv) beruhen auf den letzten 25 Minuten des 30-Minuten-Laufs vom 11.12.2026 am Dual-Referenzgerät. 800 MHz und 1175 mV je Chip waren dessen Einstellungen. 11,04 TH/s sind ein Messwert dieses Geräts. 163,3 W sind Ausgangsleistung des Reglers, nicht die Leistungsaufnahme an der Steckdose.

### Bauteilunterlagen

| Kürzel oder Teil | Grundlage |
|---|---|
| SGM, U22 | [SGM8304](https://www.sg-micro.com/product/SGM8304), Bestellvariante SGM8304YTS14G/TR |
| TI, U24 | [AVC-Kennzeichnung](https://www.ti.com/ods/sysadd/oa/symlink/sn74avc4t774_oa.pdf) und [SN74AVC4T774, Pinbelegung und elektrische Daten](https://www.ti.com/lit/ds/symlink/sn74avc4t774.pdf) |
| GS, U3 | [GSR809SZF, Seite 2](https://gs-power.com/doc/item/DS_GSR809_Rev220240305.pdf#page=2) und [alternative Zuordnung ADAA](https://www.umw-ic.com/static/pdf/dd0dd05384039e897820c11f033ad5bd.pdf#page=11) |
| Microchip, U17 | [AT24C04C, SOIC und Tabelle 6-1](https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/AT24C04C-AT24C08C-Industrial-Grade-Data-Sheet-DS20006127.pdf). |
| UMW, Q1 und Q2 | [2N7002, Markierung auf Seite 5](https://www.umw-ic.com/static/pdf/dee2ea09e199945e70e23134038b80d2.pdf#page=5) und [Nexperia AN10441, Pegelanpassung am I²C-Bus](https://assets.nexperia.com/documents/application-note/AN10441.pdf) |
| TI, U101/U102, L1/L2 | [TPS546D24A](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf), [SLC1175-151](https://www.coilcraft.com/en-us/products/power/shielded-inductors/high-current-flat-wire/slr-slc/slc1175/slc1175-151/) |
| AP, Logikversorgung | [AP3211](https://www.mouser.com/datasheet/2/115/AP3211-271560.pdf), [TLV773](https://www.ti.com/lit/ds/symlink/tlv773.pdf) |
| F1 | [Keystone MINI-Halter 3568](https://www.keyelco.com/pdfs/M55-prod09.pdf#page=1). Sicherungseinsatz höchstens 20 A. |
| WIZ, HR | [W5500-Datenblatt](https://docs.wiznet.io/img/products/w5500/w5500_ds_v109e.pdf), [WIZnet-Schaltung](https://docs.wiznet.io/img/products/w5500/w5500_sch_v110_use_mag_.pdf), [HanRun HR913550A](https://datasheet.lcsc.com/datasheet/pdf/63ae3a7254e1457b9040e00d3e298a74.pdf?productCode=C163507) |
| TDS | [LILYGO-Modulschaltplan](https://github.com/Xinyuan-LilyGO/T-Display-S3/blob/39f2468b4c49f47cde5cfdf060696c8564103a01/schematic/T_Display_S3.pdf), [STEP des Herstellers](https://github.com/Xinyuan-LilyGO/T-Display-S3/blob/39f2468b4c49f47cde5cfdf060696c8564103a01/dimensions/t-display-s3-full.stp) |
| Sensoren und Kühlung | [TMP1075N](https://www.ti.com/lit/ds/symlink/tmp1075.pdf), [EMC2302](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/EMC2301-2-3-5-Data-Sheet-DS20006532A.pdf) |

### Software

**FW** · Das [Dual-Boardprofil aus OSM-OS](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/main/boards/nexuss1.cpp) dient der Pin- und Registerzuordnung. Die eigenständige Diagnose beruht auf dem eigenen S1-Diagnoseprojekt und unterliegt der [GPL-3.0-only](../firmware/GPL-3.0.txt). [InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) wird mit dem [MIT-Lizenzhinweis](../LICENSES/InteractiveHtmlBom-MIT.txt) im interaktiven Plan verwendet.
