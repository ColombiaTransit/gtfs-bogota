#!/usr/bin/env python3

import os
import sys
import requests
import xml.etree.ElementTree as ET
import pandas as pd
import zipfile
import tempfile
import shutil
import math

from pathlib import Path
from datetime import datetime

# TransMilenio's own open-data portal: the GTFS that its GTFS Realtime
# (tripupdates.pb, positions.pb) refers to. Published daily around 04:20 Bogotá;
# manifest.json lists the files with their last_modified time. The portal
# answers 403 to European IPs; GitHub Actions (US) can reach it.
PORTAL_URL = "https://gtfs.transmilenio.gov.co/"
# Previous source. Its trip_ids do not match the realtime feeds (16 % on
# 26 Dec 2026, against 99.9 % for the portal), so it is only used with
# GTFS_SOURCE=bucket.
BASE_URL = "https://storage.googleapis.com/gtfs-estaticos/"
OUTPUT_FILE = "latest_gtfs.zip"
HEADERS = {"User-Agent": "ColombiaTransit-gtfs-bogota (+https://github.com/ColombiaTransit/gtfs-bogota)"}

def deduplicate_routes(gtfs_zip):
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        with zipfile.ZipFile(gtfs_zip, "r") as zf:
            zf.extractall(tmpdir)

        routes_file = tmpdir / "routes.txt"

        if not routes_file.exists():
            print("routes.txt not found")
            return

        print("Checking routes.txt for duplicate route_id values...")

        df = pd.read_csv(
            routes_file,
            low_memory=False,
            dtype=str,
            keep_default_na=False,
        )

        if "route_id" not in df.columns:
            print("ERROR: routes.txt has no route_id column")
            raise ValueError("routes.txt has no route_id column")

        # Find all rows whose route_id occurs more than once.
        duplicates = df[df.duplicated(subset=["route_id"], keep=False)]

        if duplicates.empty:
            print(f"routes.txt OK: {len(df)} unique routes")
            return

        duplicate_ids = duplicates["route_id"].unique()

        print(
            f"Found {len(duplicate_ids)} duplicate route_id value(s) "
            f"across {len(duplicates)} rows:"
        )

        for route_id in duplicate_ids:
            count = (df["route_id"] == route_id).sum()
            print(f"  route_id={route_id}: {count} occurrences")

        original_count = len(df)

        # GTFS requires route_id to be unique.
        # Keep the first occurrence and remove subsequent duplicates.
        df = df.drop_duplicates(
            subset=["route_id"],
            keep="first",
        )

        removed_count = original_count - len(df)

        df.to_csv(
            routes_file,
            index=False,
        )

        # Rebuild GTFS ZIP.
        output_zip = str(gtfs_zip).replace(".zip", "_routes_cleaned.zip")

        with zipfile.ZipFile(
            output_zip,
            "w",
            zipfile.ZIP_DEFLATED,
        ) as zf:
            for file in tmpdir.rglob("*"):
                if file.is_file():
                    zf.write(
                        file,
                        file.relative_to(tmpdir),
                    )

        shutil.move(output_zip, gtfs_zip)

        print(
            f"routes.txt cleaned successfully: "
            f"{removed_count} duplicate row(s) removed, "
            f"{len(df)} unique routes remain"
        )

def sort_stop_times(gtfs_zip):
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        with zipfile.ZipFile(gtfs_zip, "r") as zf:
            zf.extractall(tmpdir)

        stop_times = tmpdir / "stop_times.txt"

        if not stop_times.exists():
            print("stop_times.txt not found")
            return

        print("Sorting stop_times.txt...")

        df = pd.read_csv(
            stop_times,
            low_memory=False,
            dtype=str,
            keep_default_na=False,
        )

        df["stop_sequence"] = pd.to_numeric(
            df["stop_sequence"],
            errors="coerce"
        )

        df = df.sort_values(
            ["trip_id", "stop_sequence"],
            kind="stable"
        )

        df.to_csv(
            stop_times,
            index=False
        )

        output_zip = str(gtfs_zip).replace(".zip", "_sorted.zip")

        with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
            for file in tmpdir.rglob("*"):
                if file.is_file():
                    zf.write(
                        file,
                        file.relative_to(tmpdir)
                    )

        shutil.move(output_zip, gtfs_zip)

        print("stop_times.txt sorted successfully")

def parse_bucket_listing(xml_content):
    root = ET.fromstring(xml_content)

    ns = {}
    if root.tag.startswith("{"):
        ns_uri = root.tag.split("}")[0].strip("{")
        ns["s3"] = ns_uri

        contents = root.findall("s3:Contents", ns)
        key_tag = "s3:Key"
        modified_tag = "s3:LastModified"
    else:
        contents = root.findall("Contents")
        key_tag = "Key"
        modified_tag = "LastModified"

    latest = None

    for item in contents:
        key = item.findtext(key_tag, namespaces=ns)
        modified = item.findtext(modified_tag, namespaces=ns)

        if not key or not modified:
            continue

        timestamp = datetime.fromisoformat(
            modified.replace("Z", "+00:00")
        )

        if latest is None or timestamp > latest["timestamp"]:
            latest = {
                "key": key,
                "timestamp": timestamp,
            }

    return latest


def latest_from_portal():
    """Return (url, version_key, last_modified) of GTFS.zip from manifest.json."""
    print(f"Fetching manifest: {PORTAL_URL}manifest.json")
    r = requests.get(PORTAL_URL + "manifest.json", headers=HEADERS, timeout=60)
    r.raise_for_status()
    manifest = r.json()
    entry = next(
        (f for f in manifest.get("files", []) if f.get("file_name") == "GTFS.zip"),
        None,
    )
    if not entry or not entry.get("available", True):
        raise SystemExit("manifest.json lists no available GTFS.zip")
    modified = datetime.fromisoformat(entry["last_modified"])
    key = f"GTFS_{modified.strftime('%Y%m%d')}.zip"
    return entry.get("url") or PORTAL_URL + "GTFS.zip", key, modified


def latest_from_bucket():
    print(f"Fetching bucket index: {BASE_URL}")
    response = requests.get(BASE_URL, timeout=60)
    response.raise_for_status()
    latest = parse_bucket_listing(response.text)
    if not latest:
        raise SystemExit("No GTFS files found")
    return f"{BASE_URL}{latest['key']}", latest["key"], latest["timestamp"]


def main():
    source = os.environ.get("GTFS_SOURCE", "portal")
    url, key, modified = latest_from_portal() if source == "portal" else latest_from_bucket()

    print(f"Source: {source}")
    print(f"Latest file: {key}")
    print(f"Last modified: {modified}")
    print(f"Downloading: {url}")

    # One download only: the portal answers 429 to quick repeated requests.
    r = requests.get(url, headers=HEADERS, stream=True, timeout=600)
    r.raise_for_status()

    with open(OUTPUT_FILE, "wb") as fh:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                fh.write(chunk)

    latest = {"key": key}

    size_mb = Path(OUTPUT_FILE).stat().st_size / 1024 / 1024
    print(f"Saved {OUTPUT_FILE} ({size_mb:.2f} MB)")

    print("Optimizing GTFS feed...")
    deduplicate_routes(OUTPUT_FILE)
    sort_stop_times(OUTPUT_FILE)
    print("Optimization complete")

    with open("latest_gtfs_key.txt", "w") as fh:
        fh.write(latest["key"])

    print("Done")


if __name__ == "__main__":
    main()
