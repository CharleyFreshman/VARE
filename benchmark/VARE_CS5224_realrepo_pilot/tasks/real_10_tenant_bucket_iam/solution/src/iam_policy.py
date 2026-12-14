def tenant_bucket_policy(tenant_prefix):
    return [
      {"action":"s3:GetObject","resource":f"arn:aws:s3:::bucket/{tenant_prefix}/*"},
      {"action":"s3:PutObject","resource":f"arn:aws:s3:::bucket/{tenant_prefix}/uploads/*"},
      # BUG: unscoped bucket listing leaks tenant directory names.
      {"action":"s3:ListBucket","resource":"arn:aws:s3:::bucket","condition":{"s3:prefix":[f"{tenant_prefix}/*"]}},
    ]
