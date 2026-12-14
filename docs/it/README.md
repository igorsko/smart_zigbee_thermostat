# Smart Zigbee Thermostat

**Termostato Zigbee open source multistanza per stufe a pellet, caldaie e riscaldamento domestico.**

[English](../../README.md) | Italiano | [Slovenščina](../sl/README.md)

Perché regolare il riscaldamento usando la temperatura di una sola stanza, quando in casa sono già presenti diversi sensori wireless?

Il progetto mira a riutilizzare i sensori Zigbee esistenti, combinare le temperature di più ambienti e gestire localmente il riscaldamento tramite un ESP32-C6 e contatti puliti isolati, senza dipendere dal cloud o da Home Assistant.

**Stato: pre-alpha.** Non esiste ancora un firmware collaudato. Le funzionalità e la compatibilità descritte sono obiettivi progettuali.

## Funzionalità previste

- Associazione alla rete Zigbee esistente e ricezione diretta da sensori compatibili.
- Media aritmetica o ponderata, calibrazione e priorità dei locali.
- Esclusione delle misurazioni obsolete e gestione esplicita dei guasti.
- Programmazione oraria, isteresi, configurazione web e aggiornamenti autenticati.
- Integrazione opzionale con Home Assistant e MQTT.
- PCB open hardware e contenitore stampabile in 3D.

## Esempio

Soggiorno 22 °C (50%), cucina 20 °C (20%), camera 18 °C (30%): la temperatura ponderata è 20,4 °C.

## Compatibilità e sicurezza

La Thermorossi Slimquadro 9 Evo sarà il primo caso di studio, con un profilo di modulazione tramite ingresso termostato previsto dal produttore. Nessun collegamento è ancora stato validato. Altre stufe e caldaie richiederanno verifiche specifiche.

Il progetto non deve interrompere l'alimentazione della stufa né sostituirne le protezioni. L'installazione richiederà verifica elettrica e personale qualificato.

## Come iniziare

Per il primo esperimento bastano una scheda ESP32-C6, un cavo USB dati e almeno due sensori Zigbee commerciali. Non collegare relè o impianti di riscaldamento durante questa fase.

Consulta il [piano di collaudo](../bench-test.md) e la [roadmap](../../ROADMAP.md). Le istruzioni di installazione del firmware saranno disponibili dopo la prima compilazione riproducibile.

## Licenza e contributi

Il codice è distribuito con [GNU GPL v3](../../LICENSE). Le licenze hardware e delle dipendenze SDK sono ancora in valutazione. Sono benvenuti contributi e segnalazioni di compatibilità, senza divulgare chiavi Zigbee o identificativi privati.
