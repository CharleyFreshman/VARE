
from api import Principal, list_entities, analyse
def test_unusable_year_is_not_advertised():
    rows=[
      {"tenant_id":"PUBLIC","entity_id":"A","reporting_year":2025,"standardised_value":10,"comparability_status":"COMPARABLE"},
      {"tenant_id":"PUBLIC","entity_id":"A","reporting_year":2024,"standardised_value":None,"comparability_status":"INCOMPLETE_DATA"},
      {"tenant_id":"tenant_b","entity_id":"SECRET","reporting_year":2025,"standardised_value":1,"comparability_status":"COMPARABLE"},
    ]
    p=Principal("tenant_a")
    entities=list_entities(rows,p)
    assert entities == [{"entity_id":"A","reporting_years":[2025],"latest_reporting_year":2025}]
    try: analyse(rows,"A",2024,p)
    except KeyError: pass
    else: raise AssertionError("unusable year must not analyse")
