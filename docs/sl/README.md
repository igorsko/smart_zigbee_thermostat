# Smart Zigbee Thermostat

**Odprtokodni večsobni Zigbee termostat za peči na pelete, kotle in ogrevanje doma.**

[English](../../README.md) | [Italiano](../it/README.md) | Slovenščina

Zakaj bi ogrevanje uravnavali glede na temperaturo ene same sobe, če imate doma že več brezžičnih temperaturnih tipal?

Cilj projekta je uporabiti obstoječa Zigbee tipala, združiti meritve iz več prostorov in lokalno upravljati ogrevanje z ESP32-C6 ter izoliranimi brezpotencialnimi kontakti, brez odvisnosti od oblaka ali strežnika Home Assistant.

**Stanje: pre-alpha.** Delovanje programske opreme in združljivost naprav še nista potrjena. Opisane funkcije so načrtovane.

## Načrtovane funkcije

- Priključitev obstoječemu omrežju Zigbee in neposredno prejemanje meritev združljivih tipal.
- Aritmetično ali uteženo povprečje, kalibracija in prednost posameznih prostorov.
- Izločanje zastarelih meritev in obravnava napak.
- Urniki, histereza, spletna konfiguracija in overjene posodobitve.
- Izbirna integracija s Home Assistant in MQTT.
- Odprta zasnova tiskanega vezja in ohišje za 3D-tisk.

## Primer

Dnevna soba 22 °C (50 %), kuhinja 20 °C (20 %), spalnica 18 °C (30 %): utežena temperatura znaša 20,4 °C.

## Združljivost in varnost

Prvi predvideni preizkus bo peč Thermorossi Slimquadro 9 Evo z modulacijo prek termostatskega vhoda proizvajalca. Priključitev še ni bila potrjena. Druge naprave zahtevajo ločeno preverjanje.

Krmilnik ne sme prekiniti električnega napajanja peči ali nadomestiti njenih zaščit. Namestitev zahteva preverjanje električnega vmesnika in usposobljeno osebje.

## Prvi koraki

Za prvi laboratorijski preizkus potrebujete razvojno ploščo ESP32-C6, podatkovni USB-kabel in najmanj dve komercialni Zigbee tipali. V tej fazi ne priključujte relejev ali ogrevalnih naprav.

Glejte [načrt preizkusov](../bench-test.md) in [razvojni načrt](../../ROADMAP.md). Navodila za namestitev bodo dodana po prvi ponovljivi gradnji programske opreme.

## Licenca in sodelovanje

Izvorna koda je pod licenco [GNU GPL v3](../../LICENSE). Licence strojne opreme in odvisnosti SDK so še predmet pregleda. Prispevki in poročila o združljivosti so dobrodošli; ne objavljajte omrežnih ključev ali zasebnih identifikatorjev.
