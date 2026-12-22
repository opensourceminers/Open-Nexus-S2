# Open Nexus S2 · Auslegungsgrundlagen

## Referenzgerät

Die Vergleichsmessungen stammen vom Nexus Miner S1-2 v1.0. Dessen Betrieb mit OSM-OS und zwei BM1373 in Reihe bildeten die Grundlage für die Auswahl der Baugruppen. Kontur und Befestigung folgen Open Nexus S1 mit 90 × 165 mm bei 1,6 mm Dicke.

Der aufgezeichnete Dauerlauf des Referenzgeräts ergab in den letzten 25 Minuten im Mittel 69,8 A und 163,3 W am Reglerausgang bei 11,84 V Eingangsspannung. [Messwerte](Referenzmessung.csv). Mit diesem Strom rechnet der [Prüfbericht](../tests/Pruefbericht.md#spannungsabfall-im-platinenkupfer), verteilt auf zweimal 34,9 A.

## Baugruppen

| Bauteil | Ausführung in R1 |
|---|---|
| U21 und U6 | Zwei gleich ausgerichtete BM1373CC mit 23,5 mm Mittenabstand |
| U3 | GSR809SZF mit Code ADAA am Reset des W5500 |
| U17 | AT24C04C im SO-8-Gehäuse als Speicher für Platinenangaben |
| Q1 und Q2 | 2N7002 als Pegelanpassung für I²C |
| U27 | Eigener 25-MHz-Takt für U6 |
| Kühlerbefestigung | Gefräste Langlöcher für zwei Lochbilder |

Das Kürzel „Vorlage“ in Stückliste, Schaltplan und Pinmatrix steht für das Referenzgerät. Die übrigen Kürzel sind unter [Quellen](Quellen.md) erklärt.

## ASICs

Die Reihenschaltung und die Pinrollen folgen der [Naja-Duo-Platine](https://github.com/bitaxeorg/naja-duo/blob/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9/BitaxeNajaDuo.kicad_pcb). An beiden Chips liegen Pin 14 und 17 an der 0,8-V-Schiene sowie Pin 15 und 16 an der 1,2-V-Schiene. Open Nexus S1 blockt 16 und 17 nach der [Gaia-Referenz](https://github.com/BitMaker-hub/NerdAxe/tree/3fe000c11dbfa1c48797d55d4b8cdd4344b1d06a) nur ab. [Alle Kontakte](Pinmatrix.csv) und [Quellen](Quellen.md).
