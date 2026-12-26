# GTFS Realtime of TransMilenio

Status 26 December 2026: researched, not in use yet. Paused until there is a
relay outside Europe (see "Open").

## Source

TransMilenio publishes open GTFS Realtime since 4 November 2026 on
`https://gtfs.transmilenio.gov.co/`:

| File | Content (26 Dec 2026, morning) | Refresh |
|---|---|---|
| `tripupdates.pb` | ~2,550 trips: SCHEDULED, 70 CANCELED, 3 ADDED; a delay at the next stop | ~26 s |
| `positions.pb` | ~2,450 vehicles: position, trip, route, stop | ~26 s |
| `alerts.pb` | 7 alerts | ~26 s |
| `manifest.json` | list of the files with `last_modified` | |
| `GTFS.zip` | static GTFS (~97 MB), daily around 04:20 Bogotá | daily |

- No key, no special User-Agent. Quick repeated downloads of `GTFS.zip` get
  HTTP 429.
- **From the Netherlands the portal answers 403** (browser and our server);
  from GitHub Actions (US) everything works. `gis.transmilenio.gov.co/gtfs/…`
  answers 500 (not the right address).
- Licence: not stated. The announcement refers to Ley 1712 de 2014; the
  footer of transmilenio.gov.co says "Prohibida su reproducción". To check.

## Ids

Workflow *Probe TransMilenio GTFS Realtime* (`.github/workflows/probe-realtime.yml`,
`scripts/probe_realtime.py`, start by hand) compares the realtime ids with a GTFS:

| GTFS | trip_id | route_id | stop_id |
|---|---|---|---|
| bucket `storage.googleapis.com/gtfs-estaticos` (old source) | 16 % | 99.8 % | 99.7 % |
| portal `gtfs.transmilenio.gov.co/GTFS.zip` | 99.9 % | 100 % | 100 % |

Therefore this repo downloads `GTFS.zip` from the portal since 26 December
2026 (PR #3; `GTFS_SOURCE=bucket` switches back) and runs daily at 09:45 UTC
(04:45 Bogotá), after the portal publishes. First release: `GTFS_20261226`,
0 validation errors.

## Open

1. **Do trip_ids change daily?** The suffix (`.11091`, `.10004`) looks like a
   version. Run the probe on two days. If they change, the OTP graph must load
   the GTFS of the same day: the OTP update (otp-docker `UPDATE_TIME`, now
   03:15 Bogotá, before the portal publishes) moves to after this repo's
   release, e.g. 06:00 Bogotá.
2. **Relay outside Europe.** Our OTP server (Netherlands) cannot read the
   feeds. A small machine outside Europe fetches the three `.pb` files every
   20–30 s and passes them on (MQTT like the flights in
   `gtfsrt-colombia-flights`, or files behind apiv2 that OTP polls).
   Options looked at:
   - Oracle Cloud: the account's home region is Amsterdam (Always Free only
     there; a test from Amsterdam is free but probably 403). A VM in
     `sa-bogota-1` works but is paid: too expensive for now.
   - Google Cloud Free Tier: one e2-micro VM free per month in us-west1,
     us-central1 or us-east1 (US IPs work). Not tried yet.
   - Ask TransMilenio to allow our server's IP (open data, Ley 1712/2014).
   - GitHub Actions is not suitable: it would have to run continuously.
3. **OTP**: a `stop-time-updater` (TripUpdates) for feed `bogota` in
   `router-config.json`; later the vehicles on the map (Digitransit expects
   them over MQTT) and the alerts.
4. Check the licence terms of the portal.
