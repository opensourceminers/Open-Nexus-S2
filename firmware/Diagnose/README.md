# Open Nexus S2 · R1 · Diagnose

Das kleine ESP-IDF-Projekt dient der Fehlersuche an der Platine. Es läuft unabhängig von OSM-OS. Es gibt keine ASIC-Initialisierung, keine Verbindung zu einem Netzwerk, keine Änderung von Reglereinstellungen und keine Bedienung des Displays. Es startet keine Lüfterregelung.

**Einsatz** · Vor der Diagnose den Sicherungseinsatz F1 herausnehmen. Dann bleiben die Leistungsstufen stromlos, während F2 die Steuerung weiter versorgt. Die Befehle des Programms wirken ab app_main. Es ersetzt keinen Trennschalter.

## Schnittstellen

Der [Quelltext](main/diagnose.c) setzt GPIO1 und GPIO21 auf 0 und gibt ca. alle zwei Sekunden eine Zeile über USB Serial/JTAG aus. Bei I²C-Fehlern kann es länger dauern. Auf GPIO43 und GPIO44 liegen SCL und SDA mit 100 kHz und externen Pull-ups. Nur die Registeradresse wird vor dem jeweiligen Lesevorgang gesendet. Es gibt keinen Schreibbefehl für OPERATION. Das Programm zeigt den Zustand der Reglerregister, soweit die betreffende Stufe versorgt und erreichbar ist.

| Feld | Bedeutung |
|---|---|
| RESET_CMD, LDO_CMD | Angeforderte GPIO-Pegel. Keine Messung am ASIC oder an den Freigabeeingängen |
| U37, U38 | Temperaturwerte der [TMP1075N](https://www.ti.com/lit/ds/symlink/tmp1075.pdf#page=14) auf 0x48 und 0x49. Keine Sperrschichttemperatur |
| EMC2302, M2_TACH_RAW | Produktkennung und roher Tacho-Zähler des [EMC2302](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/EMC2301-2-3-5-Data-Sheet-DS20006532A.pdf). 0 und 8191 werden gekennzeichnet. Keine Umrechnung in eine Drehzahl |
| VRM, OP, CFG, MODE, VOUT_RAW | Kennung auf 0x24 und rohe PMBus-Daten des [TPS546D24A](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf). CHECK_OPERATION bei OP ungleich null. Ein gelesener Nullwert beweist keine Spannungsfreiheit |
| W5500_VERSION, LINK | Lesezugriff mit 1 MHz über SPI2 und GPIO10 bis GPIO13. [W5500-Register](https://docs.wiznet.io/img/products/w5500/w5500_ds_v109e.pdf#page=43) 0x0039 erwartet 4, PHYCFGR Bit 0 liefert Linkstatus 0 oder 1. −1 steht für einen nicht lesbaren Status |

NA steht für einen nicht lesbaren Wert. Ohne VIN12 antwortet der Regler nicht über PMBus und der Lüfter steht.

## Bauen

Mit ESP-IDF 5.3.6 in einer frischen Kopie dieses Verzeichnisses ausführen.

~~~sh
idf.py -B build -DIDF_TARGET=esp32s3 build
~~~

Lizenz [GPL-3.0](../GPL-3.0.txt).
