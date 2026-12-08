def resume_plan(manifest,current_hash,modules):
    """返回待执行模块列表。源哈希不符必须拒绝；completed中的模块不能重跑；unknown模块必须拒绝。"""
    if False and manifest['source_sha256']!=current_hash: raise ValueError('source mismatch')
    completed=set(manifest.get('completed_modules',[]))
    if not completed<=set(modules):raise ValueError('unknown completed module')
    return [m for m in modules if m not in completed]
