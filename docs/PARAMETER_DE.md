# HaHeliotherm · Parameter nach Menü

[English](PARAMETER_EN.md) · [Katalog](PARAMETERS.md)

**575 Parameter** · 378 mit Menübezug · 197 vorläufig zugeordnet.

Suche nach einem Namen oder Code, etwa **Betriebsart (SP13)**. Die Menüpfade beginnen im Hauptmenü. Die Seiten beziehen sich auf das [Brötje Installationshandbuch 7709620-05](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=40) ([Zeitprogramme, S. 42](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=42)). Die Adressen stammen aus dem Projektkatalog.

**Fachmann** kennzeichnet die violette, schreibgeschützte Ansicht. Die Zuordnung ist eine Orientierung. Der Regler kann je nach Ausstattung Menüs ausblenden. Die Spalte „Regler“ enthält die technische Originalbezeichnung.

Grenzen sind Rohdaten einer BSW NEO 12 mit DI 3.1.5. Daraus ergibt sich keine Schreibfreigabe. Einheiten sind vorläufig. Nur bekannte Schritte und Zustände sind aufgeführt. Ein Strich bedeutet fehlende Angaben.

† 181 Benennungen beruhen auf Reglertexten. Bei 27 davon ist die Bedeutung oder die Zuordnung noch offen (?).

**Zeitprogramme › ZP Mischer 2** kann bei fehlendem Mischkreis am Gerät ausgeblendet sein. Sieben identische Ganztagseinträge pro Tag sind dann Standardwerte. Es ist keine Korrektur nötig.

An der geprüften BSW NEO 12 (DI 3.1.5) wurden Betriebsart (SP13), Schaltuhr (SP51) und Party M1 – VL_T min (SP250) über HA geändert und zurückgestellt. Beide Zustände wurden am Regler bestätigt. Bei Party M1 zeigte das Gerät VL_T, obwohl der Rohtext RLT nennt. Die Tests erteilen keine Schreibfreigabe.

## Hinweise zur Zuordnung

- Die Seiten 43 und 52 bezeichnen Menügruppen. RT4 (MP19) setzt Mischer 2 mit Raumbedienteil 4 voraus (S. 73). GTO-Temp. (MP96) und der Minwert bei Abtauung (SP460) stehen unter VD-Mod (S. 78). Diese Themenverweise belegen keine Adressen am Gerät.
- Die Heizkurve auf S. 45 führt RL Soll 18 °C (SP80) und Heizgrenze (SP76) getrennt. Bei RL_T oder PU_T steht der Sollwert rechts (S. 38). Gleiche gerundete Werte unterscheiden MP57 und MP66 nicht.
- SP11 zählt im beobachteten Lauf aufwärts und bei Sperrzeit abwärts. SP174 kann zeitversetzt aktualisiert werden. Die Zuordnung zu „Läuft seit“ bleibt offen.
- MP75 und MP84 entsprechen auf der geprüften Anlage den gerundeten Summen aus Heizkreis und Warmwasser (S. 59). Für die Bilanz entweder die Summe oder die Teilwerte verwenden.
- S. 74 nennt Jahreswerte für Verdichter und zweite Stufe. SP395 passt zum angezeigten Datum im Format JJMMTT. SP396 stimmt beim Vergleich mit den Verdichterstunden seit diesem Datum überein. Zählerzuordnung und Reihenfolge von SP397 und SP398 bleiben offen.

## Grundbedienung · S. 41

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hauptschalter (MP36) | Hauptschalter | Standard | — | 0 … 1 | — |
| Betriebsart (SP13) | Betriebsart | Standard | — | 0 … 7 | 0 = Aus · 1 = Automatik · 2 = Kühlen · 3 = Sommer · 4 = Dauerbetrieb · 5 = Absenkung · 6 = Urlaub · 7 = Party |

## Zeitprogramme › Party · S. 42

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Party – RLT min (SP249) | HKR Party RLT min. | Standard | °C | 20 … 40 | — |

## Zeitprogramme › Party M1 · S. 42

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Party M1 – VL_T min (SP250) | MKR1 Party RLT min. | Standard | °C | 20 … 40 | — |

## Zeitprogramme › Party M2 · S. 42

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Party M2 – VLT min (SP251) | MKR2 Party RLT min. | Standard | °C | 20 … 40 | — |

## Temperaturen · S. 43

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Außentemperatur (MP0) | Temp. Aussen | Standard | °C | -20.0 … 40.0 | — |
| Brauchwassertemperatur (MP2) | Temp. Brauchwasser | Standard | °C | 0.0 … 70.0 | — |
| Vorlauftemperatur (MP3) | Temp. Vorlauf | Standard | °C | 0.0 … 70.0 | — |
| Rücklauftemperatur (MP4) | Temp. Ruecklauf | Standard | °C | 0.0 … 70.0 | — |
| Pufferspeichertemperatur (MP5) | Temp. Pufferspeicher | Standard | °C | 0.0 … 70.0 | — |
| Temperatur Energiequelleneintritt (MP6) | Temp. EQ_Eintritt | Standard | °C | -20.0 … 30.0 | — |
| Temperatur Energiequellenaustritt (MP7) | Temp. EQ_Austritt | Standard | °C | -20.0 … 30.0 | — |
| Verdichterfußtemperatur (MP8) | Temp. Verdichterfuss | Standard | °C | -20.0 … 70.0 | — |
| Sauggastemperatur (MP9) | Temp. Sauggas | Standard | °C | -20.0 … 30.0 | — |
| Frischwasser-Isttemperatur (MP11) | Temp. Frischwasser_Istwert | Standard | °C | 0.0 … 70.0 | — |
| Verdampfungstemperatur (MP12) | Temp. Verdampfung | Standard | °C | -50.0 … 30.0 | — |
| Kondensationstemperatur (MP13) | Temp. Kondensation | Standard | °C | -50.0 … 60.0 | — |
| Kältemittel-Unterkühlung (Messgröße offen) (MP14) | Temp. KM_Unterkuehlung | Standard | — | 0.0 … 60.0 | — |
| Heißgastemperatur (MP15) | Temp. Heissgas | Standard | °C | 0.0 … 150.0 | — |
| Raumfühler 1 (MP16) | Temp. Raumfuehler1 | Standard | °C | 0.0 … 60.0 | — |
| Raumfühler 2 (MP17) | Temp. Raumfuehler2 | Standard | °C | 0.0 … 60.0 | — |
| Raumfühler 3 (MP18) | Temp. Raumfuehler3 | Standard | °C | 0.0 … 60.0 | — |
| Niederdruck (MP20) | Niederdruck (bar) | Standard | bar | 0.0 … 18.0 | — |
| Hochdruck (MP21) | Hochdruck (bar) | Standard | bar | 0.0 … 40.0 | — |
| Solar-Kollektortemperatur KT1 (MP43) | Solar KT1 | Standard | °C | -30.0 … 120.0 | — |
| Mischerkreis 1 Vorlauftemperatur (MP63) | MKR1_Temp. VLT | Standard | °C | 0.0 … 70.0 | — |
| Mischerkreis 2 Vorlauftemperatur (MP69) | MKR2_Temp. VLT | Standard | °C | 0.0 … 70.0 | — |

## Temperaturen › Raumtemp. › RT4 · S. 43

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Raumfühler 4 (MP19) | Temp. Raumfuehler4 | Standard | °C | 0.0 … 60.0 | — |

## Betriebsstunden › BSZ 2. Stufe · S. 44

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| 2. Stufe – Betriebsstunden Warmwasser (SP176) † | BSZ 2.Stufe Betriebsst. WW | Standard | — | 0 … 999999 | — |
| 2. Stufe – Betriebsstunden Heizkreis (SP177) † | BSZ 2.Stufe Betriebsst. HKR | Standard | — | 0 … 999999 | — |
| 2. Stufe – Betriebsstunden gesamt (SP178) † | BSZ 2.Stufe Betriebsst. ges | Standard | — | 0 … 999999 | — |
| 2. Stufe – Schaltungen (SP180) † | BSZ 2.Stufe Schaltungen | Standard | — | 0 … 999999 | — |

## Betriebsstunden › BSZ Pumpen · S. 44

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizkreispumpe Betriebsstunden (SP153) | BSZ HKP Betriebsstunden | Standard | h | 0 … 999999 | — |
| Heizkreispumpe Schaltungen (SP155) | BSZ HKP Schaltung | Standard | — | 0 … 999999 | — |
| Pufferpumpe Betriebsstunden (SP156) | BSZ_PUP Betriebsstunden | Standard | h | 0 … 999999 | — |
| Pufferpumpe Schaltungen (SP158) | BSZ_PUP Schaltung | Standard | — | 0 … 999999 | — |
| Mischkreispumpe 1 Betriebsstunden (SP159) | BSZ_MKP1 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Mischkreispumpe 1 Schaltungen (SP161) | BSZ_MKP1 Schaltung | Standard | — | 0 … 999999 | — |
| Wärmequelle Betriebsstunden (SP162) | BSZ EQ Betriebsstunden | Standard | h | 0 … 999999 | — |
| Wärmequelle Schaltungen (SP164) | BSZ EQ Schaltungen | Standard | — | 0 … 999999 | — |
| Brauchwasservorrang Betriebsstunden (SP165) | BSZ WWV Betriebsstunden | Standard | h | 0 … 999999 | — |
| Brauchwasservorrang Schaltungen (SP167) | BSZ WWV Schaltungen | Standard | — | 0 … 999999 | — |
| Brauchwasser-Zirkulationspumpe Betriebsstunden (SP168) | BSZ ZIPWW Betriebsstunden | Standard | h | 0 … 999999 | — |
| Brauchwasser-Zirkulationspumpe Schaltungen (SP170) | BSZ ZIPWW Schaltungen | Standard | — | 0 … 999999 | — |
| Externe Pumpe – Schaltungen (SP254) † | BSZ EXTP Schaltungen | Standard | — | 0 … 999999 | — |
| Solarpumpe 1 Betriebsstunden (SP277) | Solar BSZ P1 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Solarpumpe 1 Schaltungen (SP279) | Solar BSZ P1 Schaltungen | Standard | — | 0 … 999999 | — |
| Solarpumpe 2 Betriebsstunden (SP280) | Solar BSZ P2 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Solarpumpe 2 Schaltungen (SP282) | Solar BSZ P2 Schaltungen | Standard | — | 0 … 999999 | — |
| Externe Pumpe – Betriebsstunden (SP287) † | BSZ EXTP Betriebsstunden | Standard | — | 0 … 999999 | — |
| Mischkreispumpe 2 Betriebsstunden (SP321) | BSZ_MKP2 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Mischkreispumpe 2 Schaltungen (SP323) | BSZ_MKP2 Schaltung | Standard | — | 0 … 999999 | — |

## Betriebsstunden › BSZ Verdichter · S. 44

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Verdichterschaltungen (MP41) | BSZ Verdichter Schaltungen | Standard | — | 0 … 999999 | — |
| Verdichterbetriebsstunden Brauchwasser (SP171) | BSZ Verdichter Betriebsst. WW | Standard | h | 0 … 999999 | — |
| Verdichterbetriebsstunden Heizkreis (SP172) | BSZ Verdichter Betriebsst. HKR | Standard | h | 0 … 999999 | — |
| Verdichterbetriebsstunden gesamt (SP173) | BSZ Verdichter Betriebsst. ges | Standard | h | 0 … 999999 | — |
| Verdichterschaltungen Brauchwasser (SP375) | BSZ Verdichter Schaltung WW | Standard | — | 0 … 999999 | — |

## Betriebsstunden › Messung seit · S. 44

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Betriebsstundenzähler – Messung seit (SP25) † | BSZ seit: | Standard | — | — | — |

## Heizkreis › Ausheizen · S. 45

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Ausheizstatus (MP44) | Ausheizstatus | Fachmann | — | 0 … 3 | — |
| Ausheizprogramm – Rücklaufstarttemperatur (SP181) † | Ausheizprog. RL Starttemperatu | Fachmann | — | 10 … 25 | — |
| Ausheizprogramm – Rücklaufzieltemperatur (SP182) † | Ausheizprog. RL Zieltemperatur | Fachmann | — | 26 … 50 | — |
| Ausheizprogramm – Rücklaufendtemperatur (SP183) † | Ausheizprog. RL Endtemperatur | Fachmann | — | 10 … 25 | — |
| Ausheizprogramm – Aufheiztage (SP184) † | Ausheizprog. Aufheiztage | Fachmann | — | 1 … 10 | — |
| Ausheizprogramm – Haltetage (SP185) † | Ausheizprog. Haltetage | Fachmann | — | 0 … 5 | — |
| Ausheizprogramm – Absenktage (SP186) † | Ausheizprog. Absenktage | Fachmann | — | 0 … 10 | — |
| Ausheizprogramm – Heizkreis (SP187) † (?) | Ausheizprog. HKR | Fachmann | — | 0 … 3 | — |
| Ausheizprogramm – Aufheiztage 2 (SP268) † | Ausheizprog Aufheiztage2 | Fachmann | — | 1 … 10 | — |
| Ausheizprogramm – Verzögerungstage (SP324) † | Ausheizprog. Verz.-tage | Fachmann | — | 0 … 250 | — |
| Ausheizprogramm – Sollhysterese (SP325) † | Ausheizprog. Sollhys. | Fachmann | — | 1 … 10 | — |

## Heizkreis › Heizkurve · S. 45

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizgrenze (SP76) | HKR Heizgrenze | Standard | °C | 0 … 45 | — |
| RL Soll 18 °C (SP80) | HKR RLT Soll_oHG (Heizkurve) | Standard | °C | 15.0 … 40.0 | — |
| RL Soll 0 °C (SP81) | HKR RLT Soll_0 (Heizkurve) | Standard | °C | 20.0 … 50.0 | — |
| RL Soll −15 °C (SP82) | HKR RLT Soll_uHG (Heizkurve) | Standard | °C | 25.0 … 60.0 | — |

## Heizkreis › Parameter · S. 45

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizkreis-Raumsollwertverstärkung (SP73) | HKR Soll_RaumVerst | Fachmann | — | 0.1 … 5.0 | — |
| Heizkreis-Sollhysterese oberer Grenzpunkt (SP74) | HKR Soll_Hys_oHG | Fachmann | K | 1 … 10 | — |
| Heizkreis-Sollhysterese unterer Grenzpunkt (SP75) | HKR Soll_Hys_uHG | Fachmann | K | 1 … 9 | — |
| Außentemperaturhysterese Heizkreis (SP77) | HKR AT_Hysterese | Fachmann | K | 1 … 10 | — |
| Heizkreis-Rücklauftemperatur Maximum (SP79) | HKR RLT_max | Fachmann | °C | 10 … 60 | — |
| Heizen nach Brauchwasserbereitung (SP270) | Heizen nach WW Bereitung | Fachmann | — | 0 … 2 | — |
| Heizverzögerung nach WW-Bereitung (SP328) † | Verz.Zeit Heizen nach WW (sec) | Fachmann | — | 0 … 180 | — |
| Sollwert M1 aktiv (SP330) † | Sollwert M1 aktiv | Fachmann | — | 0 … 1 | — |
| Sollwert M2 aktiv (SP331) † | Sollwert M2 aktiv | Fachmann | — | 0 … 1 | — |

## Heizkreis › Parameter › Kühlen · S. 45

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Minimale Rücklauftemperatur Kühlung (SP175) | Kuehlen RLT min. | Fachmann | °C | 5 … 25 | — |
| Kühlen – Schalthysterese (SP266) † | Kuehlen Schalthysterese | Fachmann | — | 1 … 15 | — |
| Kühlgrenze (SP293) | Kuehlgrenze | Fachmann | — | -20 … 30 | — |
| Kühlgrenze – Hysterese (SP340) † | Kuehlgrenze_Hys(K) | Fachmann | — | 1 … 20 | — |
| Kühlungs-Offset (SP438) | KUE_Offset | Fachmann | — | 0 … 10 | — |

## Heizkreis › Sollwert · S. 45

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizkreis – Raum-Solltemperatur (SP69) | HKR Soll_Raum | Standard | °C | 10.0 … 25.0 | 0.5 °C |
| Heizkreis – Aufheiztemp. (SP71) | HKR Aufheiztemp. (K) | Standard | K | 1 … 10 | 1 K |
| Heizkreis – Absenktemp. (SP72) | HKR Absenktemp. (K) | Standard | K | -10 … -1 | 1 K |
| Heizkreis-Rücklauftemperatur Minimum (SP78) | HKR RLT_min | Fachmann | °C | 5 … 45 | — |

## Warmwasser › FW System · S. 46

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Frischwasser-Strömungsschalter (MP38) | FWS Stroemungsschalter | Fachmann | — | 0 … 1 | — |
| Frischwasserpumpe (MP50) | Frischwasserpumpe | Fachmann | — | 0 … 100 | — |
| Frischwasserstation Zieltemperatur (SP87) | FWS Zieltemp | Fachmann | °C | 10 … 60 | — |
| Frischwasserstation – Vorregelwert (SP88) † | FWS Vorregelwert (%) | Fachmann | — | 40 … 100 | — |
| Frischwasserstation PID Proportionalanteil (SP89) | FWS Regler PID_P | Fachmann | — | 0 … 10000 | — |
| Frischwasserstation PID Nachstellzeit (SP90) | FWS Regler PID_I_Tn (sec) | Fachmann | s | 0 … 30000 | — |
| Frischwasserstation PID Vorhaltezeit (SP91) | FWS Regler PID_D_Tv (sec) | Fachmann | s | 0 … 1000 | — |
| Frischwasserstation – Minimum (SP92) † | FWS Min (%) | Fachmann | — | 0 … 100 | — |
| Frischwasserstation – Maximum (SP93) † | FWS Max (%) | Fachmann | — | 0 … 100 | — |

## Warmwasser › WW Bereitung › Parameter FME · S. 46

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hys. Norm (SP84) | WW Hysterese Normaltemp. | Fachmann | K | 1 … 10 | — |
| Hys. Min (SP86) | WW Hysterese Minimaltemp. | Fachmann | K | 1 … 10 | — |
| GW 2. Stufe (SP339) † | Grenzw.WW_2teStufe | Fachmann | — | 10 … 75 | — |
| WW Max (SP347) | WW Normaltemp_Gw_max | Fachmann | °C | 45 … 75 | — |

## Warmwasser › WW Bereitung › Sollwert · S. 46

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| WW Norm (SP83) | WW Normaltemp. | Standard | °C | 10 … 75 | — |
| WW Min (SP85) | WW Minimaltemp. | Standard | °C | 5 … 45 | — |

## Warmwasser › WW Zirkulation · S. 46

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Einschaltverz. (SP49) | WW Zirk.Pumpe Sperrzeit (Sec) | Standard | s | 0 … 900 | 1 s |
| Nachl. Zeit (SP50) | WW Zirk.Pumpe Nachl.Zeit (Sec) | Standard | s | 0 … 600 | 1 s |
| Schaltuhr (SP51) | WW Zirk.Pumpe Schaltuhr | Standard | — | 0 … 1 | 0 = Nein · 1 = Ja |

## Mischer 1 › Grundbed. M1 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischer 1 – Betriebsart (SP221) | MKR1 Betriebsart | Eingeschränkt | — | 0 … 7 | — |

## Mischer 1 › Heizkurve M1 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischkreis 1 Heizgrenze (SP205) | MKR1 Heizgrenze | Eingeschränkt | °C | 0 … 45 | — |
| Mischkreis 1 Heizkurve oberer Grenzpunkt (SP209) | MKR1 RLT Soll_oHG (Heizkurve) | Eingeschränkt | °C | 15.0 … 40.0 | — |
| Mischkreis 1 Heizkurve Nullpunkt (SP210) | MKR1 RLT Soll_0 (Heizkurve) | Eingeschränkt | °C | 20.0 … 50.0 | — |
| Mischkreis 1 Heizkurve unterer Grenzpunkt (SP211) | MKR1 RLT Soll_uHG (Heizkurve) | Eingeschränkt | °C | 25.0 … 60.0 | — |

## Mischer 1 › Parameter M1 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischkreis 1 Raumsollwertverstärkung (SP204) | MKR1 Soll_RaumVerst | Fachmann | — | 0.1 … 5.0 | — |
| Mischkreis 1 Außentemperaturhysterese (SP206) | MKR1 AT_Hysterese | Fachmann | K | 1 … 10 | — |
| Mischkreis 1 Rücklauftemperatur Maximum (SP208) | MKR1 RLT_max | Fachmann | °C | 10 … 60 | — |
| Mischkreis 1 Dreipunktregler Sollhysterese (SP213) | MKR1 3PR SollHys | Fachmann | K | 0 … 10 | — |
| Mischkreis 1 Dreipunktregler Schalthysterese (SP214) | MKR1 3PR SchaltHys | Fachmann | K | 0.1 … 10.0 | — |
| Mischkreis 1 PID Proportionalanteil (SP215) | MKR1 PID_P_Kp | Fachmann | — | 0 … 10000 | — |
| Mischkreis 1 PID Nachstellzeit (SP216) | MKR1 PID_I_Tn (sec) | Fachmann | s | 0 … 30000 | — |
| Mischkreis 1 PID Vorhaltezeit (SP217) | MKR1 PID_D_Tv (sec) | Fachmann | s | 0 … 1000 | — |
| Mischkreis 1 Minimum (SP218) | MKR1 Min(%) | Fachmann | % | 0 … 100 | — |
| Mischkreis 1 Spreizung (SP219) | MKR1 Spreizung(K) | Fachmann | K | 0 … 10 | — |
| Mischkreis 1 – Sollhysterese (SP351) † | MKR1 Sollhysterese(K) | Fachmann | — | 1 … 10 | — |

## Mischer 1 › Parameter M1 › Kühlen · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischer 1 – Kühlen – RLT min. (SP348) † | MKR1 Kuehlen RLT min. | Fachmann | — | 5 … 25 | — |
| Mischkreis 1 – Schalthysterese Kühlen (SP350) † | MKR1 Kuehlen Schalthys. | Fachmann | — | 1 … 15 | — |
| Mischkreis 1 – Kühloffset (SP454) † | MKR1 KUE_Offset | Fachmann | — | 0 … 10 | — |

## Mischer 1 › Sollwert M1 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischer 1 – Raum-Solltemperatur (SP200) | MKR1 Soll_Raum | Standard | °C | 10.0 … 25.0 | — |
| Mischer 1 – Aufheiztemp. (SP202) | MKR1 Aufheiztemp. (K) | Standard | K | 1 … 10 | — |
| Mischer 1 – Absenktemp. (SP203) | MKR1 Absenktemp. (K) | Standard | K | -10 … -1 | — |
| Mischkreis 1 Rücklauftemperatur Minimum (SP207) | MKR1 RLT_min | Fachmann | °C | 5 … 20 | — |

## Mischer 2 › Grundbed. M2 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischer 2 – Betriebsart (SP244) | MKR2 Betriebsart | Eingeschränkt | — | 0 … 7 | — |

## Mischer 2 › Heizkurve M2 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischkreis 2 Heizgrenze (SP228) | MKR2 Heizgrenze | Eingeschränkt | °C | 0 … 45 | — |
| Mischkreis 2 Heizkurve oberer Grenzpunkt (SP232) | MKR2 RLT Soll_oHG (Heizkurve) | Eingeschränkt | °C | 15.0 … 40.0 | — |
| Mischkreis 2 Heizkurve Nullpunkt (SP233) | MKR2 RLT Soll_0 (Heizkurve) | Eingeschränkt | °C | 20.0 … 50.0 | — |
| Mischkreis 2 Heizkurve unterer Grenzpunkt (SP234) | MKR2 RLT Soll_uHG (Heizkurve) | Eingeschränkt | °C | 25.0 … 60.0 | — |

## Mischer 2 › Parameter M2 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischkreis 2 Raumsollwertverstärkung (SP227) | MKR2 Soll_RaumVerst | Fachmann | — | 0.1 … 5.0 | — |
| Mischkreis 2 Außentemperaturhysterese (SP229) | MKR2 AT_Hysterese | Fachmann | K | 1 … 10 | — |
| Mischkreis 2 Rücklauftemperatur Maximum (SP231) | MKR2 RLT_max | Fachmann | °C | 10 … 60 | — |
| Mischkreis 2 Dreipunktregler Sollhysterese (SP236) | MKR2 3PR SollHys | Fachmann | K | 0 … 10 | — |
| Mischkreis 2 Dreipunktregler Schalthysterese (SP237) | MKR2 3PR SchaltHys | Fachmann | K | 0.1 … 10.0 | — |
| Mischkreis 2 PID Proportionalanteil (SP238) | MKR2 PID_P | Fachmann | — | 0 … 10000 | — |
| Mischkreis 2 PID Nachstellzeit (SP239) | MKR2 PID_I_Tn (sec) | Fachmann | s | 0 … 30000 | — |
| Mischkreis 2 PID Vorhaltezeit (SP240) | MKR2 PID_D_Tv (sec) | Fachmann | s | 0 … 1000 | — |
| Mischkreis 2 Minimum (SP241) | MKR2 Min(%) | Fachmann | % | 0 … 100 | — |
| Mischkreis 2 Spreizung (SP242) | MKR2 Spreizung(K) | Fachmann | K | 0 … 10 | — |
| Mischkreis 2 – Sollhysterese (SP355) † | MKR2 Sollhysterese(K) | Fachmann | — | 1 … 10 | — |

## Mischer 2 › Parameter M2 › Kühlen · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischer 2 – Kühlen – RLT min. (SP352) † | MKR2 Kuehlen RLT min. | Fachmann | — | 5 … 25 | — |
| Mischkreis 2 – Schalthysterese Kühlen (SP354) † | MKR2 Kuehlen Schalthys. | Fachmann | — | 1 … 15 | — |
| Mischkreis 2 – Kühloffset (SP456) † | MKR2 KUE_Offset | Fachmann | — | 0 … 10 | — |

## Mischer 2 › Sollwert M2 · S. 47

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischer 2 – Raum-Solltemperatur (SP223) | MKR2 Soll_Raum | Standard | °C | 10.0 … 25.0 | — |
| Mischer 2 – Aufheiztemp. (SP225) | MKR2 Aufheiztemp. (K) | Standard | K | 1 … 10 | — |
| Mischer 2 – Absenktemp. (SP226) | MKR2 Absenktemp. (K) | Standard | K | -10 … -1 | — |
| Mischkreis 2 Rücklauftemperatur Minimum (SP230) | MKR2 RLT_min | Fachmann | °C | 5 … 20 | — |

## Solaranlage › Param. Solar · S. 48

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Solar – minimale Kollektortemperatur (SP152) † | Solar KTmin | Fachmann | — | 0 … 60 | — |
| Solar – maximale Kollektortemperatur (SP272) † | Solar KTmax | Fachmann | — | 60 … 120 | — |
| Solar – Hysterese der maximalen Kollektortemperatur (SP273) † | Solar KTmax Hysterese | Fachmann | — | 1 … 5 | — |
| Solar – Normalhysterese (SP274) † | Solar Norm. Hysterese | Fachmann | — | 1 … 15 | — |
| Solar – Minimalhysterese (SP332) † | Solar Min. Hysterese | Fachmann | — | 0 … 15 | — |

## Solaranlage › Sollw. Solar · S. 48

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Solar – Grenzwert Pufferspeicher (SP283) † | Solar Grenzwert Puffer | Standard | — | 0 … 80 | — |
| Solar – Grenzwert Warmwasser (SP284) † | Solar Grenzwert Brauchwasser | Standard | — | 0 … 80 | — |
| Solaranforderung (SP285) † | Solar Anforderung | Standard | — | — | — |

## WNA Einstellung · S. 49

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Sprache (SP0) | Language | Fachmann | — | 0 … 4 | — |
| Liegenschaft (SP3) † | Liegenschaft | Fachmann | — | 0 … 2147483647 | — |
| Wärmepumpensystem (SP4) | WP_System | Fachmann | — | 1 … 2 | 1 = Erdwärmesystem |
| Brauchwassertyp (SP5) | WW Type | Fachmann | — | 0 … 4 | — |
| Frischwasserstationstyp (SP6) | FWS Type | Fachmann | — | 0 … 1 | 0 = Keine Frischwasserstation · 1 = Frischwasserstation konfiguriert |
| Pufferspeichertyp (SP7) | Puffer Type | Fachmann | — | 0 … 1 | — |
| Vollversion (SP147) † | Vollversion | Fachmann | — | 0 … 1 | — |
| MKR1 Aktiviert (SP199) | MKR1 Aktiviert | Fachmann | — | 0 … 2 | 2 = Aktiviert (Typ 2) |
| MKR2 Aktiviert (SP222) | MKR2 Aktiviert | Fachmann | — | 0 … 2 | 0 = Nicht aktiviert |
| Kühlung (SP264) | Kuehlen | Fachmann | — | 0 … 2 | 0 = Nicht konfiguriert |
| Externe Anforderung (SP267) | Externe Anforderung | Fachmann | — | 0 … 2 | — |
| Solarthermieanlage (SP271) | Solaranlage | Fachmann | — | 0 … 3 | 0 = Nicht konfiguriert |
| Modulierender Verdichter (SP315) | Verdichter modulierend | Fachmann | — | 0 … 1 | 0 = Nicht modulierender Verdichter konfiguriert · 1 = Modulierender Verdichter konfiguriert |

## WNA Einstellung › 2. Stufe · S. 50

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| 2. Stufe bei Störung (SP52) † | 2.Stufe bei Stoerung | Fachmann | — | 0 … 1 | — |
| 2. Stufe HKR – Betriebsart (SP53) † | 2.Stufe HKR Betriebsart | Fachmann | — | 0 … 3 | — |
| 2. Stufe WW – Betriebsart (SP61) † | 2. Stufe WW Betriebsart | Fachmann | — | 0 … 3 | — |
| 2. Stufe bei Frostanforderung (SP402) † | 2.Stufe bei Frostanforderung | Fachmann | — | 0 … 1 | — |
| 2. Stufe bei AH_ZP (SP403) † (?) | 2.Stufe bei AHZP | Fachmann | — | 0 … 1 | — |
| 2. Stufe EXT – Betriebsart (SP407) † | 2.Stufe EXT Betriebsart | Fachmann | — | 0 … 3 | — |

## WNA Einstellung › Erweiterungen · S. 50

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Energiezählerkonfiguration (SP263) | Energiezaehler | Fachmann | — | 0 … 3 | — |
| Erweiterungsmodul (SP428) | Erweiterungsmodul | Fachmann | — | 0 … 1 | — |
| Externe Verdichterdrehzahlvorgabe (SP432) † | FU n-Soll_Extern | Fachmann | — | 0 … 100 | — |
| NEO_KKM – Erweiterung (SP458) † (?) | KKM-Erweiterung | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Fühler · S. 51

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Verzögerte Außentemperatur (MP1) | Temp. Aussen verzoegert | Fachmann | °C | -20.0 … 40.0 | — |
| Mischerkreis 1 Rücklauftemperatur (MP64) | MKR1_Temp. RLT | Fachmann | °C | 0.0 … 70.0 | — |
| Mischerkreis 2 Rücklauftemperatur (MP70) | MKR2_Temp. RLT | Fachmann | °C | 0.0 … 70.0 | — |
| BG1 verwenden (SP288) † (?) | BG1 Verwenden | Fachmann | — | 0 … 2 | — |
| BG2 verwenden (SP289) † (?) | BG2 Verwenden | Fachmann | — | 0 … 1 | — |
| BG3 verwenden (SP290) † (?) | BG3 Verwenden | Fachmann | — | 0 … 1 | — |
| BG4 verwenden (SP291) † (?) | BG4 Verwenden | Fachmann | — | 0 … 1 | — |
| Außentemperatur-Verzögerungszeit (SP447) | AT Verzoegerungszeit (Min) | Fachmann | min | 10 … 2880 | — |

## Gesamtdaten › Ein-/Ausgänge › Ausg. Analog › FWS-Pumpe · S. 52

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| FWP invertiert (SP431) † (?) | FWP invertiert | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Ausg. Analog › VD-Mod · S. 52

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| OpFrequenz (Zuordnung offen) (MP88) | OpFrequenz | Fachmann | — | 0.00 … 500.00 | — |
| Verdichter-Sollmodulation (MP90) | n-Soll Verdichter(%) | Fachmann | % | 0.0 … 100.0 | — |
| Op-Stromabgabe (MP94) | OpStromabgabe | Fachmann | — | 0.0 … 100.0 | — |
| Op-Ausgangsspannung (MP95) | OpAusgangsspannung | Fachmann | — | 0 … 500 | — |
| Minimale Verdichtermodulation bei Heizanforderung (SP245) | n_min bei Heizanforderung(%) | Fachmann | % | 0 … 60 | — |
| Maximale Verdichtermodulation bei Brauchwasserbereitung (SP246) | n_max bei WW-Bereitung(%) | Fachmann | % | 0 … 100 | — |
| Maximale Verdichtermodulation bei Heizanforderung (SP247) | n_max bei Heizanforderung(%) | Fachmann | % | 0 … 100 | — |
| Minimale Verdichtermodulation bei Brauchwasserbereitung (SP248) | n_min bei WW-Bereitung(%) | Fachmann | % | 0 … 50 | — |
| Maximale Verdichtermodulation bei Abtauung (SP311) | n max bei Abtauung(%) | Fachmann | % | 0 … 100 | — |
| Verdichter-Startdrehzahl (SP345) | n Start_Drehzahl (%) | Fachmann | % | 15 … 50 | — |
| Drehzahlgrenzwert Ölrückführung (SP346) | n_GW Oel_Rueckfuehrung(%) | Fachmann | % | 0 … 30 | — |
| Minimale Verdichtermodulation bei externer Anforderung (SP367) | n_min bei Ext Anforderung | Fachmann | — | 0 … 50 | — |
| Maximale Verdichtermodulation bei externer Anforderung (SP368) | n_max bei Ext Anforderung | Fachmann | — | 0 … 100 | — |
| Verdichtermodulation bei Kühlung (SP381) | n bei Kuehlen (%) | Fachmann | % | 0 … 100 | — |
| Zweite Verdichter-Startdrehzahl (SP416) | n Start_Drehzahl 2 (%) | Fachmann | % | 30 … 60 | — |
| Verzögerung zweite Startdrehzahl (SP417) | Verz.Start_Drehzahl 2(sec) | Fachmann | s | 10 … 30 | — |

## Gesamtdaten › Ein-/Ausgänge › Ausg. Analog › VD-Mod › Abtauung › Minwert · S. 52

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Minimale Verdichtermodulation bei Abtauung (SP460) | n min bei Abtauung(%) | Fachmann | % | 10 … 50 | — |

## Gesamtdaten › Ein-/Ausgänge › Ausg. Analog › VD-Mod › GTO-Temp. · S. 52

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Op-GTO-Temperatur (MP96) | OpGTO_Temperatur | Fachmann | — | 0.0 … 500.0 | — |

## Gesamtdaten › Ein-/Ausgänge › Eing. Digital · S. 52

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hochdruckschalter (MP33) | Hochdruckschalter | Fachmann | — | 0 … 1 | — |
| Motorschutz Energiequelle (MP34) | EQ Motorschutz | Fachmann | — | 0 … 1 | — |
| Externe Anforderung (MP35) | Externe Anforderung | Fachmann | — | 0 … 1 | — |
| EVU-Sperre (MP37) | EVU_Sperre | Fachmann | — | 0 … 1 | — |
| Druckwächter Energiequelle (MP39) | EQ Druckwaechter | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Brauchw.-pumpe · S. 53

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Brauchwasservorrang Vorlaufzeit (SP38) | WW_Vorrang Vorlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Brauchwasservorrang Nachlaufzeit (SP39) | WW_Vorrang Nachlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Brauchwasserpumpe bei EVU-Sperre (SP300) † | BWP bei EVU-Sperre | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › EQ Pumpe · S. 53

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Energiequellenpumpe oder Ventilator (MP24) | EQ Pumpe (Ventilator) | Fachmann | — | 0 … 1 | — |
| Wärmequelle Vorlaufzeit (SP40) | EQ Vorlaufzeit (Sec) | Fachmann | s | 0 … 7200 | — |
| Wärmequelle Nachlaufzeit (SP41) | EQ Nachlaufzeit (Sec) | Fachmann | s | 0 … 7200 | — |

## Gesamtdaten › Ein-/Ausgänge › EQ-A02 · S. 53

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Analogausgang 2 Energiequelle (MP48) | AO2 Energiequelle | Fachmann | — | 0 … 100 | — |
| AO2 – Minimum bei Heizanforderung (SP312) † | AO2min bei Heizanf | Fachmann | — | 0 … 60 | — |
| AO2 – Maximum bei WW-Bereitung (SP313) † | AO2max bei WW-Bereitung | Fachmann | — | 5 … 100 | — |
| AO2 – Maximum bei Heizanforderung (SP314) † | AO2max bei Heizanf | Fachmann | — | 5 … 100 | — |
| AO2 – Minimum bei WW-Bereitung (SP327) † | AO2min bei WW-Bereitung | Fachmann | — | 5 … 70 | — |
| Wärmequellenpumpe PID Proportionalanteil (SP370) | EQP PID_P | Fachmann | — | 0 … 10000 | — |
| Wärmequellenpumpe PID Nachstellzeit (SP371) | EQP PID_I_Tn (sec) | Fachmann | s | 0 … 30000 | — |
| Wärmequellenpumpe PID Vorhaltezeit (SP372) | EQP PID_D_Tv (sec) | Fachmann | s | 0 … 1000 | — |
| Wärmequellenpumpe Minimum (SP373) | EQP n_min(%) | Fachmann | % | 5 … 100 | — |
| Wärmequellenpumpe Zieltemperaturdifferenz (SP374) | EQP Ziel_dT | Fachmann | K | 0 … 10 | — |
| Energiequellenpumpe – Vorregelzeit (SP393) † | EQP VRZ | Fachmann | — | 120 … 420 | — |
| Energiequellenpumpe – Vorregelwert (SP394) † | EQP VRW | Fachmann | — | 20 … 100 | — |
| AO2 invertiert (SP430) † | AO2 invertiert | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › HKP-A01 · S. 53

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Analogausgang 1 Heizkreispumpe (MP47) | AO1 HKP | Fachmann | — | 0 … 100 | — |
| Heizkreispumpe PID Proportionalanteil (SP356) | HKP PID_P | Fachmann | — | 0 … 10000 | — |
| Heizkreispumpe PID Nachstellzeit (SP357) | HKP PID_I_Tn (sec) | Fachmann | s | 0 … 30000 | — |
| Heizkreispumpe PID Vorhaltezeit (SP358) | HKP PID_D_Tv (sec) | Fachmann | s | 0 … 1000 | — |
| Heizkreispumpe Minimum (SP359) | HKP n_min(%) | Fachmann | % | 20 … 100 | — |
| Heizkreispumpe Zieltemperaturdifferenz (SP369) | HKP Ziel_dT | Fachmann | K | 0 … 10 | — |
| Heizkreispumpe – Vorregelzeit (SP391) † | HKP VRZ | Fachmann | — | 120 … 420 | — |
| Heizkreispumpe – Vorregelwert (SP392) † | HKP VRW | Fachmann | — | 20 … 100 | — |
| AO1 invertiert (SP429) † | AO1 invertiert | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Heizkreispumpe · S. 53

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizkreispumpenstatus (MP22) | Heizkreispumpe | Fachmann | — | 0 … 1 | — |
| Heizkreispumpe Puls-Einzeit (SP33) | HKP_Puls_ein (sec) | Fachmann | s | 0 … 600 | — |
| Heizkreispumpe Puls-Auszeit (SP34) | HKP_Puls_aus (sec) | Fachmann | s | 0 … 10800 | — |
| Heizkreispumpe Vorlaufzeit (SP35) | HKP_Vorlaufzeit (sec) | Fachmann | s | 0 … 10800 | — |
| Heizkreispumpe Nachlaufzeit (SP36) | HKP_Nachlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Heizkreispumpenmodus (SP37) | HKP_Modus | Fachmann | — | 0 … 3 | — |
| Heizkreispumpe bei EVU-Sperre (SP294) † | HKP bei EVU-Sperre | Fachmann | — | 0 … 1 | — |
| Heizkreispumpe abhängig von WW-Anforderung (SP295) † | HKP WW-Anforderungsabhaengig | Fachmann | — | 0 … 1 | — |
| Heizkreispumpe im Kühlbetrieb (SP388) † | HKP im Kuehlbetrieb | Fachmann | — | 0 … 1 | — |
| Heizkreispumpe abhängig von externer Anforderung (SP459) † | HKP Ext-Anforderungabhaengig | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Mischerpumpe 1 · S. 54

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischerkreis 1 Pumpenstatus (MP65) | MKR1_Pumpe | Fachmann | — | 0 … 1 | — |
| Mischkreispumpe 1 Puls-Einzeit (SP44) | MKP1_Puls_ein (Sec) | Fachmann | s | 0 … 600 | — |
| Mischkreispumpe 1 Puls-Auszeit (SP45) | MKP1_Puls_aus (Sec) | Fachmann | s | 0 … 10800 | — |
| Mischkreispumpe 1 Vorlaufzeit (SP46) | MKP1_Vorlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Mischkreispumpe 1 Nachlaufzeit (SP47) | MKP1_Nachlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Mischkreispumpe 1 Modus (SP48) | MKP1_Modus | Fachmann | — | 0 … 3 | — |
| Mischkreispumpe 1 bei EVU-Sperre (SP296) † | MKP1 bei EVU-Sperre | Fachmann | — | 0 … 1 | — |
| Mischkreispumpe 1 abhängig von WW-Anforderung (SP297) † | MKP1 WW-Anforderungsabhaengig | Fachmann | — | 0 … 1 | — |
| Mischkreispumpe 1 im Kühlbetrieb (SP389) † | MKP1 im Kuehlbetrieb | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Mischerpumpe 2 · S. 54

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischerkreis 2 Pumpenstatus (MP71) | MKR2_Pumpe | Fachmann | — | 0 … 1 | — |
| Mischkreispumpe 2 bei EVU-Sperre (SP298) † | MKP2 bei EVU-Sperre | Fachmann | — | 0 … 1 | — |
| Mischkreispumpe 2 abhängig von WW-Anforderung (SP299) † | MKP2 WW-Anforderungsabhaengig | Fachmann | — | 0 … 1 | — |
| Mischkreispumpe 2 Puls-Einzeit (SP316) | MKP2_Puls_ein (Sec) | Fachmann | s | 0 … 600 | — |
| Mischkreispumpe 2 Puls-Auszeit (SP317) | MKP2_Puls_aus (Sec) | Fachmann | s | 0 … 10800 | — |
| Mischkreispumpe 2 Vorlaufzeit (SP318) | MKP2_Vorlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Mischkreispumpe 2 Nachlaufzeit (SP319) | MKP2_Nachlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Mischkreispumpe 2 Modus (SP320) | MKP2_Modus | Fachmann | — | 0 … 3 | — |
| Mischkreispumpe 2 im Kühlbetrieb (SP390) † | MKP2 im Kuehlbetrieb | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Pufferpumpe · S. 54

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Pufferladepumpenstatus (MP23) | Pufferladepumpe | Fachmann | — | 0 … 1 | — |
| Pufferpumpe Vorlaufzeit (SP42) | PUP_Vorlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Pufferpumpe Nachlaufzeit (SP43) | PUP_Nachlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Pufferpumpe im Kühlbetrieb (SP265) † | PUP im Kuehlbetrieb | Fachmann | — | 0 … 1 | — |
| Pufferpumpe bei EVU-Sperre (SP301) † | PUP bei EVU-Sperre | Fachmann | — | 0 … 1 | — |
| Pufferpumpe – Puls ein (SP433) † | PUP_Puls_ein (sec) | Fachmann | — | 0 … 600 | — |
| Pufferpumpe – Puls aus (SP434) † | PUP_Puls_aus (sec) | Fachmann | — | 0 … 10800 | — |
| Pufferpumpe – Modus (SP435) † | PUP_Modus | Fachmann | — | 0 … 2 | — |

## Gesamtdaten › Ein-/Ausgänge › Pumpe Ext. · S. 54

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Externe Pumpe (MP28) | Externe Pumpe | Fachmann | — | 0 … 1 | — |
| Externe Pumpe bei EVU-Sperre (SP303) † | ExtP bei EVU-Sperre | Fachmann | — | 0 … 1 | — |
| Externe Pumpe Vorlaufzeit (SP304) | ExtP_Vorlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |
| Externe Pumpe Nachlaufzeit (SP305) | ExtP_Nachlaufzeit (Sec) | Fachmann | s | 0 … 10800 | — |

## Gesamtdaten › Ein-/Ausgänge › Solarpumpe 1/2 · S. 54

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Solarpumpe Warmwasser (MP45) | Solar_Pumpe WW | Fachmann | — | 0 … 1 | — |
| Solarpumpe Puffer (MP46) | Solar_Pumpe Puffer | Fachmann | — | 0 … 1 | — |
| Solar – Impulsdauer EIN (SP275) † | Solar Puls_ein (Sec) | Fachmann | — | 0 … 600 | — |
| Solar – Impulsdauer AUS (SP276) † | Solar Puls_aus (Sec) | Fachmann | — | 0 … 10800 | — |

## Gesamtdaten › Ein-/Ausgänge › Zirk.-pumpe · S. 54

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Warmwasser-Zirkulationspumpe (MP29) | Zirkulationspumpe WW | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Mischer 1/2 · S. 55

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischerkreis 1 Stellposition (MP67) | MKR1_Stellposition | Fachmann | — | 0.0 … 100.0 | — |
| Mischerkreis 1 Sollstellposition (MP68) | MKR1_StellSollPos | Fachmann | — | 0 … 100 | — |
| Mischerkreis 2 Stellposition (MP73) | MKR2_Stellposition | Fachmann | — | 0.0 … 100.0 | — |
| Mischerkreis 2 Sollstellposition (MP74) | MKR2_StellSollPos | Fachmann | — | 0 … 100 | — |
| Mischkreis 1 Stellzeit (SP220) | MKR1 Stellzeit | Fachmann | — | 50 … 500 | — |
| Mischkreis 2 Stellzeit (SP243) | MKR2 Stellzeit | Fachmann | — | 50 … 500 | — |

## Gesamtdaten › Ein-/Ausgänge › Pumpenparameter · S. 55

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Puffer-Abschalthysterese (SP28) | Pu_AbsHysterese | Fachmann | K | 1 … 10 | — |
| Puffer-Abschalttemperatur (SP29) | Pu_AbsTemp | Fachmann | — | 0 … 20 | — |
| Wartungslaufdauer aller Pumpen (SP30) | Wartungslaufdauer alle Pumpen | Fachmann | — | 0 … 180 | — |
| Wartungslauftag aller Pumpen (SP31) | Wartungslauftag alle Pumpen | Fachmann | — | 0 … 6 | — |
| Wartungslaufzeit aller Pumpen (SP32) | Wartungslaufzeit alle Pumpen | Fachmann | — | 0 … 23 | — |

## Gesamtdaten › Ein-/Ausgänge › Ventile und Heizung · S. 55

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Kurbelgehäuseheizung (MP26) | Carterheizung | Fachmann | — | 0 … 1 | — |
| Umschaltventil passive Kühlung (MP27) | Kuehlen UmV Passiv | Fachmann | — | 0 … 1 | — |
| Vierwegeventil Luftwärmepumpe (MP32) | Vierwegeventil Luft | Fachmann | — | 0 … 1 | — |

## Gesamtdaten › Ein-/Ausgänge › Verdichter · S. 55

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Verdichterstatus (MP30) | Verdichter | Fachmann | — | 0 … 1 | — |
| Verdichter – Ölsumpftemperatur-Grenzwert (SP235) † | Verdichter-Oelsumpftemp.GW | Fachmann | — | 0 … 30 | — |
| Verdichter – Ölsumpf-Temperaturdifferenz (SP292) † | Verdichter-Oelsumpf dT | Fachmann | — | 2 … 10 | — |

## Gesamtdaten › Ein-/Ausgänge › Externe Anforderung · S. 56

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Externe Anforderung – Verzögerung (SP306) † | Ext.Anf.Verz.-zeit | Fachmann | — | 0 … 10800 | — |
| Externe Anforderung – maximale Rücklauftemperatur (SP405) † | Externe Anforderung RLTmax | Fachmann | — | 10 … 50 | — |
| Externe Anforderung – Rücklaufhysterese (SP406) † | Externe Anforderung RLThys | Fachmann | — | 1 … 5 | — |

## Gesamtdaten › Ein-/Ausgänge › Vortexsensoren · S. 56

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Primärdurchfluss (MP104) | flow_pri (l/m) | Fachmann | L/min | 0 … 10000 | — |
| Sekundärdurchfluss (MP105) | flow_sec (l/m) | Fachmann | L/min | 0 … 10000 | — |
| Frischwasserpumpen-Durchfluss (MP113) | flow_fwp (l/m) | Fachmann | L/min | 0 … 10000 | — |
| Vortextyp – primär (SP424) † | Vortextype (pri) | Fachmann | — | 0 … 4 | — |
| Vortextyp – sekundär (SP425) † | Vortextype (sec) | Fachmann | — | 0 … 4 | — |
| Vortextyp – FWP (SP462) † | Vortextype (fwp) | Fachmann | — | 0 … 4 | — |

## Gesamtdaten › DSI › Exp. Ventil › HG Sollkurve · S. 57

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| EXV – maximale Heißgas-Sollwertdifferenz (SP15) † | EXV HGSoll_diff_max | Fachmann | — | 10 … 40 | — |
| EXV – minimale Heißgas-Sollwertdifferenz (SP16) † | EXV HGSoll_diff_min | Fachmann | — | 10 … 30 | — |
| EXV – maximale Kondensationstemperatur (SP17) † | EXV KondTemp_max | Fachmann | — | 30 … 60 | — |
| EXV – minimale Kondensationstemperatur (SP18) † | EXV KondTemp_min | Fachmann | — | 10 … 30 | — |

## Gesamtdaten › DSI › Exp. Ventil › Parameter · S. 57

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Expansionsventil (MP51) | Expansionsventil | Fachmann | — | 0.0 … 100.0 | — |
| Expansionsventil PID Proportionalanteil (SP19) | EXV Regler PID_P_Kp | Fachmann | — | 0 … 10000 | — |
| Expansionsventil PID Nachstellzeit (SP20) | EXV Regler PID_I_Tn(sec) | Fachmann | s | 0 … 30000 | — |
| Expansionsventil PID Vorhaltezeit (SP21) | EXV Regler PID_D_Tv (sec) | Fachmann | s | 0 … 1000 | — |
| EXV – PID-Regler Minimum (SP23) † | EXV Regler PID_min (%) | Fachmann | — | 0 … 80 | — |
| EXV – Einspritzzeit (SP24) † | EXV Einspritzzeit (sec) | Fachmann | — | 0 … 100 | — |
| EXV – Vorregelzeit (SP26) † | EXV Vorregelzeit (sec) | Fachmann | — | 70 … 1000 | — |
| EXV – Vorregelwert (SP27) † | EXV Vorregelwert (%) | Fachmann | — | 10 … 100 | — |
| EXV Schrittzeit (SP336) | Exv_Steptime (ms) | Fachmann | ms | 7 … 50 | — |

## 2. Stufe › 2. Stufe Ext. · S. 58

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| 2. Stufe EXT – Außentemperaturgrenze Parallelbetrieb (SP408) † | 2.Stufe EXT Paralell Gw.AT | Fachmann | — | -15 … 40 | — |
| 2. Stufe EXT – Verzögerung (SP409) † | 2.Stufe EXT Zeitverz. (Sec) | Fachmann | — | 0 … 36000 | — |
| 2. Stufe EXT – Schalthysterese (SP410) † | 2.Stufe EXT Schalthysterese | Fachmann | — | 1 … 10 | — |
| 2. Stufe EXT – Solldifferenz (SP411) † | 2.Stufe EXT Solldifferenz | Fachmann | — | 0 … 10 | — |
| 2. Stufe EXT – Gesamtdifferenz (SP412) † (?) | 2.Stufe EXT Gesamtdifferenz | Fachmann | — | — | — |
| 2. Stufe EXT – Außentemperatur-Hysterese (SP413) † | 2.Stufe EXT AT Hysterese | Fachmann | — | 1 … 10 | — |
| 2. Stufe EXT – Außentemperaturgrenze Alternativbetrieb (SP414) † | 2.Stufe EXT Alternativ Gw.AT | Fachmann | — | -15 … 40 | — |

## 2. Stufe › 2. Stufe HKR · S. 58

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| 2. Stufe HKR – Außentemperaturgrenze Parallelbetrieb (SP54) † | 2.Stufe HKR Paralell Gw.AT | Fachmann | — | -15 … 40 | — |
| 2. Stufe HKR – Verzögerung (SP55) † | 2.Stufe HKR Zeitverz. (Sec) | Fachmann | — | 0 … 36000 | — |
| 2. Stufe HKR – Schalthysterese (SP56) † | 2.Stufe HKR Schalthysterese | Fachmann | — | 1 … 10 | — |
| 2. Stufe HKR – Solldifferenz (SP57) † | 2.Stufe HKR Solldifferenz | Fachmann | — | 0 … 10 | — |
| 2. Stufe HKR – Gesamtdifferenz (SP58) † (?) | 2.Stufe HKR Gesamtdifferenz | Fachmann | — | — | — |
| 2. Stufe HKR – Außentemperatur-Hysterese (SP59) † | 2.Stufe HKR AT Hysterese | Fachmann | — | 1 … 10 | — |
| 2. Stufe HKR – Außentemperaturgrenze Alternativbetrieb (SP60) † | 2.Stufe HKR Alternativ Gw.AT | Fachmann | — | -15 … 40 | — |

## 2. Stufe › 2. Stufe WW · S. 58

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| 2. Stufe WW – Außentemperaturgrenze Parallelbetrieb (SP62) † | 2. Stufe WW Paralell Gw.AT | Fachmann | — | -15 … 40 | — |
| 2. Stufe WW – Verzögerung (SP63) † | 2. Stufe WW Zeitverz. (Sec) | Fachmann | — | 0 … 36000 | — |
| 2. Stufe WW – Schalthysterese (SP64) † | 2. Stufe WW Schalthysterese | Fachmann | — | 1 … 10 | — |
| 2. Stufe WW – Solldifferenz (SP65) † | 2. Stufe WW Solldifferenz | Fachmann | — | 0 … 10 | — |
| 2. Stufe WW – Gesamtdifferenz (SP66) † (?) | 2. Stufe WW Gesamtdifferenz | Fachmann | — | — | — |
| 2. Stufe WW – Außentemperatur-Hysterese (SP67) † | 2. Stufe WW AT Hysterese | Fachmann | — | 1 … 10 | — |
| 2. Stufe WW – Außentemperaturgrenze Alternativbetrieb (SP68) † | 2. Stufe WW Alternativ Gw.AT | Fachmann | — | -15 … 40 | — |
| Legionellenschutz Betriebsart (SP360) | Legionellenschutz | Fachmann | — | 0 … 2 | — |

## Störungen › Akt. Störung · S. 58

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Störungsstatus (MP31) | Stoerung | Fachmann | — | 0 … 1 | — |

## Effizienz › Energiewerte · S. 59

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmemenge Heizung (MP52) | WMZ_Heizung (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| Strommenge Heizung (MP53) | Stromz_Heizung (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| Wärmemenge Brauchwasser (MP54) | WMZ_Brauchwasser (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| Strommenge Brauchwasser (MP55) | Stromz_Brauchwasser (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| Leistungszahl COP (MP92) | COP | Standard | — | 0.0 … 10.0 | — |

## Effizienz › Energiezähler · S. 59

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmemengenzähler Durchfluss (MP85) | WMZ_Durchfluss | Standard | — | 0 … 1000000000 | — |
| Wärmemengenzähler Eintrittstemperatur (MP86) | WMZ_Temp. Ein. | Standard | °C | 0.00 … 100.00 | — |
| Wärmemengenzähler Austrittstemperatur (MP87) | WMZ_Temp. Aus. | Standard | °C | 0.00 … 100.00 | — |
| Thermische Leistung (MP89) | WMZ_Leistung (kW) | Standard | kW | -141006544.0 … 141006544.0 | — |

## Effizienz › Parameter · S. 59

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmemengenzählungsfaktor (SP149) | Z WM_Zaehlung Faktor | Fachmann | — | 0 … 6 | — |
| Stromzählungsfaktor (SP150) | Z Stromzaehlung Faktor | Fachmann | — | 0 … 6 | — |
| Effizienz zurücksetzen (SP286) | Reset Effizienz | Fachmann | — | 0 … 1 | — |
| Wärmemengenzähler Offset (SP400) | WMZ kWh Offset | Fachmann | kWh | -500 … 500 | — |

## Effizienz › Stromzähler · S. 59

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Spannung L1-N (MP76) | Volt L1-N | Standard | V | 0.0 … 250.0 | — |
| Spannung L2-N (MP77) | Volt L2-N | Standard | V | 0.0 … 250.0 | — |
| Spannung L3-N (MP78) | Volt L3-N | Standard | V | 0.0 … 250.0 | — |
| Strom L1 (MP79) | Strom L1 | Standard | A | 0.0 … 100.0 | — |
| Strom L2 (MP80) | Strom L2 | Standard | A | 0.0 … 100.0 | — |
| Strom L3 (MP81) | Strom L3 | Standard | A | 0.0 … 100.0 | — |
| Netzfrequenz (MP82) | Netzfrequenz | Standard | Hz | 0.0 … 60.0 | — |
| Elektrische Leistung (MP83) | Stromz_Leistung (W): | Standard | W | 0.0 … 100000.0 | — |

## Entstörung · S. 59

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Entstörung (SP14) | Entstoerung | Eingeschränkt | — | 0 … 1 | — |

## Modem · S. 60

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Rückruferlaubnis (SP2) † | Rueckruferlaubnis | Fachmann | — | 0 … 1 | — |
| Lebenszeichen – Intervall (SP252) † | Int. Lebenszeichen (s) | Fachmann | — | 300 … 610000 | — |
| Modeminitialisierung 24 h (SP418) † | Modem Init 24h | Fachmann | — | 0 … 64 | — |

## 2. Stufe › Sperre · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| 2. Stufe bei EVU (SP385) † | 2.Stufe bei EVU | Eingeschränkt | — | 0 … 1 | — |

## Betriebsstunden › Abtauung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Aktuelle Abtaulaufzeit (SP144) | BSZ Abtau aktuelle Laufzeit | Offen | — | 0 … 999999 | — |
| Abtaubetriebsstunden (SP188) | BSZ Abtau Betriebsstunden | Offen | h | 0 … 999999 | — |
| Abtauschaltungen (SP189) | BSZ Abtau Schaltungen | Offen | — | 0 … 999999 | — |

## Betriebsstunden › Jahreszähler · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| S_BSZ – Startzeit (SP395) † (?) | S_BSZ Startzeit | Eingeschränkt | — | 120701 … 999000 | — |
| S_BSZ – seit Startzeit (SP396) † (?) | S_BSZ seit Startzeit | Offen | — | 0 … 999999 | — |
| S_BSZ – Jahr 1 (SP397) † (?) | S_BSZ Jahr1 | Offen | — | 0 … 999999 | — |
| S_BSZ – Jahr 2 (SP398) † (?) | S_BSZ Jahr2 | Offen | — | 0 … 999999 | — |

## Betriebsstunden › Laufzeiten · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizkreispumpe aktuelle Laufzeit (SP154) | BSZ HKP aktuelle Laufzeit | Offen | s | 0 … 999999 | — |
| Pufferpumpe aktuelle Laufzeit (SP157) | BSZ_PUP aktuelle Laufzeit | Offen | s | 0 … 999999 | — |
| Mischkreispumpe 1 aktuelle Laufzeit (SP160) | BSZ_MKP1 aktuelle Laufzeit | Offen | s | 0 … 999999 | — |
| Wärmequelle aktuelle Laufzeit (SP163) | BSZ EQ aktuelle Laufzeit | Offen | s | 0 … 999999 | — |
| Brauchwasservorrang aktuelle Laufzeit (SP166) | BSZ WWV aktuelle Laufzeit | Offen | s | 0 … 999999 | — |
| Brauchwasser-Zirkulationspumpe aktuelle Laufzeit (SP169) | BSZ ZIPWW aktuelle Laufzeit | Offen | — | 0 … 999999 | — |
| Aktuelle Verdichterlaufzeit (SP174) | BSZ Verdichter akt. Laufzeit | Offen | — | 0 … 999999 | — |
| 2. Stufe – aktuelle Laufzeit (SP179) † | BSZ 2.Stufe akt. Laufzeit | Offen | — | 0 … 999999 | — |
| Externe Pumpe – aktuelle Laufzeit (SP253) † | BSZ EXTP aktuelle Laufzeit | Offen | — | 0 … 999999 | — |
| Solarpumpe 1 aktuelle Laufzeit (SP278) | Solar BSZ P1 aktuelle Laufzeit | Offen | — | 0 … 999999 | — |
| Solarpumpe 2 aktuelle Laufzeit (SP281) | Solar BSZ P2 aktuelle Laufzeit | Offen | — | 0 … 999999 | — |
| Mischkreispumpe 2 aktuelle Laufzeit (SP322) | BSZ_MKP2 aktuelle Laufzeit | Offen | — | 0 … 999999 | — |

## Effizienz › Gesamtzähler · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Strommenge gesamt (MP75) | Stromz_Gesamt (kWh): | Offen | kWh | 0.0 … 141006544.0 | — |
| Wärmemenge gesamt (MP84) | WMZ_Gesamt (kWh) | Offen | kWh | 0.0 … 141006544.0 | — |

## Effizienz › PV · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| PV-Energie (SP436) | PV_Energie | Offen | — | 0 … 1 | — |

## Gesamtdaten › Abtauung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Abtauzustand (MP106) | Abtauung State | Offen | — | 0 … 100 | — |
| Abtaufreigabetemperatur Verdampfung (SP140) | Abtaufreigabetemp. Verdampfung | Eingeschränkt | — | -10 … 5 | — |
| Maximale Abtauzeit (SP142) | Abtauzeit maximal | Eingeschränkt | — | 600 … 1800 | — |
| Abtaufreigabeverzögerung (SP143) | Abtaufreigabeverz.(Min) | Eingeschränkt | min | 1 … 120 | — |
| Abtaugrenze – Differenz Lufteintritt/Verdampfung (SP145) † | Abtaudiff. Luftein_Verdampf.GW | Offen | — | 1.0 … 30.0 | — |
| Dauer des letzten Abtauvorgangs (SP146) | Abtauzeit_letzter Vorgang | Offen | — | — | — |
| Abtauendtemperatur Kondensation (SP148) | Abtauendtemp. Kondensation | Eingeschränkt | — | 5 … 25 | — |
| Abtauung – minimale Rücklauftemperatur (SP195) † | Abtau RLTmin | Offen | — | 10 … 30 | — |
| Abtauung – Rücklauftemperatur-Hysterese (SP196) † | Abtau RLThys | Offen | — | 1 … 10 | — |
| Abtaudifferenz bei −15 °C – unterer Grenzwert (SP197) † | Abtaudiff.bei -15C (uGw) | Offen | — | 1 … 15 | — |
| Abtaudifferenz bei 7 °C – oberer Grenzwert (SP198) † | Abtaudiff.bei  7C (oGw) | Offen | — | 5 … 20 | — |
| Abtaueinleitung (SP255) † | Abtaueinleitung | Eingeschränkt | — | 0 … 1 | — |
| Abtauung – Grenzwert Rücklauf/Vorlauf-Differenz BWP (SP302) † (?) | Abtau RL_VLdT_GW_BWP | Offen | — | 1.0 … 20.0 | — |
| Mindest-Abtaufreigabeverzögerung (SP326) | Mindest-Abtaufreigabeverz.(Min | Eingeschränkt | min | 1 … 45 | — |
| Verdichter – Einschaltverzögerung beim Abtauen (SP337) † | Verd.Abtau Einschaltvz.(Sec) | Offen | — | 0 … 10800 | — |
| Abtauung – minimale WW-Rücklauftemperatur (SP382) † | Abtau RLTmin_WW | Offen | — | 10 … 30 | — |
| Abtauung – Vorlaufzeit (SP383) † | Abtau Vorlaufzeit (Sec) | Offen | — | 1 … 240 | — |
| Abtauverzögerung (SP384) † | Abtauverz.(sec) | Offen | — | 0 … 120 | — |
| Abtauung – EXV-Start ND max. (SP387) † | Abtau Exv Start_NDmax(bar) | Eingeschränkt | — | 5 … 15 | — |
| Abtauung – Vorregelzeit (SP442) † | Abtauung Vorregelzeit (sec) | Offen | — | 10 … 1000 | — |
| Abtauung – Vorregelwert (SP443) † | Abtauung Vorregelwert (%) | Offen | — | 10 … 100 | — |
| Abtauung – KUEV-Differenzdruck (SP446) † | Abtauung KUEV pdiff(bar) | Eingeschränkt | — | 0.0 … 20.0 | — |

## Gesamtdaten › DSI › EXV · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heißgas-Solltemperatur (MP58) | Heissgassollwert | Offen | °C | 0.0 … 130.0 | — |
| Maximaler Enddifferenzdruck (SP22) † | max_End_Differenzdruck | Eingeschränkt | — | 0 … 50 | — |
| EXV – Offset bei Drehzahl 0 % (SP309) † (?) | EXV offset bei n_0% (%) | Eingeschränkt | — | -50 … 0 | — |
| EXV – Offset 0 bei Drehzahl n (SP310) † (?) | EXV offset_0 bei n (%) | Eingeschränkt | — | 0 … 50 | — |
| Maximaler Startdifferenzdruck (SP344) † | max_Start_Differenzdruck | Eingeschränkt | — | 1 … 40 | — |
| EXV – Fehler 100 % (SP376) † (?) | EXV Fehler 100% (min) | Eingeschränkt | — | 0 … 100 | — |

## Gesamtdaten › Differenzen · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hochdruck-Niederdruck-Differenz (MP59) | Druckdifferenz HD_ND | Offen | bar | -10.0 … 50.0 | — |
| Temperaturdifferenz Energiequelle (MP60) | EQ_Temp.differenz | Offen | K | -10.0 … 50.0 | — |
| Temperaturdifferenz Lufteintritt/Verdampfung (MP61) | Abtau Luftein_Verdampf_diff. | Offen | K | -20.0 … 50.0 | — |
| Temperaturdifferenz Vorlauf/Rücklauf (MP62) | VL_RL_Temp.diff. | Offen | K | -20.0 … 50.0 | — |

## Gesamtdaten › Kühlen › EQ-Pumpe · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmequellenpumpe Minimum (SP353) | KUE_EQP Min (%) | Eingeschränkt | % | 0 … 100 | — |
| Wärmequellenpumpe Kühlung PID Proportionalanteil (SP448) | KUE_EQP PID_P | Offen | — | 0 … 10000 | — |
| Wärmequellenpumpe Kühlung PID Nachstellzeit (SP449) | KUE_EQP PID_I_Tn (sec) | Offen | s | 0 … 30000 | — |
| Wärmequellenpumpe Kühlung PID Vorhaltezeit (SP450) | KUE_EQP PID_D_Tv (sec) | Offen | s | 0 … 1000 | — |
| Wärmequellenpumpe Maximum (SP451) | KUE_EQP Max (%) | Offen | % | 0 … 100 | — |

## Gesamtdaten › Kühlventil · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Kühlventil (MP103) | Kuehlventil | Offen | — | 0.0 … 100.0 | — |
| Kühlen – SG-Solldifferenz (SP349) † (?) | KUE SG Solldiff(K) | Offen | — | 0 … 20 | — |
| Kühlen – Differenzdruck-Sollwert (SP404) † | Soll p-diff bei Kuehlen | Offen | — | 0.0 … 10.0 | — |
| KUEVmax PID Proportionalanteil (SP419) | KUEVmax PID_P | Offen | — | 0 … 10000 | — |
| KUEVmax PID Nachstellzeit (SP420) | KUEVmax PID_I_Tn (sec) | Offen | s | 0 … 30000 | — |
| KUEVmax PID Vorhaltezeit (SP421) | KUEVmax PID_D_Tv (sec) | Offen | s | 0 … 1000 | — |
| KUEV – Minimum (SP422) † | KUEV min(%) | Offen | — | 0 … 80 | — |
| KUEV – Differenzdruck (SP423) † | KUEV pdiff(bar) | Offen | — | 0.0 … 20.0 | — |
| KUEV – Vorregelzeit (SP426) † | KUEV Vorregelzeit (sec) | Offen | — | 10 … 1000 | — |
| KUEV – Vorregelwert (SP427) † | KUEV Vorregelwert (%) | Offen | — | 10 … 100 | — |
| KUEV PID Proportionalanteil (SP439) | KUEV PID_P | Offen | — | 0 … 10000 | — |
| KUEV PID Nachstellzeit (SP440) | KUEV PID_I_Tn (sec) | Offen | s | 0 … 30000 | — |
| KUEV PID Vorhaltezeit (SP441) | KUEV PID_D_Tv (sec) | Offen | s | 0 … 1000 | — |

## Gesamtdaten › Pumpen und Ausgänge · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Analogausgang 3 Warmwasser (MP112) | AO3 WW | Offen | — | 0 … 100 | — |
| Externe Anforderung – VNG (SP141) † (?) | Externe Anforderung VNG | Offen | — | 0 … 1 | — |
| Lüfterverzögerung (SP338) † | Luefterverz.(sec) | Offen | — | 0 … 90 | — |
| WWP invertiert (SP461) † (?) | WWP invertiert | Eingeschränkt | — | 0 … 1 | — |

## Gesamtdaten › Systemdiagnose · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| ModStatus (Kodierung offen) (MP40) | ModStatus | Offen | — | 0 … 7 | — |
| DIP-Schalter (Kodierung offen) (MP42) | DIP_SW | Offen | — | 0 … 255 | — |
| KKM-Flag (Bedeutung offen) (MP111) | KKM_flg | Offen | — | 0 … 32768 | — |
| TBF-Bit (SP1) † (?) | TBF_BIT | Eingeschränkt | — | 0 … 1 | — |
| Initialisierung (SP8) | Initialisieren | Eingeschränkt | — | 0 … 1 | — |
| Firmwarekennung (SP9) | 3.1.5 | Offen | — | — | — |
| Reglerfeld F (SP151) † (?) | F | Offen | — | — | — |
| KKM-Version (SP463) | KKM_Version | Offen | — | — | — |

## Gesamtdaten › Verdichter › Drehzahl · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Verdichter-Anfangsdrehzahl bei Heizanforderung (SP212) | n_0 bei Heizanforderung(%) | Eingeschränkt | % | 0 … 70 | — |
| Drehzahl – Steigung (SP257) † | n_Steigung (ppm) | Offen | — | 1 … 100 | — |
| Verdichtermodulation Regelabweichung Heizkreis (SP335) | n Regelabweichung_HK(%) | Eingeschränkt | % | 0 … 100 | — |
| Drehzahlrampe (SP380) † | n_Rampe (ppm) | Offen | — | 1 … 32000 | — |
| Externer Drehzahlsollwert (SP452) † (?) | n-Soll Extern | Eingeschränkt | — | 0 … 1 | — |
| n1 – Vorlaufzeit (SP457) † (?) | n1 Vorlaufzeit | Offen | — | 60 … 900 | — |

## Gesamtdaten › Verdichter › Fehler · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Letzter Op-Fehler (MP93) | OpFault last | Offen | — | 0 … 32768 | — |
| Op-Fehler 5 (MP97) | OpFault 5 | Offen | — | 0 … 32768 | — |
| Op-Fehler 6 (MP98) | OpFault 6 | Offen | — | 0 … 32768 | — |
| Op-Fehler 7 (MP99) | OpFault 7 | Offen | — | 0 … 32768 | — |
| Op-Fehler 8 (MP100) | OpFault 8 | Offen | — | 0 … 32768 | — |
| Op-Fehler 9 (MP101) | OpFault 9 | Offen | — | 0 … 32768 | — |
| Op-Fehler 10 (MP102) | OpFault 10 | Offen | — | 0 … 32768 | — |
| Op-Fehler 2 (MP108) | OpFault 2 | Offen | — | 0 … 32768 | — |
| Op-Fehler 3 (MP109) | OpFault 3 | Offen | — | 0 … 32768 | — |
| Op-Fehler 4 (MP110) | OpFault 4 | Offen | — | 0 … 32768 | — |

## Gesamtdaten › Verdichter › Status · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| OpVerdichter (Kodierung offen) (MP91) | OpVerdichter | Offen | — | 0 … 10 | — |
| OpStatus (Kodierung offen) (MP107) | OpStatus | Offen | — | 0 … 32768 | — |
| Verdichterstatus (SP10) | Verdichter_Status | Offen | — | 0 … 11 | 0 = Aus oder Sperrzeit · 3 = Kompressoraufheizung oder Voreinspritzung · 6 = Umwälzpumpenvorlauf · 7 = Start oder Vorregelung · 9 = Lauf oder Absaugen · 10 = Nachlauf |
| Aktuelle Verdichterlaufzeit (SP11) | Verdichter laeuft seit | Eingeschränkt | s | 10 … 100000 | — |
| Verdichtereinschaltverzögerung (SP12) | Verdichter Einschaltverz.(sec) | Eingeschränkt | s | 0 … 10800 | — |

## Grundbedienung › Anforderung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Warmwasservorrang (MP25) | Warmwasservorrang | Offen | — | 0 … 1 | — |
| Anforderung zweite Stufe (MP49) | Anforderung 2.Stufe | Offen | — | 0 … 100 | — |
| Verdichteranforderung (MP56) | Verdichteranforderung | Offen | — | 0 … 5 | 0 = Keine Anforderung · 1 = Kühlen · 2 = Heizen · 3 = Warmwasser · 4 = Extern · 5 = AH_ZP |

## Heizkreis › Ausheizen · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Ausheizprogramm – Aufheizzähler (SP269) † | Ausheizprog AufheizCounter | Offen | — | — | — |

## Heizkreis › Regelung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heizkreis-Solltemperatur (MP57) | HKR_Sollwert | Offen | °C | 5.0 … 55.0 | — |
| Heizkreis – Sollhysterese uHGmin (SP256) † (?) | HKR Soll_Hys_uHGmin | Offen | — | -20 … -5 | — |
| Heizungs-Offset (SP437) | HZ_Offset | Eingeschränkt | — | 0 … 10 | — |

## Mischer 1 › Regelung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischerkreis 1 Solltemperatur (MP66) | MKR1_Sollwert | Offen | °C | 5.0 … 45.0 | — |
| Mischkreis 1 Sollwert-ZP-Korrektur (SP201) | MKR1 Soll_ZP_Korr | Offen | — | 0 … 10 | — |
| Mischkreis 1 – Heizoffset (SP453) † | MKR1 HZ_Offset | Offen | — | 0 … 10 | — |

## Mischer 2 › Regelung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Mischerkreis 2 Solltemperatur (MP72) | MKR2_Sollwert | Offen | °C | 5.0 … 45.0 | — |
| Mischkreis 2 Sollwert-ZP-Korrektur (SP224) | MKR2 Soll_ZP_Korr | Offen | — | 0 … 10 | — |
| Mischkreis 2 – Heizoffset (SP455) † | MKR2 HZ_Offset | Offen | — | 0 … 10 | — |

## Schutzfunktionen › Druckdifferenz · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hoch-/Niederdruckdifferenz Grenzwert (SP115) | HD_ND Diff. Grenzwert | Eingeschränkt | bar | -20.0 … 20.0 | — |
| Hoch-/Niederdruckdifferenz Hysterese (SP116) | HD_ND Diff. Hysterese | Eingeschränkt | bar | 1.0 … 10.0 | — |
| Hoch-/Niederdruckdifferenz Ansprechverzögerung (SP117) | HD_ND Anspr.verz.Zeit (Sec) | Eingeschränkt | s | 0 … 300 | — |
| Hoch-/Niederdruckdifferenz Einschaltverzögerung (SP118) | HD_ND Diff.Einschaltverz.(Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Hoch-/Niederdruckdifferenz Fehlerwiederholungen (24 h) (SP119) | HD_ND Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › EQ Austritt · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmequellenaustritt Grenzwert (SP130) | EQ Aus. Minimaltemp. (K) | Eingeschränkt | — | -10 … 10 | — |
| Wärmequellenaustritt Hysterese (SP131) | EQ Aus. Hysterese (K) | Eingeschränkt | K | 1.0 … 10.0 | — |
| Wärmequellenaustritt Ansprechverzögerung (SP132) | EQ Aus. Anspr.verz.Zeit (Sec) | Eingeschränkt | s | 0 … 300 | — |
| Wärmequellenaustritt Einschaltverzögerung (SP133) | EQ Aus. Einschaltverz. (Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Wärmequellenaustritt Fehlerwiederholungen (24 h) (SP134) | EQ Aus. Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › EQ Differenz · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmequellen-Temperaturdifferenz Grenzwert (SP125) | EQ Diff. Maximaltemp. (K) | Eingeschränkt | K | -10 … 20 | — |
| Wärmequellen-Temperaturdifferenz Hysterese (SP126) | EQ Diff. Hysterese Max. (K) | Eingeschränkt | K | 1.0 … 10.0 | — |
| Wärmequellen-Temperaturdifferenz Ansprechverzögerung (SP127) | EQ Diff. Anspr.verz.Zeit (Sec) | Eingeschränkt | s | 0 … 300 | — |
| Wärmequellen-Temperaturdifferenz Einschaltverzögerung (SP128) | EQ Diff. Einschaltverz. (Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Wärmequellen-Temperaturdifferenz Fehlerwiederholungen (24 h) (SP129) | EQ Diff. Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › EQ Motorschutz · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Wärmequellen-Motorschutz Ansprechverzögerung (SP97) | EQ MS Anspr.verz.Zeit (sec) | Eingeschränkt | s | 0 … 300 | — |
| Wärmequellen-Motorschutz Einschaltverzögerung (SP98) | EQ MS Einschaltverz. (sec) | Eingeschränkt | s | 0 … 10800 | — |
| Wärmequellen-Motorschutz Fehlerwiederholungen (24 h) (SP99) | EQ MS Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Frequenzumrichter · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Frequenzumrichterfehler Ansprechverzögerung (SP377) | FU_ERR Anspr.verz.Zeit (sec) | Eingeschränkt | s | 0 … 300 | — |
| Frequenzumrichterfehler Einschaltverzögerung (SP378) | FU_ERR Einschaltverz. (sec) | Eingeschränkt | s | 0 … 10800 | — |
| Frequenzumrichterfehler Fehlerwiederholungen (24 h) (SP379) | FU_ERR Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Heißgas · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Heißgasbegrenzung Grenzwert (SP110) | HG Begrenzung Grenzwert | Eingeschränkt | °C | 90 … 130 | — |
| Heißgasbegrenzung Hysterese (SP111) | HG Begrenzung Hysterese | Eingeschränkt | K | 1.0 … 20.0 | — |
| Heißgasbegrenzung Ansprechverzögerung (SP112) | HG Begr.Anspr.verz.Zeit(Sec) | Eingeschränkt | s | 0 … 300 | — |
| Heißgasbegrenzung Einschaltverzögerung (SP113) | HG Begrenzung EinschVz.(Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Heißgasbegrenzung Fehlerwiederholungen (24 h) (SP114) | HG Begr. Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Hochdruck · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hochdrucktransmitter Grenzwert (SP100) | HD Transm. Grenzwert | Eingeschränkt | bar | 5 … 45 | — |
| Hochdrucktransmitter Hysterese (SP101) | HD Transm. Hysterese | Eingeschränkt | bar | 1.0 … 5.0 | — |
| Hochdrucktransmitter Ansprechverzögerung (SP102) | HD Transm.Anspr.verz.Zeit(sec) | Eingeschränkt | s | 0 … 300 | — |
| Hochdrucktransmitter Einschaltverzögerung (SP103) | HD Transm.Einschaltverz. (sec) | Eingeschränkt | s | 0 … 10800 | — |
| Hochdrucktransmitter Fehlerwiederholungen (24 h) (SP104) | HD Transm.Fehlerwiederh.(24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Hochdruckschalter · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Hochdruckschalter Ansprechverzögerung (SP94) | HDS Anspr.verz.Zeit (sec) | Eingeschränkt | s | 0 … 300 | — |
| Hochdruckschalter Einschaltverzögerung (SP95) | HDS Einschaltverz. (sec) | Eingeschränkt | s | 0 … 10800 | — |
| Hochdruckschalter Fehlerwiederholungen (24 h) (SP96) | HDS Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Kondensation · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Kondensationstemperatur Grenzwert (SP135) | KondTemp Grenzwert (C) | Eingeschränkt | °C | 10 … 80 | — |
| Kondensationstemperatur Hysterese (SP136) | KondTemp Hysterese (h) | Eingeschränkt | — | 1.0 … 10.0 | — |
| Kondensationstemperatur Ansprechverzögerung (SP137) | KondTemp Anspr.Verz.Zeit(Sec) | Eingeschränkt | s | 0 … 300 | — |
| Kondensationstemperatur Einschaltverzögerung (SP138) | KondTemp Einschaltverz.(Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Kondensationstemperatur Fehlerwiederholungen (24 h) (SP139) | KondTemp Fehlerwiederh.(24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Niederdruck · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Niederdrucktransmitter Grenzwert (SP105) | ND Transm. Grenzwert | Eingeschränkt | bar | 0.1 … 7.0 | — |
| Niederdrucktransmitter Hysterese (SP106) | ND Transm. Hysterese | Eingeschränkt | bar | 0.1 … 5.0 | — |
| Niederdrucktransmitter Ansprechverzögerung (SP107) | ND Transm.Anspr.verz.Zeit(Sec) | Eingeschränkt | s | 0 … 300 | — |
| Niederdrucktransmitter Einschaltverzögerung (SP108) | ND Transm.Einschaltverz.(Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Niederdrucktransmitter Fehlerwiederholungen (24 h) (SP109) | ND Transm.Fehlerwiederh.(24 h) | Eingeschränkt | — | 0 … 6 | — |
| NDT – Grenzwert Kühlen (SP308) † | NDT Grenzwert Kuehlen | Eingeschränkt | — | 1.0 … 10.0 | — |
| Kühlen – Niederdruckgrenzwert 2 (SP444) † | ND Gw2 Kuehlen | Eingeschränkt | — | 1.0 … 10.0 | — |
| Kühlen – Ansprechverzögerung Niederdruckgrenzwert 2 (SP445) † | ND Gw2 Kuehlen Anspr.verz.Zeit | Eingeschränkt | — | 0 … 300 | — |

## Schutzfunktionen › RL/VL Differenz · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Rücklauf-/Vorlaufdifferenz Grenzwert (SP190) | RLVL Diff. Maximaldiff. (K) | Eingeschränkt | K | 1.0 … 20.0 | — |
| Rücklauf-/Vorlaufdifferenz Hysterese (SP191) | RLVL Diff. Hysterese Max. (K) | Eingeschränkt | K | 1.0 … 10.0 | — |
| Rücklauf-/Vorlaufdifferenz Ansprechverzögerung (SP192) | RLVL Diff. Anspr.verz.Zeit (Se | Eingeschränkt | s | 0 … 300 | — |
| Rücklauf-/Vorlaufdifferenz Einschaltverzögerung (SP193) | RLVL Diff. Einschaltverz. (Sec | Eingeschränkt | s | 0 … 10800 | — |
| Rücklauf-/Vorlaufdifferenz Fehlerwiederholungen (24 h) (SP194) | RLVL Diff. Fehlerwiederh. (24  | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Regeldifferenz · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Regeldifferenz Grenzwert (SP258) | Regeldiff Grenzwert (K) | Eingeschränkt | — | 20 … 60 | — |
| Regeldifferenz Hysterese (SP259) | Regeldiff Hysterese (h) | Eingeschränkt | — | 1.0 … 10.0 | — |
| Regeldifferenz Ansprechverzögerung (SP260) | Regeldiff Anspr.Verz.Zeit(Sec) | Eingeschränkt | s | 0 … 300 | — |
| Regeldifferenz Einschaltverzögerung (SP261) | Regeldiff Einschaltverz.(Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Regeldifferenz Fehlerwiederholungen (24 h) (SP262) | Regeldiff Fehlerwiederh.(24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › SDS · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| SDS Ansprechverzögerung (SP341) | SDS Anspr.verz.Zeit (sec) | Eingeschränkt | s | 0 … 300 | — |
| SDS Einschaltverzögerung (SP342) | SDS Einschaltverz. (sec) | Eingeschränkt | s | 0 … 10800 | — |
| SDS Fehlerwiederholungen (24 h) (SP343) | SDS Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |

## Schutzfunktionen › Sauggas · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Sauggas Grenzwert (SP120) | Sauggas Grenzwert | Eingeschränkt | °C | -20 … 20 | — |
| Sauggas Hysterese (SP121) | Sauggas Hysterese | Eingeschränkt | K | 1.0 … 10.0 | — |
| Sauggas Ansprechverzögerung (SP122) | Sauggas Anspr.verz.Zeit(Sec) | Eingeschränkt | s | 0 … 300 | — |
| Sauggas Einschaltverzögerung (SP123) | Sauggas Einschaltverz. (Sec) | Eingeschränkt | s | 0 … 10800 | — |
| Sauggas Fehlerwiederholungen (24 h) (SP124) | Sauggas Fehlerwiederh. (24 h) | Eingeschränkt | — | 0 … 6 | — |
| Sauggas – Grenzwert Kühlen (SP307) † | Sauggas Grenzwert Kuehlen | Eingeschränkt | — | -20 … 20 | — |
| Sauggas – Fehlerverzögerung (SP386) † | Sauggas Fehler.verz.(Sec) | Eingeschränkt | — | 0 … 240 | — |

## Solaranlage › Pendelladung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Solar – Pendelladezeit (SP333) † | Solar Pendel Ladezeit (Min) | Offen | — | 1 … 30 | — |
| Solar – Pendelpause (SP334) † | Solar Pendel Pausezeit (Min) | Offen | — | 1 … 30 | — |

## Temperaturen › Weitere Fühler · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Temperaturfühler TF22 (Zuordnung offen) (MP10) | TF 22 | Offen | °C | -8.0 … 8.0 | — |
| TF22 – Offset (SP329) † | TF22 Offset | Eingeschränkt | — | 0 … 5 | — |

## Warmwasser › Enthitzung · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| WW Enthitzung – Heißgastemperatur-Grenzwert (SP70) † | WW Enthitzung_Hgt_Gw | Offen | — | 10 … 75 | — |

## Warmwasser › Legionellenschutz · vorläufig

| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |
|---|---|---|---|---|---|
| Legionellenschutz Dauer (SP361) | Legionellenschutz Dauer | Eingeschränkt | — | 0 … 36000 | — |
| Legionellenschutz Tag (SP362) | Legionellenschutz Tag | Eingeschränkt | — | 0 … 6 | — |
| Legionellenschutz Zeitpunkt (SP363) | Legionellenschutz Zeitpunkt | Eingeschränkt | — | 0 … 23 | — |
| Legionellenschutz Temperatur (SP364) | Legionellenschutz Temp | Eingeschränkt | °C | 30 … 70 | — |
| Legionellenschutz Laufzeit (SP365) | Legionellenschutz Laufzeit | Offen | — | 0 … 999999 | — |
| Legionellenschutz Brauchwasserzirkulation (SP366) | Legionellenschutz WW Zirk. | Eingeschränkt | — | 0 … 1 | — |
