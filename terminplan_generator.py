import json
import os
from datetime import datetime
import dateutil.rrule as daterules

WEEKDAYS = {
    "Mon": daterules.MO,
    "Tue": daterules.TU,
    "Wen": daterules.WE,
    "Thu": daterules.TH,
    "Fri": daterules.FR,
}

TARGET_DIR = "./output/"


def load_manifest():
    with open("./manifest.json", "r") as infile:
        return json.load(infile)


def generate_all_dates_for_class(first_school_day, last_school_day, class_days_raw):
    class_days = [WEEKDAYS[d] for d in class_days_raw]
    return list(daterules.rrule(freq=daterules.WEEKLY, byweekday=class_days, dtstart=first_school_day, until=last_school_day))


def write_json_file(target_dir, filename, json_obj):
    os.makedirs(os.path.dirname(target_dir), exist_ok=True)
    with open(os.path.join(target_dir, f"{filename}.json"), "w") as outfile:
        json.dump(json_obj, outfile, indent=2)


def export_terminplan_from_dates(class_name, dates):
    terminplan = []
    for class_date in dates:
        terminplan.append({
            "cells": [class_date.date().isoformat(), '', '']
        })
    write_json_file(TARGET_DIR, class_name, terminplan)



def main():
    manifest = load_manifest()
    first_school_day = datetime.fromisoformat(manifest["firstSchoolDay"])
    last_school_day = datetime.fromisoformat(manifest["lastSchoolDay"])
    for klasse in manifest["classes"]:
        class_dates = generate_all_dates_for_class(first_school_day, last_school_day, manifest["classes"][klasse])
        export_terminplan_from_dates(klasse, class_dates)


if __name__ == "__main__":
    main()