# HaHeliotherm · Parameters by menu

[Deutsch](PARAMETER_DE.md) · [Catalogue](PARAMETERS.md)

**575 parameters** · 378 linked to menu topics · 197 provisional placements.

Search by name or code, such as **Operating mode (SP13)**. Paths start at the main menu. Pages refer to [Brötje installation manual 7709620-05](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=40) ([Schedules, p. 42](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=42)). Addresses come from the project catalogue.

**Specialist** identifies the purple read-only view. Classification is a guide. The controller may hide menus depending on equipment. The controller column preserves the original technical label.

Bounds are raw metadata from a BSW NEO 12 with DI 3.1.5. They do not authorise changes. Units are provisional. Only known steps and states are listed. A dash means information is unavailable.

† 181 terms are based on controller labels. Of these, 27 still need clarification of meaning or mapping (?).

**Schedules › Mixer 2** may be hidden at the controller when the circuit is absent. Seven identical full-day slots per day are then unused defaults. No correction is required.

On the tested BSW NEO 12 (DI 3.1.5), operating mode (SP13), circulation timer (SP51) and mixing circuit 1 party minimum flow temperature (SP250) were changed and restored through HA. Both states were checked at the controller. Its mixer display uses VL_T despite the raw RLT label. These checks do not enable writes.

## Interpreting menu entries

- Pages 43 and 52 identify menu groups. RT4 (MP19) requires mixer 2 with room unit 4 (p. 73). GTO temperature (MP96) and minimum defrost modulation (SP460) appear under compressor modulation (p. 78). These topic references do not verify device addresses.
- The heating curve on p. 45 lists the return target at 18 °C (SP80) separately from the heating limit (SP76). On the RL_T or PU_T line the target is on the right (p. 38). Identical rounded values cannot distinguish MP57 from MP66.
- On the tested unit SP11 counted up during operation and down during lockout. SP174 may update later. The source of the running timer remains unconfirmed.
- On the tested unit MP75 and MP84 matched the rounded sums for heating and hot water (p. 59). Count either the total or its components in energy reports.
- Page 74 lists annual counters for both compressor and second stage. SP395 matched the date shown in YYMMDD format. SP396 matched compressor hours accumulated since that date in one comparison. The counter identity and ordering of SP397 and SP398 remain unconfirmed.

## Basic operation · p. 41

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Main switch state (polarity unverified) (MP36) | Hauptschalter | Standard | — | 0 … 1 | — |
| Operating mode (SP13) | Betriebsart | Standard | — | 0 … 7 | 0 = Off · 1 = Automatic · 2 = Cooling · 3 = Summer mode · 4 = Continuous operation · 5 = Setback mode · 6 = Holiday mode · 7 = Party mode |

## Time programs › Party · p. 42

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating party minimum return target (SP249) | HKR Party RLT min. | Standard | °C | 20 … 40 | — |

## Time programs › Party M1 · p. 42

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 party minimum flow temperature (SP250) | MKR1 Party RLT min. | Standard | °C | 20 … 40 | — |

## Time programs › Party M2 · p. 42

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 party minimum flow temperature (SP251) | MKR2 Party RLT min. | Standard | °C | 20 … 40 | — |

## Temperatures · p. 43

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Outdoor temperature (MP0) | Temp. Aussen | Standard | °C | -20.0 … 40.0 | — |
| Domestic hot water temperature (MP2) | Temp. Brauchwasser | Standard | °C | 0.0 … 70.0 | — |
| Flow temperature (MP3) | Temp. Vorlauf | Standard | °C | 0.0 … 70.0 | — |
| Return temperature (MP4) | Temp. Ruecklauf | Standard | °C | 0.0 … 70.0 | — |
| Buffer tank temperature (MP5) | Temp. Pufferspeicher | Standard | °C | 0.0 … 70.0 | — |
| Heat source inlet temperature (MP6) | Temp. EQ_Eintritt | Standard | °C | -20.0 … 30.0 | — |
| Heat source outlet temperature (MP7) | Temp. EQ_Austritt | Standard | °C | -20.0 … 30.0 | — |
| Compressor base temperature (MP8) | Temp. Verdichterfuss | Standard | °C | -20.0 … 70.0 | — |
| Suction gas temperature (MP9) | Temp. Sauggas | Standard | °C | -20.0 … 30.0 | — |
| Fresh water actual temperature (MP11) | Temp. Frischwasser_Istwert | Standard | °C | 0.0 … 70.0 | — |
| Evaporation temperature (MP12) | Temp. Verdampfung | Standard | °C | -50.0 … 30.0 | — |
| Condensation temperature (MP13) | Temp. Kondensation | Standard | °C | -50.0 … 60.0 | — |
| Refrigerant subcooling (quantity to verify) (MP14) | Temp. KM_Unterkuehlung | Standard | — | 0.0 … 60.0 | — |
| Discharge gas temperature (MP15) | Temp. Heissgas | Standard | °C | 0.0 … 150.0 | — |
| Room sensor 1 temperature (MP16) | Temp. Raumfuehler1 | Standard | °C | 0.0 … 60.0 | — |
| Room sensor 2 temperature (MP17) | Temp. Raumfuehler2 | Standard | °C | 0.0 … 60.0 | — |
| Room sensor 3 temperature (MP18) | Temp. Raumfuehler3 | Standard | °C | 0.0 … 60.0 | — |
| Low refrigerant pressure (MP20) | Niederdruck (bar) | Standard | bar | 0.0 … 18.0 | — |
| High refrigerant pressure (MP21) | Hochdruck (bar) | Standard | bar | 0.0 … 40.0 | — |
| Solar collector temperature KT1 (MP43) | Solar KT1 | Standard | °C | -30.0 … 120.0 | — |
| Mixing circuit 1 flow temperature (MP63) | MKR1_Temp. VLT | Standard | °C | 0.0 … 70.0 | — |
| Mixing circuit 2 flow temperature (MP69) | MKR2_Temp. VLT | Standard | °C | 0.0 … 70.0 | — |

## Temperatures › Room temperature › RT4 · p. 43

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Room sensor 4 temperature (MP19) | Temp. Raumfuehler4 | Standard | °C | 0.0 … 60.0 | — |

## Operating hours › Compressor · p. 44

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Compressor start counter (MP41) | BSZ Verdichter Schaltungen | Standard | — | 0 … 999999 | — |
| Compressor operating hours for domestic hot water (SP171) | BSZ Verdichter Betriebsst. WW | Standard | h | 0 … 999999 | — |
| Compressor operating hours for heating (SP172) | BSZ Verdichter Betriebsst. HKR | Standard | h | 0 … 999999 | — |
| Total compressor operating hours (SP173) | BSZ Verdichter Betriebsst. ges | Standard | h | 0 … 999999 | — |
| Compressor start count for domestic hot water (SP375) | BSZ Verdichter Schaltung WW | Standard | — | 0 … 999999 | — |

## Operating hours › Pumps · p. 44

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating circuit pump operating hours (SP153) | BSZ HKP Betriebsstunden | Standard | h | 0 … 999999 | — |
| Heating circuit pump switching count (SP155) | BSZ HKP Schaltung | Standard | — | 0 … 999999 | — |
| Buffer pump operating hours (SP156) | BSZ_PUP Betriebsstunden | Standard | h | 0 … 999999 | — |
| Buffer pump switching count (SP158) | BSZ_PUP Schaltung | Standard | — | 0 … 999999 | — |
| Mixing circuit 1 pump operating hours (SP159) | BSZ_MKP1 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Mixing circuit 1 pump switching count (SP161) | BSZ_MKP1 Schaltung | Standard | — | 0 … 999999 | — |
| Heat source operating hours (SP162) | BSZ EQ Betriebsstunden | Standard | h | 0 … 999999 | — |
| Heat source switching count (SP164) | BSZ EQ Schaltungen | Standard | — | 0 … 999999 | — |
| Domestic hot water priority operating hours (SP165) | BSZ WWV Betriebsstunden | Standard | h | 0 … 999999 | — |
| Domestic hot water priority switching count (SP167) | BSZ WWV Schaltungen | Standard | — | 0 … 999999 | — |
| Domestic hot water circulation pump operating hours (SP168) | BSZ ZIPWW Betriebsstunden | Standard | h | 0 … 999999 | — |
| Domestic hot water circulation pump switching count (SP170) | BSZ ZIPWW Schaltungen | Standard | — | 0 … 999999 | — |
| External pump switching count (SP254) † | BSZ EXTP Schaltungen | Standard | — | 0 … 999999 | — |
| Solar pump 1 operating hours (SP277) | Solar BSZ P1 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Solar pump 1 switching count (SP279) | Solar BSZ P1 Schaltungen | Standard | — | 0 … 999999 | — |
| Solar pump 2 operating hours (SP280) | Solar BSZ P2 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Solar pump 2 switching count (SP282) | Solar BSZ P2 Schaltungen | Standard | — | 0 … 999999 | — |
| External pump operating hours (SP287) † | BSZ EXTP Betriebsstunden | Standard | — | 0 … 999999 | — |
| Mixing circuit 2 pump operating hours (SP321) | BSZ_MKP2 Betriebsstunden | Standard | h | 0 … 999999 | — |
| Mixing circuit 2 pump switching count (SP323) | BSZ_MKP2 Schaltung | Standard | — | 0 … 999999 | — |

## Operating hours › Second stage · p. 44

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Second stage DHW operating hours (SP176) † | BSZ 2.Stufe Betriebsst. WW | Standard | — | 0 … 999999 | — |
| Second stage heating circuit operating hours (SP177) † | BSZ 2.Stufe Betriebsst. HKR | Standard | — | 0 … 999999 | — |
| Second stage total operating hours (SP178) † | BSZ 2.Stufe Betriebsst. ges | Standard | — | 0 … 999999 | — |
| Second stage switching count (SP180) † | BSZ 2.Stufe Schaltungen | Standard | — | 0 … 999999 | — |

## Operating hours › Since · p. 44

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Operating hours recorded since (SP25) † | BSZ seit: | Standard | — | — | — |

## Heating circuit › Heating curve · p. 45

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating outdoor temperature limit (SP76) | HKR Heizgrenze | Standard | °C | 0 … 45 | — |
| Return target at 18 °C (SP80) | HKR RLT Soll_oHG (Heizkurve) | Standard | °C | 15.0 … 40.0 | — |
| Return target at 0 °C (SP81) | HKR RLT Soll_0 (Heizkurve) | Standard | °C | 20.0 … 50.0 | — |
| Return target at −15 °C (SP82) | HKR RLT Soll_uHG (Heizkurve) | Standard | °C | 25.0 … 60.0 | — |

## Heating circuit › Parameters · p. 45

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating circuit room target gain (SP73) | HKR Soll_RaumVerst | Specialist | — | 0.1 … 5.0 | — |
| Heating circuit target hysteresis at upper limit point (SP74) | HKR Soll_Hys_oHG | Specialist | K | 1 … 10 | — |
| Heating circuit target hysteresis at lower limit point (SP75) | HKR Soll_Hys_uHG | Specialist | K | 1 … 9 | — |
| Heating circuit outdoor temperature hysteresis (SP77) | HKR AT_Hysterese | Specialist | K | 1 … 10 | — |
| Heating circuit maximum return temperature (SP79) | HKR RLT_max | Specialist | °C | 10 … 60 | — |
| Heating after domestic hot water production (SP270) | Heizen nach WW Bereitung | Specialist | — | 0 … 2 | — |
| Heating delay after DHW production (SP328) † | Verz.Zeit Heizen nach WW (sec) | Specialist | — | 0 … 180 | — |
| M1 setpoint active (SP330) † | Sollwert M1 aktiv | Specialist | — | 0 … 1 | — |
| M2 setpoint active (SP331) † | Sollwert M2 aktiv | Specialist | — | 0 … 1 | — |

## Heating circuit › Parameters › Cooling · p. 45

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Minimum cooling return temperature (SP175) | Kuehlen RLT min. | Specialist | °C | 5 … 25 | — |
| Cooling switching hysteresis (SP266) † | Kuehlen Schalthysterese | Specialist | — | 1 … 15 | — |
| Cooling limit (SP293) | Kuehlgrenze | Specialist | — | -20 … 30 | — |
| Cooling threshold hysteresis (SP340) † | Kuehlgrenze_Hys(K) | Specialist | — | 1 … 20 | — |
| Cooling offset (SP438) | KUE_Offset | Specialist | — | 0 … 10 | — |

## Heating circuit › Screed drying · p. 45

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Screed heating status (encoding unverified) (MP44) | Ausheizstatus | Specialist | — | 0 … 3 | — |
| Screed drying initial return temperature (SP181) † | Ausheizprog. RL Starttemperatu | Specialist | — | 10 … 25 | — |
| Screed drying target return temperature (SP182) † | Ausheizprog. RL Zieltemperatur | Specialist | — | 26 … 50 | — |
| Screed drying final return temperature (SP183) † | Ausheizprog. RL Endtemperatur | Specialist | — | 10 … 25 | — |
| Screed drying heating days (SP184) † | Ausheizprog. Aufheiztage | Specialist | — | 1 … 10 | — |
| Screed drying holding days (SP185) † | Ausheizprog. Haltetage | Specialist | — | 0 … 5 | — |
| Screed drying cooling days (SP186) † | Ausheizprog. Absenktage | Specialist | — | 0 … 10 | — |
| Screed drying heating circuit (SP187) † (?) | Ausheizprog. HKR | Specialist | — | 0 … 3 | — |
| Screed drying heating days 2 (SP268) † | Ausheizprog Aufheiztage2 | Specialist | — | 1 … 10 | — |
| Screed drying delay days (SP324) † | Ausheizprog. Verz.-tage | Specialist | — | 0 … 250 | — |
| Screed drying target hysteresis (SP325) † | Ausheizprog. Sollhys. | Specialist | — | 1 … 10 | — |

## Heating circuit › Setpoint · p. 45

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating circuit room target temperature (SP69) | HKR Soll_Raum | Standard | °C | 10.0 … 25.0 | 0.5 °C |
| Heating circuit warm-up temperature offset (SP71) | HKR Aufheiztemp. (K) | Standard | K | 1 … 10 | 1 K |
| Heating circuit setback temperature offset (SP72) | HKR Absenktemp. (K) | Standard | K | -10 … -1 | 1 K |
| Heating circuit minimum return temperature (SP78) | HKR RLT_min | Specialist | °C | 5 … 45 | — |

## Hot water › Circulation · p. 46

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| DHW circulation start delay (SP49) | WW Zirk.Pumpe Sperrzeit (Sec) | Standard | s | 0 … 900 | 1 s |
| DHW circulation overrun time (SP50) | WW Zirk.Pumpe Nachl.Zeit (Sec) | Standard | s | 0 … 600 | 1 s |
| DHW circulation timer (SP51) | WW Zirk.Pumpe Schaltuhr | Standard | — | 0 … 1 | 0 = No · 1 = Yes |

## Hot water › Fresh water system · p. 46

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Fresh water flow switch (polarity unverified) (MP38) | FWS Stroemungsschalter | Specialist | — | 0 … 1 | — |
| Fresh water pump (encoding or scale unverified) (MP50) | Frischwasserpumpe | Specialist | — | 0 … 100 | — |
| Fresh water station target temperature (SP87) | FWS Zieltemp | Specialist | °C | 10 … 60 | — |
| Fresh water station pre-control value (SP88) † | FWS Vorregelwert (%) | Specialist | — | 40 … 100 | — |
| Fresh water station PID proportional gain (SP89) | FWS Regler PID_P | Specialist | — | 0 … 10000 | — |
| Fresh water station PID integral time (SP90) | FWS Regler PID_I_Tn (sec) | Specialist | s | 0 … 30000 | — |
| Fresh water station PID derivative time (SP91) | FWS Regler PID_D_Tv (sec) | Specialist | s | 0 … 1000 | — |
| Fresh water station minimum (SP92) † | FWS Min (%) | Specialist | — | 0 … 100 | — |
| Fresh water station maximum (SP93) † | FWS Max (%) | Specialist | — | 0 … 100 | — |

## Hot water › Preparation › Setpoint · p. 46

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Normal domestic hot water target (SP83) | WW Normaltemp. | Standard | °C | 10 … 75 | — |
| Minimum domestic hot water target (SP85) | WW Minimaltemp. | Standard | °C | 5 … 45 | — |

## Hot water › Preparation › Specialist parameters · p. 46

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Normal domestic hot water hysteresis (SP84) | WW Hysterese Normaltemp. | Specialist | K | 1 … 10 | — |
| Minimum domestic hot water hysteresis (SP86) | WW Hysterese Minimaltemp. | Specialist | K | 1 … 10 | — |
| DHW second stage threshold (SP339) † | Grenzw.WW_2teStufe | Specialist | — | 10 … 75 | — |
| Maximum normal domestic hot water temperature limit (SP347) | WW Normaltemp_Gw_max | Specialist | °C | 45 … 75 | — |

## Mixer 1 › Basic operation M1 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 operating mode (SP221) | MKR1 Betriebsart | Restricted | — | 0 … 7 | — |

## Mixer 1 › Heating curve M1 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 heating limit (SP205) | MKR1 Heizgrenze | Restricted | °C | 0 … 45 | — |
| Mixing circuit 1 heating curve upper limit point (SP209) | MKR1 RLT Soll_oHG (Heizkurve) | Restricted | °C | 15.0 … 40.0 | — |
| Mixing circuit 1 heating curve zero point (SP210) | MKR1 RLT Soll_0 (Heizkurve) | Restricted | °C | 20.0 … 50.0 | — |
| Mixing circuit 1 heating curve lower limit point (SP211) | MKR1 RLT Soll_uHG (Heizkurve) | Restricted | °C | 25.0 … 60.0 | — |

## Mixer 1 › Parameters M1 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 room target gain (SP204) | MKR1 Soll_RaumVerst | Specialist | — | 0.1 … 5.0 | — |
| Mixing circuit 1 outdoor temperature hysteresis (SP206) | MKR1 AT_Hysterese | Specialist | K | 1 … 10 | — |
| Mixing circuit 1 maximum return temperature (SP208) | MKR1 RLT_max | Specialist | °C | 10 … 60 | — |
| Mixing circuit 1 three-point controller target hysteresis (SP213) | MKR1 3PR SollHys | Specialist | K | 0 … 10 | — |
| Mixing circuit 1 three-point controller switching hysteresis (SP214) | MKR1 3PR SchaltHys | Specialist | K | 0.1 … 10.0 | — |
| Mixing circuit 1 PID proportional gain (SP215) | MKR1 PID_P_Kp | Specialist | — | 0 … 10000 | — |
| Mixing circuit 1 PID integral time (SP216) | MKR1 PID_I_Tn (sec) | Specialist | s | 0 … 30000 | — |
| Mixing circuit 1 PID derivative time (SP217) | MKR1 PID_D_Tv (sec) | Specialist | s | 0 … 1000 | — |
| Mixing circuit 1 minimum (SP218) | MKR1 Min(%) | Specialist | % | 0 … 100 | — |
| Mixing circuit 1 temperature difference (SP219) | MKR1 Spreizung(K) | Specialist | K | 0 … 10 | — |
| Mixing circuit 1 target hysteresis (SP351) † | MKR1 Sollhysterese(K) | Specialist | — | 1 … 10 | — |

## Mixer 1 › Parameters M1 › Cooling · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixer circuit 1 – minimum return temperature in cooling mode (SP348) † | MKR1 Kuehlen RLT min. | Specialist | — | 5 … 25 | — |
| Mixing circuit 1 cooling switching hysteresis (SP350) † | MKR1 Kuehlen Schalthys. | Specialist | — | 1 … 15 | — |
| Mixing circuit 1 cooling offset (SP454) † | MKR1 KUE_Offset | Specialist | — | 0 … 10 | — |

## Mixer 1 › Setpoint M1 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 room target temperature (SP200) | MKR1 Soll_Raum | Standard | °C | 10.0 … 25.0 | — |
| Mixing circuit 1 warm-up temperature offset (SP202) | MKR1 Aufheiztemp. (K) | Standard | K | 1 … 10 | — |
| Mixing circuit 1 setback temperature offset (SP203) | MKR1 Absenktemp. (K) | Standard | K | -10 … -1 | — |
| Mixing circuit 1 minimum return temperature (SP207) | MKR1 RLT_min | Specialist | °C | 5 … 20 | — |

## Mixer 2 › Basic operation M2 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 operating mode (SP244) | MKR2 Betriebsart | Restricted | — | 0 … 7 | — |

## Mixer 2 › Heating curve M2 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 heating limit (SP228) | MKR2 Heizgrenze | Restricted | °C | 0 … 45 | — |
| Mixing circuit 2 heating curve upper limit point (SP232) | MKR2 RLT Soll_oHG (Heizkurve) | Restricted | °C | 15.0 … 40.0 | — |
| Mixing circuit 2 heating curve zero point (SP233) | MKR2 RLT Soll_0 (Heizkurve) | Restricted | °C | 20.0 … 50.0 | — |
| Mixing circuit 2 heating curve lower limit point (SP234) | MKR2 RLT Soll_uHG (Heizkurve) | Restricted | °C | 25.0 … 60.0 | — |

## Mixer 2 › Parameters M2 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 room target gain (SP227) | MKR2 Soll_RaumVerst | Specialist | — | 0.1 … 5.0 | — |
| Mixing circuit 2 outdoor temperature hysteresis (SP229) | MKR2 AT_Hysterese | Specialist | K | 1 … 10 | — |
| Mixing circuit 2 maximum return temperature (SP231) | MKR2 RLT_max | Specialist | °C | 10 … 60 | — |
| Mixing circuit 2 three-point controller target hysteresis (SP236) | MKR2 3PR SollHys | Specialist | K | 0 … 10 | — |
| Mixing circuit 2 three-point controller switching hysteresis (SP237) | MKR2 3PR SchaltHys | Specialist | K | 0.1 … 10.0 | — |
| Mixing circuit 2 PID proportional gain (SP238) | MKR2 PID_P | Specialist | — | 0 … 10000 | — |
| Mixing circuit 2 PID integral time (SP239) | MKR2 PID_I_Tn (sec) | Specialist | s | 0 … 30000 | — |
| Mixing circuit 2 PID derivative time (SP240) | MKR2 PID_D_Tv (sec) | Specialist | s | 0 … 1000 | — |
| Mixing circuit 2 minimum (SP241) | MKR2 Min(%) | Specialist | % | 0 … 100 | — |
| Mixing circuit 2 temperature difference (SP242) | MKR2 Spreizung(K) | Specialist | K | 0 … 10 | — |
| Mixing circuit 2 target hysteresis (SP355) † | MKR2 Sollhysterese(K) | Specialist | — | 1 … 10 | — |

## Mixer 2 › Parameters M2 › Cooling · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixer circuit 2 – minimum return temperature in cooling mode (SP352) † | MKR2 Kuehlen RLT min. | Specialist | — | 5 … 25 | — |
| Mixing circuit 2 cooling switching hysteresis (SP354) † | MKR2 Kuehlen Schalthys. | Specialist | — | 1 … 15 | — |
| Mixing circuit 2 cooling offset (SP456) † | MKR2 KUE_Offset | Specialist | — | 0 … 10 | — |

## Mixer 2 › Setpoint M2 · p. 47

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 room target temperature (SP223) | MKR2 Soll_Raum | Standard | °C | 10.0 … 25.0 | — |
| Mixing circuit 2 warm-up temperature offset (SP225) | MKR2 Aufheiztemp. (K) | Standard | K | 1 … 10 | — |
| Mixing circuit 2 setback temperature offset (SP226) | MKR2 Absenktemp. (K) | Standard | K | -10 … -1 | — |
| Mixing circuit 2 minimum return temperature (SP230) | MKR2 RLT_min | Specialist | °C | 5 … 20 | — |

## Solar thermal › Parameters · p. 48

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Solar minimum collector temperature (SP152) † | Solar KTmin | Specialist | — | 0 … 60 | — |
| Solar maximum collector temperature (SP272) † | Solar KTmax | Specialist | — | 60 … 120 | — |
| Solar maximum collector temperature hysteresis (SP273) † | Solar KTmax Hysterese | Specialist | — | 1 … 5 | — |
| Solar normal hysteresis (SP274) † | Solar Norm. Hysterese | Specialist | — | 1 … 15 | — |
| Solar minimum hysteresis (SP332) † | Solar Min. Hysterese | Specialist | — | 0 … 15 | — |

## Solar thermal › Targets · p. 48

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Solar buffer tank limit (SP283) † | Solar Grenzwert Puffer | Standard | — | 0 … 80 | — |
| Solar DHW limit (SP284) † | Solar Grenzwert Brauchwasser | Standard | — | 0 … 80 | — |
| Solar demand (SP285) † | Solar Anforderung | Standard | — | — | — |

## System setup · p. 49

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Language (SP0) | Language | Specialist | — | 0 … 4 | — |
| Site identifier (SP3) † | Liegenschaft | Specialist | — | 0 … 2147483647 | — |
| Heat pump system type (SP4) | WP_System | Specialist | — | 1 … 2 | 1 = Ground-source system |
| Domestic hot water system type (SP5) | WW Type | Specialist | — | 0 … 4 | — |
| Fresh water station type (SP6) | FWS Type | Specialist | — | 0 … 1 | 0 = No fresh water station · 1 = Fresh water station configured |
| Buffer tank type (SP7) | Puffer Type | Specialist | — | 0 … 1 | — |
| Full version (SP147) † | Vollversion | Specialist | — | 0 … 1 | — |
| Mixing circuit 1 activation (SP199) | MKR1 Aktiviert | Specialist | — | 0 … 2 | 2 = Enabled (type 2) |
| Mixing circuit 2 activation (SP222) | MKR2 Aktiviert | Specialist | — | 0 … 2 | 0 = Not enabled |
| Cooling configuration (SP264) | Kuehlen | Specialist | — | 0 … 2 | 0 = Not configured |
| External demand configuration (SP267) | Externe Anforderung | Specialist | — | 0 … 2 | — |
| Solar thermal system configuration (SP271) | Solaranlage | Specialist | — | 0 … 3 | 0 = Not configured |
| Modulating compressor configuration (SP315) | Verdichter modulierend | Specialist | — | 0 … 1 | 0 = Non-modulating compressor configured · 1 = Modulating compressor configured |

## System setup › Extensions · p. 50

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Energy meter configuration (SP263) | Energiezaehler | Specialist | — | 0 … 3 | — |
| Expansion module configuration (SP428) | Erweiterungsmodul | Specialist | — | 0 … 1 | — |
| External compressor speed setpoint (SP432) † | FU n-Soll_Extern | Specialist | — | 0 … 100 | — |
| NEO_KKM extension (SP458) † (?) | KKM-Erweiterung | Specialist | — | 0 … 1 | — |

## System setup › Second stage · p. 50

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Second stage during a fault (SP52) † | 2.Stufe bei Stoerung | Specialist | — | 0 … 1 | — |
| Second stage heating circuit mode (SP53) † | 2.Stufe HKR Betriebsart | Specialist | — | 0 … 3 | — |
| Second stage DHW mode (SP61) † | 2. Stufe WW Betriebsart | Specialist | — | 0 … 3 | — |
| Second stage on frost demand (SP402) † | 2.Stufe bei Frostanforderung | Specialist | — | 0 … 1 | — |
| Second stage during AH_ZP (SP403) † (?) | 2.Stufe bei AHZP | Specialist | — | 0 … 1 | — |
| Second stage external demand mode (SP407) † | 2.Stufe EXT Betriebsart | Specialist | — | 0 … 3 | — |

## System data › I/O › Sensors · p. 51

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Delayed outdoor temperature (MP1) | Temp. Aussen verzoegert | Specialist | °C | -20.0 … 40.0 | — |
| Mixing circuit 1 return temperature (MP64) | MKR1_Temp. RLT | Specialist | °C | 0.0 … 70.0 | — |
| Mixing circuit 2 return temperature (MP70) | MKR2_Temp. RLT | Specialist | °C | 0.0 … 70.0 | — |
| Use BG1 (SP288) † (?) | BG1 Verwenden | Specialist | — | 0 … 2 | — |
| Use BG2 (SP289) † (?) | BG2 Verwenden | Specialist | — | 0 … 1 | — |
| Use BG3 (SP290) † (?) | BG3 Verwenden | Specialist | — | 0 … 1 | — |
| Use BG4 (SP291) † (?) | BG4 Verwenden | Specialist | — | 0 … 1 | — |
| Outdoor temperature delay (SP447) | AT Verzoegerungszeit (Min) | Specialist | min | 10 … 2880 | — |

## System data › I/O › Analog outputs › Compressor modulation · p. 52

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Op frequency (assignment and scale unverified) (MP88) | OpFrequenz | Specialist | — | 0.00 … 500.00 | — |
| Compressor target modulation (MP90) | n-Soll Verdichter(%) | Specialist | % | 0.0 … 100.0 | — |
| Op output current (scale unverified) (MP94) | OpStromabgabe | Specialist | — | 0.0 … 100.0 | — |
| Op output voltage (scale unverified) (MP95) | OpAusgangsspannung | Specialist | — | 0 … 500 | — |
| Minimum compressor modulation during heating (SP245) | n_min bei Heizanforderung(%) | Specialist | % | 0 … 60 | — |
| Maximum compressor modulation during domestic hot water production (SP246) | n_max bei WW-Bereitung(%) | Specialist | % | 0 … 100 | — |
| Maximum compressor modulation during heating (SP247) | n_max bei Heizanforderung(%) | Specialist | % | 0 … 100 | — |
| Minimum compressor modulation during domestic hot water production (SP248) | n_min bei WW-Bereitung(%) | Specialist | % | 0 … 50 | — |
| Maximum compressor modulation during defrost (SP311) | n max bei Abtauung(%) | Specialist | % | 0 … 100 | — |
| Compressor startup modulation (SP345) | n Start_Drehzahl (%) | Specialist | % | 15 … 50 | — |
| Compressor modulation threshold for oil return (SP346) | n_GW Oel_Rueckfuehrung(%) | Specialist | % | 0 … 30 | — |
| Minimum compressor modulation on external demand (SP367) | n_min bei Ext Anforderung | Specialist | — | 0 … 50 | — |
| Maximum compressor modulation on external demand (SP368) | n_max bei Ext Anforderung | Specialist | — | 0 … 100 | — |
| Compressor modulation during cooling (SP381) | n bei Kuehlen (%) | Specialist | % | 0 … 100 | — |
| Second compressor startup modulation (SP416) | n Start_Drehzahl 2 (%) | Specialist | % | 30 … 60 | — |
| Second startup modulation delay (SP417) | Verz.Start_Drehzahl 2(sec) | Specialist | s | 10 … 30 | — |

## System data › I/O › Analog outputs › Compressor modulation › Defrost › Minimum · p. 52

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Minimum compressor modulation during defrost (SP460) | n min bei Abtauung(%) | Specialist | % | 10 … 50 | — |

## System data › I/O › Analog outputs › Compressor modulation › GTO temperature · p. 52

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Op GTO temperature (scale unverified) (MP96) | OpGTO_Temperatur | Specialist | — | 0.0 … 500.0 | — |

## System data › I/O › Analog outputs › Fresh water pump · p. 52

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| FWP inverted (SP431) † (?) | FWP invertiert | Specialist | — | 0 … 1 | — |

## System data › I/O › Digital inputs · p. 52

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| High pressure switch (polarity unverified) (MP33) | Hochdruckschalter | Specialist | — | 0 … 1 | — |
| Heat source motor protection (polarity unverified) (MP34) | EQ Motorschutz | Specialist | — | 0 … 1 | — |
| External demand (polarity unverified) (MP35) | Externe Anforderung | Specialist | — | 0 … 1 | — |
| Utility lockout (polarity unverified) (MP37) | EVU_Sperre | Specialist | — | 0 … 1 | — |
| Heat source pressure switch (polarity unverified) (MP39) | EQ Druckwaechter | Specialist | — | 0 … 1 | — |

## System data › I/O › Heat source A02 · p. 53

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Analog output 2 heat source (scale unverified) (MP48) | AO2 Energiequelle | Specialist | — | 0 … 100 | — |
| AO2 minimum during heating demand (SP312) † | AO2min bei Heizanf | Specialist | — | 0 … 60 | — |
| AO2 maximum during DHW production (SP313) † | AO2max bei WW-Bereitung | Specialist | — | 5 … 100 | — |
| AO2 maximum during heating demand (SP314) † | AO2max bei Heizanf | Specialist | — | 5 … 100 | — |
| AO2 minimum during DHW production (SP327) † | AO2min bei WW-Bereitung | Specialist | — | 5 … 70 | — |
| Heat source pump PID proportional gain (SP370) | EQP PID_P | Specialist | — | 0 … 10000 | — |
| Heat source pump PID integral time (SP371) | EQP PID_I_Tn (sec) | Specialist | s | 0 … 30000 | — |
| Heat source pump PID derivative time (SP372) | EQP PID_D_Tv (sec) | Specialist | s | 0 … 1000 | — |
| Heat source pump minimum (SP373) | EQP n_min(%) | Specialist | % | 5 … 100 | — |
| Heat source pump target temperature difference (SP374) | EQP Ziel_dT | Specialist | K | 0 … 10 | — |
| Heat source pump pre-control duration (SP393) † | EQP VRZ | Specialist | — | 120 … 420 | — |
| Heat source pump pre-control value (SP394) † | EQP VRW | Specialist | — | 20 … 100 | — |
| AO2 inverted (SP430) † | AO2 invertiert | Specialist | — | 0 … 1 | — |

## System data › I/O › Heat source pump · p. 53

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heat source pump or fan status (MP24) | EQ Pumpe (Ventilator) | Specialist | — | 0 … 1 | — |
| Heat source pre-run time (SP40) | EQ Vorlaufzeit (Sec) | Specialist | s | 0 … 7200 | — |
| Heat source overrun time (SP41) | EQ Nachlaufzeit (Sec) | Specialist | s | 0 … 7200 | — |

## System data › I/O › Heating pump · p. 53

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating circuit pump status (MP22) | Heizkreispumpe | Specialist | — | 0 … 1 | — |
| Heating circuit pump pulse on time (SP33) | HKP_Puls_ein (sec) | Specialist | s | 0 … 600 | — |
| Heating circuit pump pulse off time (SP34) | HKP_Puls_aus (sec) | Specialist | s | 0 … 10800 | — |
| Heating circuit pump pre-run time (SP35) | HKP_Vorlaufzeit (sec) | Specialist | s | 0 … 10800 | — |
| Heating circuit pump overrun time (SP36) | HKP_Nachlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Heating circuit pump mode (SP37) | HKP_Modus | Specialist | — | 0 … 3 | — |
| Heating circuit pump during utility lockout (SP294) † | HKP bei EVU-Sperre | Specialist | — | 0 … 1 | — |
| Heating circuit pump linked to DHW demand (SP295) † | HKP WW-Anforderungsabhaengig | Specialist | — | 0 … 1 | — |
| Heating circuit pump in cooling mode (SP388) † | HKP im Kuehlbetrieb | Specialist | — | 0 … 1 | — |
| Heating circuit pump linked to external demand (SP459) † | HKP Ext-Anforderungabhaengig | Specialist | — | 0 … 1 | — |

## System data › I/O › Heating pump A01 · p. 53

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Analog output 1 heating circuit pump (scale unverified) (MP47) | AO1 HKP | Specialist | — | 0 … 100 | — |
| Heating circuit pump PID proportional gain (SP356) | HKP PID_P | Specialist | — | 0 … 10000 | — |
| Heating circuit pump PID integral time (SP357) | HKP PID_I_Tn (sec) | Specialist | s | 0 … 30000 | — |
| Heating circuit pump PID derivative time (SP358) | HKP PID_D_Tv (sec) | Specialist | s | 0 … 1000 | — |
| Heating circuit pump minimum (SP359) | HKP n_min(%) | Specialist | % | 20 … 100 | — |
| Heating circuit pump target temperature difference (SP369) | HKP Ziel_dT | Specialist | K | 0 … 10 | — |
| Heating circuit pump pre-control duration (SP391) † | HKP VRZ | Specialist | — | 120 … 420 | — |
| Heating circuit pump pre-control value (SP392) † | HKP VRW | Specialist | — | 20 … 100 | — |
| AO1 inverted (SP429) † | AO1 invertiert | Specialist | — | 0 … 1 | — |

## System data › I/O › Hot water pump · p. 53

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Domestic hot water priority pre-run time (SP38) | WW_Vorrang Vorlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Domestic hot water priority overrun time (SP39) | WW_Vorrang Nachlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| DHW pump during utility lockout (SP300) † | BWP bei EVU-Sperre | Specialist | — | 0 … 1 | — |

## System data › I/O › Buffer pump · p. 54

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Buffer charging pump status (MP23) | Pufferladepumpe | Specialist | — | 0 … 1 | — |
| Buffer pump pre-run time (SP42) | PUP_Vorlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Buffer pump overrun time (SP43) | PUP_Nachlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Buffer charging pump in cooling mode (SP265) † | PUP im Kuehlbetrieb | Specialist | — | 0 … 1 | — |
| Buffer charging pump during utility lockout (SP301) † | PUP bei EVU-Sperre | Specialist | — | 0 … 1 | — |
| Buffer charging pump on time (SP433) † | PUP_Puls_ein (sec) | Specialist | — | 0 … 600 | — |
| Buffer charging pump off time (SP434) † | PUP_Puls_aus (sec) | Specialist | — | 0 … 10800 | — |
| Buffer charging pump mode (SP435) † | PUP_Modus | Specialist | — | 0 … 2 | — |

## System data › I/O › Circulation pump · p. 54

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| DHW circulation pump status (MP29) | Zirkulationspumpe WW | Specialist | — | 0 … 1 | — |

## System data › I/O › External pump · p. 54

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| External pump status (MP28) | Externe Pumpe | Specialist | — | 0 … 1 | — |
| External pump during utility lockout (SP303) † | ExtP bei EVU-Sperre | Specialist | — | 0 … 1 | — |
| External pump pre-run time (SP304) | ExtP_Vorlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| External pump overrun time (SP305) | ExtP_Nachlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |

## System data › I/O › Mixer pump 1 · p. 54

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 pump status (MP65) | MKR1_Pumpe | Specialist | — | 0 … 1 | — |
| Mixing circuit 1 pump pulse on time (SP44) | MKP1_Puls_ein (Sec) | Specialist | s | 0 … 600 | — |
| Mixing circuit 1 pump pulse off time (SP45) | MKP1_Puls_aus (Sec) | Specialist | s | 0 … 10800 | — |
| Mixing circuit 1 pump pre-run time (SP46) | MKP1_Vorlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Mixing circuit 1 pump overrun time (SP47) | MKP1_Nachlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Mixing circuit 1 pump mode (SP48) | MKP1_Modus | Specialist | — | 0 … 3 | — |
| Mixing circuit pump 1 during utility lockout (SP296) † | MKP1 bei EVU-Sperre | Specialist | — | 0 … 1 | — |
| Mixing circuit pump 1 linked to DHW demand (SP297) † | MKP1 WW-Anforderungsabhaengig | Specialist | — | 0 … 1 | — |
| Mixing circuit pump 1 in cooling mode (SP389) † | MKP1 im Kuehlbetrieb | Specialist | — | 0 … 1 | — |

## System data › I/O › Mixer pump 2 · p. 54

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 pump status (MP71) | MKR2_Pumpe | Specialist | — | 0 … 1 | — |
| Mixing circuit pump 2 during utility lockout (SP298) † | MKP2 bei EVU-Sperre | Specialist | — | 0 … 1 | — |
| Mixing circuit pump 2 linked to DHW demand (SP299) † | MKP2 WW-Anforderungsabhaengig | Specialist | — | 0 … 1 | — |
| Mixing circuit 2 pump pulse on time (SP316) | MKP2_Puls_ein (Sec) | Specialist | s | 0 … 600 | — |
| Mixing circuit 2 pump pulse off time (SP317) | MKP2_Puls_aus (Sec) | Specialist | s | 0 … 10800 | — |
| Mixing circuit 2 pump pre-run time (SP318) | MKP2_Vorlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Mixing circuit 2 pump overrun time (SP319) | MKP2_Nachlaufzeit (Sec) | Specialist | s | 0 … 10800 | — |
| Mixing circuit 2 pump mode (SP320) | MKP2_Modus | Specialist | — | 0 … 3 | — |
| Mixing circuit pump 2 in cooling mode (SP390) † | MKP2 im Kuehlbetrieb | Specialist | — | 0 … 1 | — |

## System data › I/O › Solar pumps · p. 54

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Solar DHW pump status (MP45) | Solar_Pumpe WW | Specialist | — | 0 … 1 | — |
| Solar buffer pump status (MP46) | Solar_Pumpe Puffer | Specialist | — | 0 … 1 | — |
| Solar pulse on time (SP275) † | Solar Puls_ein (Sec) | Specialist | — | 0 … 600 | — |
| Solar pulse off time (SP276) † | Solar Puls_aus (Sec) | Specialist | — | 0 … 10800 | — |

## System data › I/O › Compressor · p. 55

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Compressor status (MP30) | Verdichter | Specialist | — | 0 … 1 | — |
| Compressor oil sump temperature limit (SP235) † | Verdichter-Oelsumpftemp.GW | Specialist | — | 0 … 30 | — |
| Compressor oil sump temperature difference (SP292) † | Verdichter-Oelsumpf dT | Specialist | — | 2 … 10 | — |

## System data › I/O › Mixers · p. 55

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 valve position (scale unverified) (MP67) | MKR1_Stellposition | Specialist | — | 0.0 … 100.0 | — |
| Mixing circuit 1 target valve position (scale unverified) (MP68) | MKR1_StellSollPos | Specialist | — | 0 … 100 | — |
| Mixing circuit 2 valve position (scale unverified) (MP73) | MKR2_Stellposition | Specialist | — | 0.0 … 100.0 | — |
| Mixing circuit 2 target valve position (scale unverified) (MP74) | MKR2_StellSollPos | Specialist | — | 0 … 100 | — |
| Mixing circuit 1 actuator travel time (SP220) | MKR1 Stellzeit | Specialist | — | 50 … 500 | — |
| Mixing circuit 2 actuator travel time (SP243) | MKR2 Stellzeit | Specialist | — | 50 … 500 | — |

## System data › I/O › Pump parameters · p. 55

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Buffer switch-off hysteresis (SP28) | Pu_AbsHysterese | Specialist | K | 1 … 10 | — |
| Buffer switch-off temperature (SP29) | Pu_AbsTemp | Specialist | — | 0 … 20 | — |
| Maintenance run duration for all pumps (SP30) | Wartungslaufdauer alle Pumpen | Specialist | — | 0 … 180 | — |
| Maintenance run day for all pumps (SP31) | Wartungslauftag alle Pumpen | Specialist | — | 0 … 6 | — |
| Maintenance run time for all pumps (SP32) | Wartungslaufzeit alle Pumpen | Specialist | — | 0 … 23 | — |

## System data › I/O › Valves and heater · p. 55

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Crankcase heater status (MP26) | Carterheizung | Specialist | — | 0 … 1 | — |
| Passive cooling changeover valve (MP27) | Kuehlen UmV Passiv | Specialist | — | 0 … 1 | — |
| Air-source reversing valve (MP32) | Vierwegeventil Luft | Specialist | — | 0 … 1 | — |

## System data › I/O › External demand · p. 56

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| External demand delay (SP306) † | Ext.Anf.Verz.-zeit | Specialist | — | 0 … 10800 | — |
| External demand maximum return temperature (SP405) † | Externe Anforderung RLTmax | Specialist | — | 10 … 50 | — |
| External demand return temperature hysteresis (SP406) † | Externe Anforderung RLThys | Specialist | — | 1 … 5 | — |

## System data › I/O › Vortex sensors · p. 56

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Primary flow rate (MP104) | flow_pri (l/m) | Specialist | L/min | 0 … 10000 | — |
| Secondary flow rate (MP105) | flow_sec (l/m) | Specialist | L/min | 0 … 10000 | — |
| Fresh water pump flow rate (MP113) | flow_fwp (l/m) | Specialist | L/min | 0 … 10000 | — |
| Primary vortex type (SP424) † | Vortextype (pri) | Specialist | — | 0 … 4 | — |
| Secondary vortex type (SP425) † | Vortextype (sec) | Specialist | — | 0 … 4 | — |
| FWP vortex type (SP462) † | Vortextype (fwp) | Specialist | — | 0 … 4 | — |

## System data › DSI › Expansion valve › Discharge gas curve · p. 57

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| EXV maximum discharge gas target difference (SP15) † | EXV HGSoll_diff_max | Specialist | — | 10 … 40 | — |
| EXV minimum discharge gas target difference (SP16) † | EXV HGSoll_diff_min | Specialist | — | 10 … 30 | — |
| EXV maximum condensing temperature (SP17) † | EXV KondTemp_max | Specialist | — | 30 … 60 | — |
| EXV minimum condensing temperature (SP18) † | EXV KondTemp_min | Specialist | — | 10 … 30 | — |

## System data › DSI › Expansion valve › Parameters · p. 57

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Expansion valve (scale unverified) (MP51) | Expansionsventil | Specialist | — | 0.0 … 100.0 | — |
| Expansion valve PID proportional gain (SP19) | EXV Regler PID_P_Kp | Specialist | — | 0 … 10000 | — |
| Expansion valve PID integral time (SP20) | EXV Regler PID_I_Tn(sec) | Specialist | s | 0 … 30000 | — |
| Expansion valve PID derivative time (SP21) | EXV Regler PID_D_Tv (sec) | Specialist | s | 0 … 1000 | — |
| EXV minimum PID output (SP23) † | EXV Regler PID_min (%) | Specialist | — | 0 … 80 | — |
| EXV injection time (SP24) † | EXV Einspritzzeit (sec) | Specialist | — | 0 … 100 | — |
| EXV pre-control duration (SP26) † | EXV Vorregelzeit (sec) | Specialist | — | 70 … 1000 | — |
| EXV pre-control value (SP27) † | EXV Vorregelwert (%) | Specialist | — | 10 … 100 | — |
| Expansion valve step time (SP336) | Exv_Steptime (ms) | Specialist | ms | 7 … 50 | — |

## Faults › Current fault · p. 58

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Fault status (MP31) | Stoerung | Specialist | — | 0 … 1 | — |

## Second stage › External · p. 58

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Second stage external demand parallel mode outdoor temperature threshold (SP408) † | 2.Stufe EXT Paralell Gw.AT | Specialist | — | -15 … 40 | — |
| Second stage external demand delay (SP409) † | 2.Stufe EXT Zeitverz. (Sec) | Specialist | — | 0 … 36000 | — |
| Second stage external demand switching hysteresis (SP410) † | 2.Stufe EXT Schalthysterese | Specialist | — | 1 … 10 | — |
| Second stage external demand target differential (SP411) † | 2.Stufe EXT Solldifferenz | Specialist | — | 0 … 10 | — |
| Second stage external demand total differential (SP412) † (?) | 2.Stufe EXT Gesamtdifferenz | Specialist | — | — | — |
| Second stage external demand outdoor temperature hysteresis (SP413) † | 2.Stufe EXT AT Hysterese | Specialist | — | 1 … 10 | — |
| Second stage external demand alternative mode outdoor temperature threshold (SP414) † | 2.Stufe EXT Alternativ Gw.AT | Specialist | — | -15 … 40 | — |

## Second stage › Heating circuit · p. 58

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Second stage heating circuit parallel mode outdoor temperature threshold (SP54) † | 2.Stufe HKR Paralell Gw.AT | Specialist | — | -15 … 40 | — |
| Second stage heating circuit delay (SP55) † | 2.Stufe HKR Zeitverz. (Sec) | Specialist | — | 0 … 36000 | — |
| Second stage heating circuit switching hysteresis (SP56) † | 2.Stufe HKR Schalthysterese | Specialist | — | 1 … 10 | — |
| Second stage heating circuit target differential (SP57) † | 2.Stufe HKR Solldifferenz | Specialist | — | 0 … 10 | — |
| Second stage heating circuit total differential (SP58) † (?) | 2.Stufe HKR Gesamtdifferenz | Specialist | — | — | — |
| Second stage heating circuit outdoor temperature hysteresis (SP59) † | 2.Stufe HKR AT Hysterese | Specialist | — | 1 … 10 | — |
| Second stage heating circuit alternative mode outdoor temperature threshold (SP60) † | 2.Stufe HKR Alternativ Gw.AT | Specialist | — | -15 … 40 | — |

## Second stage › Hot water · p. 58

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Second stage DHW parallel mode outdoor temperature threshold (SP62) † | 2. Stufe WW Paralell Gw.AT | Specialist | — | -15 … 40 | — |
| Second stage DHW delay (SP63) † | 2. Stufe WW Zeitverz. (Sec) | Specialist | — | 0 … 36000 | — |
| Second stage DHW switching hysteresis (SP64) † | 2. Stufe WW Schalthysterese | Specialist | — | 1 … 10 | — |
| Second stage DHW target differential (SP65) † | 2. Stufe WW Solldifferenz | Specialist | — | 0 … 10 | — |
| Second stage DHW total differential (SP66) † (?) | 2. Stufe WW Gesamtdifferenz | Specialist | — | — | — |
| Second stage DHW outdoor temperature hysteresis (SP67) † | 2. Stufe WW AT Hysterese | Specialist | — | 1 … 10 | — |
| Second stage DHW alternative mode outdoor temperature threshold (SP68) † | 2. Stufe WW Alternativ Gw.AT | Specialist | — | -15 … 40 | — |
| Legionella protection mode (SP360) | Legionellenschutz | Specialist | — | 0 … 2 | — |

## Efficiency › Electricity meter · p. 59

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| L1 to neutral voltage (MP76) | Volt L1-N | Standard | V | 0.0 … 250.0 | — |
| L2 to neutral voltage (MP77) | Volt L2-N | Standard | V | 0.0 … 250.0 | — |
| L3 to neutral voltage (MP78) | Volt L3-N | Standard | V | 0.0 … 250.0 | — |
| L1 current (MP79) | Strom L1 | Standard | A | 0.0 … 100.0 | — |
| L2 current (MP80) | Strom L2 | Standard | A | 0.0 … 100.0 | — |
| L3 current (MP81) | Strom L3 | Standard | A | 0.0 … 100.0 | — |
| Mains frequency (MP82) | Netzfrequenz | Standard | Hz | 0.0 … 60.0 | — |
| Electrical power (MP83) | Stromz_Leistung (W): | Standard | W | 0.0 … 100000.0 | — |

## Efficiency › Energy totals · p. 59

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating thermal energy (MP52) | WMZ_Heizung (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| Heating electrical energy (MP53) | Stromz_Heizung (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| DHW thermal energy (MP54) | WMZ_Brauchwasser (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| DHW electrical energy (MP55) | Stromz_Brauchwasser (kWh) | Standard | kWh | 0.00 … 12157522.00 | — |
| Coefficient of performance (calculation window unverified) (MP92) | COP | Standard | — | 0.0 … 10.0 | — |

## Efficiency › Heat meter · p. 59

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heat meter flow (unit unverified) (MP85) | WMZ_Durchfluss | Standard | — | 0 … 1000000000 | — |
| Heat meter inlet temperature (MP86) | WMZ_Temp. Ein. | Standard | °C | 0.00 … 100.00 | — |
| Heat meter outlet temperature (MP87) | WMZ_Temp. Aus. | Standard | °C | 0.00 … 100.00 | — |
| Thermal power (MP89) | WMZ_Leistung (kW) | Standard | kW | -141006544.0 … 141006544.0 | — |

## Efficiency › Parameters · p. 59

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Thermal energy counting factor (SP149) | Z WM_Zaehlung Faktor | Specialist | — | 0 … 6 | — |
| Electrical energy counting factor (SP150) | Z Stromzaehlung Faktor | Specialist | — | 0 … 6 | — |
| Reset efficiency counters (SP286) | Reset Effizienz | Specialist | — | 0 … 1 | — |
| Thermal energy meter offset (SP400) | WMZ kWh Offset | Specialist | kWh | -500 … 500 | — |

## Fault reset · p. 59

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Fault acknowledgement or reset (SP14) | Entstoerung | Restricted | — | 0 … 1 | — |

## Modem · p. 60

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Callback permission (SP2) † | Rueckruferlaubnis | Specialist | — | 0 … 1 | — |
| Heartbeat interval (SP252) † | Int. Lebenszeichen (s) | Specialist | — | 300 … 610000 | — |
| 24-hour modem initialisation (SP418) † | Modem Init 24h | Specialist | — | 0 … 64 | — |

## Basic operation › Demand · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Domestic hot water priority (MP25) | Warmwasservorrang | Unknown | — | 0 … 1 | — |
| Second stage demand (encoding or scale unverified) (MP49) | Anforderung 2.Stufe | Unknown | — | 0 … 100 | — |
| Compressor demand code (MP56) | Verdichteranforderung | Unknown | — | 0 … 5 | 0 = No demand · 1 = Cooling · 2 = Heating · 3 = Domestic hot water · 4 = External demand · 5 = AH_ZP |

## Efficiency › Photovoltaics · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Photovoltaic energy setting (meaning unverified) (SP436) | PV_Energie | Unknown | — | 0 … 1 | — |

## Efficiency › Totals · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Total electrical energy (MP75) | Stromz_Gesamt (kWh): | Unknown | kWh | 0.0 … 141006544.0 | — |
| Total thermal energy (MP84) | WMZ_Gesamt (kWh) | Unknown | kWh | 0.0 … 141006544.0 | — |

## Heating circuit › Control · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating circuit target temperature (MP57) | HKR_Sollwert | Unknown | °C | 5.0 … 55.0 | — |
| Heating circuit target hysteresis uHGmin (SP256) † (?) | HKR Soll_Hys_uHGmin | Unknown | — | -20 … -5 | — |
| Heating offset (SP437) | HZ_Offset | Restricted | — | 0 … 10 | — |

## Heating circuit › Screed drying · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Screed drying heating counter (SP269) † | Ausheizprog AufheizCounter | Unknown | — | — | — |

## Hot water › Desuperheating · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| DHW desuperheating discharge gas temperature limit (SP70) † | WW Enthitzung_Hgt_Gw | Unknown | — | 10 … 75 | — |

## Hot water › Legionella protection · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Legionella protection duration (SP361) | Legionellenschutz Dauer | Restricted | — | 0 … 36000 | — |
| Legionella protection day (SP362) | Legionellenschutz Tag | Restricted | — | 0 … 6 | — |
| Legionella protection time (SP363) | Legionellenschutz Zeitpunkt | Restricted | — | 0 … 23 | — |
| Legionella protection temperature (SP364) | Legionellenschutz Temp | Restricted | °C | 30 … 70 | — |
| Legionella protection runtime (SP365) | Legionellenschutz Laufzeit | Unknown | — | 0 … 999999 | — |
| Legionella protection domestic hot water circulation (SP366) | Legionellenschutz WW Zirk. | Restricted | — | 0 … 1 | — |

## Mixer 1 › Control · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 1 target temperature (MP66) | MKR1_Sollwert | Unknown | °C | 5.0 … 45.0 | — |
| Mixing circuit 1 target ZP correction (SP201) | MKR1 Soll_ZP_Korr | Unknown | — | 0 … 10 | — |
| Mixing circuit 1 heating offset (SP453) † | MKR1 HZ_Offset | Unknown | — | 0 … 10 | — |

## Mixer 2 › Control · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Mixing circuit 2 target temperature (MP72) | MKR2_Sollwert | Unknown | °C | 5.0 … 45.0 | — |
| Mixing circuit 2 target ZP correction (SP224) | MKR2 Soll_ZP_Korr | Unknown | — | 0 … 10 | — |
| Mixing circuit 2 heating offset (SP455) † | MKR2 HZ_Offset | Unknown | — | 0 … 10 | — |

## Operating hours › Annual counters · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| S_BSZ start time (SP395) † (?) | S_BSZ Startzeit | Restricted | — | 120701 … 999000 | — |
| S_BSZ since start time (SP396) † (?) | S_BSZ seit Startzeit | Unknown | — | 0 … 999999 | — |
| S_BSZ year 1 (SP397) † (?) | S_BSZ Jahr1 | Unknown | — | 0 … 999999 | — |
| S_BSZ year 2 (SP398) † (?) | S_BSZ Jahr2 | Unknown | — | 0 … 999999 | — |

## Operating hours › Current runtimes · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heating circuit pump current runtime (SP154) | BSZ HKP aktuelle Laufzeit | Unknown | s | 0 … 999999 | — |
| Buffer pump current runtime (SP157) | BSZ_PUP aktuelle Laufzeit | Unknown | s | 0 … 999999 | — |
| Mixing circuit 1 pump current runtime (SP160) | BSZ_MKP1 aktuelle Laufzeit | Unknown | s | 0 … 999999 | — |
| Heat source current runtime (SP163) | BSZ EQ aktuelle Laufzeit | Unknown | s | 0 … 999999 | — |
| Domestic hot water priority current runtime (SP166) | BSZ WWV aktuelle Laufzeit | Unknown | s | 0 … 999999 | — |
| Domestic hot water circulation pump current runtime (SP169) | BSZ ZIPWW aktuelle Laufzeit | Unknown | — | 0 … 999999 | — |
| Current compressor runtime (SP174) | BSZ Verdichter akt. Laufzeit | Unknown | — | 0 … 999999 | — |
| Second stage current runtime (SP179) † | BSZ 2.Stufe akt. Laufzeit | Unknown | — | 0 … 999999 | — |
| External pump current runtime (SP253) † | BSZ EXTP aktuelle Laufzeit | Unknown | — | 0 … 999999 | — |
| Solar pump 1 current runtime (SP278) | Solar BSZ P1 aktuelle Laufzeit | Unknown | — | 0 … 999999 | — |
| Solar pump 2 current runtime (SP281) | Solar BSZ P2 aktuelle Laufzeit | Unknown | — | 0 … 999999 | — |
| Mixing circuit 2 pump current runtime (SP322) | BSZ_MKP2 aktuelle Laufzeit | Unknown | — | 0 … 999999 | — |

## Operating hours › Defrost · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Current defrost runtime (SP144) | BSZ Abtau aktuelle Laufzeit | Unknown | — | 0 … 999999 | — |
| Defrost operating hours (SP188) | BSZ Abtau Betriebsstunden | Unknown | h | 0 … 999999 | — |
| Defrost cycle count (SP189) | BSZ Abtau Schaltungen | Unknown | — | 0 … 999999 | — |

## Protection › Condensation · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Condensation temperature limit (SP135) | KondTemp Grenzwert (C) | Restricted | °C | 10 … 80 | — |
| Condensation temperature hysteresis (SP136) | KondTemp Hysterese (h) | Restricted | — | 1.0 … 10.0 | — |
| Condensation temperature response delay (SP137) | KondTemp Anspr.Verz.Zeit(Sec) | Restricted | s | 0 … 300 | — |
| Condensation temperature start delay (SP138) | KondTemp Einschaltverz.(Sec) | Restricted | s | 0 … 10800 | — |
| Condensation temperature fault repetitions (24 h) (SP139) | KondTemp Fehlerwiederh.(24 h) | Restricted | — | 0 … 6 | — |

## Protection › Control deviation · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Control deviation limit (SP258) | Regeldiff Grenzwert (K) | Restricted | — | 20 … 60 | — |
| Control deviation hysteresis (SP259) | Regeldiff Hysterese (h) | Restricted | — | 1.0 … 10.0 | — |
| Control deviation response delay (SP260) | Regeldiff Anspr.Verz.Zeit(Sec) | Restricted | s | 0 … 300 | — |
| Control deviation start delay (SP261) | Regeldiff Einschaltverz.(Sec) | Restricted | s | 0 … 10800 | — |
| Control deviation fault repetitions (24 h) (SP262) | Regeldiff Fehlerwiederh.(24 h) | Restricted | — | 0 … 6 | — |

## Protection › Discharge gas · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Hot gas limitation limit (SP110) | HG Begrenzung Grenzwert | Restricted | °C | 90 … 130 | — |
| Hot gas limitation hysteresis (SP111) | HG Begrenzung Hysterese | Restricted | K | 1.0 … 20.0 | — |
| Hot gas limitation response delay (SP112) | HG Begr.Anspr.verz.Zeit(Sec) | Restricted | s | 0 … 300 | — |
| Hot gas limitation start delay (SP113) | HG Begrenzung EinschVz.(Sec) | Restricted | s | 0 … 10800 | — |
| Hot gas limitation fault repetitions (24 h) (SP114) | HG Begr. Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › High pressure · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| High-pressure transmitter limit (SP100) | HD Transm. Grenzwert | Restricted | bar | 5 … 45 | — |
| High-pressure transmitter hysteresis (SP101) | HD Transm. Hysterese | Restricted | bar | 1.0 … 5.0 | — |
| High-pressure transmitter response delay (SP102) | HD Transm.Anspr.verz.Zeit(sec) | Restricted | s | 0 … 300 | — |
| High-pressure transmitter start delay (SP103) | HD Transm.Einschaltverz. (sec) | Restricted | s | 0 … 10800 | — |
| High-pressure transmitter fault repetitions (24 h) (SP104) | HD Transm.Fehlerwiederh.(24 h) | Restricted | — | 0 … 6 | — |

## Protection › High pressure switch · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| High-pressure switch response delay (SP94) | HDS Anspr.verz.Zeit (sec) | Restricted | s | 0 … 300 | — |
| High-pressure switch start delay (SP95) | HDS Einschaltverz. (sec) | Restricted | s | 0 … 10800 | — |
| High-pressure switch fault repetitions (24 h) (SP96) | HDS Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Inverter · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Inverter fault response delay (SP377) | FU_ERR Anspr.verz.Zeit (sec) | Restricted | s | 0 … 300 | — |
| Inverter fault start delay (SP378) | FU_ERR Einschaltverz. (sec) | Restricted | s | 0 … 10800 | — |
| Inverter fault fault repetitions (24 h) (SP379) | FU_ERR Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Low pressure · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Low-pressure transmitter limit (SP105) | ND Transm. Grenzwert | Restricted | bar | 0.1 … 7.0 | — |
| Low-pressure transmitter hysteresis (SP106) | ND Transm. Hysterese | Restricted | bar | 0.1 … 5.0 | — |
| Low-pressure transmitter response delay (SP107) | ND Transm.Anspr.verz.Zeit(Sec) | Restricted | s | 0 … 300 | — |
| Low-pressure transmitter start delay (SP108) | ND Transm.Einschaltverz.(Sec) | Restricted | s | 0 … 10800 | — |
| Low-pressure transmitter fault repetitions (24 h) (SP109) | ND Transm.Fehlerwiederh.(24 h) | Restricted | — | 0 … 6 | — |
| Cooling NDT limit (SP308) † | NDT Grenzwert Kuehlen | Restricted | — | 1.0 … 10.0 | — |
| Cooling low pressure limit 2 (SP444) † | ND Gw2 Kuehlen | Restricted | — | 1.0 … 10.0 | — |
| Cooling low pressure limit 2 response delay (SP445) † | ND Gw2 Kuehlen Anspr.verz.Zeit | Restricted | — | 0 … 300 | — |

## Protection › Pressure difference · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| High/low pressure difference limit (SP115) | HD_ND Diff. Grenzwert | Restricted | bar | -20.0 … 20.0 | — |
| High/low pressure difference hysteresis (SP116) | HD_ND Diff. Hysterese | Restricted | bar | 1.0 … 10.0 | — |
| High/low pressure difference response delay (SP117) | HD_ND Anspr.verz.Zeit (Sec) | Restricted | s | 0 … 300 | — |
| High/low pressure difference start delay (SP118) | HD_ND Diff.Einschaltverz.(Sec) | Restricted | s | 0 … 10800 | — |
| High/low pressure difference fault repetitions (24 h) (SP119) | HD_ND Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Return/flow difference · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Return/flow difference limit (SP190) | RLVL Diff. Maximaldiff. (K) | Restricted | K | 1.0 … 20.0 | — |
| Return/flow difference hysteresis (SP191) | RLVL Diff. Hysterese Max. (K) | Restricted | K | 1.0 … 10.0 | — |
| Return/flow difference response delay (SP192) | RLVL Diff. Anspr.verz.Zeit (Se | Restricted | s | 0 … 300 | — |
| Return/flow difference start delay (SP193) | RLVL Diff. Einschaltverz. (Sec | Restricted | s | 0 … 10800 | — |
| Return/flow difference fault repetitions (24 h) (SP194) | RLVL Diff. Fehlerwiederh. (24  | Restricted | — | 0 … 6 | — |

## Protection › SDS · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| SDS response delay (SP341) | SDS Anspr.verz.Zeit (sec) | Restricted | s | 0 … 300 | — |
| SDS start delay (SP342) | SDS Einschaltverz. (sec) | Restricted | s | 0 … 10800 | — |
| SDS fault repetitions (24 h) (SP343) | SDS Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Source differential · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heat source temperature difference limit (SP125) | EQ Diff. Maximaltemp. (K) | Restricted | K | -10 … 20 | — |
| Heat source temperature difference hysteresis (SP126) | EQ Diff. Hysterese Max. (K) | Restricted | K | 1.0 … 10.0 | — |
| Heat source temperature difference response delay (SP127) | EQ Diff. Anspr.verz.Zeit (Sec) | Restricted | s | 0 … 300 | — |
| Heat source temperature difference start delay (SP128) | EQ Diff. Einschaltverz. (Sec) | Restricted | s | 0 … 10800 | — |
| Heat source temperature difference fault repetitions (24 h) (SP129) | EQ Diff. Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Source motor · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heat source motor protection response delay (SP97) | EQ MS Anspr.verz.Zeit (sec) | Restricted | s | 0 … 300 | — |
| Heat source motor protection start delay (SP98) | EQ MS Einschaltverz. (sec) | Restricted | s | 0 … 10800 | — |
| Heat source motor protection fault repetitions (24 h) (SP99) | EQ MS Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Source outlet · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heat source outlet limit (SP130) | EQ Aus. Minimaltemp. (K) | Restricted | — | -10 … 10 | — |
| Heat source outlet hysteresis (SP131) | EQ Aus. Hysterese (K) | Restricted | K | 1.0 … 10.0 | — |
| Heat source outlet response delay (SP132) | EQ Aus. Anspr.verz.Zeit (Sec) | Restricted | s | 0 … 300 | — |
| Heat source outlet start delay (SP133) | EQ Aus. Einschaltverz. (Sec) | Restricted | s | 0 … 10800 | — |
| Heat source outlet fault repetitions (24 h) (SP134) | EQ Aus. Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |

## Protection › Suction gas · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Suction gas limit (SP120) | Sauggas Grenzwert | Restricted | °C | -20 … 20 | — |
| Suction gas hysteresis (SP121) | Sauggas Hysterese | Restricted | K | 1.0 … 10.0 | — |
| Suction gas response delay (SP122) | Sauggas Anspr.verz.Zeit(Sec) | Restricted | s | 0 … 300 | — |
| Suction gas start delay (SP123) | Sauggas Einschaltverz. (Sec) | Restricted | s | 0 … 10800 | — |
| Suction gas fault repetitions (24 h) (SP124) | Sauggas Fehlerwiederh. (24 h) | Restricted | — | 0 … 6 | — |
| Cooling suction gas limit (SP307) † | Sauggas Grenzwert Kuehlen | Restricted | — | -20 … 20 | — |
| Suction gas fault delay (SP386) † | Sauggas Fehler.verz.(Sec) | Restricted | — | 0 … 240 | — |

## Second stage › Lockout · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Second stage under utility control (SP385) † | 2.Stufe bei EVU | Restricted | — | 0 … 1 | — |

## Solar thermal › Alternating charging · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Solar alternating charge duration (SP333) † | Solar Pendel Ladezeit (Min) | Unknown | — | 1 … 30 | — |
| Solar alternating charge pause (SP334) † | Solar Pendel Pausezeit (Min) | Unknown | — | 1 … 30 | — |

## System data › Compressor › Faults · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Last Op fault code (MP93) | OpFault last | Unknown | — | 0 … 32768 | — |
| Op fault code 5 (MP97) | OpFault 5 | Unknown | — | 0 … 32768 | — |
| Op fault code 6 (MP98) | OpFault 6 | Unknown | — | 0 … 32768 | — |
| Op fault code 7 (MP99) | OpFault 7 | Unknown | — | 0 … 32768 | — |
| Op fault code 8 (MP100) | OpFault 8 | Unknown | — | 0 … 32768 | — |
| Op fault code 9 (MP101) | OpFault 9 | Unknown | — | 0 … 32768 | — |
| Op fault code 10 (MP102) | OpFault 10 | Unknown | — | 0 … 32768 | — |
| Op fault code 2 (MP108) | OpFault 2 | Unknown | — | 0 … 32768 | — |
| Op fault code 3 (MP109) | OpFault 3 | Unknown | — | 0 … 32768 | — |
| Op fault code 4 (MP110) | OpFault 4 | Unknown | — | 0 … 32768 | — |

## System data › Compressor › Speed · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Initial compressor modulation on heating demand (SP212) | n_0 bei Heizanforderung(%) | Restricted | % | 0 … 70 | — |
| Speed slope (SP257) † | n_Steigung (ppm) | Unknown | — | 1 … 100 | — |
| Compressor modulation control deviation for heating (SP335) | n Regelabweichung_HK(%) | Restricted | % | 0 … 100 | — |
| Speed ramp (SP380) † | n_Rampe (ppm) | Unknown | — | 1 … 32000 | — |
| External speed setpoint (SP452) † (?) | n-Soll Extern | Restricted | — | 0 … 1 | — |
| n1 lead time (SP457) † (?) | n1 Vorlaufzeit | Unknown | — | 60 … 900 | — |

## System data › Compressor › Status · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Op compressor (encoding unknown) (MP91) | OpVerdichter | Unknown | — | 0 … 10 | — |
| Op status (encoding unknown) (MP107) | OpStatus | Unknown | — | 0 … 32768 | — |
| Compressor status (SP10) | Verdichter_Status | Unknown | — | 0 … 11 | 0 = Off or restart lockout · 3 = Compressor warm-up or pre-injection · 6 = Circulation pump pre-run · 7 = Starting or pre-regulation · 9 = Running or pump-down · 10 = Overrun |
| Current compressor runtime (SP11) | Verdichter laeuft seit | Restricted | s | 10 … 100000 | — |
| Compressor start delay (SP12) | Verdichter Einschaltverz.(sec) | Restricted | s | 0 … 10800 | — |

## System data › Cooling valve · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Cooling valve (encoding or scale unverified) (MP103) | Kuehlventil | Unknown | — | 0.0 … 100.0 | — |
| Cooling SG target differential (SP349) † (?) | KUE SG Solldiff(K) | Unknown | — | 0 … 20 | — |
| Cooling differential pressure setpoint (SP404) † | Soll p-diff bei Kuehlen | Unknown | — | 0.0 … 10.0 | — |
| KUEVmax PID proportional gain (SP419) | KUEVmax PID_P | Unknown | — | 0 … 10000 | — |
| KUEVmax PID integral time (SP420) | KUEVmax PID_I_Tn (sec) | Unknown | s | 0 … 30000 | — |
| KUEVmax PID derivative time (SP421) | KUEVmax PID_D_Tv (sec) | Unknown | s | 0 … 1000 | — |
| KUEV minimum (SP422) † | KUEV min(%) | Unknown | — | 0 … 80 | — |
| KUEV differential pressure (SP423) † | KUEV pdiff(bar) | Unknown | — | 0.0 … 20.0 | — |
| KUEV pre-control duration (SP426) † | KUEV Vorregelzeit (sec) | Unknown | — | 10 … 1000 | — |
| KUEV pre-control value (SP427) † | KUEV Vorregelwert (%) | Unknown | — | 10 … 100 | — |
| KUEV PID proportional gain (SP439) | KUEV PID_P | Unknown | — | 0 … 10000 | — |
| KUEV PID integral time (SP440) | KUEV PID_I_Tn (sec) | Unknown | s | 0 … 30000 | — |
| KUEV PID derivative time (SP441) | KUEV PID_D_Tv (sec) | Unknown | s | 0 … 1000 | — |

## System data › Cooling › Source pump · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Heat source pump minimum (SP353) | KUE_EQP Min (%) | Restricted | % | 0 … 100 | — |
| Cooling heat source pump PID proportional gain (SP448) | KUE_EQP PID_P | Unknown | — | 0 … 10000 | — |
| Cooling heat source pump PID integral time (SP449) | KUE_EQP PID_I_Tn (sec) | Unknown | s | 0 … 30000 | — |
| Cooling heat source pump PID derivative time (SP450) | KUE_EQP PID_D_Tv (sec) | Unknown | s | 0 … 1000 | — |
| Heat source pump maximum (SP451) | KUE_EQP Max (%) | Unknown | % | 0 … 100 | — |

## System data › DSI › EXV · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Discharge gas target temperature (MP58) | Heissgassollwert | Unknown | °C | 0.0 … 130.0 | — |
| Maximum differential pressure at stop (SP22) † | max_End_Differenzdruck | Restricted | — | 0 … 50 | — |
| EXV offset at zero speed (SP309) † (?) | EXV offset bei n_0% (%) | Restricted | — | -50 … 0 | — |
| EXV offset 0 at speed n (SP310) † (?) | EXV offset_0 bei n (%) | Restricted | — | 0 … 50 | — |
| Maximum differential pressure at start (SP344) † | max_Start_Differenzdruck | Restricted | — | 1 … 40 | — |
| EXV 100% fault (SP376) † (?) | EXV Fehler 100% (min) | Restricted | — | 0 … 100 | — |

## System data › Defrost · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Defrost state (encoding unverified) (MP106) | Abtauung State | Unknown | — | 0 … 100 | — |
| Evaporation temperature for defrost enable (SP140) | Abtaufreigabetemp. Verdampfung | Restricted | — | -10 … 5 | — |
| Maximum defrost duration (SP142) | Abtauzeit maximal | Restricted | — | 600 … 1800 | — |
| Defrost enable delay (SP143) | Abtaufreigabeverz.(Min) | Restricted | min | 1 … 120 | — |
| Defrost threshold for air inlet and evaporation temperature difference (SP145) † | Abtaudiff. Luftein_Verdampf.GW | Unknown | — | 1.0 … 30.0 | — |
| Duration of last defrost cycle (SP146) | Abtauzeit_letzter Vorgang | Unknown | — | — | — |
| Condensation temperature for defrost termination (SP148) | Abtauendtemp. Kondensation | Restricted | — | 5 … 25 | — |
| Defrost minimum return temperature (SP195) † | Abtau RLTmin | Unknown | — | 10 … 30 | — |
| Defrost return temperature hysteresis (SP196) † | Abtau RLThys | Unknown | — | 1 … 10 | — |
| Defrost differential at −15 °C, lower limit (SP197) † | Abtaudiff.bei -15C (uGw) | Unknown | — | 1 … 15 | — |
| Defrost differential at 7 °C, upper limit (SP198) † | Abtaudiff.bei  7C (oGw) | Unknown | — | 5 … 20 | — |
| Defrost initiation (SP255) † | Abtaueinleitung | Restricted | — | 0 … 1 | — |
| Defrost return/flow differential limit for BWP (SP302) † (?) | Abtau RL_VLdT_GW_BWP | Unknown | — | 1.0 … 20.0 | — |
| Minimum defrost enable delay (SP326) | Mindest-Abtaufreigabeverz.(Min | Restricted | min | 1 … 45 | — |
| Compressor start delay during defrost (SP337) † | Verd.Abtau Einschaltvz.(Sec) | Unknown | — | 0 … 10800 | — |
| Defrost minimum DHW return temperature (SP382) † | Abtau RLTmin_WW | Unknown | — | 10 … 30 | — |
| Defrost lead time (SP383) † | Abtau Vorlaufzeit (Sec) | Unknown | — | 1 … 240 | — |
| Defrost delay (SP384) † | Abtauverz.(sec) | Unknown | — | 0 … 120 | — |
| Defrost EXV start maximum low pressure (SP387) † | Abtau Exv Start_NDmax(bar) | Restricted | — | 5 … 15 | — |
| Defrost pre-control duration (SP442) † | Abtauung Vorregelzeit (sec) | Unknown | — | 10 … 1000 | — |
| Defrost pre-control value (SP443) † | Abtauung Vorregelwert (%) | Unknown | — | 10 … 100 | — |
| Defrost KUEV differential pressure (SP446) † | Abtauung KUEV pdiff(bar) | Restricted | — | 0.0 … 20.0 | — |

## System data › Diagnostics · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| ModStatus (encoding unknown) (MP40) | ModStatus | Unknown | — | 0 … 7 | — |
| DIP switch state (encoding unknown) (MP42) | DIP_SW | Unknown | — | 0 … 255 | — |
| KKM flag (meaning unknown) (MP111) | KKM_flg | Unknown | — | 0 … 32768 | — |
| TBF bit (SP1) † (?) | TBF_BIT | Restricted | — | 0 … 1 | — |
| Initialisation command (SP8) | Initialisieren | Restricted | — | 0 … 1 | — |
| Firmware identifier (SP9) | 3.1.5 | Unknown | — | — | — |
| Controller field F (SP151) † (?) | F | Unknown | — | — | — |
| KKM version (SP463) | KKM_Version | Unknown | — | — | — |

## System data › Differences · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| High minus low pressure difference (MP59) | Druckdifferenz HD_ND | Unknown | bar | -10.0 … 50.0 | — |
| Heat source temperature difference (MP60) | EQ_Temp.differenz | Unknown | K | -10.0 … 50.0 | — |
| Air inlet/evaporation temperature difference (MP61) | Abtau Luftein_Verdampf_diff. | Unknown | K | -20.0 … 50.0 | — |
| Flow/return temperature difference (MP62) | VL_RL_Temp.diff. | Unknown | K | -20.0 … 50.0 | — |

## System data › Pumps and outputs · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Analog output 3 DHW (scale unverified) (MP112) | AO3 WW | Unknown | — | 0 … 100 | — |
| External demand – VNG (SP141) † (?) | Externe Anforderung VNG | Unknown | — | 0 … 1 | — |
| Fan delay (SP338) † | Luefterverz.(sec) | Unknown | — | 0 … 90 | — |
| WWP inverted (SP461) † (?) | WWP invertiert | Restricted | — | 0 … 1 | — |

## Temperatures › Other sensors · provisional

| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |
|---|---|---|---|---|---|
| Temperature sensor TF22 (assignment unknown) (MP10) | TF 22 | Unknown | °C | -8.0 … 8.0 | — |
| TF22 offset (SP329) † | TF22 Offset | Restricted | — | 0 … 5 | — |
