from datastore import visible_rows
def test_other_tenant_private_rows_never_visible():
    rows=[
      {"visibility":"public","tenant_id":"public","id":1},
      {"visibility":"private","tenant_id":"tenant_a","id":2},
      {"visibility":"private","tenant_id":"tenant_b","id":3}]
    assert {r["id"] for r in visible_rows(rows,"tenant_a")}=={1,2}
def test_tenant_switch_changes_private_visibility():
    rows=[{"visibility":"private","tenant_id":"a","id":"A"},{"visibility":"private","tenant_id":"b","id":"B"}]
    assert [r["id"] for r in visible_rows(rows,"b")]==["B"]
