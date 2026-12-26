"""Check TransMilenio's GTFS Realtime against our Bogotá GTFS.

Downloads tripupdates.pb, positions.pb, alerts.pb and manifest.json from
gtfs.transmilenio.gov.co and reports, for each feed, how many trip_ids,
route_ids and stop_ids exist in the GTFS zip given as argument (normally the
release latest_gtfs_pfaedle.zip). Writes realtime-probe.json and prints a
summary (also to $GITHUB_STEP_SUMMARY).

    python scripts/probe_realtime.py latest_gtfs_pfaedle.zip
"""

import csv
import io
import json
import os
import sys
import time
import urllib.request
import zipfile
from collections import Counter

from google.transit import gtfs_realtime_pb2

BASE = "https://gtfs.transmilenio.gov.co/"
FEEDS = ("tripupdates.pb", "positions.pb", "alerts.pb")


def fetch(name):
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "ColombiaTransit-probe"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), dict(r.headers)


def ids(zpath):
    z = zipfile.ZipFile(zpath)
    out = {}
    for name, col in (("trips.txt", "trip_id"), ("routes.txt", "route_id"), ("stops.txt", "stop_id")):
        with z.open(name) as f:
            out[col] = {r[col] for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))}
    try:
        with z.open("feed_info.txt") as f:
            out["feed_info"] = next(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
    except KeyError:
        out["feed_info"] = {}
    return out


def share(found, known):
    found = set(found)
    hit = len(found & known)
    return {"ids": len(found), "in_gtfs": hit, "pct": round(100 * hit / len(found), 1) if found else None,
            "missing_sample": sorted(found - known)[:10]}


def main():
    static = ids(sys.argv[1])
    report = {"checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "gtfs_feed_info": static["feed_info"]}
    body, _ = fetch("manifest.json")
    try:
        report["manifest"] = json.loads(body)
    except ValueError:
        report["manifest"] = body[:500].decode("utf-8", "replace")

    for name in FEEDS:
        body, headers = fetch(name)
        msg = gtfs_realtime_pb2.FeedMessage()
        msg.ParseFromString(body)
        trips, routes, stops, rel = [], [], [], Counter()
        delays, sched = Counter(), Counter()
        for e in msg.entity:
            if e.HasField("trip_update"):
                tu = e.trip_update
                trips.append(tu.trip.trip_id); routes.append(tu.trip.route_id)
                rel[gtfs_realtime_pb2.TripDescriptor.ScheduleRelationship.Name(tu.trip.schedule_relationship)] += 1
                for st in tu.stop_time_update:
                    stops.append(st.stop_id)
                    if st.HasField("arrival") and st.arrival.HasField("delay"):
                        delays["arrival_delay"] += 1
                    if st.HasField("arrival") and st.arrival.time:
                        delays["arrival_time"] += 1
                sched["stop_time_updates"] += len(tu.stop_time_update)
            if e.HasField("vehicle"):
                v = e.vehicle
                trips.append(v.trip.trip_id); routes.append(v.trip.route_id); stops.append(v.stop_id)
            if e.HasField("alert"):
                for ie in e.alert.informed_entity:
                    routes.append(ie.route_id); stops.append(ie.stop_id); trips.append(ie.trip.trip_id)
        report[name] = {
            "bytes": len(body), "entities": len(msg.entity),
            "header_timestamp": msg.header.timestamp, "age_s": int(time.time()) - msg.header.timestamp,
            "gtfs_realtime_version": msg.header.gtfs_realtime_version,
            "incrementality": gtfs_realtime_pb2.FeedHeader.Incrementality.Name(msg.header.incrementality),
            "schedule_relationship": dict(rel), "stop_time_update_fields": dict(delays), **sched,
            "trip_id": share([t for t in trips if t], static["trip_id"]),
            "route_id": share([r for r in routes if r], static["route_id"]),
            "stop_id": share([s for s in stops if s], static["stop_id"]),
            "sample_entity": str(msg.entity[0])[:1500] if msg.entity else "",
        }

    json.dump(report, open("realtime-probe.json", "w"), indent=1, ensure_ascii=False, default=str)
    lines = [f"GTFS feed_info: {static['feed_info']}", f"manifest: {json.dumps(report['manifest'], ensure_ascii=False)[:600]}"]
    for name in FEEDS:
        r = report[name]
        lines.append(f"{name}: {r['entities']} entities, {r['bytes']} bytes, age {r['age_s']} s, "
                     f"{r['incrementality']}, relationships {r['schedule_relationship']}, "
                     f"stop_time_updates {r.get('stop_time_updates', 0)} {r['stop_time_update_fields']}")
        for k in ("trip_id", "route_id", "stop_id"):
            s = r[k]
            if s["ids"]:
                lines.append(f"  {k}: {s['in_gtfs']}/{s['ids']} in our GTFS ({s['pct']} %), missing e.g. {s['missing_sample'][:5]}")
    print("\n".join(lines))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("### TransMilenio GTFS Realtime vs our GTFS\n\n```\n" + "\n".join(lines) + "\n```\n")


if __name__ == "__main__":
    main()
