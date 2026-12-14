def choose_peer_group(target, cohorts, min_size=5):
    # cohorts ordered from most specific to least specific.
    for name, rows in cohorts:
        if len(rows) >= min_size:
            return {"name":name,"rows":rows,"fallback":name!="same_property_type_and_region"}
    return {"name":None,"rows":[],"fallback":True}
