from iam_policy import tenant_bucket_policy
def test_object_access_is_prefix_scoped():
    p=tenant_bucket_policy("tenants/a")
    get=next(x for x in p if x["action"]=="s3:GetObject")
    assert get["resource"].endswith("tenants/a/*")
