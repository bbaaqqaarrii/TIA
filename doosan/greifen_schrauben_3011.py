DART
tp_log("Greifen + Schrauben, Stand 21.12. V8.2 - schnellerer Start (ABL_OK_FEST), J_SCHRAUBE + Loch 2 neu, H_FAHR 220, Loecher: Erreichbarkeit statt gleicher Armhaltung, nach Loch 3 nur 5 cm hoch")   # steht im Log: so siehst du, welche Fassung laeuft
# =====================================================================================
# AENDERUNGEN 21.12. (V8) gegenueber V7 (18.12.)
#   - J_SCHRAUBE neu (vorher versehentlich = Loch 2), Loch 2 neu eingelernt
#   - H_FAHR 220 mm (Vereinzeler Z 204, Loch 2 Z 342 -> mindestens ca. 168)
#   - Loecher: Pruefung "in der Armhaltung des Vereinzelers erreichbar?" statt "gleiche Armhaltung?"
#     (Loecher werden per movel als Position angefahren, die Haltung kommt vom Vereinzeler)
#   - Log: Hoehe jedes Lochs, noetige und erreichbare Fahrhoehe
#   - H_NACH_LOCH: nach dem letzten Loch (3) nur 5 cm hoch statt auf Fahrhoehe
#   - SPS (21.12.): FB14 Stationsaufnahme: Freigabe = TRUE, Auswurf = %I287.2 (Bit 10)
# =====================================================================================

# SIGNALE (Output-Register-Bits an die SPS)
#   Bit 2 = Vakuum (Schraube ansaugen)
#   Bit 3 = Kolver (Schrauber Start)
#   Bit 4 = Greifer
#   Bit 6 = Zyklus fertig (Impuls am Programmende -> SPS %I286.6, Taktzeit FB6)
#   Bit 7 = Ablauf abgebrochen (-> SPS %I286.7 Cobot_In_Fehler -> Signalleuchte rot blinkend),
#           wird bei jedem Start wieder 0
#   Bit 8 = Kamera anfragen (-> SPS %I287.0, FB_Kamera_Anfrage -> Kam_Prog = 2)
#   Bit 9  = grosser Zylinder spannen (-> SPS %I287.1 -> FB14 -> %Q219.2). DAUERSIGNAL: 1 = spannen, 0 = loesen.
#            1 nach dem Ablegen, 0 nach der 4. Schraube.
#   Bit 10 = Auswurf: kleiner Zylinder einfahren (-> SPS %I287.2 -> FB14 -> %Q219.3 negiert). DAUERSIGNAL:
#            1 = einfahren (Teil faellt in den Behaelter), 0 = ausfahren (haelt das Teil).
#            T_AUSWURF nach dem Loesen 1, nach T_FALLEN wieder 0 (und bei jedem Programmstart 0).
# SIGNALE (Input-Register-Bits von der SPS)
#   Bit 1 = Schraube fertig (<- SPS %Q2.1, spaeter OK_BIT, noch nicht benutzt)
#   Bit 2 = Kamera-Antwort da (<- SPS %Q2.2): X/Y/Winkel in Float 0/1 und Int 1 sind neu
#
# KOORDINATEN
#   Roboter (Base): +Z = nach oben. Roboterfuss liegt ca. bei Kamera X 472 / Y -114 (ueber der Matten-Oberkante).
#   Kamera (Tisch-mm): 0/0 = Punkt 1 der Tischkalibrierung, X bis 900 (Punkt 1 -> 2), Y bis 600 (Punkt 1 -> 4)
#
# Kommentare ohne Umlaute (ae/oe/ue): DRL vertraegt nur ASCII-Zeichen.
# =====================================================================================

# ===================== STATIONEN =====================

J_ABLAGE = posj(45.64, 52.70, 38.38, 0.06, 89.19, -221.98)          # 18.12. 13:44 Aufnahme auf Kiste (Anzeige X 473.61 Y 587.86 Z 207.89)
ABLAGE_GIER_AUTO = True  # True = Gierwinkel aus J_ABLAGE (steht im Log). False = ABLAGE_GIER unten nehmen.
ABLAGE_GIER = -43.7      # Grad: nur bei ABLAGE_GIER_AUTO = False (alter Wert vom 01.12.).
ABLAGE_DREH_KORR = 0.0    # Grad: Teil an der Ablage zusaetzlich so weit um die Senkrechte drehen
                          #   (gilt bei AUTO und bei festem ABLAGE_GIER). 0.0 = keine Korrektur.
                          #   17.12.: Ablage neu eingelernt -> 0.0. Liegt das Teil quer: 90.0 / -90.0.
ABLAGE_ABSTAND = -8.0     # mm Krallenspitzen relativ zur Bauteil-Oberseite beim Ablegen (fuer die Schwebehoehe;
                          #   wird zur Zeit von der Transporthoehe Z_TRANS ueberschrieben)
ABLAGE_DZ = 3.0           # mm: Loslasshoehe gegenueber J_ABLAGE verschieben. Positiv = hoeher loslassen.
                          #   21.12.: 5 -> 3. Sitzt das Teil zu tief (Kollision): in 1-2 mm Schritten erhoehen.
                          #   Wird Z_ABSTAND geaendert (tiefer greifen), ABLAGE_DZ um denselben Betrag mitaendern.
#
# Drehstellung: nach dem Ablegen und HOCH_ENDE faehrt der Roboter per Gelenkfahrt hierhin
#   und dreht dabei den Kopf vom Greifer auf den Schrauber. Der Schrauber schaut auf das Bauteil.
#   Von hier faehrt der Roboter SENKRECHT auf die Fahrhoehe und dann gerade ueber den Vereinzeler.
#   J_DREH = None: ohne Drehstellung per Gelenkfahrt direkt auf Fahrhoehe ueber den Vereinzeler.
# 17.12. (alte Aufnahme): J_DREH = posj(46.15, 43.46, 85.70, 86.15, 97.32, -217.21)
J_DREH = posj(33.63, 32.58, 71.85, 89.44, 111.18, -191.63)          # 18.12. "J_hoch" (Anzeige X -9.53 Y 675.38 Z 437.63)
#
# Zwischenstellungen: auf dem Weg von J_DREH zum Vereinzeler, per Gelenkfahrt der Reihe nach.
#   Leer [] = keine Zwischenstellung (dann senkrecht von J_DREH hoch und gerade zum Vereinzeler).
#   18.12. eingelernt, aber NICHT aktiv (Simulation: Bitspitze geht schraeg nach unten -> Kiste/Zylinder):
#   ZWISCHEN = [posj(20.76, 26.83, 114.21, 75.85, 104.85, -233.40),
#               posj(59.95, 17.17, 127.32, 117.29, 74.42, -239.27),
#               posj(73.72, 18.52, 122.09, 126.93, 66.93, -235.71),
#               posj(78.61, 27.74, 108.02, 133.70, 56.73, -234.37)]
ZWISCHEN = []
#
# Vereinzeler: Bit steckt in der Schraube. Die Punkte darueber rechnet das Programm selbst
#   (senkrecht ueber diesem Punkt, gleiche Drehung und Armhaltung).
#   Die Loecher werden in DIESER Armhaltung angefahren (Pruefung vor dem Start).
# 18.12.: J_SCHRAUBE = posj(78.40, 32.16, 110.32, 136.54, 61.35, -239.26)
J_SCHRAUBE = posj(73.00, 34.39, 105.96, 99.02, 79.2, -230.64)    
H_2CM = 20.0              # mm ueber der Schraube: von hier faehrt das Bit langsam in die Schraube
H_3CM = 30.0              # mm ueber der Schraube: so hoch geht es langsam mit der Schraube aus dem Vereinzeler
H_FAHR = 260.0            # mm ueber der Schraube am Vereinzeler = FAHRHOEHE fuer alle Fahrten (Vereinzeler <-> Bauteil).
                          #   21.12.: Loch 2 liegt ca. 138 mm ueber dem Vereinzeler -> mindestens ca. 168.
                          #   Nach oben begrenzt durch die Reichweite am Vereinzeler (ca. 250-270, siehe Log).
                          #   Noetige und erreichbare Fahrhoehe stehen bei jedem Start im Log.
#
# Loecher: Bitspitze H_BIT (3 mm) ueber dem Loch, Bit senkrecht.
#   Loch 1 und 4 liegen diagonal gegenueber, 2 und 3 ebenso (geschraubt wird 1-4-2-3).
#   Einlernen: vom Vereinzeler oder von einem anderen Loch aus LINEAR in Base fahren (nicht Handfuehrung),
#   dann bleibt die Armhaltung gleich. J5 moeglichst ueber 30 Grad (Naehe 0 = Singularitaet).
# HINWEIS TCP: Tool_v1 ist in der Steuerung als 0 / 0 / 480 mm eingetragen - das ist NICHT die
#   Bitspitze. Das Programm faehrt Loecher und Vereinzeler nur SENKRECHT versetzt zu den eingelernten
#   Stellungen (gleiche Drehung) - dafuer ist der TCP egal.
#   Bei den geraden Fahrten auf Fahrhoehe dreht der Kopf um diesen Punkt: das Bit faehrt dort im Bogen.
# 17.12. (alte Aufnahme): 1: posj(47.44, 57.95, 67.58, 70.93, 115.79, -220.87)
#                        4: posj(44.89, 54.42, 75.08, 67.16, 115.41, -225.29)
#                        2: posj(47.21, 55.49, 73.60, 67.66, 117.90, -226.80)
#                        3: posj(44.84, 60.25, 63.04, 67.08, 124.63, -218.46)
# Vor dem 21.12. Loch 2: posj(42.08, 52.39, 47.63, 95.24, 98.61, -187.24)
J_LOCH = {
    1: posj(45.11, 52.27, 46.43, 95.39, 81.59, -184.76),
    4: posj(41.22, 54.94, 41.63, 93.30, 92.92, -182.87),
    2: posj(51.85, 42.11, 65.52, 128.59, 28.87, -218.94),    # 21.12. 11:02 (Anzeige X 547.69 Y 1073.17 Z 341.81)
    3: posj(44.15, 53.01, 45.82, 98.64, 72.31, -186.60),
}
FAHR_DIAGNOSE = False     # 21.12.: True = bei jedem Start die hoechste erreichbare Fahrhoehe suchen (dauert einige s)
H_FAHR_MIN = 30.0        # mm: so hoch muss die Fahrhoehe mindestens ueber jedem Loch liegen (wird vor dem Start
                          #   geprueft). 21.12.: die Loecher liegen ca. 14 cm HOEHER als der Vereinzeler.
# Feinkorrektur je Loch: (X, Y, Z) in mm im Base-System, Z positiv = hoeher, -Z = tiefer ins Bauteil.
#   Im Echtbetrieb neu bestimmen: sitzt eine Schraube nicht tief genug, Z in -1-mm-Schritten.
KORR = {1: (0.0, 0.0, 0.0), 2: (0.0, 0.0, 0.0), 3: (0.0, 0.0, 0.0), 4: (0.0, 0.0, 0.0)}
#
# Startstellung (15.12.): hier faehrt der Roboter bei jedem Start zuerst hin (nach dem Freifahren).
#   PLATZHALTER = VOR_HOCH (alte Startstellung) - am Roboter eigene Stellung einlernen und eintragen!
START_FAHREN = False      # True = jeder Start ueber J_START. False = direkt zum Teil (18.12.: False,
                          #   der Roboter faehrt auf Transporthoehe Z_TRANS ueber das Teil und dann senkrecht runter).
J_START = posj(-29.51, 17.72, 103.38, -2.95, 62.07, -94.97)
V_START = 50              # Grad/s Gelenkfahrt in die Startstellung (langsam genug zum Zuschauen)

# ===================== EINSTELLUNGEN KAMERA =====================
# Umrechnung Kamera (Tisch-mm) -> Roboter (Base-mm), affin:
#   x = KX_X * x_kam + KX_Y * y_kam + KX_0
#   y = KY_X * x_kam + KY_Y * y_kam + KY_0
# WINKEL_K = Kamerawinkel + Greifer-Gierwinkel in Greiflage (Grad), gehoert zur Umrechnung.
# UMRECHNUNG_NEU = False: Programm zeigt nur die Kamerawerte im Popup und faehrt NICHT
#   (so liest du beim Einmessen die Kamerawerte ab).
# Eingemessen am 30.11.2026 mit 5 Teilen (Greifer-TCP per fkin aus den Gelenkwinkeln),
#   Restfehler max. 2.4 mm. Nach einer neuen Tischkalibrierung neu einmessen
#   (einmessen_kamera_roboter.py) und diese 8 Zeilen ersetzen.
#   Vorher (05.11.): KX = -0.0187 / 0.9842 / 343.80, KY = 0.9842 / 0.0187 / -283.80, WINKEL_K = 89.3
UMRECHNUNG_NEU = True
KX_X = -0.00604
KX_Y = 0.97505
KX_0 = 114.21
KY_X = 0.97666
KY_Y = 0.02293
KY_0 = -458.08
WINKEL_K = 89.1

# Graue Matte, so wie in der Tischkalibrierung eingegeben
MATTE_B    = 900.0        # mm Breite (Punkt 1 -> 2) = X der Kamera
MATTE_H    = 600.0        # mm Hoehe  (Punkt 1 -> 4) = Y der Kamera
MATTE_RAND = 10.0         # mm: Teilmitte muss mindestens so weit innerhalb der Matte liegen.
                          #   Alles ausserhalb (Teil in der Aufnahme, Vereinzeler, Greifer) zaehlt nicht.

# Kamera anfragen (04.12.: Jetson rechnet nur auf Anfrage, prueft das Teil selbst ueber 2 Bilder)
KAMERA_BIT     = 8        # Output-Register-Bit "Kamera anfragen" (-> SPS %I287.0)
ANTWORT_BIT    = 2        # Input-Register-Bit "Kamera-Antwort da" (<- SPS %Q2.2)
KAMERA_TIMEOUT = 10.0     # s: so lange wird hoechstens auf die Antwort gewartet
VORAB_ANFRAGE  = True     # 14.12.: True = nach Loch VORAB_NACH_LOCH die Kamera schon fuer den naechsten Zyklus
                          #   anfragen (Bit 8 bleibt an). Beim naechsten Start werden die Werte nur abgeholt.
                          #   Das naechste Teil muss dann schon auf der Matte liegen! Liegt keins da oder ist
                          #   die Antwort ungueltig, fragt der Roboter beim Start einfach neu an.
                          #   Im Log pruefen, ob "Vorab-Anfrage ... abgeholt" erscheint (sonst greift die Vorab-Anfrage nie).
VORAB_NACH_LOCH = 2       # Loch, nach dem angefragt wird. Reihenfolge 1-4-2-3 -> Loch 2 = 3. Schraube.

# Erster Test nach dem Einmessen
NUR_ZEIGEN   = False      # True = Greifer nur FAHRHOEHE ueber das erkannte Teil fahren (langsam, nach
                          #   Kamerawinkel gedreht), ZEIGEN_PAUSE stehen bleiben, zurueck, Ende.
                          #   Nichts wird gegriffen. Wenn Mitte und Drehung passen: False.
V_ZEIGEN     = 40         # Grad/s Gelenkfahrt im Zeigemodus (langsam)
ZEIGEN_PAUSE = 2.0        # s ueber dem Teil stehen bleiben

# Umfang des Ablaufs
SCHRAUBEN    = True       # False = Teil greifen, in die Aufnahme legen, Ende (ohne Schrauben,
                          #   ohne "Zyklus fertig"). Vor jedem neuen Start das Teil wieder
                          #   aus der Aufnahme nehmen! True = kompletter Zyklus mit 4 Schrauben.

# ===================== EINSTELLUNGEN GREIFEN =====================
Z_TISCH   = -20.87        # mm TCP-Z (Base), Krallenspitzen am Tisch (gemessen -24.87, 4 mm Puffer)
MATTE_DICKE = 0.0         # mm: so viel hoeher liegt die Oberseite der grauen Matte als der Tisch, auf dem
                          #   Z_TISCH gemessen wurde. 07.12.: duenne Matte direkt auf dem Tisch -> 0.0.
Z_MATTE   = Z_TISCH + MATTE_DICKE   # (wird berechnet) Greifen auf der Matte
BAUTEIL_H = 12.0          # mm Hoehe des Bauteils
Z_ABSTAND = -8.0          # mm Greifhoehe: Krallenspitzen relativ zur Bauteil-Oberseite (nie unter -12).
                          #   2 mm tiefer greifen: -10.0 (dann ABLAGE_DZ ebenfalls 2 mm kleiner).
FAHRHOEHE = 50.0          # mm ueber der Matte (Z_MATTE) zum Rueberfahren und Drehen
H_FREI    = 50.0          # mm: beim Start zuerst so weit senkrecht hoch (aus jeder Stellung, z. B. vom
                          #   letzten Loch), dann direkt zum Teil. 0.0 = nicht freifahren.
                          #   21.12.: der Roboter steht am Ende nur 5 cm ueber Loch 3 (H_NACH_LOCH) ->
                          #   wird der Kopfschwenk am Zyklusbeginn knapp: 100.0
MAX_DREH  = 180.0         # Grad: hoechstens so weit dreht der Greifer; mehr = Teil wird 180 Grad
                          #   verdreht gegriffen, die Ablage gleicht das aus
DREHEN    = True          # True = Greifer nach Kamerawinkel drehen
GREIFEN   = True          # True = Greifer wirklich schalten (False = nur Wege testen)
ZU        = 1             # Wert fuer "Greifer zu"
DX, DY, DW = 0.0, 0.0, 0.0  # Feinkorrektur Greifposition X/Y (mm) und Greifwinkel (Grad)
R_MIN, R_MAX = 0.0, 800.0   # mm erlaubter Abstand Roboterfuss - Teil. Ob ein Teil greifbar ist, prueft ikin (J3_MAX)
J3_MAX = 135.0            # Grad: hoechstens so weit darf Achse 3 beim Greifen einknicken.
                          #   01.12.: Controller lehnte die Fahrt bei ca. 138 Grad ab (r = 348, Fehler 2.1206).
J3_GUT = 125.0            # Grad: bis hierhin wird die kurze Drehung genommen, darueber die Greiflage,
                          #   in der der Arm weniger einknickt (Greifer dreht dann bis 180 Grad)

# Ablage: Position und Drehung kommen aus J_ABLAGE (unter STATIONEN)
HOCH_TRANSPORT = 300.0    # 18.12.: mm ueber der Matte: nach dem Greifen so hoch, dann auf dieser Hoehe zur Ablage
                          #   (Kiste 20 cm + Platte/Zylinder 4 cm). Wenn die Aufnahme im Tisch sitzt: wieder kleiner.
HOCH_ENDE = 100.0         # mm nach dem Ablegen senkrecht hoch, danach Gelenkfahrt in die Drehstellung J_DREH.
ABL_OK_FEST = None        # 21.12.: Die Pruefung "Ablage in beiden Greiflagen erreichbar?" dauert beim Start lange.
                          #   Ergebnis haengt nur von J_ABLAGE ab. Einmal mit None laufen lassen, Log lesen, dann eintragen:
                          #   "Ablage in beiden Greiflagen erreichbar"  -> [True, True]
                          #   "nur in einer Greiflage [True, False]"   -> [True, False] (Werte aus dem Log uebernehmen)
                          #   Nach jedem Neueinlernen von J_ABLAGE wieder None!
R_ZWISCHEN = 550.0       # mm vom Roboterfuss: Zwischenpunkt auf dem Weg zu einer weit entfernten Raute

# Pausen
GREIF_WARTEN  = 0.1       # s nach "Greifer zu" (rutscht das Teil: wieder 0.4)
ABLAGE_WARTEN = 0.1       # s nach "Greifer auf"

# Geschwindigkeiten Greifen
V_J = 100                 # Grad/s Gelenkfahrt (Achse 1/2 des M0609 schaffen hoechstens 150)
A_J = 100                 # Grad/s2
V_L = 200                 # mm/s waagerecht
A_L = 5000                # mm/s2
V_RUNTER = 200            # mm/s senkrecht runter
V_HOCH = 400              # mm/s senkrecht hoch
A_Z = 800                 # mm/s2 senkrecht
V_DREH = 150              # Grad/s Drehen waehrend der Fahrt
A_DREH = 400              # Grad/s2

VOR_HOCH = posj(-29.51, 17.72, 103.38, -2.95, 62.07, -94.97)   # Bezugsstellung Greifer: Flansch nach unten.
                                                                #   Wird NICHT mehr angefahren - daraus werden
                                                                #   nur Greiflage und Armhaltung berechnet.

# ===================== EINSTELLUNGEN SCHRAUBEN =====================
# Alle Hoehen h beziehen sich auf die Bitspitze ueber dem Loch.
H_BIT      = 3.0          # mm Bitspitze ueber dem Loch in den eingelernten Stellungen J_LOCH
                          #   Im Trockenlauf mit 3-mm-Lehre pruefen: ist der Abstand groesser,
                          #   H_BIT um die Differenz erhoehen (gilt fuer alle 4 Loecher).
L_SCHRAUBE = 5.0          # mm, so weit schaut die Schraube unten aus der Bitspitze heraus
ZUSTELL    = 5.0          # mm tiefer als "Schraube sitzt auf", bevor der Kolver startet
                          #   = Andruck ueber die Feder im Schrauber (kleiner als der Federweg!)
SCHRAUBWEG = 10.0         # mm hoechstens nach unten bei laufendem Kolver (wird durch T_KOLVER begrenzt)
V_SCHRAUB  = 1.5          # mm/s beim Schrauben - muss zum Kolver passen, NICHT erhoehen
VAK_NACH   = 2.0          # s Vakuum bleibt nach "Kolver an" noch an (= 3 mm Weg bei 1.5 mm/s)
ANFAHR     = 10           # mm Langsamstrecke vor dem Kolver-Start
T_KOLVER   = 5.0          # s "Max time" am Kolver: so lange faehrt der Roboter hoechstens runter

# Kraftstopp: erkennt "Schraube fest", weil der Roboter dann die Feder zusammendrueckt
F_STOP     = 5.0          # N Kraftanstieg = Schraube fest -> sofort stoppen
F_SPERRE   = 0.5          # s nach Kolver-Start wird die Kraft noch nicht ausgewertet (Anlaufruck)
F_ANZAHL   = 3            # so oft hintereinander (alle 0.02 s) ueber F_STOP = wirklich fest
F_KRAFTKONTAKT = 2.0      # N Unterschied "in der Luft" / "aufgesetzt", ab dem die Andrueckrichtung gilt
OK_BIT     = -1           # Eingangs-Bit "Screw OK" von der SPS (-1 = noch nicht angeschlossen)

# Pausen
T_ANSAUG   = 0.5          # s Schraube am Vereinzeler ansaugen
NACHLAUF   = 1.0          # s Kolver laeuft unten weiter (Roboter steht), bis er selbst abschaltet

# Abbruch an die SPS (15.12.: Signalleuchte MBC250, FC_LED)
FEHLER_BIT = 7            # Output-Register-Bit "Ablauf abgebrochen" (-> SPS %I286.7 Cobot_In_Fehler)

# Stationsaufnahme (18.12.): Dauersignale an die SPS, die SPS schaltet die Ventile direkt (FB14)
SPANNEN_BIT = 9           # Output-Register-Bit "grosser Zylinder spannen" (-> SPS %I287.1, -> %Q219.2)
AUSWURF_BIT = 10          # Output-Register-Bit "kleiner Zylinder einfahren" (-> SPS %I287.2, -> %Q219.3 negiert)
T_AUSWURF = 1.0           # s nach dem Loesen des grossen Zylinders, dann kleiner Zylinder ein (Teil faellt)
T_FALLEN = 3.0            # s so lange bleibt der kleine Zylinder eingefahren, dann wieder aus.
                          #   0.0 = erst beim naechsten Programmstart wieder aus (spart Zykluszeit).

# Zyklus fertig an die SPS (Taktzeitmessung)
ZYKLUS_BIT = 6            # Output-Register-Bit "Zyklus fertig"
T_ZYKLUS   = 0.1          # s Impulslaenge (zum Testen 1.0, spaeter 0.1)

# Reihenfolge
REIHENFOLGE   = [1, 4, 2, 3]  # Loecher ueber Kreuz
H_NACH_LOCH   = {3: 50.0}     # 21.12.: nach diesen Loechern nur so weit hoch (mm Bitspitze ueber dem Loch)
                              #   statt auf Fahrhoehe. NUR fuer das LETZTE Loch der REIHENFOLGE erlaubt
                              #   (sonst ginge es schraeg und tief zum Vereinzeler) - wird vor dem Start geprueft.
                              #   {} = nach jedem Loch auf Fahrhoehe.

# Geschwindigkeiten Schrauben
V_WEG  = 50               # Grad/s freie Fahrten zum Vereinzeler
A_WEG  = 100              # Grad/s2
V_REIN = 3                # Grad/s Bit in die Schraube
V_RAUS = 6                # Grad/s mit Schraube aus dem Vereinzeler
V_AB   = 150              # mm/s ueber der Aufnahme
A_AB   = 400              # mm/s2
V_AUF  = 15               # mm/s Langsamstrecke bis zum Aufsetzen


# ===================== HILFSFUNKTIONEN =====================
J_GRENZE = 360.0          # Grad: anwenderdefinierte Gelenkgrenze (Zone global-normal, alle Achsen +-360)

def norm180(w):
    """Winkel auf -180 ... +180 Grad bringen (kuerzeste Drehung)."""
    while w > 180.0:
        w = w - 360.0
    while w < -180.0:
        w = w + 360.0
    return w

def alles_aus():
    """Kolver und Vakuum ausschalten."""
    set_output_register_bit(3, 0)    # Kolver aus
    set_output_register_bit(2, 0)    # Vakuum aus

def abbruch(text):
    """Ablauf abbrechen: Kolver und Vakuum aus, Fehler-Bit an die SPS (Leuchte rot blinkend),
    Meldung am Teach Pendant, Programmende. Das Bit wird beim naechsten Start wieder 0."""
    alles_aus()
    set_output_register_bit(FEHLER_BIT, 1)
    tp_log("ABBRUCH: " + text)
    tp_popup(text, DR_PM_ALARM)
    exit()

def auf_matte(xk, yk):
    """True, wenn der Kamerapunkt (Tisch-mm) auf der grauen Matte liegt (mindestens MATTE_RAND vom Rand)."""
    if xk < MATTE_RAND or xk > MATTE_B - MATTE_RAND:
        return False
    if yk < MATTE_RAND or yk > MATTE_H - MATTE_RAND:
        return False
    return True

def bit_hoehe(n, h):
    """Zielposition: Bitspitze h mm ueber Loch n = eingelernte Stellung, senkrecht um (h - H_BIT) + KORR versetzt."""
    p = LOCH_P[n]
    return posx(p[0] + KORR[n][0], p[1] + KORR[n][1], p[2] + (h - H_BIT) + KORR[n][2], p[3], p[4], p[5])

def ueber_loch(n):
    """Fahrhoehe Z_FAHR genau ueber Loch n (Drehung wie eingelernt, inkl. KORR in X/Y)."""
    p = LOCH_P[n]
    return posx(p[0] + KORR[n][0], p[1] + KORR[n][1], Z_FAHR, p[3], p[4], p[5])

def senkrecht(p, dz):
    """Position p um dz mm senkrecht verschoben, gleiche Drehung (Vereinzeler und Fahrhoehen)."""
    return posx(p[0], p[1], p[2] + dz, p[3], p[4], p[5])

def gelenke(ziel, sol, j_nah):
    """Gelenkwerte, mit denen der aktive TCP auf ziel steht, in der Armhaltung sol (0..7).
    Jede Achse so nah wie moeglich an j_nah (kein unnoetiges Drehen um 360 Grad),
    aber immer innerhalb +-J_GRENZE (17.12.: sonst lehnt der Controller ab, Fehler 2.1207).
    Rueckgabe None = nicht erreichbar."""
    try:
        q = ikin(ziel, sol, DR_BASE)          # ikin = Rueckwaertskinematik: Position -> Gelenkwinkel
    except Exception:
        return None                           # gar nicht erreichbar
    w = []
    for i in range(6):
        a = j_nah[i] + norm180(q[i] - j_nah[i])
        if a > J_GRENZE:                      # ueber der Grenze: eine Umdrehung zurueck
            a = a - 360.0
        elif a < -J_GRENZE:
            a = a + 360.0
        w.append(a)
    q = posj(w[0], w[1], w[2], w[3], w[4], w[5])
    k = fkin(q, ref=DR_BASE)                  # Gegenprobe: steht der TCP damit wirklich auf ziel?
    if abs(k[0] - ziel[0]) + abs(k[1] - ziel[1]) + abs(k[2] - ziel[2]) > 0.5:
        return None
    return q

def kraft_z():
    """Kraft in Base-Z: Mittelwert aus 5 Messungen im Abstand von 0.02 s (dauert 0.1 s)."""
    summe = 0.0
    for k in range(5):
        summe = summe + get_tool_force(DR_BASE)[2]   # [2] = Kraft in Z
        wait(0.02)
    return summe / 5.0

def runter_bis_fertig(n, ziel, f0, richtung, sperre):
    """Faehrt mit V_SCHRAUB nach ziel und stoppt sofort, wenn die Schraube fest ist.
    n        = Lochnummer (nur fuers Log)
    ziel     = Zielposition unten (aus bit_hoehe)
    f0       = Kraft beim Aufsetzen (Bezugswert)
    richtung = +1 / -1: Vorzeichen, mit dem "staerker druecken" im Sensor erscheint,
               0 = unbekannt (dann zaehlt der Betrag)
    sperre   = so viele Sekunden nach dem Start wird die Kraft noch nicht ausgewertet
    Rueckgabe: True = vorzeitig gestoppt (fest), False = Wegende erreicht."""
    amovel(ziel, vel=V_SCHRAUB, acc=10, ref=DR_BASE)   # asynchron: Programm laeuft waehrend der Fahrt weiter
    t = 0.0
    while check_motion() == 0 and t < 0.2:   # kurz warten, bis die Fahrt wirklich laeuft
        wait(0.01)
        t = t + 0.01
    ueber = 0
    df_max = 0.0
    while check_motion() != 0:       # 0 = Roboter steht (Ziel erreicht)
        fz = get_tool_force(DR_BASE)[2]
        if richtung == 0:
            df = abs(fz - f0)
        else:
            df = (fz - f0) * richtung        # positiv = Roboter drueckt staerker
        if df > df_max:
            df_max = df
        if t >= sperre and df > F_STOP:
            ueber = ueber + 1
        else:
            ueber = 0
        fertig = ueber >= F_ANZAHL
        if OK_BIT >= 0 and get_input_register_bit(OK_BIT) == 1:
            fertig = True                    # "Screw OK" vom Kolver (sobald angeschlossen)
        if fertig:
            stop(DR_SSTOP)                   # sanft anhalten
            wait(0.05)
            tp_log("Loch " + str(n) + ": fest nach ca. " + str(round(t, 2)) + " s, dF=" + str(round(df, 1)) + " N")
            return True
        wait(0.02)
        t = t + 0.02
    tp_log("Loch " + str(n) + ": Wegende erreicht, dF max=" + str(round(df_max, 1)) + " N")
    return False

def frei_hoehe(dz_max):
    """Wie weit kann der aktive TCP von hier senkrecht hoch (dz_max / 30 / 10 / 0 mm)? Keine Bewegung."""
    if dz_max <= 0.0:
        return 0.0
    p_s, sol_s0 = get_current_posx(ref=DR_BASE)
    j_s = get_current_posj()
    for dz in (dz_max, 30.0, 10.0):
        if dz <= dz_max and gelenke(posx(p_s[0], p_s[1], p_s[2] + dz, p_s[3], p_s[4], p_s[5]), sol_s0, j_s) is not None:
            if dz < dz_max:
                tp_log("Freifahren: " + str(dz_max) + " mm nach oben nicht erreichbar (Z " + str(round(p_s[2], 1))
                       + ") - nur " + str(dz) + " mm")
            return dz
    tp_log("Freifahren: nach oben nicht erreichbar (Z " + str(round(p_s[2], 1)) + ") - kein Freifahren, steht schon hoch")
    return 0.0

def kamera_lesen(anfragen):
    """Kamerawerte holen (Handshake mit der SPS).
    anfragen = True:  neue Anfrage (Bit 8 erst sicher aus, warten bis Input 2 = 0, dann Bit 8 = 1)
    anfragen = False: Vorab-Anfrage aus dem letzten Zyklus laeuft schon, nur auf die Antwort warten
    Danach Bit 8 = 0. Rueckgabe: [antwort, x_kam, y_kam, winkel, gewartet]"""
    if anfragen:
        set_output_register_bit(KAMERA_BIT, 0)
        gewartet = 0.0
        while get_input_register_bit(ANTWORT_BIT) == 1 and gewartet < 5.0:   # Antwort der letzten Anfrage erst weg
            wait(0.1)
            gewartet = gewartet + 0.1
        if get_input_register_bit(ANTWORT_BIT) == 1:
            abbruch("Kamera-Antwort-Bit (Input 2) haengt auf 1: an der SPS Kam_Prog auf 0 setzen bzw. "
                     + "FB_Kamera_Anfrage quittieren, dann neu starten - Ablauf abgebrochen")
        set_output_register_bit(KAMERA_BIT, 1)   # Kamera anfragen
    gewartet = 0.0
    while get_input_register_bit(ANTWORT_BIT) == 0 and gewartet < KAMERA_TIMEOUT:
        wait(0.1)
        gewartet = gewartet + 0.1
    antwort = get_input_register_bit(ANTWORT_BIT)
    xk = get_input_register_float(0)
    yk = get_input_register_float(1)
    wk = get_input_register_int(1)              # Drehlage des Teils von der Kamera (0..360 Grad)
    set_output_register_bit(KAMERA_BIT, 0)       # Anfrage beenden
    return [antwort, xk, yk, wk, gewartet]


# =====================================================================================
# TEIL 1: GREIFEN
# =====================================================================================
alles_aus()
set_output_register_bit(ZYKLUS_BIT, 0)       # Zyklus-fertig-Bit sicher aus
set_output_register_bit(FEHLER_BIT, 0)       # Fehler-Bit vom letzten Abbruch zuruecksetzen (Leuchte aus)
set_output_register_bit(SPANNEN_BIT, 0)      # grosser Zylinder offen (Aufnahme muss leer sein!)
set_output_register_bit(AUSWURF_BIT, 0)      # kleiner Zylinder aus = haelt das naechste Teil
# Bit 8 (Kamera anfragen) wird hier NICHT zurueckgesetzt: es kann eine Vorab-Anfrage aus dem
#   letzten Zyklus sein (VORAB_ANFRAGE). Zurueckgesetzt wird in kamera_lesen().

# ----- Stationen aus den eingelernten Punkten (hier wird nur gerechnet, keine Bewegung) -----
# Ablage: Krallen in der Raute (TCP Greifer)
set_tcp("Greifer")
g = fkin(J_ABLAGE, ref=DR_BASE)
ABL_X = g[0]
ABL_Y = g[1]
Z_ABL_LOS = g[2] + ABLAGE_DZ                                        # Loslasshoehe (+ ABLAGE_DZ)
Z_ABL_OBEN = Z_ABL_LOS + FAHRHOEHE - BAUTEIL_H - ABLAGE_ABSTAND     # Schwebehoehe
Z_TRANS = Z_MATTE + HOCH_TRANSPORT                                  # 18.12.: Transporthoehe nach dem Greifen
if Z_ABL_OBEN < Z_TRANS:
    Z_ABL_OBEN = Z_TRANS                                            # auf Transporthoehe ueber die Ablage, dann runter
if ABLAGE_GIER_AUTO:
    ABLAGE_GIER = norm180(g[3] - g[5] + 180.0)                      # Gierwinkel wie eingelernt (A - C + 180)
    if abs(abs(g[4]) - 180.0) > 15.0:
        tp_log("Hinweis: J_ABLAGE ist " + str(round(abs(abs(g[4]) - 180.0), 1))
               + " Grad schraeg eingelernt - Gierwinkel nur ungefaehr, besser senkrechter einlernen")
ABLAGE_GIER = norm180(ABLAGE_GIER + ABLAGE_DREH_KORR)               # Korrektur VOR der Erreichbarkeitspruefung
set_tcp("Tool_v1")                                                 # Loecher und Vereinzeler (nur senkrecht versetzt)
if not NUR_ZEIGEN:
    tp_log("Ablage X " + str(round(ABL_X, 1)) + " Y " + str(round(ABL_Y, 1)) + " Z " + str(round(Z_ABL_LOS, 1))
           + " Gier " + str(round(ABLAGE_GIER, 1)) + " Grad (inkl. Korrektur " + str(ABLAGE_DREH_KORR) + ")")

# Loecher: eingelernte Stellungen als Positionen (gleicher TCP wie beim Fahren, siehe HINWEIS TCP)
LOCH_P = {}
for n in (1, 2, 3, 4):
    LOCH_P[n] = fkin(J_LOCH[n], ref=DR_BASE)
if not NUR_ZEIGEN and SCHRAUBEN:
    tp_log("Loecher: Korrektur Z (mm) 1: " + str(KORR[1][2]) + " / 2: " + str(KORR[2][2])
           + " / 3: " + str(KORR[3][2]) + " / 4: " + str(KORR[4][2]))

# Vereinzeler: eingelernter Punkt, H_2CM / H_3CM / H_FAHR senkrecht darueber (gleiche Drehung und Armhaltung).
sol_v = get_solution_space(J_SCHRAUBE)
s_p = fkin(J_SCHRAUBE, ref=DR_BASE)
Q_SCHRAUBE = J_SCHRAUBE
P_V_2CM = senkrecht(s_p, H_2CM)               # von hier langsam ins Bit
P_V_3CM = senkrecht(s_p, H_3CM)               # langsam mit der Schraube bis hier
P_V_FAHR = senkrecht(s_p, H_FAHR)             # Fahrhoehe ueber dem Vereinzeler
Z_FAHR = P_V_FAHR[2]                          # Fahrhoehe (Base-Z) fuer alle Fahrten
Q_2CM = gelenke(P_V_2CM, sol_v, J_SCHRAUBE)
Q_3CM = gelenke(P_V_3CM, sol_v, J_SCHRAUBE)
Q_FAHR = gelenke(P_V_FAHR, sol_v, J_SCHRAUBE)   # Fahrhoehe ueber dem Vereinzeler (Gelenkwerte)

if not NUR_ZEIGEN and SCHRAUBEN:
    # ----- 21.12.: Diagnose Fahrhoehe: wie hoch MUSS sie sein, wie hoch KANN sie sein? -----
    z_loch_max = LOCH_P[1][2]
    for n in REIHENFOLGE:
        tp_log("Loch " + str(n) + ": Z " + str(round(LOCH_P[n][2], 1)) + " (Vereinzeler Z " + str(round(s_p[2], 1))
               + "), Armhaltung " + str(get_solution_space(J_LOCH[n])) + " (Vereinzeler " + str(sol_v) + ")")
        if LOCH_P[n][2] > z_loch_max:
            z_loch_max = LOCH_P[n][2]
    h_noetig = z_loch_max + H_FAHR_MIN - s_p[2]
    # 21.12. V8.1: die Suche nach der hoechsten erreichbaren Fahrhoehe kostet viele ikin-Aufrufe (langsamer Start).
    #   Sie laeuft nur noch, wenn H_FAHR am Vereinzeler NICHT erreichbar ist (oder FAHR_DIAGNOSE = True).
    h_kann = -1
    if Q_FAHR is None or FAHR_DIAGNOSE:
        h_kann = 0
        for h in range(300, 100, -20):
            if gelenke(senkrecht(s_p, h), sol_v, J_SCHRAUBE) is not None:
                h_kann = h
                break
    tp_log("Fahrhoehe: noetig mind. " + str(round(h_noetig, 1)) + " mm, H_FAHR = " + str(H_FAHR)
           + (" (erreichbar)" if h_kann < 0 else ", am Vereinzeler erreichbar max. ca. " + str(h_kann) + " mm"))

    # ----- Drehstellung und Vereinzeler in derselben Armhaltung? (zwischen ihnen wird gerade gefahren) -----
    if J_DREH is not None and get_solution_space(J_DREH) != sol_v:
        abbruch("Drehstellung J_DREH (Armhaltung " + str(get_solution_space(J_DREH)) + ") und Vereinzeler ("
                 + str(sol_v) + ") verschieden. J_DREH vom Vereinzeler aus linear anfahren und neu einlernen. Keine Bewegung.")

    # ----- 21.12.: Loecher werden per movel als Position angefahren -> der Roboter kommt in der Armhaltung
    #       des Vereinzelers an. Entscheidend ist nur, ob jedes Loch in DIESER Haltung erreichbar ist. -----
    for n in REIHENFOLGE:
        if get_solution_space(J_LOCH[n]) != sol_v:
            tp_log("Hinweis: Loch " + str(n) + " in anderer Armhaltung eingelernt - wird in der Armhaltung "
                   + "des Vereinzelers angefahren (erster Lauf langsam beobachten)")
        if (gelenke(ueber_loch(n), sol_v, J_SCHRAUBE) is None
                or gelenke(bit_hoehe(n, -SCHRAUBWEG), sol_v, J_SCHRAUBE) is None):
            abbruch("Loch " + str(n) + " in der Armhaltung des Vereinzelers nicht erreichbar (Loch: "
                     + str(get_solution_space(J_LOCH[n])) + ", Vereinzeler: " + str(sol_v) + "). "
                     + "Loch vom Vereinzeler aus linear anfahren und neu einlernen. Keine Bewegung.")

    # ----- 21.12.: H_NACH_LOCH nur fuer das letzte Loch -----
    for n in H_NACH_LOCH:
        if n != REIHENFOLGE[len(REIHENFOLGE) - 1]:
            abbruch("H_NACH_LOCH: Loch " + str(n) + " ist nicht das letzte Loch der REIHENFOLGE. "
                     + "Nur fuer das letzte Loch erlaubt. Keine Bewegung.")
        if gelenke(bit_hoehe(n, H_NACH_LOCH[n]), sol_v, J_SCHRAUBE) is None:
            abbruch("H_NACH_LOCH: " + str(H_NACH_LOCH[n]) + " mm ueber Loch " + str(n) + " nicht erreichbar. Keine Bewegung.")

    if Q_2CM is None or Q_3CM is None:
        abbruch("Vereinzeler: Punkt ueber der Schraube nicht erreichbar. Keine Bewegung.")
    if J_DREH is not None and len(ZWISCHEN) == 0:
        d_p = fkin(J_DREH, ref=DR_BASE)               # Drehstellung als Position (Tool_v1)
        P_DREH_HOCH = posx(d_p[0], d_p[1], Z_FAHR, d_p[3], d_p[4], d_p[5])   # senkrecht darueber auf Fahrhoehe
        if Z_FAHR < d_p[2]:
            P_DREH_HOCH = d_p                           # Drehstellung liegt schon hoeher: nicht hochfahren
        if gelenke(P_DREH_HOCH, sol_v, J_DREH) is None:
            abbruch("Drehstellung: senkrecht darueber auf Fahrhoehe nicht erreichbar. H_FAHR kleiner. Keine Bewegung.")
    if Q_FAHR is None:
        abbruch("Vereinzeler: Fahrhoehe H_FAHR (" + str(H_FAHR) + " mm) darueber nicht erreichbar (max. ca. "
                 + str(h_kann) + "). H_FAHR kleiner. Keine Bewegung.")
    for n in REIHENFOLGE:
        if Z_FAHR - LOCH_P[n][2] < H_FAHR_MIN:
            abbruch("Fahrhoehe nur " + str(round(Z_FAHR - LOCH_P[n][2], 1)) + " mm ueber Loch " + str(n)
                     + " (mindestens " + str(H_FAHR_MIN) + "). H_FAHR mind. " + str(round(h_noetig)) + ". Keine Bewegung.")
    tp_log("Vereinzeler X " + str(round(s_p[0], 1)) + " Y " + str(round(s_p[1], 1)) + " Z " + str(round(s_p[2], 1))
           + " / Fahrhoehe " + str(H_FAHR) + " mm ueber der Schraube, ca. "
           + str(round(Z_FAHR - z_loch_max, 1)) + " mm ueber dem hoechsten Loch")

ABL_OK = [True, True]     # Ablage erreichbar? [Teil normal gegriffen, Teil 180 Grad verdreht gegriffen]
if not NUR_ZEIGEN and ABL_OK_FEST is not None:
    ABL_OK = [ABL_OK_FEST[0], ABL_OK_FEST[1]]     # 21.12. V8.2: feste Werte statt Pruefung (spart Zeit beim Start)
    tp_log("Ablage-Pruefung uebersprungen (ABL_OK_FEST = " + str(ABL_OK) + ")")
elif not NUR_ZEIGEN:
    # Greifer an der Ablage: beide Greiflagen pruefen, Schwebe- und Loslasshoehe,
    # Armhaltung wie in VOR_HOCH (movel aendert sie nicht). Geht nur eine Lage,
    # greift das Programm jedes Teil so, dass es in dieser Lage abgelegt werden kann.
    set_tcp("Greifer")
    vh = fkin(VOR_HOCH, ref=DR_BASE)
    sol_g = get_solution_space(VOR_HOCH)
    for k in range(2):
        psi = ABLAGE_GIER + 180.0 * k
        for z in (Z_ABL_OBEN, Z_ABL_LOS, Z_ABL_LOS + HOCH_ENDE):   # auch die Hoehe nach dem Ablegen
            ziel = posx(ABL_X, ABL_Y, z, vh[3], 180.0, norm180(vh[3] - psi + 180.0))
            if gelenke(ziel, sol_g, VOR_HOCH) is None:
                ABL_OK[k] = False
                break                                  # 21.12.: diese Lage geht nicht - restliche Hoehen nicht mehr pruefen
    if not ABL_OK[0] and not ABL_OK[1]:
        abbruch("Greifer erreicht die Ablage in keiner Greiflage. Raute naeher an den Roboterfuss stellen. Keine Bewegung.")
    if ABL_OK[0] and ABL_OK[1]:
        tp_log("Ablage in beiden Greiflagen erreichbar")
    else:
        tp_log("Ablage nur in einer Greiflage erreichbar " + str(ABL_OK) + " - Teile werden passend gegriffen (Greifer dreht bis 180 Grad)")
    set_tcp("Tool_v1")

# ----- 15.12.: Startstellung: erst senkrecht frei, dann J_START (vor der Kamera, Arm aus dem Bild) -----
if START_FAHREN:
    set_tcp("Greifer")
    dz_start = frei_hoehe(H_FREI)
    if dz_start > 0.0:
        tp_log("Freifahren: " + str(dz_start) + " mm senkrecht hoch")
        movel(posx(0, 0, dz_start, 0, 0, 0), vel=V_HOCH, acc=A_Z, ref=DR_BASE, mod=DR_MV_MOD_REL)
    movej(J_START, vel=V_START, acc=A_J)
    set_tcp("Tool_v1")
    tp_log("Startstellung J_START erreicht")

# ----- Kamera anfragen -----
# Ablauf: Bit 8 = 1 -> SPS schreibt Kam_Prog = 2 -> Jetson nimmt JETZT Bilder auf, prueft das
# erste greifbare Teil ueber 2 Bilder, schreibt X/Y/Winkel -> SPS setzt Bit Input 2 = 1.
# Dann Werte lesen und Bit 8 = 0 (SPS setzt Kam_Prog = 0 und Bit Input 2 = 0).
# X = 0 und Y = 0 bedeutet: Kamera hat kein greifbares Teil gefunden.
# 14.12.: Steht Bit 8 noch auf 1, lief im letzten Zyklus schon eine Vorab-Anfrage -> nur Werte abholen.
tp_log("Pruefungen fertig - Kamera wird angefragt")   # 21.12.: Zeitstempel im Log zeigt, wie lange die Pruefungen dauern
vorab = False
if VORAB_ANFRAGE:
    try:
        vorab = get_output_register_bit(KAMERA_BIT) == 1
    except Exception:
        vorab = False                            # Bit nicht lesbar: normal anfragen
if vorab:
    tp_log("Vorab-Anfrage aus dem letzten Zyklus laeuft - Kamerawerte werden abgeholt")
k = kamera_lesen(not vorab)
if vorab and (k[0] == 0 or (k[1] == 0.0 and k[2] == 0.0) or not auf_matte(k[1], k[2])):
    tp_log("Vorab-Antwort ungueltig (kein Teil oder keine Antwort) - Kamera wird neu angefragt")
    k = kamera_lesen(True)
antwort = k[0]
x_kam = k[1]
y_kam = k[2]
winkel = k[3]
gewartet = k[4]
if antwort == 0:
    abbruch("Kamera antwortet nicht (" + str(round(gewartet, 1)) + " s) - Jetson mit start_auf_anfrage.sh gestartet? Ablauf abgebrochen")
kam_text = "Kamera x=" + str(round(x_kam, 1)) + " y=" + str(round(y_kam, 1)) + " Winkel=" + str(winkel)
tp_log(kam_text + " (Antwort nach " + str(round(gewartet, 1)) + " s)")

# Kein Teil, oder Teil nicht auf der Matte (z. B. das fertige Teil in der Aufnahme): abbrechen
if (x_kam == 0.0 and y_kam == 0.0) or not auf_matte(x_kam, y_kam):
    abbruch("Kein gueltiges Teil auf der Matte (" + kam_text + ") - Ablauf abgebrochen")

# Sperre, bis die Umrechnung zur neuen Tischkalibrierung passt
if not UMRECHNUNG_NEU:
    abbruch(kam_text + " - Umrechnung noch nicht neu eingemessen (UMRECHNUNG_NEU = False), keine Bewegung")

# ----- Kamera (Tisch-mm) -> Roboter (Base-mm), Werte unter EINSTELLUNGEN KAMERA -----
x = KX_X * x_kam + KX_Y * y_kam + KX_0 + DX
y = KY_X * x_kam + KY_Y * y_kam + KY_0 + DY
r = (x * x + y * y) ** 0.5                    # Abstand Roboterfuss - Teil
tp_log("-> Roboter x=" + str(round(x, 1)) + " y=" + str(round(y, 1)) + " r=" + str(round(r, 1)))

if r < R_MIN or r > R_MAX:
    abbruch("Teil ausserhalb der Reichweite (r=" + str(round(r, 1)) + ") - Ablauf abgebrochen")

# ----- Greiflage als Bezug: VOR_HOCH wird NICHT angefahren, nur damit gerechnet -----
set_tcp("Greifer")
jetzt = fkin(VOR_HOCH, ref=DR_BASE)           # Greifer in VOR_HOCH [X, Y, Z, A, B, C] - ohne hinzufahren
A0 = jetzt[3]
C0 = jetzt[5]
psi_start = A0 - C0 + 180.0                   # Gierwinkel des Greifers (Drehung um die Senkrechte)

# ----- Drehung zum Greifen aus dem Kamerawinkel -----
# Jedes Teil kann in zwei Greiflagen gegriffen werden (Greifer um 180 Grad verdreht).
# Beide Lagen werden VOR der Fahrt mit ikin geprueft und die passende genommen:
#   - die kurze Drehung (hoechstens MAX_DREH), wenn Achse 3 dort hoechstens J3_GUT braucht
#   - sonst die Lage, in der Achse 3 weniger einknickt
#   - nie eine Lage, in der der Greifer nicht an die Ablage kommt (ABL_OK)
drehung = 0.0
umgedreht = 0.0                               # 0, 180 oder -180: Teil verdreht gegriffen
Q_UEBER = None                                # Gelenkwerte ueber dem Teil (aus der Pruefung)
Q_UEBER_HOCH = None                           # Gelenkwerte auf Transporthoehe ueber dem Teil
if DREHEN:
    drehung_voll = norm180(psi_start - (WINKEL_K - winkel) + DW)
    d_kurz = drehung_voll
    while d_kurz > MAX_DREH:
        d_kurz = d_kurz - 180.0
    while d_kurz < -MAX_DREH:
        d_kurz = d_kurz + 180.0
    if d_kurz > 0:
        d_lang = d_kurz - 180.0               # andere Greiflage
    else:
        d_lang = d_kurz + 180.0
    sol_s = get_solution_space(VOR_HOCH)      # Armhaltung wie in VOR_HOCH
    wahl = None
    wahl_j3 = 999.0
    for d in (d_kurz, d_lang):
        lage = 0
        if abs(norm180(drehung_voll - d)) > 90.0:
            lage = 1
        if not ABL_OK[lage]:
            continue                          # so gegriffen kaeme der Greifer nicht an die Ablage
        j3 = 0.0
        q_ueber = None
        q_hoch = None
        for z in (Z_MATTE + FAHRHOEHE, Z_MATTE + BAUTEIL_H + Z_ABSTAND, Z_TRANS):
            q = gelenke(posx(x, y, z, A0, 180.0, norm180(C0 + d)), sol_s, VOR_HOCH)
            if q is None:
                j3 = 999.0                    # nicht erreichbar
            else:
                if q_ueber is None:
                    q_ueber = q
                if z == Z_TRANS:
                    q_hoch = q
                if abs(q[2]) > j3:
                    j3 = abs(q[2])
        if j3 > J3_MAX:
            continue
        if wahl is None or (wahl_j3 > J3_GUT and j3 < wahl_j3):
            wahl = d
            wahl_j3 = j3
            Q_UEBER = q_ueber
            Q_UEBER_HOCH = q_hoch
    if wahl is None:
        abbruch("Teil in dieser Drehlage nicht greifbar (r=" + str(round(r)) + " mm, zu nah am Roboterfuss oder zu weit weg). "
                 + "Teil weiter in die Mattenmitte legen oder um 90 Grad drehen. Keine Bewegung.")
    drehung = wahl
    umgedreht = drehung_voll - drehung        # merken, die Ablage gleicht es aus
    if drehung != d_kurz:
        tp_log("Andere Greiflage gewaehlt, Drehung " + str(round(drehung)) + " Grad, Achse 3 max. "
               + str(round(wahl_j3)) + " Grad")

if not DREHEN and not ABL_OK[0]:
    abbruch("DREHEN = False, aber die Ablage ist nur mit 180 Grad verdreht gegriffenem Teil erreichbar. "
             + "DREHEN = True setzen. Keine Bewegung.")
if Q_UEBER is None:
    Q_UEBER = gelenke(posx(x, y, Z_MATTE + FAHRHOEHE, A0, 180.0, norm180(C0 + drehung)),
                      get_solution_space(VOR_HOCH), VOR_HOCH)
    if Q_UEBER is None:
        abbruch("Stellung ueber dem Teil nicht erreichbar (r=" + str(round(r)) + " mm). Keine Bewegung.")

# ----- Freifahren: aus jeder Stellung zuerst H_FREI senkrecht hoch, dann direkt zum Teil -----
set_tcp("Greifer")
dz_frei = 0.0
if not START_FAHREN:
    dz_frei = frei_hoehe(H_FREI)
    if dz_frei > 0.0:
        tp_log("Freifahren: " + str(dz_frei) + " mm senkrecht hoch")

if GREIFEN:
    set_output_register_bit(4, 1 - ZU)        # Greifer auf
if dz_frei > 0.0:
    movel(posx(0, 0, dz_frei, 0, 0, 0), vel=V_HOCH, acc=A_Z, ref=DR_BASE, mod=DR_MV_MOD_REL)

# ----- Nur zeigen (erster Test nach dem Einmessen) -----
if NUR_ZEIGEN:
    j_frei = get_current_posj()
    movej(Q_UEBER, vel=V_ZEIGEN, acc=A_J)
    tp_log("NUR_ZEIGEN: Greifer steht " + str(FAHRHOEHE) + " mm ueber dem Teil - Mitte und Drehung pruefen")
    wait(ZEIGEN_PAUSE)
    movej(j_frei, vel=V_ZEIGEN, acc=A_J)
    if dz_frei > 0.0:
        movel(posx(0, 0, -dz_frei, 0, 0, 0), vel=100, acc=A_Z, ref=DR_BASE, mod=DR_MV_MOD_REL)
    set_tcp("Tool_v1")
    tp_log("NUR_ZEIGEN fertig - fuer den echten Ablauf NUR_ZEIGEN = False setzen")
    exit()

# ----- Ueber das Teil (von oben), runter, greifen, hoch -----
# 18.12.: zuerst auf Transporthoehe ueber das Teil, dann senkrecht auf FAHRHOEHE runter.
if Q_UEBER_HOCH is not None:
    movej(Q_UEBER_HOCH, vel=V_J, acc=A_J)
    p_u = fkin(Q_UEBER, ref=DR_BASE)
    movel(p_u, vel=V_RUNTER, acc=A_Z, ref=DR_BASE)
else:
    movej(Q_UEBER, vel=V_J, acc=A_J)
oben, sol = get_current_posx()                # Position ueber dem Teil merken
movel(posx(oben[0], oben[1], Z_MATTE + BAUTEIL_H + Z_ABSTAND, oben[3], oben[4], oben[5]),
      vel=V_RUNTER, acc=A_Z)
if GREIFEN:
    set_output_register_bit(4, ZU)            # Greifer zu
    wait(GREIF_WARTEN)
else:
    wait(2.0)
movel(oben, vel=V_HOCH, acc=A_Z)              # wieder hoch

# ----- Zur Ablage (dabei drehen), runter, loslassen, hoch -----
psi_ablage = ABLAGE_GIER + umgedreht          # Ziel-Gierwinkel an der Ablage
abl_drehung = norm180((oben[3] - oben[5] + 180.0) - psi_ablage)
movel(posx(oben[0], oben[1], Z_TRANS, oben[3], oben[4], oben[5]), vel=V_HOCH, acc=A_Z)   # auf Transporthoehe
ziel_abl = posx(ABL_X, ABL_Y, Z_ABL_OBEN, oben[3], oben[4], norm180(oben[5] + abl_drehung))
q_abl = gelenke(ziel_abl, get_solution_space(VOR_HOCH), get_current_posj())
if q_abl is not None and abs(q_abl[2]) <= J3_MAX:
    movej(q_abl, vel=V_J, acc=A_J)
else:
    r_abl = (ABL_X ** 2 + ABL_Y ** 2) ** 0.5
    if r_abl > R_ZWISCHEN + 50.0:
        f = R_ZWISCHEN / r_abl
        movel(posx(ABL_X * f, ABL_Y * f, Z_ABL_OBEN, oben[3], oben[4], norm180(oben[5] + abl_drehung)),
              vel=[V_L, V_DREH], acc=[A_L, A_DREH])
    movel(ziel_abl, vel=[V_L, V_DREH], acc=[A_L, A_DREH])
abl_oben, sol = get_current_posx()
movel(posx(abl_oben[0], abl_oben[1], Z_ABL_LOS, abl_oben[3], abl_oben[4], abl_oben[5]),
      vel=V_RUNTER, acc=A_Z)
if GREIFEN:
    set_output_register_bit(4, 1 - ZU)        # Greifer auf
wait(ABLAGE_WARTEN)
movel(posx(0, 0, HOCH_ENDE, 0, 0, 0), vel=V_HOCH, acc=A_Z, ref=DR_BASE, mod=DR_MV_MOD_REL)
set_tcp("Tool_v1")                            # J_LOCH wurden mit Tool_v1 eingelernt
# Greifer ist offen und HOCH_ENDE ueber der Aufnahme -> grosser Zylinder spannt (bleibt bis nach Schraube 4)
set_output_register_bit(SPANNEN_BIT, 1)
tp_log("Teil abgelegt: Bit 9 = 1 (grosser Zylinder spannt)")

# ----- Ohne Schrauben: hier ist Schluss -----
if not SCHRAUBEN:
    alles_aus()
    tp_log("Ohne Schrauben: Teil liegt in der Aufnahme - Ende (kein Zyklus-fertig-Signal)")
    tp_popup("Teil abgelegt (SCHRAUBEN = False). Vor dem naechsten Start das Teil aus der Aufnahme nehmen.")
    exit()


# =====================================================================================
# TEIL 2: SCHRAUBEN
# =====================================================================================
alles_aus()
# ----- Drehen: Gelenkfahrt in die Drehstellung J_DREH (Kopf dreht vom Greifer auf den Schrauber) -----
if J_DREH is not None:
    movej(J_DREH, vel=V_WEG, acc=A_WEG)
    if len(ZWISCHEN) == 0:
        movel(P_DREH_HOCH, vel=V_AB, acc=A_AB, ref=DR_BASE)   # senkrecht auf Fahrhoehe, dann gerade zum Vereinzeler
for i in range(len(ZWISCHEN)):
    tp_log("Zwischenstellung " + str(i + 1))
    movej(ZWISCHEN[i], vel=V_WEG, acc=A_WEG)
if J_DREH is None or len(ZWISCHEN) > 0:
    movej(Q_FAHR, vel=V_WEG, acc=A_WEG)       # per Gelenkfahrt auf Fahrhoehe ueber den Vereinzeler

h_sitz = L_SCHRAUBE - ZUSTELL                 # Bitspitze beim Kolver-Start (Feder um ZUSTELL gespannt)
weg_vak = V_SCHRAUB * VAK_NACH                # mm, die das Vakuum nach "Kolver an" noch haelt

# Weg mit laufendem Kolver auf die Kolver-Zeit begrenzen (0.2 s Reserve fuers Anfahren)
weg = SCHRAUBWEG
weg_max = V_SCHRAUB * (T_KOLVER - 0.2)
if weg > weg_max:
    weg = weg_max
    tp_log("Schraubweg auf " + str(weg) + " mm begrenzt (Kolver-Zeit " + str(T_KOLVER) + " s)")
if weg_vak > weg:
    weg_vak = weg

for n in REIHENFOLGE:
    # ----- auf Fahrhoehe ueber den Vereinzeler -----
    movel(P_V_FAHR, vel=[V_AB, V_DREH], acc=[A_AB, A_DREH], ref=DR_BASE)

    # ----- Schraube holen: kurz runter, langsam ins Bit, ansaugen, langsam raus, hoch auf Fahrhoehe -----
    movel(P_V_2CM, vel=V_AB, acc=A_AB, ref=DR_BASE)
    movej(Q_SCHRAUBE, vel=V_REIN, acc=10)
    set_output_register_bit(2, 1)             # Vakuum ein
    wait(T_ANSAUG)
    movej(Q_3CM, vel=V_RAUS, acc=30)          # langsam mit der Schraube aus dem Vereinzeler
    movel(P_V_FAHR, vel=V_AB, acc=A_AB, ref=DR_BASE)   # senkrecht hoch auf Fahrhoehe

    # ----- zum Loch: waagerecht auf Fahrhoehe darueber, dann senkrecht runter -----
    movel(ueber_loch(n), vel=[V_AB, V_DREH], acc=[A_AB, A_DREH], ref=DR_BASE)
    movel(bit_hoehe(n, h_sitz + ANFAHR), vel=V_AB, acc=A_AB, ref=DR_BASE)
    f_frei = kraft_z()                        # Kraft in der Luft (Schraube noch ueber dem Loch)
    movel(bit_hoehe(n, h_sitz), vel=V_AUF, acc=50, ref=DR_BASE)

    # ----- schrauben: stoppt sofort, sobald die Schraube fest ist -----
    f0 = kraft_z()                            # Kraft aufgesetzt (Bezugswert)
    richtung = 0.0
    if f0 - f_frei > F_KRAFTKONTAKT:
        richtung = 1.0
    elif f_frei - f0 > F_KRAFTKONTAKT:
        richtung = -1.0
    tp_log("Loch " + str(n) + ": F frei=" + str(round(f_frei, 1)) + " F sitz=" + str(round(f0, 1)) + " Richtung=" + str(richtung))
    set_output_register_bit(3, 1)             # Kolver an
    # Abschnitt 1: mit Vakuum (haelt die Schraube, bis sie im Gewinde greift)
    fertig = runter_bis_fertig(n, bit_hoehe(n, h_sitz - weg_vak), f0, richtung, F_SPERRE)
    set_output_register_bit(2, 0)             # Vakuum aus
    # Abschnitt 2: ohne Vakuum bis zum Wegende
    if not fertig:
        fertig = runter_bis_fertig(n, bit_hoehe(n, h_sitz - weg), f0, richtung, 0.0)
    if NACHLAUF > 0:
        wait(NACHLAUF)                        # Kolver an lassen, bis er selbst abschaltet
    alles_aus()
    if not fertig:
        tp_log("Loch " + str(n) + ": unten, aber Kraftstopp hat nicht ausgeloest")

    # ----- senkrecht hoch: auf Fahrhoehe, bzw. beim letzten Loch nur H_NACH_LOCH (21.12.) -----
    if n in H_NACH_LOCH:
        movel(bit_hoehe(n, H_NACH_LOCH[n]), vel=V_AB, acc=A_AB, ref=DR_BASE)
        tp_log("Loch " + str(n) + ": nur " + str(H_NACH_LOCH[n]) + " mm hoch (H_NACH_LOCH)")
    else:
        movel(ueber_loch(n), vel=V_AB, acc=A_AB, ref=DR_BASE)

    # ----- 14.12.: Kamera schon fuer den naechsten Zyklus anfragen (Bit 8 bleibt an) -----
    if VORAB_ANFRAGE and n == VORAB_NACH_LOCH:
        set_output_register_bit(KAMERA_BIT, 1)
        tp_log("Nach Loch " + str(n) + ": Kamera fuer den naechsten Zyklus angefragt (Bit 8 = 1)")

alles_aus()
tp_log("Fertig - 4 Schrauben")

# ----- 18.12.: Auswurf: grosser Zylinder loest, T_AUSWURF spaeter kleiner Zylinder ein -> Teil faellt -----
set_output_register_bit(SPANNEN_BIT, 0)
tp_log("Auswurf: Bit 9 = 0 (grosser Zylinder loest)")
wait(T_AUSWURF)
set_output_register_bit(AUSWURF_BIT, 1)
tp_log("Auswurf: Bit 10 = 1 (kleiner Zylinder ein, Teil faellt)")
if T_FALLEN > 0.0:
    wait(T_FALLEN)
    set_output_register_bit(AUSWURF_BIT, 0)
    tp_log("Auswurf: Bit 10 = 0 (kleiner Zylinder wieder aus)")

# ----- Zyklus fertig an die SPS melden (Taktzeit FB6) -----
set_output_register_bit(ZYKLUS_BIT, 1)
tp_log("Zyklus fertig: Bit 6 = 1")
wait(T_ZYKLUS)
set_output_register_bit(ZYKLUS_BIT, 0)
tp_log("Zyklus fertig: Bit 6 = 0")
