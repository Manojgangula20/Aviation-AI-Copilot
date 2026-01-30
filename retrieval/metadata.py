def parse_metadata_from_markdown(text: str) -> dict:
    raw = {}

    for line in text.splitlines():
        if ":" not in line:
            break
        key, value = line.split(":", 1)
        raw[key.strip().lower()] = value.strip()

    return {
        "title": raw.get("title"),
        "aircraft_type": raw.get("aircraft"),
        "manual_type": raw.get("manual"),
        "ata_chapter": raw.get("ata"),
        "section_id": raw.get("section"),
        "revision": raw.get("revision"),
        "effective_date": raw.get("effective date"),
        "authority": raw.get("authority"),
    }
