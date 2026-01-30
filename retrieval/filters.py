def apply_filters(chunks, aircraft=None, ata=None, manual_type=None):
    filtered = []
    for c in chunks:
        if aircraft and c.aircraft_type != aircraft:
            continue
        if ata and c.ata_chapter != ata:
            continue
        if manual_type and c.manual_type != manual_type:
            continue
        filtered.append(c)
    return filtered