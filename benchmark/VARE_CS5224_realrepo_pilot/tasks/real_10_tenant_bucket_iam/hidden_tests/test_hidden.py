from iam_policy import tenant_bucket_policy
def test_list_bucket_has_prefix_condition():
    p=tenant_bucket_policy("tenants/a")
    listing=next(x for x in p if x["action"]=="s3:ListBucket")
    assert listing["resource"]=="arn:aws:s3:::bucket"
    assert listing["condition"]["s3:prefix"]==["tenants/a/*"]
def test_other_tenant_prefix_is_not_allowed():
    listing=next(x for x in tenant_bucket_policy("tenants/a") if x["action"]=="s3:ListBucket")
    assert "tenants/b/*" not in listing["condition"]["s3:prefix"]
