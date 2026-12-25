"""Write strings.json and translations/{en,nl,de}.json from one table (run from the repo root)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "custom_components" / "jk_bms_smart"

L = ("en", "nl", "de")


def t(en: str, nl: str, de: str) -> dict[str, str]:
    return {"en": en, "nl": nl, "de": de}


CONFIG = {
    "flow_title": t("{name}", "{name}", "{name}"),
    "step": {
        "user": {
            "title": t("Connect your JK BMS units", "Je JK BMS'en koppelen", "JK BMS verbinden"),
            "description": t(
                "How are the BMS units connected?\n\n**What you need:** a USB-RS485 adapter (preferably FTDI FT232R) or an RS485 network gateway, and a CAT5/6 cable cut open at one end: RJ45 **pin 1 = B (D−)**, **pin 2 = A (D+)**, **pin 3 = GND** (white-orange, orange, white-green).\n\n**Where:** the free **RS485-2** (parallel) socket on the communication board of the first or last pack — not CAN / RS485-1, that one goes to the inverter. Every pack needs its own DIP address.",
                "Hoe zitten de BMS'en aan Home Assistant?\n\n**Wat je nodig hebt:** een USB-RS485-adapter (liefst met FTDI FT232R-chip) of een RS485-netwerkgateway, en een netwerkkabel (CAT5/6) die je aan één kant doorknipt: RJ45 **pin 1 = B (D−)**, **pin 2 = A (D+)**, **pin 3 = GND** (wit-oranje, oranje, wit-groen).\n\n**Waar:** in de vrije **RS485-2**-bus (parallel) op de communicatieprint van het eerste of laatste pakket — niet in CAN / RS485-1, die gaat naar de omvormer. Elk pakket heeft een eigen DIP-adres.",
                "Wie sind die BMS verbunden?\n\n**Was du brauchst:** einen USB-RS485-Adapter (am besten FTDI FT232R) oder ein RS485-Netzwerk-Gateway und ein CAT5/6-Kabel, an einem Ende abgeschnitten: RJ45 **Pin 1 = B (D−)**, **Pin 2 = A (D+)**, **Pin 3 = GND** (weiß-orange, orange, weiß-grün).\n\n**Wo:** die freie **RS485-2**-Buchse (Parallel) auf der Kommunikationsplatine des ersten oder letzten Packs — nicht CAN / RS485-1, die geht zum Wechselrichter. Jedes Pack braucht eine eigene DIP-Adresse.",
            ),
            "menu_options": {
                "usb": t("USB-RS485 stick", "USB-RS485-stick", "USB-RS485-Stick"),
                "network": t("RS485 network gateway (Wi-Fi/Ethernet)", "RS485-netwerkgateway (wifi/ethernet)", "RS485-Netzwerk-Gateway (WLAN/Ethernet)"),
            },
        },
        "usb": {
            "title": t("Choose the USB stick", "Kies de USB-stick", "USB-Stick wählen"),
            "description": t(
                "Found {count} serial port(s); the most likely RS485 stick is on top. Not in the list? Choose … and type the path.\n\nThe port must be free: stop any add-on that uses it (e.g. a JK BMS add-on) first.",
                "{count} seriële poort(en) gevonden; de meest waarschijnlijke RS485-stick staat bovenaan. Staat hij er niet bij? Kies … en typ het pad.\n\nDe poort moet vrij zijn: zet een add-on die hem gebruikt (bijv. een JK BMS-add-on) eerst uit.",
                "{count} serielle(r) Port(s) gefunden; der wahrscheinlichste RS485-Stick steht oben. Nicht dabei? Wähle … und gib den Pfad ein.\n\nDer Port muss frei sein: stoppe zuerst ein Add-on, das ihn nutzt (z. B. ein JK-BMS-Add-on).",
            ),
            "data": {"device": t("Serial port", "Seriële poort", "Serieller Port"), "manual_path": t("Path (only for …)", "Pad (alleen bij …)", "Pfad (nur bei …)")},
        },
        "usb_confirm": {
            "title": t("RS485 stick found", "RS485-stick gevonden", "RS485-Stick gefunden"),
            "description": t(
                "A USB-RS485 stick was plugged in ({device}). Search it for JK BMS units?",
                "Er is een USB-RS485-stick aangesloten ({device}). Daarop zoeken naar JK BMS'en?",
                "Ein USB-RS485-Stick wurde angeschlossen ({device}). Darauf nach JK BMS suchen?",
            ),
        },
        "network": {
            "title": t("RS485 network gateway", "RS485-netwerkgateway", "RS485-Netzwerk-Gateway"),
            "description": t(
                "For converters such as Elfin EW11 or USR-TCP232 in transparent TCP server mode at 115200 baud, 8N1.",
                "Voor omzetters zoals Elfin EW11 of USR-TCP232 in transparante TCP-servermodus op 115200 baud, 8N1.",
                "Für Wandler wie Elfin EW11 oder USR-TCP232 im transparenten TCP-Server-Modus mit 115200 Baud, 8N1.",
            ),
            "data": {"host": t("IP address", "IP-adres", "IP-Adresse"), "port": t("TCP port", "TCP-poort", "TCP-Port")},
        },
        "found": {
            "title": t("{count} BMS unit(s) found", "{count} BMS('en) gevonden", "{count} BMS gefunden"),
            "description": t(
                "{units}\n\nBus mode: **{mode}** — *listen* means one BMS (address 0) is the master and Home Assistant only listens; *poll* means Home Assistant asks every BMS itself.\n\nGive the bank and each pack a name.",
                "{units}\n\nBusmodus: **{mode}** — *listen* betekent dat één BMS (adres 0) de master is en Home Assistant alleen meeluistert; *poll* betekent dat Home Assistant zelf elke BMS uitvraagt.\n\nGeef de accubank en elk pakket een naam.",
                "{units}\n\nBusmodus: **{mode}** — *listen* heißt, ein BMS (Adresse 0) ist Master und Home Assistant hört nur mit; *poll* heißt, Home Assistant fragt jedes BMS selbst ab.\n\nGib der Akkubank und jedem Pack einen Namen.",
            ),
            "data": {"title": t("Name of the battery bank", "Naam van de accubank", "Name der Akkubank")},
        },
        "failed": {
            "title": t("No JK BMS found yet", "Nog geen JK BMS gevonden", "Noch kein JK BMS gefunden"),
            "description": t(
                "Details: {detail}\n\nCheck: the adapter is in the **RS485-2** socket (not CAN / RS485-1), RJ45 pin 1 = B, 2 = A, 3 = GND (swap A and B if nothing comes in), and that no add-on uses the port. Tick the box to search again, untick to choose another port.",
                "Details: {detail}\n\nControleer: zit de adapter in de **RS485-2**-bus (niet CAN / RS485-1), RJ45 pin 1 = B, 2 = A, 3 = GND (A en B omwisselen als er niets binnenkomt) en of geen add-on de poort gebruikt. Vinkje aan = opnieuw zoeken, uit = andere poort kiezen.",
                "Details: {detail}\n\nPrüfe: steckt der Adapter in der **RS485-2**-Buchse (nicht CAN / RS485-1), RJ45 Pin 1 = B, 2 = A, 3 = GND (A und B tauschen, wenn nichts ankommt) und ob kein Add-on den Port nutzt. Haken = erneut suchen, ohne Haken = anderen Port wählen.",
            ),
            "data": {"retry": t("Search again on this port", "Opnieuw zoeken op deze poort", "Auf diesem Port erneut suchen")},
        },
    },
    "progress": {
        "probe": t(
            "Listening on the RS485 bus and looking for JK BMS units. This takes up to 40 seconds.",
            "Luisteren op de RS485-bus en zoeken naar JK BMS'en. Dit duurt tot 40 seconden.",
            "Höre am RS485-Bus mit und suche JK BMS. Das dauert bis zu 40 Sekunden.",
        )
    },
    "error": {
        "no_port": t("Choose a port or type a path.", "Kies een poort of typ een pad.", "Wähle einen Port oder gib einen Pfad ein."),
        "port_busy": t(
            "The port is in use by another program. Stop the add-on that uses it and try again.",
            "De poort is in gebruik door een ander programma. Zet de add-on die hem gebruikt uit en probeer opnieuw.",
            "Der Port wird von einem anderen Programm benutzt. Stoppe das Add-on und versuche es erneut.",
        ),
        "cannot_open": t("The port could not be opened.", "De poort kon niet worden geopend.", "Der Port konnte nicht geöffnet werden."),
        "no_bms": t(
            "No JK BMS answered on this port.", "Er antwoordde geen JK BMS op deze poort.", "Auf diesem Port hat kein JK BMS geantwortet."
        ),
        "unknown": t("Unexpected error, see the log.", "Onverwachte fout, zie het logboek.", "Unerwarteter Fehler, siehe Protokoll."),
    },
    "abort": {
        "already_configured": t("This port is already set up.", "Deze poort is al ingesteld.", "Dieser Port ist bereits eingerichtet."),
    },
}

OPTIONS = {
    "step": {
        "init": {
            "title": t("JK BMS Smart", "JK BMS Smart", "JK BMS Smart"),
            "menu_options": {
                "dashboard": t("Create dashboard", "Dashboard aanmaken", "Dashboard erstellen"),
                "names": t("Names of the packs", "Namen van de pakketten", "Namen der Packs"),
                "settings": t("Update interval", "Verversen", "Aktualisierung"),
                "notifications": t("Notifications", "Meldingen", "Benachrichtigungen"),
                "rescan": t("Search for BMS units again", "Opnieuw zoeken naar BMS'en", "Erneut nach BMS suchen"),
            },
        },
        "settings": {
            "title": t("Update interval", "Verversen", "Aktualisierung"),
            "description": t(
                "The interval is only used when Home Assistant polls the BMS units itself; with a master BMS (address 0) the master sets the pace.\n\n**Allow changing BMS settings** adds switches (charge, discharge, balance) and the protection settings, and makes the settings card editable. Changes go straight into the BMS: only change what you understand. With a master BMS the integration sends a change in a quiet moment on the bus and checks that the BMS confirms it.",
                "Het interval geldt alleen als Home Assistant de BMS'en zelf uitvraagt; met een master-BMS (adres 0) bepaalt die het tempo.\n\n**Instellingen van de BMS mogen wijzigen** voegt schakelaars toe (laden, ontladen, balanceren) en de beveiligingsinstellingen, en maakt de instellingenkaart bewerkbaar. Wijzigingen gaan direct de BMS in: verander alleen wat je begrijpt. Met een master-BMS stuurt de integratie een wijziging in een stil moment op de bus en controleert dat de BMS hem bevestigt.",
                "Das Intervall gilt nur, wenn Home Assistant die BMS selbst abfragt; mit einem Master-BMS (Adresse 0) gibt dieses den Takt vor.\n\n**Ändern der BMS-Einstellungen erlauben** fügt Schalter (Laden, Entladen, Balancieren) und die Schutzeinstellungen hinzu und macht die Einstellungskarte bearbeitbar. Änderungen gehen direkt ins BMS: nur ändern, was du verstehst. Mit Master-BMS sendet die Integration eine Änderung in einer ruhigen Busphase und prüft die Bestätigung.",
            ),
            "data": {
                "poll_interval": t("Ask every … seconds", "Elke … seconden uitvragen", "Alle … Sekunden abfragen"),
                "stale_after": t("Show as offline after … seconds without data", "Offline tonen na … seconden zonder gegevens", "Nach … Sekunden ohne Daten als offline zeigen"),
                "allow_changes": t("Allow changing BMS settings", "Instellingen van de BMS mogen wijzigen", "Ändern der BMS-Einstellungen erlauben"),
            },
        },
        "notifications": {
            "title": t("Notifications", "Meldingen", "Benachrichtigungen"),
            "description": t(
                "Get a message on your phone (Home Assistant app) and/or in the HA notifications when something needs attention. Every message waits a moment first (cell difference 5 minutes, temperature 1 minute, offline 1 minute, different settings 10 minutes), so short spikes never wake you up. {count} notify service(s) available.",
                "Krijg een bericht op je telefoon (Home Assistant-app) en/of in de meldingen van HA als er iets aandacht nodig heeft. Elk bericht wacht eerst even (celverschil 5 minuten, temperatuur 1 minuut, offline 1 minuut, andere instellingen 10 minuten), zodat korte pieken je nooit wakker maken. {count} meldingsdienst(en) beschikbaar.",
                "Erhalte eine Nachricht auf dem Handy (Home-Assistant-App) und/oder in den HA-Benachrichtigungen, wenn etwas Aufmerksamkeit braucht. Jede Meldung wartet zuerst kurz (Zelldifferenz 5 Minuten, Temperatur 1 Minute, offline 1 Minute, unterschiedliche Einstellungen 10 Minuten). {count} Benachrichtigungsdienst(e) verfügbar.",
            ),
            "data": {
                "notify_targets": t("Send to (phones)", "Sturen naar (telefoons)", "Senden an (Handys)"),
                "notify_persistent": t("Also show in Home Assistant notifications", "Ook tonen in de meldingen van Home Assistant", "Auch in den Home-Assistant-Benachrichtigungen zeigen"),
                "notify_events": t("Notify about", "Melden bij", "Melden bei"),
                "alert_delta_mv": t("Cell difference above", "Celverschil boven", "Zelldifferenz über"),
                "alert_temp_high": t("Temperature above", "Temperatuur boven", "Temperatur über"),
                "alert_temp_low": t("Temperature below", "Temperatuur onder", "Temperatur unter"),
                "alert_soc_low": t("Battery bank below (0 = off)", "Accubank onder (0 = uit)", "Akkubank unter (0 = aus)"),
                "notify_resolved": t("Also tell me when it is solved", "Ook melden als het opgelost is", "Auch melden, wenn es behoben ist"),
                "send_test": t("Send a test message now", "Nu een testbericht sturen", "Jetzt eine Testnachricht senden"),
            },
        },
        "names": {
            "title": t("Names of the packs", "Namen van de pakketten", "Namen der Packs"),
            "description": t("Packs on RS485 addresses {units}.", "Pakketten op RS485-adres {units}.", "Packs auf RS485-Adresse {units}."),
        },
        "rescan": {
            "title": t("Search again", "Opnieuw zoeken", "Erneut suchen"),
            "description": t(
                "Pauses reading for up to 40 seconds and searches the bus. Use this after adding a pack or changing a DIP address. Packs that are not found stay, so a pack that is switched off is not lost.",
                "Pauzeert het uitlezen tot 40 seconden en doorzoekt de bus. Gebruik dit na het toevoegen van een pakket of het wijzigen van een DIP-adres. Niet gevonden pakketten blijven staan, zodat een uitgeschakeld pakket niet verdwijnt.",
                "Pausiert das Auslesen bis zu 40 Sekunden und durchsucht den Bus. Nach dem Hinzufügen eines Packs oder Ändern einer DIP-Adresse nutzen. Nicht gefundene Packs bleiben erhalten.",
            ),
        },
        "rescan_done": {
            "title": t("Search finished", "Zoeken klaar", "Suche beendet"),
            "description": t(
                "Found: {found}\nNew: {new}\n{error}\n\nSubmit to save.",
                "Gevonden: {found}\nNieuw: {new}\n{error}\n\nOpslaan om over te nemen.",
                "Gefunden: {found}\nNeu: {new}\n{error}\n\nZum Übernehmen absenden.",
            ),
        },
        "dashboard": {
            "title": t("Create dashboard", "Dashboard aanmaken", "Dashboard erstellen"),
            "description": t(
                "Adds a dashboard \"Home battery\" to the sidebar with the battery bank and every pack with its cells. Your own dashboards are never changed. Press again later to refresh it. {error}",
                "Voegt een dashboard \"Thuisaccu\" toe aan de zijbalk met de accubank en elk pakket met zijn cellen. Je eigen dashboards worden nooit aangepast. Later nog eens drukken ververst het. {error}",
                "Fügt der Seitenleiste ein Dashboard \"Heimspeicher\" mit der Akkubank und jedem Pack mit seinen Zellen hinzu. Eigene Dashboards werden nie geändert. Später erneut drücken aktualisiert es. {error}",
            ),
        },
    },
    "progress": CONFIG["progress"],
    "error": {
        "not_admin": t("Only administrators can do this.", "Alleen beheerders kunnen dit.", "Nur Administratoren können das."),
        "dashboard_failed": t("Could not create the dashboard.", "Dashboard aanmaken lukte niet.", "Dashboard konnte nicht erstellt werden."),
    },
    "abort": {
        "dashboard_created": t(
            "Dashboard ready: open {url} or find \"Home battery\" in the sidebar.",
            "Dashboard klaar: open {url} of kies \"Thuisaccu\" in de zijbalk.",
            "Dashboard fertig: öffne {url} oder wähle \"Heimspeicher\" in der Seitenleiste.",
        )
    },
}

SENSORS = {
    "soc": t("State of charge", "Laadtoestand", "Ladezustand"),
    "voltage": t("Voltage", "Spanning", "Spannung"),
    "current": t("Current", "Stroom", "Strom"),
    "power": t("Power", "Vermogen", "Leistung"),
    "remaining_capacity": t("Remaining capacity", "Resterende capaciteit", "Restkapazität"),
    "full_capacity": t("Full capacity", "Volle capaciteit", "Volle Kapazität"),
    "stored_energy": t("Stored energy", "Opgeslagen energie", "Gespeicherte Energie"),
    "soh": t("State of health", "Gezondheid", "Gesundheitszustand"),
    "cycles": t("Cycles", "Cycli", "Zyklen"),
    "cycle_capacity": t("Total cycled capacity", "Totaal gecycleerde capaciteit", "Gesamte Zykluskapazität"),
    "cell_min": t("Lowest cell voltage", "Laagste celspanning", "Niedrigste Zellspannung"),
    "cell_max": t("Highest cell voltage", "Hoogste celspanning", "Höchste Zellspannung"),
    "cell_avg": t("Average cell voltage", "Gemiddelde celspanning", "Mittlere Zellspannung"),
    "cell_delta": t("Cell voltage difference", "Celspanningsverschil", "Zellspannungsdifferenz"),
    "cell_min_number": t("Lowest cell", "Laagste cel", "Niedrigste Zelle"),
    "cell_max_number": t("Highest cell", "Hoogste cel", "Höchste Zelle"),
    "mos_temperature": t("MOS temperature", "MOS-temperatuur", "MOS-Temperatur"),
    "balance_current": t("Balance current", "Balanceerstroom", "Balancierstrom"),
    "balance_state": t("Balancer", "Balancer", "Balancer"),
    "problems": t("Active alarms", "Actieve alarmen", "Aktive Alarme"),
    "energy_charged": t("Energy charged", "Energie geladen", "Energie geladen"),
    "energy_discharged": t("Energy discharged", "Energie ontladen", "Energie entladen"),
    "runtime": t("Running time", "Draaitijd", "Laufzeit"),
    "heater_current": t("Heater current", "Verwarmingsstroom", "Heizstrom"),
    "design_capacity": t("Design capacity", "Ontwerpcapaciteit", "Nennkapazität"),
    "cell_ovp": t("Cell overvoltage protection", "Cel-overspanningsbeveiliging", "Zellüberspannungsschutz"),
    "cell_uvp": t("Cell undervoltage protection", "Cel-onderspanningsbeveiliging", "Zellunterspannungsschutz"),
    "charge_voltage_setting": t("Charge voltage per cell", "Laadspanning per cel", "Ladespannung je Zelle"),
    "balance_trigger": t("Balance trigger difference", "Balanceren vanaf verschil", "Balancieren ab Differenz"),
    "max_charge_current": t("Max charge current", "Max. laadstroom", "Max. Ladestrom"),
    "max_discharge_current": t("Max discharge current", "Max. ontlaadstroom", "Max. Entladestrom"),
    "cell_voltage": t("Cell {cell}", "Cel {cell}", "Zelle {cell}"),
    "cell_resistance": t("Cell {cell} wire resistance", "Cel {cell} draadweerstand", "Zelle {cell} Leitungswiderstand"),
    "temperature": t("Temperature {sensor}", "Temperatuur {sensor}", "Temperatur {sensor}"),
    "bank_soc": t("State of charge", "Laadtoestand", "Ladezustand"),
    "bank_power": t("Power", "Vermogen", "Leistung"),
    "bank_current": t("Current", "Stroom", "Strom"),
    "bank_voltage": t("Voltage", "Spanning", "Spannung"),
    "bank_stored_energy": t("Stored energy", "Opgeslagen energie", "Gespeicherte Energie"),
    "bank_capacity_energy": t("Capacity", "Capaciteit", "Kapazität"),
    "bank_remaining_capacity": t("Remaining capacity", "Resterende capaciteit", "Restkapazität"),
    "bank_cell_min": t("Lowest cell voltage", "Laagste celspanning", "Niedrigste Zellspannung"),
    "bank_cell_max": t("Highest cell voltage", "Hoogste celspanning", "Höchste Zellspannung"),
    "bank_cell_delta": t("Cell voltage difference", "Celspanningsverschil", "Zellspannungsdifferenz"),
    "bank_temperature_max": t("Highest temperature", "Hoogste temperatuur", "Höchste Temperatur"),
    "bank_energy_charged": t("Energy charged", "Energie geladen", "Energie geladen"),
    "bank_energy_discharged": t("Energy discharged", "Energie ontladen", "Energie entladen"),
    "bank_units_online": t("Packs online", "Pakketten online", "Packs online"),
    "bank_soc_spread": t("Charge difference between packs", "Ladingsverschil tussen pakketten", "Ladungsdifferenz zwischen Packs"),
    "bank_time_to_full": t("Time to full", "Tijd tot vol", "Zeit bis voll"),
    "bank_time_to_empty": t("Time to empty", "Tijd tot leeg", "Zeit bis leer"),
    "time_to_full": t("Time to full", "Tijd tot vol", "Zeit bis voll"),
    "time_to_empty": t("Time to empty", "Tijd tot leeg", "Zeit bis leer"),
    "weakest_cell": t("Weakest cell", "Zwakste cel", "Schwächste Zelle"),
    "cell_delta_max_today": t("Largest cell difference today", "Grootste celverschil vandaag", "Größte Zelldifferenz heute"),
    'status': t('Status', 'Status', 'Status'),
    'c_rate': t('C-rate', 'C-waarde', 'C-Rate'),
    'temperature_max': t('Highest temperature', 'Hoogste temperatuur', 'Höchste Temperatur'),
    'charged_today': t('Charged today', 'Vandaag geladen', 'Heute geladen'),
    'discharged_today': t('Discharged today', 'Vandaag ontladen', 'Heute entladen'),
    'peak_charge_today': t('Peak charge power today', 'Piek laden vandaag', 'Spitze Laden heute'),
    'peak_discharge_today': t('Peak discharge power today', 'Piek ontladen vandaag', 'Spitze Entladen heute'),
    'soc_min_today': t('Lowest charge today', 'Laagste lading vandaag', 'Niedrigste Ladung heute'),
    'soc_max_today': t('Highest charge today', 'Hoogste lading vandaag', 'Höchste Ladung heute'),
    'last_full': t('Last full charge', 'Laatst vol geladen', 'Zuletzt voll geladen'),
    'days_since_full': t('Days since full', 'Dagen sinds vol', 'Tage seit voll'),
    'available_energy': t('Available above reserve', 'Beschikbaar boven reserve', 'Verfügbar über Reserve'),
    'resistance_max': t('Highest wire resistance', 'Hoogste draadweerstand', 'Höchster Leitungswiderstand'),
    'resistance_max_cell': t('Cell with highest resistance', 'Cel met hoogste weerstand', 'Zelle mit höchstem Widerstand'),
    'bank_status': t('Status', 'Status', 'Status'),
    'bank_c_rate': t('C-rate', 'C-waarde', 'C-Rate'),
    'bank_temperature_min': t('Lowest temperature', 'Laagste temperatuur', 'Niedrigste Temperatur'),
    'bank_charged_today': t('Charged today', 'Vandaag geladen', 'Heute geladen'),
    'bank_discharged_today': t('Discharged today', 'Vandaag ontladen', 'Heute entladen'),
    'bank_peak_charge_today': t('Peak charge power today', 'Piek laden vandaag', 'Spitze Laden heute'),
    'bank_peak_discharge_today': t('Peak discharge power today', 'Piek ontladen vandaag', 'Spitze Entladen heute'),
    'bank_soc_min_today': t('Lowest charge today', 'Laagste lading vandaag', 'Niedrigste Ladung heute'),
    'bank_soc_max_today': t('Highest charge today', 'Hoogste lading vandaag', 'Höchste Ladung heute'),
    'bank_efficiency': t('Round-trip efficiency (30 days)', 'Rendement (30 dagen)', 'Wirkungsgrad (30 Tage)'),
    'bank_available_energy': t('Available above reserve', 'Beschikbaar boven reserve', 'Verfügbar über Reserve'),
    'bank_time_to_reserve': t('Time until reserve', 'Tijd tot reserve', 'Zeit bis Reserve'),
    'bank_weakest_pack': t('Lowest pack', 'Leegste pakket', 'Leerstes Pack'),
    'bank_days_since_full': t('Days since full', 'Dagen sinds vol', 'Tage seit voll'),
    'bank_firmware_updates': t('Firmware updates available', 'Firmware-updates beschikbaar', 'Firmware-Updates verfügbar'),
}
BALANCE_STATES = {
    "off": t("Idle", "Rust", "Ruhe"),
    "charging": t("Moving charge (charging)", "Verplaatst lading (laden)", "Verschiebt Ladung (Laden)"),
    "discharging": t("Moving charge (discharging)", "Verplaatst lading (ontladen)", "Verschiebt Ladung (Entladen)"),
}
STATUS_STATES = {"idle": t("Idle", "Rust", "Ruhe"), "charging": t("Charging", "Laden", "Lädt"), "discharging": t("Discharging", "Ontladen", "Entlädt")}
BINARY = {
    "online": t("Connected", "Verbonden", "Verbunden"),
    "charging_enabled": t("Charging allowed", "Laden toegestaan", "Laden erlaubt"),
    "discharging_enabled": t("Discharging allowed", "Ontladen toegestaan", "Entladen erlaubt"),
    "balancing": t("Balancing", "Balanceren", "Balancieren"),
    "heating": t("Heating", "Verwarming", "Heizung"),
    "charger_plugged": t("Charger connected", "Lader aangesloten", "Ladegerät angeschlossen"),
    "precharge": t("Precharge", "Voorladen", "Vorladung"),
    "problem": t("Problem", "Probleem", "Problem"),
    "bank_problem": t("Problem", "Probleem", "Problem"),
    "settings_mismatch": t("Pack settings differ", "Instellingen verschillen per pakket", "Pack-Einstellungen unterschiedlich"),
    'bank_charging': t('Charging', 'Aan het laden', 'Lädt'),
    'bank_discharging': t('Discharging', 'Aan het ontladen', 'Entlädt'),
    'bank_full': t('Full', 'Vol', 'Voll'),
    'bank_low': t('Almost empty', 'Bijna leeg', 'Fast leer'),
    'delta_warning': t('Cell difference warning', 'Waarschuwing celverschil', 'Warnung Zelldifferenz'),
    'temperature_warning': t('Temperature warning', 'Waarschuwing temperatuur', 'Warnung Temperatur'),
    'cell_warning': t('Cell voltage warning', 'Waarschuwing celspanning', 'Warnung Zellspannung'),
    'current_warning': t('High current warning', 'Waarschuwing hoge stroom', 'Warnung hoher Strom'),
    'full_charge_needed': t('Full charge needed', 'Vol laden nodig', 'Vollladung nötig'),
}
SWITCHES = {
    "charge_switch": t("Charging", "Laden", "Laden"),
    "discharge_switch": t("Discharging", "Ontladen", "Entladen"),
    "balance_switch": t("Balancer", "Balanceren", "Balancer"),
    'notify_enabled': t('Phone notifications', 'Telefoonmeldingen', 'Handy-Benachrichtigungen'),
    'quiet_hours': t('Quiet hours', 'Stille uren', 'Ruhezeiten'),
    'critical_push': t('Urgent alarms break silent mode', 'Spoedalarmen door stille stand', 'Notfallalarme trotz Stumm'),
    'daily_report': t('Daily report', 'Dagrapport', 'Tagesbericht'),
    'weekly_report': t('Weekly report (Sunday)', 'Weekrapport (zondag)', 'Wochenbericht (Sonntag)'),
    'daily_backup': t('Automatic settings backup', 'Automatische instellingen-back-up', 'Automatische Einstellungssicherung'),
    'firmware_check': t('Firmware check', 'Firmwarecontrole', 'Firmware-Prüfung'),
}
import sys  # noqa: E402

sys.path.insert(0, str(ROOT))
from labels import SETTING_LABELS  # noqa: E402

NUMBERS = {f"set_{k}": t(*v) for k, v in SETTING_LABELS.items() if not k.endswith("_switch")}
NUMBERS.update({
    'reserve_soc': t('Reserve to keep', 'Reserve om te bewaren', 'Reserve behalten'),
    'alert_soc_low': t('Alert: almost empty below', 'Melding: bijna leeg onder', 'Meldung: fast leer unter'),
    'alert_soc_high': t('Alert: well charged above', 'Melding: goed gevuld boven', 'Meldung: gut geladen über'),
    'alert_delta_mv': t('Alert: cell difference above', 'Melding: celverschil boven', 'Meldung: Zelldifferenz über'),
    'alert_temp_high': t('Alert: too warm above', 'Melding: te warm boven', 'Meldung: zu warm über'),
})
BUTTONS = {
    'test_notification': t('Send test notification', 'Testmelding sturen', 'Testnachricht senden'),
    'report_day': t('Send daily report now', 'Dagrapport nu sturen', 'Tagesbericht jetzt senden'),
    'report_week': t('Send weekly report now', 'Weekrapport nu sturen', 'Wochenbericht jetzt senden'),
    'mute_8h': t('Quiet for 8 hours', '8 uur stil', '8 Stunden stumm'),
    'unmute': t('Notifications on again', 'Meldingen weer aan', 'Benachrichtigungen wieder an'),
    'backup_all': t('Back up all packs', 'Back-up van alle pakketten', 'Alle Packs sichern'),
    'check_firmware': t('Check firmware now', 'Nu op firmware controleren', 'Jetzt Firmware prüfen'),
    'refresh_info': t('Read device info again', 'Apparaatinfo opnieuw uitlezen', 'Geräteinfo neu lesen'),
    'backup': t('Back up settings', 'Instellingen back-uppen', 'Einstellungen sichern'),
    'reset_statistics': t('Reset weakest-cell statistics', 'Zwakste-cel-statistiek wissen', 'Schwächste-Zelle-Statistik löschen'),
}
EXCEPTIONS = {
    "port_busy": t(
        "The RS485 port is in use ({error}). Stop the add-on or program that uses it.",
        "De RS485-poort is in gebruik ({error}). Zet de add-on of het programma dat hem gebruikt uit.",
        "Der RS485-Port ist belegt ({error}). Stoppe das Add-on oder Programm, das ihn nutzt.",
    ),
    "port_error": t("The RS485 port could not be opened: {error}", "De RS485-poort kon niet worden geopend: {error}", "Der RS485-Port konnte nicht geöffnet werden: {error}"),
    "no_bus": t("JK BMS Smart is not set up.", "JK BMS Smart is niet ingesteld.", "JK BMS Smart ist nicht eingerichtet."),
    "dashboard_failed": t("Could not create the dashboard: {error}", "Dashboard aanmaken lukte niet: {error}", "Dashboard konnte nicht erstellt werden: {error}"),
}
SERVICES = {
    "set_setting": {
        "name": t("Change BMS setting", "BMS-instelling wijzigen", "BMS-Einstellung ändern"),
        "description": t(
            "Writes one setting into one JK BMS, or into every pack of the bank (administrators only; 'Allow changing BMS settings' must be on).",
            "Schrijft één instelling in één JK BMS, of in alle pakketten van de bank (alleen beheerders; 'Instellingen van de BMS mogen wijzigen' moet aan staan).",
            "Schreibt eine Einstellung in ein JK BMS oder in alle Packs der Bank (nur Administratoren; 'Ändern der BMS-Einstellungen erlauben' muss an sein).",
        ),
        "fields": {
            "entity_id": {"name": t("Pack", "Pakket", "Pack"), "description": t("Any JK BMS Smart entity of the pack.", "Een willekeurige JK BMS Smart-entiteit van het pakket.", "Eine beliebige JK-BMS-Smart-Entität des Packs.")},
            "key": {"name": t("Setting", "Instelling", "Einstellung"), "description": t("Which setting.", "Welke instelling.", "Welche Einstellung.")},
            "value": {"name": t("Value", "Waarde", "Wert"), "description": t("Volts, amps, Ah or °C; switches 1 = on, 0 = off.", "Volt, ampère, Ah of °C; schakelaars 1 = aan, 0 = uit.", "Volt, Ampere, Ah oder °C; Schalter 1 = an, 0 = aus.")},
            "all_packs": {"name": t("All packs", "Alle pakketten", "Alle Packs"), "description": t("Apply to every pack of the bank.", "Toepassen op alle pakketten van de bank.", "Auf alle Packs der Bank anwenden.")},
        },
    },
    "copy_settings": {
        "name": t("Make packs equal", "Pakketten gelijk trekken", "Packs angleichen"),
        "description": t(
            "Copies the protection and balancer settings of one pack to the other packs (administrators only). Switches and capacity are left alone unless asked. Every target pack is backed up first.",
            "Kopieert de beveiligings- en balancerinstellingen van één pakket naar de andere pakketten (alleen beheerders). Schakelaars en capaciteit blijven staan, tenzij je dat vraagt. Van elk doelpakket wordt eerst een back-up gemaakt.",
            "Kopiert die Schutz- und Balancer-Einstellungen eines Packs auf die anderen Packs (nur Administratoren). Schalter und Kapazität bleiben, außer gewünscht. Vorher wird jedes Ziel-Pack gesichert.",
        ),
        "fields": {
            "source": {"name": t("Copy from", "Kopiëren van", "Kopieren von"), "description": t("Any entity of the pack with the right settings.", "Een entiteit van het pakket met de goede instellingen.", "Eine Entität des Packs mit den richtigen Einstellungen.")},
            "targets": {"name": t("Copy to", "Kopiëren naar", "Kopieren nach"), "description": t("Entities of the target packs; empty = all other packs.", "Entiteiten van de doelpakketten; leeg = alle andere pakketten.", "Entitäten der Ziel-Packs; leer = alle anderen Packs.")},
            "keys": {"name": t("Only these settings", "Alleen deze instellingen", "Nur diese Einstellungen"), "description": t("Setting keys, e.g. cell_ovp; empty = all.", "Instellingssleutels, bijv. cell_ovp; leeg = alle.", "Einstellungsschlüssel, z. B. cell_ovp; leer = alle.")},
            "include_capacity": {"name": t("Also capacity", "Ook capaciteit", "Auch Kapazität"), "description": t("Copy the battery capacity (Ah) too.", "Ook de accucapaciteit (Ah) kopiëren.", "Auch die Akkukapazität (Ah) kopieren.")},
            "dry_run": {"name": t("Only show", "Alleen tonen", "Nur anzeigen"), "description": t("Return what would change without writing.", "Laat zien wat er zou veranderen, zonder te schrijven.", "Zeigt, was sich ändern würde, ohne zu schreiben.")},
        },
    },
    "backup_settings": {
        "name": t("Back up settings", "Instellingen back-uppen", "Einstellungen sichern"),
        "description": t(
            "Saves the settings of a pack (or of every pack, for a bank entity) to a JSON file in config/jk_bms_smart/backups.",
            "Slaat de instellingen van een pakket (of van alle pakketten, bij een bank-entiteit) op in een JSON-bestand in config/jk_bms_smart/backups.",
            "Speichert die Einstellungen eines Packs (oder aller Packs bei einer Bank-Entität) als JSON in config/jk_bms_smart/backups.",
        ),
        "fields": {"entity_id": {"name": t("Pack or bank", "Pakket of bank", "Pack oder Bank"), "description": t("Any JK BMS Smart entity.", "Een JK BMS Smart-entiteit.", "Eine JK-BMS-Smart-Entität.")}},
    },
    "restore_settings": {
        "name": t("Restore settings", "Instellingen terugzetten", "Einstellungen wiederherstellen"),
        "description": t(
            "Writes the settings from a backup file back into a pack (administrators only). Only values that differ are written.",
            "Schrijft de instellingen uit een back-upbestand terug in een pakket (alleen beheerders). Alleen afwijkende waarden worden geschreven.",
            "Schreibt die Einstellungen aus einer Sicherung zurück in ein Pack (nur Administratoren). Nur abweichende Werte werden geschrieben.",
        ),
        "fields": {
            "entity_id": {"name": t("Pack", "Pakket", "Pack"), "description": t("Entity of the pack to restore to (a bank entity uses the pack the backup came from).", "Entiteit van het pakket waarin je terugzet (bij een bank-entiteit: het pakket waar de back-up van is).", "Entität des Ziel-Packs (bei Bank-Entität: das Pack der Sicherung).")},
            "file": {"name": t("Backup file", "Back-upbestand", "Sicherungsdatei"), "description": t("File name in config/jk_bms_smart/backups.", "Bestandsnaam in config/jk_bms_smart/backups.", "Dateiname in config/jk_bms_smart/backups.")},
            "include_switches": {"name": t("Also switches", "Ook schakelaars", "Auch Schalter"), "description": t("Also restore charge / discharge / balance on-off.", "Ook laden / ontladen / balanceren aan-uit terugzetten.", "Auch Laden / Entladen / Balancer an-aus wiederherstellen.")},
            "dry_run": {"name": t("Only show", "Alleen tonen", "Nur anzeigen"), "description": t("Return what would change without writing.", "Laat zien wat er zou veranderen, zonder te schrijven.", "Zeigt, was sich ändern würde, ohne zu schreiben.")},
        },
    },
    "reset_cell_statistics": {
        "name": t("Reset weakest-cell statistics", "Zwakste-cel-statistiek wissen", "Statistik der schwächsten Zelle zurücksetzen"),
        "description": t(
            "Starts counting again which cell runs out first, e.g. after replacing or top-balancing cells. Daily history is kept.",
            "Begint opnieuw te tellen welke cel als eerste leeg raakt, bijv. na het vervangen of top-balanceren van cellen. De daggeschiedenis blijft staan.",
            "Zählt neu, welche Zelle zuerst leer wird, z. B. nach Zellentausch oder Top-Balancing. Der Tagesverlauf bleibt.",
        ),
        "fields": {"entity_id": {"name": t("Pack or bank", "Pakket of bank", "Pack oder Bank"), "description": t("Any JK BMS Smart entity.", "Een JK BMS Smart-entiteit.", "Eine JK-BMS-Smart-Entität.")}},
    },
    "send_report": {
        "name": t("Send battery report", "Accurapport sturen", "Akkubericht senden"),
        "description": t("Sends the day or week report now.", "Stuurt nu het dag- of weekrapport.", "Sendet jetzt den Tages- oder Wochenbericht."),
        "fields": {
            "config_entry_id": {"name": t("Battery bank", "Accubank", "Akkubank"), "description": t("Empty = all.", "Leeg = alle.", "Leer = alle.")},
            "period": {"name": t("Period", "Periode", "Zeitraum"), "description": t("Day or week.", "Dag of week.", "Tag oder Woche.")},
        },
    },
    "mute_notifications": {
        "name": t("Quiet for a while", "Een tijdje stil", "Eine Weile stumm"),
        "description": t("Holds non-urgent messages for some hours (0 = on again).", "Houdt niet-dringende meldingen een aantal uren vast (0 = weer aan).", "Hält nicht dringende Meldungen einige Stunden zurück (0 = wieder an)."),
        "fields": {
            "config_entry_id": {"name": t("Battery bank", "Accubank", "Akkubank"), "description": t("Empty = all.", "Leeg = alle.", "Leer = alle.")},
            "hours": {"name": t("Hours", "Uren", "Stunden"), "description": t("How long.", "Hoe lang.", "Wie lange.")},
        },
    },
    "test_notification": {
        "name": t("Send test notification", "Testmelding sturen", "Testnachricht senden"),
        "description": t("Sends a test message to the chosen phones.", "Stuurt een testbericht naar de gekozen telefoons.", "Sendet eine Testnachricht an die gewählten Handys."),
        "fields": {"config_entry_id": {"name": t("Battery bank", "Accubank", "Akkubank"), "description": t("Empty = all.", "Leeg = alle.", "Leer = alle.")}},
    },
    "create_dashboard": {
        "name": t("Create dashboard", "Dashboard aanmaken", "Dashboard erstellen"),
        "description": t(
            "Adds or refreshes the JK BMS Smart dashboard (administrators only).",
            "Maakt of ververst het JK BMS Smart-dashboard (alleen beheerders).",
            "Erstellt oder aktualisiert das JK-BMS-Smart-Dashboard (nur Administratoren).",
        ),
        "fields": {
            "config_entry_id": {
                "name": t("Battery bank", "Accubank", "Akkubank"),
                "description": t("Only needed with more than one bus.", "Alleen nodig bij meer dan één bus.", "Nur bei mehr als einem Bus nötig."),
            }
        },
    }
}


OPTIONS["step"]["limits"] = {"title": t("Limits", "Grenswaarden", "Grenzwerte"), "description": t("When should something count as a warning?", "Wanneer is iets een waarschuwing?", "Wann gilt etwas als Warnung?"), "data": {'alert_soc_low': t('Almost empty below (bank)', 'Bijna leeg onder (bank)', 'Fast leer unter (Bank)'), 'alert_soc_high': t('Well charged above', 'Goed gevuld boven', 'Gut geladen über'), 'reserve_soc': t('Reserve to keep in the battery', 'Reserve om in de accu te houden', 'Reserve im Akku behalten'), 'alert_delta_mv': t('Cell difference above', 'Celverschil boven', 'Zelldifferenz über'), 'alert_cell_low': t('Cell too low below', 'Cel te laag onder', 'Zelle zu niedrig unter'), 'alert_cell_high': t('Cell too high above', 'Cel te hoog boven', 'Zelle zu hoch über'), 'alert_temp_high': t('Too warm above', 'Te warm boven', 'Zu warm über'), 'alert_temp_low': t('Too cold below', 'Te koud onder', 'Zu kalt unter'), 'alert_soc_spread': t('Charge difference between packs above', 'Ladingsverschil tussen pakketten boven', 'Ladungsdifferenz der Packs über'), 'alert_current_high': t('Current per pack above', 'Stroom per pakket boven', 'Strom je Pack über'), 'alert_full_days': t('Full charge overdue after', 'Vol laden nodig na', 'Vollladung fällig nach'), 'alert_soh_low': t('State of health below', 'Gezondheid onder', 'Gesundheit unter')}}
OPTIONS["step"]["quiet"] = {"title": t("Quiet hours, reports and automation", "Stille uren, rapporten en automatisch", "Ruhezeiten, Berichte und Automatik"), "description": t("Held messages arrive as one summary when the quiet time is over.", "Vastgehouden meldingen komen na de stilte als één overzicht.", "Zurückgehaltene Meldungen kommen danach gesammelt."), "data": {'quiet_hours': t('Use quiet hours', 'Stille uren gebruiken', 'Ruhezeiten nutzen'), 'quiet_start': t('Quiet from', 'Stil vanaf', 'Ruhe ab'), 'quiet_end': t('Quiet until', 'Stil tot', 'Ruhe bis'), 'quiet_allow_critical': t('Urgent alarms still come through', 'Dringende alarmen komen toch door', 'Dringende Alarme kommen trotzdem'), 'critical_push': t('Urgent alarms with sound, also on silent', 'Dringende alarmen met geluid, ook op stil', 'Dringende Alarme mit Ton, auch stumm'), 'remind_hours': t('Repeat urgent alarms every (0 = once)', 'Dringende alarmen herhalen om de (0 = één keer)', 'Dringende Alarme wiederholen alle (0 = einmal)'), 'daily_report': t('Daily report', 'Dagrapport', 'Tagesbericht'), 'weekly_report': t('Weekly report on Sunday', 'Weekrapport op zondag', 'Wochenbericht am Sonntag'), 'report_time': t('Report at', 'Rapport om', 'Bericht um'), 'daily_backup': t('Back up BMS settings automatically when they change', 'BMS-instellingen automatisch back-uppen als ze wijzigen', 'BMS-Einstellungen bei Änderung automatisch sichern'), 'firmware_check': t('Check for new JK firmware', 'Controleren op nieuwe JK-firmware', 'Auf neue JK-Firmware prüfen')}}
OPTIONS["step"]["init"].setdefault("menu_options", {}).update({"limits": t("Limits", "Grenswaarden", "Grenzwerte"), "quiet": t("Quiet hours, reports, automation", "Stille uren, rapporten, automatisch", "Ruhezeiten, Berichte, Automatik")})
OPTIONS["step"]["notifications"]["data"]["notify_enabled"] = t("Send notifications to phones", "Meldingen naar telefoons sturen", "Benachrichtigungen an Handys senden")
for _k in ("alert_delta_mv", "alert_temp_high", "alert_temp_low", "alert_soc_low"):
    OPTIONS["step"]["notifications"]["data"].pop(_k, None)

def pick(node, lang):
    if isinstance(node, dict):
        if set(node) == set(L):
            return node[lang]
        return {k: pick(v, lang) for k, v in node.items()}
    return node


NAME_FIELDS = {
    f"name_{a}": t(f"Name of the pack on address {a}", f"Naam van het pakket op adres {a}", f"Name des Packs auf Adresse {a}")
    for a in range(16)
}
CONFIG["step"]["found"]["data"].update(NAME_FIELDS)
OPTIONS["step"]["names"]["data"] = dict(NAME_FIELDS)


SELECTOR = {
    "notify_events": {"options": {
        'soc_high': t('Battery well charged', 'Accu goed gevuld', 'Akku gut geladen'),
        'full': t('Battery full', 'Accu vol', 'Akku voll'),
        'charge_blocked': t('Charging switched off by the BMS', 'Laden door de BMS uitgezet', 'Laden vom BMS abgeschaltet'),
        'discharge_blocked': t('Discharging switched off by the BMS', 'Ontladen door de BMS uitgezet', 'Entladen vom BMS abgeschaltet'),
        'cell_low': t('A cell is too low', 'Een cel staat te laag', 'Eine Zelle ist zu niedrig'),
        'cell_high': t('A cell is too high', 'Een cel staat te hoog', 'Eine Zelle ist zu hoch'),
        'spread': t('Packs differ in charge', 'Pakketten verschillen in lading', 'Packs unterschiedlich geladen'),
        'current_high': t('High current', 'Hoge stroom', 'Hoher Strom'),
        'heating': t('Heater on', 'Verwarming aan', 'Heizung an'),
        'full_overdue': t('Not fully charged for a long time', 'Lang niet vol geladen', 'Lange nicht vollgeladen'),
        'soh_low': t('State of health low', 'Gezondheid gedaald', 'Gesundheit niedrig'),
        'firmware': t('New JK firmware available', 'Nieuwe JK-firmware beschikbaar', 'Neue JK-Firmware verfügbar'),
        'settings_changed': t('A BMS setting was changed', 'Een BMS-instelling is gewijzigd', 'Eine BMS-Einstellung wurde geändert'),
        "offline": t("Pack or RS485 connection offline", "Pakket of RS485-verbinding offline", "Pack oder RS485-Verbindung offline"),
        "alarm": t("BMS alarms (protection tripped)", "BMS-alarmen (beveiliging aangesproken)", "BMS-Alarme (Schutz ausgelöst)"),
        "delta": t("Cells drift apart", "Cellen lopen uit elkaar", "Zellen driften auseinander"),
        "temp": t("Too warm / too cold", "Te warm / te koud", "Zu warm / zu kalt"),
        "soc_low": t("Battery bank almost empty", "Accubank bijna leeg", "Akkubank fast leer"),
        "mismatch": t("Packs have different settings", "Pakketten hebben andere instellingen", "Packs haben unterschiedliche Einstellungen"),
    }}
}
ISSUES = {
    "port_lost": {
        "title": t("JK BMS Smart: RS485 connection lost", "JK BMS Smart: RS485-verbinding weg", "JK BMS Smart: RS485-Verbindung verloren"),
        "description": t(
            "The USB-RS485 adapter or network gateway does not answer ({error}). Check that the stick is plugged in, that no add-on uses the port, and the gateway's power. This message disappears by itself when the connection is back.",
            "De USB-RS485-adapter of netwerkgateway antwoordt niet ({error}). Controleer of de stick erin zit, of geen add-on de poort gebruikt en de voeding van de gateway. Dit bericht verdwijnt vanzelf als de verbinding terug is.",
            "Der USB-RS485-Adapter oder das Netzwerk-Gateway antwortet nicht ({error}). Prüfe, ob der Stick steckt, ob kein Add-on den Port nutzt und die Stromversorgung des Gateways. Diese Meldung verschwindet von selbst.",
        ),
    },
    "pack_offline": {
        "title": t("JK BMS Smart: {pack} sends no data", "JK BMS Smart: {pack} stuurt geen gegevens", "JK BMS Smart: {pack} sendet keine Daten"),
        "description": t(
            "{pack} has not been heard for more than 10 minutes while other packs are. Check the RS485 (parallel) cable between the packs, the DIP address and that the pack is switched on. This message disappears by itself.",
            "{pack} is al meer dan 10 minuten niet gehoord terwijl de andere pakketten wel praten. Controleer de RS485-kabel (parallel) tussen de pakketten, het DIP-adres en of het pakket aan staat. Dit bericht verdwijnt vanzelf.",
            "{pack} wurde seit über 10 Minuten nicht gehört. Prüfe das RS485-Kabel (parallel) zwischen den Packs, die DIP-Adresse und ob das Pack eingeschaltet ist. Diese Meldung verschwindet von selbst.",
        ),
    },
    "settings_mismatch": {
        "title": t("JK BMS Smart: packs have different settings", "JK BMS Smart: pakketten hebben andere instellingen", "JK BMS Smart: Packs haben unterschiedliche Einstellungen"),
        "description": t(
            "Packs in one bank should protect and balance the same way. Different: {keys}.\n\nOpen the JK BMS Smart dashboard → Settings and press **Make equal**, or call the action `jk_bms_smart.copy_settings`. A backup of every pack is made first.",
            "Pakketten in één bank horen op dezelfde manier te beveiligen en balanceren. Verschillend: {keys}.\n\nOpen het JK BMS Smart-dashboard → Instellingen en druk op **Gelijk trekken**, of gebruik de actie `jk_bms_smart.copy_settings`. Van elk pakket wordt eerst een back-up gemaakt.",
            "Packs einer Bank sollten gleich schützen und balancieren. Unterschiedlich: {keys}.\n\nÖffne das JK-BMS-Smart-Dashboard → Einstellungen und drücke **Angleichen** oder nutze die Aktion `jk_bms_smart.copy_settings`. Vorher wird von jedem Pack eine Sicherung erstellt.",
        ),
    },
}


def build(lang: str) -> dict:
    sensor = {k: {"name": v} for k, v in SENSORS.items()}
    sensor["balance_state"]["state"] = BALANCE_STATES
    sensor["status"]["state"] = sensor["bank_status"]["state"] = STATUS_STATES
    out = {
        "config": CONFIG,
        "options": OPTIONS,
        "entity": {"sensor": sensor, "binary_sensor": {k: {"name": v} for k, v in BINARY.items()},
                   "switch": {k: {"name": v} for k, v in SWITCHES.items()},
                   "number": {k: {"name": v} for k, v in NUMBERS.items()},
                   "button": {k: {"name": v} for k, v in BUTTONS.items()},
                   "update": {"firmware": {"name": t("Firmware", "Firmware", "Firmware")}}},
        "exceptions": {k: {"message": v} for k, v in EXCEPTIONS.items()},
        "services": SERVICES,
        "selector": SELECTOR,
        "issues": ISSUES,
    }
    return pick(out, lang)


def main() -> None:
    (ROOT / "translations").mkdir(exist_ok=True)
    for lang in L:
        (ROOT / "translations" / f"{lang}.json").write_text(json.dumps(build(lang), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "strings.json").write_text(json.dumps(build("en"), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
