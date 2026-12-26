# Parameternamen / Parameter names

## Deutsch

Unter **Einstellungen → Geräte & Dienste → HaHeliotherm → Konfigurieren**
für den nativen TCP-Eintrag die **Sprache der Parameternamen** wählen.
Deutsch und Englisch stehen zur Auswahl. Ohne gespeicherte Auswahl
gilt Deutsch bei deutscher HA-Serversprache, sonst Englisch. Beim Speichern
wird der Integrationseintrag neu geladen. Bestehende eigene Namen haben Vorrang.

Die Einstellung gilt für alle Benutzer dieses Eintrags. Die Sprache des
Optionsformulars folgt dem HA-Profil. Der Parametercode steht in Klammern
hinter dem Namen, etwa **Betriebsart (SP13)**. Die Textsensoren behalten
ihren bisherigen Zustandswert für Automatisierungen. Die Attribute
`description_de` und `description_en` enthalten die jeweiligen Texte.

Die Bezeichnungen der Kundenfunktionen orientieren sich am
[Brötje Installationshandbuch BSW NEO 8–20, Kapitel 9](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf).
Die Zuordnung der Adressen stammt aus dem Projektkatalog. Wo keine
Menübezeichnung geprüft wurde, dienen Katalogtexte oder Reglernamen als
Ersatz. Der Menüplan auf S. 42 zeigt für Party M1 – VLT min (SP250)
und Party M2 – VLT min (SP251) den Vorlauf, die Rohdaten nennen den Rücklauf.
Die Zuordnung am Gerät prüfen, bevor eine Schreibfreigabe erwogen wird.

## English

Choose **Settings → Devices & services → HaHeliotherm → Configure →
Parameter name language** for a native TCP entry. This changes shared names
such as **Operating mode (SP13)** and reloads the entry. German HA servers
default to German and other servers to English. User-assigned names take
precedence. The options form follows the viewer's HA profile.
Text sensor states remain stable for automations. Both translations are
available in the attributes above. The Modbus path is unchanged.

Menu labels are mapped using the project catalogue. The manual's mixer
party menus refer to flow temperature, while the firmware labels refer to
return temperature. Verify the mapping on the physical controller first.
Changing the display language does not grant write access.
