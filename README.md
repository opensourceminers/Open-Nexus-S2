# Open Nexus S2

![Open Nexus S2 · Hardware R1 von Open Source Miners](docs/Open-Nexus-S2.svg)

**Open Nexus S2** ist ein Bitcoin-Miner mit zwei BM1373CC in Reihe, Ethernet und einem abnehmbaren ESP32-S3-Display. Auf der 90 × 165 mm großen Platine speisen zwei Leistungsstufen die Reihenschaltung der beiden ASICs. Ein Pegelwandler verbindet die Signale ihrer Spannungsbereiche. Die Steuerung hat einen eigenen Versorgungszweig.

**[Schaltplan](docs/Schaltplan.pdf) · [Layout](docs/Lageplan.svg) · [KiCad](hardware/Open-Nexus-S2.kicad_pro) · [Stückliste](bom/Stueckliste.csv) · [Firmware](firmware/README.md)**

## Hardware R1

| Baugruppe | Ausführung |
|---|---|
| ASIC | 2 × BM1373CC in Reihe, je ein externer 25-MHz-Takt |
| Pegelanpassung | SGM8304 für vier Signale zwischen den beiden ASICs |
| Steuerung | LILYGO T-Display-S3 ohne Touch, USB rechts |
| Netzwerk | WIZnet W5500 mit RJ45 |
| Stromversorgung | 12 V DC über XT30, zwei TPS546D24A für die Kernspannung |
| Absicherung | Halter für eine MINI-Flachsicherung bis 20 A, eigene 2-A-Sicherung für die Steuerung |
| Lüfter | EMC2302, drei Anschlüsse auf zwei Kanälen |
| Temperatur | Zwei TMP1075N, einer nahe U21 und einer an den Leistungsstufen |
| Leiterplatte | 90 × 165 × 1,6 mm, sechs Kupferlagen |

## Projektdateien

| Bereich | Dateien |
|---|---|
| Elektronik | [Systembeschreibung](docs/Schaltung.md) · [Schaltplanquellen](hardware/Open-Nexus-S2.kicad_sch) · [PCB](hardware/Open-Nexus-S2.kicad_pcb) · [Pinmatrix](docs/Pinmatrix.csv) |
| Mechanik | [3D-Modell mit Bauteilen](mechanik/Bauraum.step) · [DXF](mechanik/Kontur.dxf) · [Schablone 1:1](mechanik/Passprobe-A4.pdf) · [Einbaumaße](mechanik/README.md) |
| Bestückung | [Bauteilplan für den Browser](bom/Bauteilplan.html) · [219 Einzelpositionen](bom/BOM.csv) · [Systemteile](bom/Systemteile.csv) |
| Fertigungsdaten | [CAM und Lagenaufbau](DFM/README.md) · [Positionsdaten](bom/Positionen-KiCad.csv) · [IPC-2581](DFM/Open-Nexus-S2-IPC2581.xml) · [IPC-D-356-Netzliste](DFM/Open-Nexus-S2.d356) |
| Software | [Schnittstellen](firmware/README.md) · [USB-Diagnose](firmware/Diagnose/README.md) · [Build-Prüfsummen](firmware/Build.csv) |
| Qualität | [Prüfbericht](tests/Pruefbericht.md) · [Gleichstromrechnung](tests/Gleichstrom.txt) · [SHA-256](SHA256SUMS.txt) |

Für KiCad 10 das gesamte Verzeichnis herunterladen und **hardware/Open-Nexus-S2.kicad_pro** öffnen. Der interaktive Bauteilplan lässt sich nach dem Entpacken lokal im Browser öffnen.

## Lizenz

Open Source Miners · [Hardware unter CERN-OHL-S-2.0](LICENSE) · [Diagnose unter GPL-3.0](firmware/GPL-3.0.txt) · [Quellen und Mitwirkende](docs/Quellen.md)
