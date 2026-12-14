
from dataclasses import dataclass

@dataclass
class Principal:
    tenant_id: str

def _usable(group):
    # Rows with unusable comparability status cannot produce an analysis.
    bad={"BOUNDARY_MISMATCH","INCOMPLETE_DATA","ANOMALY_FLAGGED"}
    return [r for r in group if r.get("standardised_value") is not None and r.get("comparability_status") not in bad]

def list_entities(rows, principal):
    visible=[r for r in rows if r["tenant_id"] in ("PUBLIC", principal.tenant_id)]
    out=[]
    ids=sorted({r["entity_id"] for r in visible})
    for eid in ids:
        group=[r for r in visible if r["entity_id"]==eid]
        # BUG: advertises every year present, including years with no analysable observation.
        years=sorted({int(r["reporting_year"]) for r in _usable(group)}, reverse=True)
        if years:
            out.append({"entity_id":eid,"reporting_years":years,"latest_reporting_year":years[0]})
    return out

def analyse(rows, entity_id, year, principal):
    visible=[r for r in rows if r["tenant_id"] in ("PUBLIC", principal.tenant_id)]
    group=[r for r in visible if r["entity_id"]==entity_id and int(r["reporting_year"])==int(year)]
    if not _usable(group):
        raise KeyError("entity/year is not analysable")
    return {"entity_id":entity_id,"reporting_year":int(year)}
