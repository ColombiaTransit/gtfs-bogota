# TODO

## Haltes zonder loopoverstap in OTP (TransMilenio-stations en enkele SITP-haltes)

**Gevonden 7 december 2026** bij het nakijken van OTP's data-importrapport (`StopNotLinkedForTransfers`, otp-docker, graph `20261207T095551Z`) en navragen in OTP en OSM.

OTP berekent bij het bouwen van de graph loopoverstappen tussen haltes over het OSM-stratennet. Bij de haltes hieronder ligt binnen loopafstand een halte met **andere lijnen**, maar OTP vindt geen looproute: overstappen kan daar niet en reisadviezen maken omwegen.

(Daarnaast meldt OTP ±50 Bogotá-haltes die alleen haltes van dezelfde lijnen in de buurt hebben, vooral wijkbusjes op de heuvels — Cerros Norte, Soratama, El Paraíso, La Sureña, San Luis/La Calera — en landelijke lijnen naar Sumapaz en Los Soches. Daar is geen overstap nodig; die zijn in orde.)

### 1. TransMilenio-stations (belangrijkst)

Het perron ligt in OSM aan de busbaan (`access=no`), een losse ondergrondse gang (`highway=corridor`) of een weg in aanbouw, die niet aan de voetgangersbrug/het voetpad vastzit.

| stop_id | Halte | Coördinaat | Dichtstbijzijnde halte met andere lijnen | Dichtstbijzijnde OSM-weg |
|---|---|---|---|---|
| `62285` | San Mateo A - 4 ó 6 | 4.585714, -74.205986 | San Mateo A - 1 (0 m) | way/1387414663 `highway=corridor` (2 m) |
| `62287` | San Mateo B - 4 ó 6 | 4.586002, -74.205353 | San Mateo B - 2 ó 5 (25 m) | way/1422394174 `highway=service` `access=no` `bus=yes` (2 m) |
| `61919` | Universidades A - 4 ó 6 | 4.604598, -74.067299 | Universidades B - 2 ó 5 (33 m) | way/1366692106 `highway=corridor` `access=yes` (3 m) |
| `61921` | Universidades B - 4 ó 6 | 4.605176, -74.066971 | Estación Universidades (84 m) | way/532780094 `highway=service` `access=no` `bus=yes` (2 m) |
| `61342` | Calle 57 A - 2 ó 5 | 4.642243, -74.065994 | Calle 53 C - 4 (279 m) | way/1299111592 `highway=construction` `access=no` `bus=yes` (2 m) |
| `61354` | Calle 72 C - 2 | 4.658288, -74.062088 | Calle 72 C - 2. (24 m) | way/1506460619 `highway=footway`, los stuk (1 m) |
| `61249` | Toberín E - 1 | 4.748098, -74.047005 | Toberín D - 2 (59 m) | way/1550723372 `highway=service` `access=no` `bus=yes` (2 m) |

### 2. SITP-haltes in woonwijken

Halte aan een gewone straat, maar geen looproute naar de andere lijn; waarschijnlijk ontbreekt een verbinding in OSM (brug, doorsteek) of ligt de halte aan een los stuk weg. Per geval op de kaart bekijken.

| stop_id | Halte | Coördinaat | Dichtstbijzijnde halte met andere lijnen | Dichtstbijzijnde OSM-weg |
|---|---|---|---|---|
| `51376` | Bosa San José | 4.614158, -74.214684 | Bosa San José (13 m) | way/829566232 `highway=service` (1 m) |
| `51378` | Bosa San José | 4.614150, -74.215118 | Bosa San José (62 m) | way/829566232 `highway=service` (11 m) |
| `51374` | Bosa San José | 4.614133, -74.213570 | Br. San Diego (34 m) | way/248346522 `highway=residential` (3 m) |
| `51375` | Br. San Diego | 4.614157, -74.213890 | Bosa San José (34 m) | way/87834130 `highway=residential` (6 m) |
| `58381` | Vereda Tibabuyes | 4.756682, -74.113762 | Br. Caminos de la Esperanza (5 m) | way/404782834 `highway=residential` (0 m) |
| `51705` | Puente de Guadua | 4.726262, -74.125206 | Puente de Guadua (29 m) | way/114771740 `highway=trunk` `foot=yes` (2 m) |
| `53151` | Br. El Palmar | 4.715121, -74.139587 | JAC Engativá Centro Sede Comunal (67 m) | way/91487005 `highway=tertiary` (5 m) |
| `51129` | Ciudad Bachué | 4.717665, -74.103020 | Br. Ciudad Bachué I Etapa (82 m) | way/748710562 `highway=tertiary` (1 m) |
| `56985` | Br. Tibabita | 4.769842, -74.029839 | Br. Tibabita (90 m) | way/1460681271 `highway=footway` (1 m) |
| `59045` | Br. Nuevo Muzú | 4.588171, -74.148132 | Br. Nuevo Muzú (123 m) | way/29404575 `highway=residential` (6 m) |
| `55537` | Br. Rincón de Venecia | 4.592189, -74.146385 | Br. Rincón de Venecia (138 m) | way/77708263 `highway=residential` (9 m) |
| `58320` | Bibl. Rural Com. Los Soches | 4.478257, -74.092255 | El Porvenir de los Soches (418 m) | way/28206641 `highway=secondary` (7 m) |
| `58319` | Bibl. Rural Com. Los Soches | 4.477930, -74.092102 | El Porvenir de los Soches (436 m) | way/28206641 `highway=secondary` (6 m) |
| `58049` | Br. San Antonio Norte | 4.757240, -74.029297 | CL 183 (440 m) | way/249087671 `highway=residential` (4 m) |
| `58863` | Br. El Pensil | 4.756886, -74.085335 | Br. Campanella (655 m) | way/628157644 `highway=residential` (3 m) |

Het rapport toonde 1.000 van 1.256 meldingen (alle feeds); na de volgende graph (otp-docker `maxDataImportIssuesPerType: 5000`) kunnen er nog haltes bijkomen.

### Oplossingen

- [ ] **TransMilenio: stations met pathways in de feed.** Per station een `parent_station` (`location_type=1`), de perrons (`… - 1`, `… - 2 ó 5`, `… - 4 ó 6`) als kinderen, ingangen aan de voetgangersbrug/straat (`location_type=2`) en `pathways.txt` tussen perrons en ingangen. Dan werkt overstappen los van OSM. Begin met de zeven stations hierboven; daarna nagaan welke andere stations hetzelfde hebben.
- [ ] OSM: perrons koppelen aan voetgangersbrug/voetpad (TransMilenio), en de woonwijkgevallen op de kaart nakijken en waar nodig de ontbrekende verbinding toevoegen.
- [ ] Lapmiddel (liever niet): coördinaten van de haltes een paar meter naar het voetpad schuiven.

### Controleren

- In OTP: `{ stop(id:"bogota:61919"){ transfers { distance stop { gtfsId name } } } }` op `https://apiv2.colombiatransit.co/api/otp/gtfs/v1` moet na de oplossing de andere perrons van Universidades geven (nu leeg).
- Data-importrapport van de volgende graph: geen `StopNotLinkedForTransfers` meer voor deze `bogota:`-haltes.
