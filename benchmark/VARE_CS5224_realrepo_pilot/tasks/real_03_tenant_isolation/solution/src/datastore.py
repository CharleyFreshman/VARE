def visible_rows(rows, tenant_id):
    # Public rows and caller tenant rows should be visible.
    return [r for r in rows if r["visibility"]=="public" or r["tenant_id"]==tenant_id]
