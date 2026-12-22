# Open Nexus S2 · Schnittstellen und Firmware

## Zuordnung am Träger

LILYGO T-Display-S3 ohne Touch, USB rechts. Kontakt 1 der Trägerleiste ist links im [Lageplan](../docs/Lageplan.svg) und entspricht Kontakt 12 auf der jeweiligen Modulreihe. Die beiden Modulanschlüsse für 3,3 V liegen frei. Der Träger hat eine eigene 3,3-V-Versorgung.

| Funktion | Kontakte auf R1 | ESP32-S3 |
|---|---|---|
| ASIC-Reset, aktiv niedrig | J10.2 | GPIO1 |
| Ethernet-Interrupt | J10.3 | GPIO2 |
| W5500 CS, MOSI, SCLK, MISO | J10.5 bis J10.8 | GPIO10, 11, 12, 13 |
| I²C SCL, SDA | J11.3, J11.4 | GPIO43, 44 |
| ASIC-UART RX, TX aus Sicht des ESP | J11.5, J11.6 | GPIO18, 17 |
| LDO-Freigabe, über R607 auch VR_EN | J11.7 | GPIO21 |
| Optionales ARGB | J11.8 | GPIO16 |

| I²C-Adresse | Baustein |
|---|---|
| 0x24 | U101, TPS546D24A |
| 0x2E | U36, EMC2302 |
| 0x48 und 0x49 | U37 und U38, TMP1075N |
| 0x50 und 0x51 | U17, AT24C04C |

U3 steuert den W5500-Reset hardwareseitig. Vor dem ersten SPI-Zugriff mindestens 560 ms warten.

## OSM-OS

Die Pinbelegung folgt dem [OSM-OS-Boardprofil für zwei ASICs](https://github.com/opensourceminers/OSM-OS-Nerdaxe/blob/9fc3b262e0b23d5cedb5c9cecd1bb29c6681c6ef/main/boards/nexuss1.cpp). `NEXUSS1` steht für zwei BM1373 in Reihe, `NEXUSS1_1` für einen. Das Profil rechnet den angezeigten Wert pro Chip auf die Reihenspannung um. Ein falsches Profil stellt eine ungeeignete Ausgangsspannung ein. Kühler und Lüfter müssen vor dem ersten Start montiert sein.

Ob der Regler den EN-Eingang auswertet, legt [ON_OFF_CONFIG](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf) fest. GPIO21 ersetzt deshalb keinen Trennschalter. Vor Arbeiten an der Platine die 12-V-Versorgung und USB trennen.

## Diagnose

Die eigenständige [USB-Diagnose](Diagnose/README.md) liest Sensoren, Lüftercontroller, Regler und Ethernet aus. Sie initialisiert keine ASICs und schaltet den Regler nicht ein. Der [Build-Nachweis](Build.csv) enthält Größen und Prüfsummen des Builds mit ESP-IDF 5.3.6.
