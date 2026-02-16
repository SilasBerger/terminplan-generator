import json
import os
from datetime import datetime
import dateutil.rrule as daterules
from pathlib import Path

WEEKDAYS = {
    "Mon": daterules.MO,
    "Tue": daterules.TU,
    "Wed": daterules.WE,
    "Thu": daterules.TH,
    "Fri": daterules.FR,
}

TARGET_DIR = Path("./output/")


def load_manifest():
    with open("./manifest.json", "r") as infile:
        return json.load(infile)


def special_dates_list_to_datetime(special_dates):
    transformed_entries = []
    for entry in special_dates:
        transformed_entries.append({
            **entry,
            "dateFrom": datetime.fromisoformat(entry["dateFrom"]).date() if "dateFrom" in entry else None,
            "dateTo": datetime.fromisoformat(entry["dateTo"]).date() if "dateTo" in entry else None,
        })
    return transformed_entries


def generate_all_dates_for_class(first_school_day, last_school_day, class_days_raw):
    class_days = [WEEKDAYS[d] for d in class_days_raw]
    return [d.date() for d in daterules.rrule(freq=daterules.WEEKLY, byweekday=class_days, dtstart=first_school_day, until=last_school_day)]


def write_json_file(out_path, json_obj):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf8") as outfile:
        json.dump(json_obj, outfile, indent=2, ensure_ascii=False)


def find_special_date(class_date, special_dates):
    for special_date in special_dates:
        if "dateFrom" not in special_date:
            raise Exception("Invalid special date (missing 'dateFrom')", special_date)
        start = special_date["dateFrom"]
        end = special_date["dateTo"] if special_date["dateTo"] is not None else start
        if start <= class_date <= end:
            return special_date
    return None


def transform_to_special_date_if_applicable(entry, class_date, special_dates, is_praktikum):
    special_date = find_special_date(class_date, special_dates)
    if special_date is not None:
        entry["cells"][2 if is_praktikum else 1] = special_date["thema"] if "thema" in special_date else ''
        entry["cells"][3 if is_praktikum else 2] = special_date["inhalt"] if "inhalt" in special_date else ''
        if "type" in special_date:
            entry["type"] = special_date["type"] 
    return entry


def export_terminplan_from_dates(dates, special_dates, is_praktikum, out_path):
    terminplan = []
    for class_date in dates:
        entry = transform_to_special_date_if_applicable({
            "cells": [class_date.isoformat(), '', '', ''] if is_praktikum else [class_date.isoformat(), '', '']
        }, class_date, special_dates, is_praktikum)
        terminplan.append(entry)
    write_json_file(out_path, terminplan)


def main():
    manifest = load_manifest()
    first_school_day = datetime.fromisoformat(manifest["firstSchoolDay"]).date()
    last_school_day = datetime.fromisoformat(manifest["lastSchoolDay"]).date()
    special_dates = special_dates_list_to_datetime(manifest["specialDates"])
    default_filename = manifest["defaultFilename"]
    for class_name in manifest["classes"]:
        class_manifest = manifest["classes"][class_name]
        class_dates = generate_all_dates_for_class(first_school_day, last_school_day, class_manifest["days"])
        is_praktikum = class_manifest["isPraktikum"] if "isPraktikum" in class_manifest else False
        out_path = TARGET_DIR / class_name / (class_manifest["filename"] if "filename" in class_manifest else default_filename)
        export_terminplan_from_dates(class_dates, special_dates, is_praktikum, out_path)
        print(f"Terminplan for {class_name} written to {out_path}")


if __name__ == "__main__":
    main()