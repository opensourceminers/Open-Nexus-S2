# Open Nexus S2 · Schaltung

[Übersicht](../README.md) · [Schaltplan](Schaltplan.pdf) · [Lageplan](Lageplan.svg) · [Steuerung](Steuerung.svg) · [Pinmatrix](Pinmatrix.csv) · [Auslegungsgrundlagen](Referenz.md) · [Quellen](Quellen.md)

## Steuerung zwischen J10 und J11

**Ethernet auf Blatt 02, PDF-Seite 3.** Der [GSR809SZF](https://gs-power.com/doc/item/DS_GSR809_Rev220240305.pdf#page=2) trägt den Code ADAA. Pinkompatibel ist der [UMW MAX809S](https://www.umw-ic.com/static/pdf/dd0dd05384039e897820c11f033ad5bd.pdf#page=11) mit gleichem Code. In R1 überwacht U3 mit C54 die 3,3-V-Versorgung. U3.2 steuert über R22 mit 33 Ω den Eingang RSTn des W5500 an U2.37. Er hat eine nominale Schwelle von 2,93 V und hält den Reset nach Überschreiten 140 bis 560 ms aktiv, typisch 240 ms. Vor dem ersten SPI-Zugriff mindestens die 560 ms abwarten, dazu die [W5500-Resetzeit](https://docs.wiznet.io/img/products/w5500/w5500_ds_v109e.pdf).

**I²C auf Blatt 06, PDF-Seite 7.** U17 ist ein [AT24C04C](https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/AT24C04C-AT24C08C-Industrial-Grade-Data-Sheet-DS20006127.pdf) als Speicher für vorab programmierte Platinenangaben. A1 und A2 liegen auf GND. Die 7-Bit-Adressen 0x50 und 0x51 wählen die beiden Hälften des Speichers. WP liegt fest an AUX5. Der Speicher hat keine Aufgabe beim Start der ASICs. Die Diagnose greift nicht darauf zu.

| Bauteil | Gate, Pin 1 | Source, Pin 2 | Drain, Pin 3 | Anschluss U17 |
|---|---|---|---|---|
| Q1 | GATE3 über R67 an 3V3 | SCL mit R202 an 3V3 | SCL5 mit R69 an AUX5 | Pin 6 |
| Q2 | GATE3 über R67 an 3V3 | SDA mit R201 an 3V3 | SDA5 mit R70 an AUX5 | Pin 5 |

Q1 und Q2 sind [2N7002](https://www.umw-ic.com/static/pdf/dee2ea09e199945e70e23134038b80d2.pdf#page=5) mit der Kennzeichnung 7002. Die Schaltung folgt dem Prinzip aus [AN10441](https://assets.nexperia.com/documents/application-note/AN10441.pdf). Für die gewählten Pull-ups von 4,7 kΩ ergibt sich bei Low idealisiert ein gemeinsamer Strom von (3,3 V + 5 V) / 4,7 kΩ ≈ 1,77 mA je Leitung. Weitere Pull-ups auf der Steckkarte erhöhen den Strom.

## Elektrisches Prinzip

Die beiden Leistungsstufen speisen über L1 und L2 denselben Ausgang CORE. Die Kernanschlüsse der Chips liegen in Reihe. U6 sieht CORE minus MID, U21 sieht MID minus GND. Durch beide Kerne fließt im vereinfachten Modell derselbe Laststrom. MID ist ein beweglicher Bezugspunkt. Die Regelung erfasst ausschließlich die äußeren Anschlüsse. Bei 2,35 V über der Reihe liegen nominell 1,175 V an jedem Chip.

| ASIC | Nachbarpins | Bezug und Hilfsversorgung | Takt |
|---|---|---|---|
| U21 · 0 | 5 Reset, 6 CI, 7 RO, 8 CLKI, 19 unbeschaltet, 22 BO, 24 RI, 25 CO, 26 NRSTO | 31 MID, 32 GND. U20 erzeugt V08 und U19 V12 gegen GND. | U23 auf V12, 25 MHz |
| U6 · 1 | 19 MID für umgekehrte Pinrolle, 22 Reset, 23 CI, 24 RO, 25 CLKI, 26 BI, 7 RI über R101 an H12 | 31 CORE, 32 MID. U18 erzeugt H08 und U16 H12 gegen MID. | U27 auf H12, 25 MHz |

Jeder Chip hat wie bei [Naja Duo](https://github.com/bitaxeorg/naja-duo/tree/103d35aba3c8b9944f78cf8c7154df54dc2ceaa9) eine eigene Taktquelle. R1 verzichtet auf eine direkte Taktverbindung zwischen den Spannungsbereichen. Vier [TLV773](https://www.ti.com/lit/ds/symlink/tlv773.pdf) bilden die Hilfsspannungen. D4 führt EN_LDO zur Freigabe EN_H und R100 zieht sie bei gesperrter Diode auf MID zurück.

## U22 und die vier Signale

Der [SGM8304](https://www.sg-micro.com/product/SGM8304) ist ein Vierfachverstärker für 4,5 bis 12 V bei einfacher Versorgung. R1 nutzt AUX5 gegen GND. Das Widerstandsnetz R701 bis R716 arbeitet mit 1 kΩ und 0,1 %. Pro Ausgang sind 33 Ω in Serie vorgesehen. Die folgenden Beziehungen gelten im idealen linearen Bereich. Ein realer Verstärker erreicht die Versorgungsschienen nicht exakt.

| Kanal | Eingang | Ausgang über Serienwiderstand | Ideale Funktion gegen GND |
|---|---|---|---|
| A | U21.25 CO0 | R717 → U6.23 CI1 | CO0 + MID |
| B | U21.26 RST0 | R718 → U6.22 RST1 | RST0 + MID |
| C | U21.22 BO0 | R719 → U6.26 BI1 | BO0 + MID |
| D | U6.24 RO1 | R720 → U21.24 RI0 | RO1 − MID |

Jeder Vorwärtskanal mittelt das lokale Signal und MID am positiven Eingang und verstärkt um zwei. Der Rückkanal bildet die Differenz. U22 wird mit der Hilfsversorgung aktiv. Messungen gegen MID brauchen differenzielle Messmittel. Eine geerdete Messklemme an MID überbrückt den unteren ASIC.

## Startwerte

Für U101 ergibt sich aus dem [TPS546D24A-Datenblatt, Tabellen 7-8 bis 7-17](https://www.ti.com/lit/ds/symlink/tps546d24a.pdf#page=39) folgende Konfiguration bei aktiver Widerstandsprogrammierung.

| Funktion | Bestückung | Folgerung |
|---|---|---|
| MSEL1 | R344 4,64 kΩ nach GND, R345 3,16 kΩ nach BP1 | Widerstandscode 0, Teilercode 8. 650 kHz, Kompensation aus EEPROM. |
| VSEL | R346 4,64 kΩ nach GND, R347 7,15 kΩ nach BP1 | Widerstandscode 0, Teilercode 4. 1,20 V gesamt zum Start, VOUT_SCALE_LOOP 0,25. Tabellenbereich 1 bis 3 V beschreibt den Regler. |
| MSEL2 | U101 unbeschaltet, U102 an GND. U102 GOSNS über R343 an BP2. | Master mit einer zweiten Phase. |

Die Betriebsspannung liegt oberhalb der Startspannung. Die Firmware stellt sie über PMBus ein. Das passende Profil steht in den [Firmware-Hinweisen](../firmware/README.md).

## Anschlüsse

U24 verbindet die Steuerung mit dem ersten Chip. Eingesetzt ist der [SN74AVC4T774PWR](https://www.ti.com/lit/ds/symlink/sn74avc4t774.pdf) mit der [Kennzeichnung WT774](https://www.ti.com/ods/sysadd/oa/symlink/sn74avc4t774_oa.pdf). U24.16 liegt an V12, U24.15 an 3V3. DIR1 und DIR2 liegen an GND, DIR3 und DIR4 an V12. Kanal 4 hat einen festen Low-Eingang und einen freien Ausgang.

J12 zählt vom 5-V-Ende aus 5 V, DIN, Lücke und GND. Die Pinmatrix zählt die drei bestückten Kontakte. M1 und M3 teilen PWM1, M2 verwendet PWM2. Nur M1 und M2 liefern Tachosignale. Das T-Display-S3 erhält MOD_5V über D3. Beide Modulanschlüsse für 3,3 V bleiben isoliert. U26 versorgt die Logik auf dem Träger.
