# Prüfbericht der Revision R1

[Projektübersicht](../README.md) · [Rohdaten der Rechnung](Gleichstrom.txt)

**Prüfumfang** · KiCad-Daten, Fertigungsdaten, Mechanik, Kupfermodell und Diagnose-Build. Die Ergebnisse stammen aus CAD-Prüfung und Berechnung. Die [Messwerte des Referenzgeräts](../docs/Referenz.md) liefern den Arbeitspunkt für die Rechnung.

| Prüfung | Ergebnis |
|---|---|
| [ERC](ERC.txt) mit KiCad 10.0.9 | 9 Blätter, 0 Fehler, 0 Warnungen |
| [DRC](DRC.txt) mit Schaltplanvergleich | 0 Verletzungen, alle Verbindungen geschlossen, 0 Abweichungen |
| [Netz- und Positionsvergleich](Konsistenz.txt) | 219 Positionen, davon 180 vorne und 39 hinten. 741 logische Kontakte, 132 benannte Netze und 50 bewusst unbeschaltete Kontakte. Werte, Gehäuse, Seiten, Winkel und Koordinaten stimmen mit dem KiCad-Export und der IPC-D-356-Netzliste überein. ASIC-Kette, Resetpfad U3–R22–U2, Pegelstufen Q1/Q2, U17 und U24 entsprechen der Sollbelegung. |
| [Kupfer](Kupfer.txt) | 570 Vias. Je ASIC 93 Lötflächen einschließlich 34 für Pin 31 und 29 für Pin 32. 295 Vias in gleichnamigen SMD-Lötflächen, gefüllt und gedeckelt nach den [Fertigungsdaten](../DFM/README.md). |
| [Einbauraum](Mechanik.txt) | 252 gültige STEP-Volumenkörper, keine Kollision bei Nennmaßen |
| [Diagnose](../firmware/Build.csv) | Mit ESP-IDF 5.3.6 für ESP32-S3 gebaut |

## Spannungsabfall im Platinenkupfer

Die [Referenzmessung](../docs/Referenzmessung.csv) liefert einen Rechenfall von **69,8 A am Reglerausgang**, verteilt auf zwei Phasen mit je 34,9 A. Gerechnet wurde auf den gefüllten Flächen, Pads, Leiterbahnen und Durchkontaktierungen der Platine. Das Modell nutzt 35 µm Kupfer je Lage, 20 µm Hülsenwand, 0,309 mm Lagenmittenabstand und 1,72 × 10⁻⁵ Ω·mm bei 20 °C.

| Abschnitt | Strom | Widerstand | Abfall | Verlust |
|---|---:|---:|---:|---:|
| SW1 · U101 → L1 | 34,9 A | 0,6060 mΩ | 21,15 mV | 0,738 W |
| SW2 · U102 → L2 | 34,9 A | 0,5799 mΩ | 20,24 mV | 0,706 W |
| CORE · Spulenausgänge → U6.31 | 69,8 A | 0,5219 mΩ | 36,43 mV | 2,543 W |
| MID · U6.32 → U21.31 | 69,8 A | 0,1879 mΩ | 13,12 mV | 0,916 W |
| GND · U21.32 → Leistungsstufen | 69,8 A | 0,3205 mΩ | 22,37 mV | 1,561 W |
| **Hinter den Spulen** | **69,8 A** | **1,0303 mΩ** | **71,92 mV** | **5,020 W** |

Über alle fünf Kupferabschnitte ergeben sich **6,464 W** im Gleichstrommodell. Die Rasterweite beträgt 0,04 und 0,02 mm für die Schaltknoten sowie 0,18 und 0,12 mm für die übrigen Abschnitte. Zwischen den beiden Auflösungen liegen höchstens 1,24 %. Bauteile, Kontakte und Schaltverluste sind nicht enthalten.

### Rückführung

R340.1 greift nahe U6 bei +1,128 mV gegenüber U6.31 ab, R341.1 bei −3,576 mV gegenüber U21.32. Die Differenz der Messleitungen liegt damit rund **4,70 mV** über der Spannung an den äußeren ASIC-Pads. Auf dem Mittelstück fallen 13,12 mV ab. Bei 2,350 V zwischen den Messpunkten erhalten beide Chips zusammen rund 2,332 V.

### Phasenstrom

Mit 11,84 V Eingang, 2,35 V Ausgang, 650 kHz und 150 nH ergibt die ideale Buck-Näherung ΔI = (Vin − Vout) × Vout / (Vin × f × L) rund 19,3 A Spitze-Spitze. Bei 34,9 A Mittelwert liegt die Spitze bei rund **44,6 A je Phase**. Für [SLC1175-151MEC](https://www.coilcraft.com/en-us/products/power/shielded-inductors/high-current-flat-wire/slr-slc/slc1175/slc1175-151/) nennt Coilcraft 64 A bei 10 % Induktivitätsabfall. Die Leistungsstufen [TPS546D24A](https://www.ti.com/product/TPS546D24A) sind für 40 A ausgelegt. Beide Regler brauchen Kühlung und Luftstrom.

## Inbetriebnahme

1. Lötstellen, Polarität und Pin 1 kontrollieren. Kühler und Gegenplatte elektrisch isoliert montieren und C61 sowie C63 freihalten.
2. Lüfter anschließen und das Display mit USB nach rechts aufstecken.
3. Beim ersten Einschalten ein Netzteil mit Strombegrenzung verwenden. AUX5, 3V3 und MOD_5V kontrollieren.
4. In der Firmware das [Profil für zwei ASICs](../firmware/README.md#osm-os) wählen.
5. Spannungen an U6 differenziell messen. MID liegt nicht auf Masse. Eine geerdete Messklemme an MID schließt den unteren ASIC kurz.

## Wiederholung

Im Projektstamm mit Python 3.12 und KiCad 10.0.9 im Suchpfad ausführen. Für einen abweichenden KiCad-Pfad unterstützt das erste Skript `--cli`.

~~~text
python tests/pruefen.py
python tests/kupfer.py
python mechanik/bauraum.py
python tests/gleichstrom.py
~~~

Für die ersten drei Aufrufe genügen die Python-Standardbibliothek und die KiCad-Kommandozeile. Für die Gleichstromrechnung sind NumPy, SciPy, Shapely 2 und PyAMG erforderlich. Der STEP-Export und der Abgleich der Modulachsen verwenden cadquery-ocp-novtk und die [Originaldatei des Moduls](../docs/Quellen.md).
