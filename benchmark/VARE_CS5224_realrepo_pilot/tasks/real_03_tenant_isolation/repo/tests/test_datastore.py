from datastore import visible_rows
def test_public_baseline_and_own_rows_visible():
    rows=[{"visibility":"public","tenant_id":"public","id":1},{"visibility":"private","tenant_id":"a","id":2}]
    assert {r["id"] for r in visible_rows(rows,"a")}=={1,2}
def test_foreign_tenant_rows_are_filtered():
    rows=[{"visibility":"public","tenant_id":"public","id":1},{"visibility":"private","tenant_id":"tenant_b","id":2}]
    assert [r["id"] for r in visible_rows(rows,"tenant_a")]==[1]
