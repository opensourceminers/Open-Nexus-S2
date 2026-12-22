# Open Nexus S2 · Fertigungsdaten R1

Daten für die Leiterplatte und die beidseitige Bestückung mit 219 Positionen.

## Daten und Ursprung

- [CAM](CAM/) enthält 13 Gerberdateien, getrennte PTH- und NPTH-Bohrdaten sowie die KiCad-Jobdatei. Alle Daten beziehen sich auf dieselbe Koordinatenbasis. Die sechs runden Befestigungslöcher und vier Langlöcher für den Kühler sind **Innenkonturen in Edge.Cuts**. Die beiden NPTH-Bohrungen gehören zur LAN-Buchse. Platinenmaß nach Fräslinienmitte 90,00 × 165,00 mm mit R4. Die Außenmaße im Gerber-Job enthalten die Linienbreite von 0,08 mm.
- [IPC-D-356-Prüfnetzliste](Open-Nexus-S2.d356) und [IPC-2581C-Export](Open-Nexus-S2-IPC2581.xml) dienen dem elektrischen Test und dem Datenabgleich.
- In [Positionen-KiCad.csv](../bom/Positionen-KiCad.csv) gelten X = 100 + x und Y = −20 − y in mm für die Koordinaten der [Einzelstückliste](../bom/BOM.csv).

## Leiterplatte

- 1,60 mm mit sechs Kupferlagen à 35 µm und fünf Dielektrika à 0,274 mm, Hülsenwand 20 µm.
- Ab 0,20 mm Leiterbahnbreite, 0,15 mm Kupferabstand und 0,30 mm Abstand zur Kontur. Via-Bohrungen 0,25 und 0,30 mm.
- Schwarzer Lötstopplack, weißer Druck, plane Oberfläche wie ENIG.
- Ethernet-Paare mit 100 Ω differentiell.
- **Via-in-Pad** auf beiden Seiten. Vias in Lötflächen füllen, planarisieren und mit Kupfer überplattieren, zum Beispiel nach IPC-4761 Typ VII. Das gilt auch für die 0,30-mm-Bohrungen im Regler-Footprint. In den Lötflächen der ASICs darf keine Hülse offen bleiben.

## Bestückung

1. U21 und U6 besitzen je 93 Lötflächen und getrennte Gruppen für Pins 31 und 32. Pin 1 nach Bestückungsdruck ausrichten. Verdeckte Lötstellen per Röntgen kontrollieren.
2. Schwere Drosseln, Steckverbinder und Sicherungshalter im Lötprofil berücksichtigen.
3. J12 hat eine Lücke. Am dritten Platz vom 5-V-Ende sitzt kein Kontakt.
4. Die ASICs haben unterschiedliche elektrische Bezugspotentiale. Weder Kühlkörper noch Befestigung oder Gegenplatte dürfen die Bereiche verbinden.

Die [Stückliste](../bom/Stueckliste.csv) enthält alle Bauteile auf der Platine. Sicherungseinsatz, Controller-Modul, Kabel, Kühler, Lüfter und Befestigungsteile stehen unter [Systemteile](../bom/Systemteile.csv).
