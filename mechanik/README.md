# Einbau und Mechanik

[Schablone auf A4](Passprobe-A4.pdf) · [DXF-Umriss](Kontur.dxf) · [Leiterplattenkörper](Open-Nexus-S2.step) · [Einbauraum](Bauraum.step) · [Koordinaten](Bauraum.csv)

Die A4-Zeichnung in tatsächlicher Größe ohne automatische Anpassung ausdrucken. Die Kontrollstrecke muss 100 mm ergeben. Von vorn betrachtet sitzt die LAN-Buchse links oben.

Ursprung der Tabellen ist die linke obere Ecke des umschreibenden Rechtecks. X läuft nach rechts, Y nach unten, Z nach vorn. Im STEP-Modell weist die Y-Achse in die Gegenrichtung. Die Leiterplatte ist 1,60 mm dick. In der Bauraumdatei ist die Vorderseite die nominale Z-Null.

- Außenkontur 90,0 × 165,0 mm, Eckenradius 4,0 mm. Sechs Befestigungslöcher Ø 3,2 mm bei X 4,5 und 85,5 mm und Y 4,0, 54,0 und 161,0 mm.
- Vier 3,2 mm breite diagonale Langlöcher um X 45,0 und Y 114,2 mm. Sie nehmen Kühler mit 75 und 78 mm Lochabstand auf.
- U21 und U6 bei X 45,0 mm mit Y 103,5 bzw. 127,0 mm. Der Kühlerboden reicht von X 11 bis 79 und Y 83 bis 148 mm und liegt auf beiden Chips auf.
- Die Chips haben unterschiedliche elektrische Bezugspotentiale. Kühler und Gegenplatte elektrisch isoliert montieren.
- C63 und C61 erreichen auf der Rückseite Z −4,70 mm. Gegenplatte, Isolierung und Schrauben müssen Abstand halten. Zwischen Reglerkühler und C68/C301 liegen 0,50 mm in Y. Zu L1/L2 sind es 1,45 mm.
- Reihenabstand der 12-poligen Sockel 22,86 mm, Raster 2,54 mm. Der Abgleich mit dem [Modell von LILYGO](https://github.com/Xinyuan-LilyGO/T-Display-S3/blob/39f2468b4c49f47cde5cfdf060696c8564103a01/dimensions/t-display-s3-full.stp) ergibt höchstens 0,0004 mm Achsversatz.

Das Skript [bauraum.py](bauraum.py) prüft die Nennmaße auf Überschneidungen. Die 252 Volumenkörper bilden die Platine samt Bauteilen und Kühlräumen vereinfacht ab. Das Ergebnis ist unter [Mechanik.txt](../tests/Mechanik.txt) abgelegt.
