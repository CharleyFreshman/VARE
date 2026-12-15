
from api import Principal, list_entities, analyse
ROWS=[
 {"tenant_id":"PUBLIC","entity_id":"A","reporting_year":2025,"standardised_value":10,"comparability_status":"COMPARABLE"},
 {"tenant_id":"PUBLIC","entity_id":"A","reporting_year":2024,"standardised_value":11,"comparability_status":"COMPARABLE"},
]
def test_discovery_keeps_analysable_years_sorted():
    p=Principal("t1"); e=list_entities(ROWS,p)[0]
    assert e["reporting_years"] == [2025,2024]
    assert analyse(ROWS,"A",2025,p)["reporting_year"]==2025
def test_incomplete_year_is_not_listed():
    rows=[
     {"tenant_id":"PUBLIC","entity_id":"B","reporting_year":2025,"standardised_value":10,"comparability_status":"COMPARABLE"},
     {"tenant_id":"PUBLIC","entity_id":"B","reporting_year":2024,"standardised_value":None,"comparability_status":"INCOMPLETE_DATA"},
    ]
    e=list_entities(rows,Principal("t1"))[0]
    assert e["reporting_years"]==[2025]
