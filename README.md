# TIA – Cobot-Montagestation

Steuerungsprogramme der Cobot-gestützten Montagestation: SPS-Projekt mit HMI (Siemens TIA Portal) und Roboterprogramm (Doosan DRL).

Stand der Beschreibung: 22.12.2026

## Inhalt

| Pfad | Inhalt | Stand |
|---|---|---|
| `tia/archiv/MontageZelle.zap21` | **Aktuelles TIA-Projekt** (SPS und HMI) | 22.12.2026 |
| `tia/archiv/Cobot_Montagezelle.zap21` | TIA-Archiv, älterer Stand | 28.10.2026 |
| `tia/archiv/HMI.zap21` | TIA-Archiv, älterer Stand mit HMI | 28.10.2026 |
| `doosan/greifen_schrauben_3011.py` | Roboterprogramm Greifen + Schrauben, V8.2 | 21.12.2026 |

> **Hinweis:** Die Programmstruktur unten beschreibt `MontageZelle.zap21`. Dieser Stand ist fehlerfrei übersetzt, aber noch nicht an der Anlage getestet.

Die Bilderkennung auf dem Jetson liegt in einem eigenen Repo: `Cobot_ComputerVision`.

## Ablauf

1. Werker montiert vor und legt das Teil ein
2. Kamera erkennt Position (X, Y) und Winkel
3. Cobot greift das Teil
4. Teil wird im Schrauben-Nest abgelegt und gespannt
5. Cobot holt eine Schraube am Vereinzelner ab
6. Kolver verschraubt. Schritt 5 und 6 laufen viermal, über Kreuz in der Reihenfolge 1-4-2-3
7. Auswurf, Zyklusende

## Hardware

| Komponente | Typ |
|---|---|
| SPS | Siemens S7-1200 G2, CPU 1214C DC/DC/DC |
| HMI | MTP1000 Unified Basic Panel |
| Roboter | Doosan M-Serie, über PROFINET |
| Schrauber | Kolver EDU 2AE/TOP/NT/TA |
| Bildverarbeitung | NVIDIA Jetson mit Kamera |
| Signalleuchten | MBC250 (Zelle), MBC100 (Schrauber) |

## SPS-Programm

Programmiersprache ist überwiegend FUP, einzelne Bausteine sind in SCL. Der OB1 enthält nur Bausteinaufrufe, einen pro Netzwerk:

| NW | Baustein | Aufgabe |
|---|---|---|
| 1 | `FB_Doosan` | Cobot-Steuerung, Programmnummer und Koordinaten |
| 2 | `FB_PC_Trend` | Trenddaten für den PC |
| 3 | `FB_Kolver_Signale` | Start, Stop und Reset für den Schrauber bilden |
| 4 | `FB_Kolver` | Schraubersteuerung |
| 5 | `FB_Vereinzelner` | Schraubenvereinzelner, Schrauben zählen |
| 6 | `FB_Taktzeit` | Taktzeit, Laufzeit, Mittelwert |
| 7 | `FC_HMI_Taster` | Zyklusende bilden, HMI-Taster zurücksetzen |
| 8 | `FC_Stoerungen` | Störwort und Sammelstörung |
| 9 | `FB_HMI` | Statuswerte für das Panel |
| 10 | `FB_Kamera_Anfrage` | Handshake mit der Bilderkennung, Timeout |
| 11 | `FB_Schraube_OK` | OK/NOK-Auswertung je Schraube |
| 12 | `FB_Zaehler` | Zähler OK/NOK je Schraubposition |
| 13 | `FB_Schraubposition` | Schraubposition und Schraubstatus 1–4 |
| 14 | `FC_Schrittkette_HMI` | Schrittanzeige im Status-Bild |
| 15 | `FB_Teil_Zaehler` | Gut, NIO, Stückzahl, Quote |
| 16 | `FB_Jetson` | Lebenszeichen, Skript Start/Stopp, Herunterfahren |
| 17 | `FC_LED` | Signalleuchte MBC250 |
| 18 | `FB_Stationsaufnahme` | Spann- und Auswurfzylinder |
| 19 | `FB_Kolver_LED` | Signalleuchte MBC100 |

NW 7 muss nach NW 5 und 6 stehen, weil `FC_HMI_Taster` deren Reset-Bits löscht.

### Namenskonvention

| Präfix / Suffix | Bedeutung |
|---|---|
| `FB_`, `FC_`, `DB_` | Bausteinart |
| `FB_…_DB` | Instanz-DB eines FBs |
| `<Gerät>_In_`, `<Gerät>_Out_` | Ein- und Ausgänge, z. B. `Kolver_In_Error` |
| `M_` | Merker |
| `FM_` | Flankenmerker |
| `Test_` | Variablen zum Testen |

Noch nicht angepasst sind die DB-Namen `Kolver_DB`, `Taktzeit_DB`, `Stationsaufnahme_FB_DB` und `FB_Zaehler(OK/NOK)_DB`.

## Signale Cobot ↔ SPS

| Richtung | Bit | Adresse | Bedeutung |
|---|---|---|---|
| Cobot → SPS | 0 | %I286.0 | Roboter arbeitet |
| Cobot → SPS | 1 | %I286.1 | Unterprogramm fertig |
| Cobot → SPS | 2 | %I286.2 | Cobot am Vereinzelner, Vakuum ein |
| Cobot → SPS | 3 | %I286.3 | Schraubfreigabe |
| Cobot → SPS | 4 | %I286.4 | Greifer schließen |
| Cobot → SPS | 6 | %I286.6 | Zyklus fertig (Impuls) |
| Cobot → SPS | 7 | %I286.7 | Ablauf abgebrochen |
| Cobot → SPS | 8 | %I287.0 | Kamera anfragen |
| Cobot → SPS | 9 | %I287.1 | Teil abgelegt, spannen |
| Cobot → SPS | 10 | %I287.2 | Auswurf |
| SPS → Cobot | 0 | %Q2.0 | Unterprogramm starten |
| SPS → Cobot | 1 | %Q2.1 | Schraube fertig |
| SPS → Cobot | 2 | %Q2.2 | Kamera-Antwort da |

Doosan überträgt Zahlenwerte in umgekehrter Byte-Reihenfolge, deshalb werden sie in der SPS mit `SWAP` gedreht.

## Projekt öffnen

Benötigt werden TIA Portal V21 (STEP 7 und WinCC Unified) und Git LFS, weil die `.zap21`-Dateien über LFS gespeichert sind.

```
git lfs install
git clone https://github.com/bbaaqqaarrii/TIA.git
```

Danach in TIA Portal: **Projekt → Dearchivieren** und `tia/archiv/MontageZelle.zap21` auswählen.

## Änderungen

**22.12.2026**
- OB1 von 31 auf 19 Netzwerke verkleinert, Logik in Bausteine ausgelagert
- Neu: `FB_Kolver_Signale`, `FB_Schraubposition`, `FC_HMI_Taster`
- ODER-Logik der Signalleuchte in `FC_LED` verschoben
- FB-Namen auf `FB_…` vereinheitlicht
- Nicht mehr benutzte Flankenmerker und Timer-DBs entfernt

## Offen

- [ ] Umgebauten Stand vom 22.12. in die SPS laden und an der Anlage testen
- [ ] Zähler zeigt vermutlich 1 zu viel: Ursache klären
- [ ] DB-Namen vereinheitlichen
