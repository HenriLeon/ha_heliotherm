# Parameternamen / Parameter names

[Menüreferenz · Deutsch](PARAMETER_DE.md) · [Menu reference · English](PARAMETER_EN.md)

Die beiden Verzeichnisse enthalten jeweils 575 öffentliche Parameter. Das Zeichen †
kennzeichnet aus Reglertexten abgeleitete Begriffe. Die Wochenansicht zeigt für
einen ungenutzten Mischer 2 mit sieben identischen ganztägigen NORMAL-Einträgen
pro Tag einen Hinweis auf Standardwerte. Der Mischkreis bleibt unverändert.

Each guide lists 575 public parameters. A dagger (†) marks labels derived from
controller text. When the unused second mixer reports seven identical full-day
NORMAL entries on every day, the week view identifies the unused defaults.
No circuit activation or schedule adjustment is needed.

## Deutsch

Unter **Einstellungen → Geräte & Dienste → HaHeliotherm → Konfigurieren**
für den nativen TCP-Eintrag die **Sprache der Parameternamen** wählen.
Deutsch und Englisch stehen unabhängig von der HA-Sprache zur Auswahl.
Die Voreinstellung ist Englisch. Beim Speichern
wird der Integrationseintrag neu geladen. Bestehende eigene Namen haben Vorrang.

Die Einstellung gilt für alle Benutzer dieses Eintrags. Nach dem Speichern
und erneuten Öffnen verwendet auch das Formular die gewählten Parameternamen.
Bedienhinweise folgen weiterhin dem HA-Profil. Der Parametercode steht in Klammern
hinter dem Namen, etwa **Betriebsart (SP13)**. Die Textsensoren behalten
ihren bisherigen Zustandswert für Automatisierungen. Die Attribute
`description_de` und `description_en` enthalten die jeweiligen Texte.

Die Bezeichnungen der Kundenfunktionen orientieren sich am
[Brötje Installationshandbuch BSW NEO 8–20, Kapitel 9](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf).
Die Zuordnung der Adressen stammt aus dem Projektkatalog. Wo keine
Menübezeichnung geprüft wurde, dienen Katalogtexte oder Reglernamen als
Ersatz. Der Menüplan auf S. 42 zeigt für Party M1 – VL_T min (SP250)
und Party M2 – VLT min (SP251) den Vorlauf, die Rohdaten nennen den Rücklauf.
Die Zuordnung am Gerät prüfen, bevor eine Schreibfreigabe erwogen wird.

## English

Choose **Settings → Devices & services → HaHeliotherm → Configure →
Parameter name language** for a native TCP entry. This changes shared names
such as **Operating mode (SP13)** and reloads the entry. English is the default.
Choose **Deutsch**, save and reopen Configure to see **Betriebsart (SP13)**
in the English interface. Parameter names are shared per entry and independent
of server and profile language. User-assigned names take precedence.
Text sensor states remain stable for automations. Both translations are
available in the attributes above. The Modbus path is unchanged.

Menu labels are mapped using the project catalogue. The manual's mixer
party menus refer to flow temperature, while the firmware labels refer to
return temperature. Verify the mapping on the physical controller first.
Changing the display language does not grant write access.

The Brötje operating manual 7709621-06 (figure 4, p. 19) and installation
manual 7709620-05 (figure 24, p. 42) place both minima under Zeitprogramme.
Heliotherm web control 321, Kundenebene, section 17.3 (p. 28) marks the
mixer entry as dependent on model, software and settings. These diagrams
do not establish native addresses or availability on an individual unit.
If the menu item cannot be verified, leave its write trial disabled.
