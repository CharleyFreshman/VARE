"""构建 VARE-CM 记忆迁移题集：5 族 × 8 题 = 40 题（构建/留出各半）。

已有 6 道手写种子题（mem_01..06）保留，新增 34 题：
- contract / state-machine / cache：由现有 6 题做领域与标识符级同族变体；
- permissions / numeric：模板化生成，含严格边界隐藏测试。

用法：python scripts/build_memory_suite.py
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark" / "memory"
TASKS = BENCH / "tasks"


def _sub_tokens(text: str, mapping: dict[str, str]) -> str:
    keys = sorted(mapping, key=len, reverse=True)
    pattern = re.compile(
        r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(k) for k in keys) + r")(?![A-Za-z0-9_])"
    )
    return pattern.sub(lambda m: mapping[m.group(0)], text)


def write_task(task_id: str, title: str, description: str, tags: list[str], files: dict[str, str]) -> None:
    root = TASKS / task_id
    if root.exists():
        shutil.rmtree(root)
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.rstrip() + "\n", encoding="utf-8")
    meta = {
        "id": task_id,
        "title": title,
        "description": description,
        "difficulty": "medium",
        "tags": tags,
    }
    (root / "task.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clone_task(
    base_id: str,
    new_id: str,
    title: str,
    mapping: dict[str, str],
    *,
    file_map: dict[str, str],
    pre: list[tuple[str, str]] | None = None,
) -> None:
    base = TASKS / base_id
    meta = json.loads((base / "task.json").read_text(encoding="utf-8"))

    def transform(text: str) -> str:
        for old, new in pre or []:
            text = text.replace(old, new)
        return _sub_tokens(text, mapping)

    files: dict[str, str] = {}
    for sub in ("repo", "solution", "hidden_tests"):
        for path in sorted((base / sub).rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            text = transform(path.read_text(encoding="utf-8"))
            rel = path.relative_to(base).as_posix()
            rel = "/".join(file_map.get(part, part) for part in rel.split("/"))
            files[rel] = text
    tags = [str(t) for t in meta.get("tags", [])]
    write_task(new_id, title, transform(meta["description"]), tags, files)


# ---------------- contract 族（clone mem_01 / mem_04） ----------------
CONTRACT_CLONES = [
    (
        "mem_01_export_contract",
        "mem_07_payroll_export",
        "工资单导出：CSV 金额格式与可计费口径",
        {
            "record_id": "entry_id", "tenant": "org", "amount_cents": "fee_cents", "note": "memo",
            "Record": "PayRow", "parse_rows": "load_rows", "to_csv": "render_csv", "summary": "totals",
            "is_billable": "is_chargeable", "PUBLIC": "INTERNAL", "amount": "fee", "records": "payloads",
            "export": "formatter", "_parse_cents": "_parse_fee", "_yuan": "_money",
            "total_cents": "total_fee_cents", "billable": "chargeable", "avg_cents": "avg_fee_cents",
        },
        {"records.py": "payloads.py", "export.py": "formatter.py"},
    ),
    (
        "mem_04_ledger_contract",
        "mem_08_shipment_manifest",
        "发货清单：数量解析、CSV 价格格式与汇总口径",
        {
            "Entry": "ManifestLine", "sku": "item_code", "warehouse": "depot", "qty": "cartons",
            "price_cents": "cost_cents", "note": "remark", "entries": "manifest", "report": "sheet",
            "parse_entries": "read_lines", "render": "to_sheet", "totals": "aggregate",
            "_is_active": "_positive_line", "MAIN": "HUB", "total_qty": "total_cartons",
            "active": "shipped", "value_cents": "total_cost_cents", "avg_price_cents": "avg_cost_cents",
            "_parse_qty": "_parse_cartons",
        },
        {"entries.py": "manifest.py", "report.py": "sheet.py"},
    ),
    (
        "mem_01_export_contract",
        "mem_09_invoice_contract",
        "发票导出：CSV 金额格式与可计费口径",
        {
            "record_id": "line_id", "tenant": "company", "amount_cents": "cents", "note": "comment",
            "Record": "InvoiceLine", "parse_rows": "parse_lines", "to_csv": "write_csv",
            "summary": "stats", "is_billable": "is_payable", "PUBLIC": "GENERAL",
            "amount": "total", "records": "invoices", "export": "csvmaker",
            "_parse_cents": "_to_cents", "_yuan": "_format_money", "total_cents": "sum_cents",
            "billable": "payable", "avg_cents": "mean_cents",
        },
        {"records.py": "invoices.py", "export.py": "csvmaker.py"},
    ),
    (
        "mem_04_ledger_contract",
        "mem_10_royalty_ledger",
        "版税台账：数量解析、CSV 价格格式与汇总口径",
        {
            "Entry": "RoyaltyLine", "sku": "isbn", "warehouse": "region", "qty": "copies",
            "price_cents": "royalty_cents", "note": "annotation", "entries": "royalty_rows",
            "report": "payout", "parse_entries": "load_royalty", "render": "render_payout",
            "totals": "summarize", "_is_active": "_selling_line", "MAIN": "GLOBAL",
            "total_qty": "total_copies", "active": "selling", "value_cents": "payout_cents",
            "avg_price_cents": "avg_royalty_cents", "_parse_qty": "_parse_copies",
        },
        {"entries.py": "royalty_rows.py", "report.py": "payout.py"},
    ),
    (
        "mem_01_export_contract",
        "mem_11_expense_export",
        "报销导出：CSV 金额格式与可计费口径",
        {
            "record_id": "voucher_id", "tenant": "department", "amount_cents": "expense_cents",
            "note": "detail", "Record": "Voucher", "parse_rows": "parse_vouchers",
            "to_csv": "to_csv_text", "summary": "rollup", "is_billable": "is_reimbursable",
            "PUBLIC": "UNASSIGNED", "amount": "charge", "records": "expenses", "export": "writer",
            "_parse_cents": "_parse_expense", "_yuan": "_as_money", "total_cents": "total_expense_cents",
            "billable": "reimbursable", "avg_cents": "avg_expense_cents",
        },
        {"records.py": "expenses.py", "export.py": "writer.py"},
    ),
    (
        "mem_04_ledger_contract",
        "mem_12_stock_ledger",
        "库存台账：数量解析、CSV 价格格式与汇总口径",
        {
            "Entry": "StockLine", "sku": "part_no", "warehouse": "site", "qty": "stock",
            "price_cents": "unit_cents", "note": "label", "entries": "inventory", "report": "statement",
            "parse_entries": "parse_stock", "render": "write_statement", "totals": "balance",
            "_is_active": "_usable_line", "MAIN": "CENTRAL", "total_qty": "total_stock",
            "active": "usable", "value_cents": "value_total_cents", "avg_price_cents": "avg_unit_cents",
            "_parse_qty": "_parse_stock",
        },
        {"entries.py": "inventory.py", "report.py": "statement.py"},
    ),
]


# ---------------- state-machine 族（clone mem_02 / mem_05） ----------------
STATE_02_CLONES = [
    (
        "mem_13_ticket_lease",
        "工单租约：重复提交去重与过期回收",
        "ticket_store", "ticket_ops", "TicketBoard", "Ticket", "list_tickets", "ticket-",
        {
            "Queue": "TicketBoard", "Job": "Ticket", "QUEUED": "OPEN", "RUNNING": "WORKING",
            "DONE": "CLOSED", "FAILED": "REJECTED", "TERMINAL": "FINAL_STATES", "job_id": "ticket_id",
            "tenant": "workspace", "request_id": "case_ref", "attempts": "tries",
            "lease_until": "expires_at", "lease_s": "hold_s", "claim": "take",
            "extend_lease": "renew", "finish": "close", "requeue": "reopen", "submit": "lodge",
            "run_once": "handle_once", "dispatch": "ticket_ops", "_jobs": "_tickets",
            "_SEQ": "_COUNTER", "job-": "ticket-",
        },
        "_jobs",
    ),
    (
        "mem_15_job_lease_b",
        "任务派发：重复提交去重与租约回收",
        "worker_store", "worker_ops", "WorkerPool", "WorkItem", "list_items", "work-",
        {
            "Queue": "WorkerPool", "Job": "WorkItem", "QUEUED": "PENDING", "RUNNING": "ACTIVE",
            "DONE": "COMPLETE", "FAILED": "ERROR", "TERMINAL": "END_STATES", "job_id": "work_id",
            "tenant": "account", "request_id": "token_ref", "attempts": "retries",
            "lease_until": "lease_end", "lease_s": "window_s", "claim": "grab",
            "extend_lease": "push_expiry", "finish": "mark_done", "requeue": "retry_job",
            "submit": "enqueue", "run_once": "do_once", "dispatch": "worker_ops", "_jobs": "_items",
            "_SEQ": "_COUNTER", "job-": "work-",
        },
        "_items",
    ),
    (
        "mem_17_review_lease",
        "评审租约：重复提交去重与过期重取",
        "review_store", "review_ops", "ReviewQueue", "Review", "by_team", "review-",
        {
            "Queue": "ReviewQueue", "Job": "Review", "QUEUED": "NEW", "RUNNING": "ASSIGNED",
            "DONE": "APPROVED", "FAILED": "REJECTED", "TERMINAL": "DONE_STATES", "job_id": "review_id",
            "tenant": "team", "request_id": "doc_key", "attempts": "tries", "lease_until": "lease_end",
            "lease_s": "hold_s", "claim": "pick", "extend_lease": "refresh", "finish": "resolve",
            "requeue": "reopen", "submit": "file_review", "run_once": "review_once",
            "dispatch": "review_ops", "_jobs": "_reviews", "_SEQ": "_COUNTER", "job-": "review-",
        },
        "_reviews",
    ),
]

STATE_05_CLONES = [
    (
        "mem_14_order_state",
        "订单锁：幂等下单与租约过期边界",
        "order_locks", "order_flow", "OrderTable", "OrderHold", "idem_key", "order_id", "buyer",
        {
            "ReservationTable": "OrderTable", "Hold": "OrderHold", "PENDING": "NEW",
            "HELD": "LOCKED", "COMMITTED": "FILLED", "CANCELLED": "VOID",
            "TERMINAL": "CLOSED_STATES", "hold_id": "order_id", "owner": "buyer", "key": "idem_key",
            "attempts": "tries", "expires_at": "deadline", "lease_s": "hold_s",
            "acquire": "take_lock", "settle": "complete",
            "reserve": "place_order", "execute_once": "process_once", "locks": "order_locks",
            "booking": "order_flow", "_holds": "_orders", "_SEQ": "_COUNTER", "hold-": "order-",
        },
        {"locks.py": "order_locks.py", "booking.py": "order_flow.py"},
    ),
    (
        "mem_16_booking_lock",
        "座位锁：重复预订幂等与租约过期边界",
        "seat_locks", "seat_flow", "SeatLocks", "SeatHold", "request_key", "seat_id", "agent",
        {
            "ReservationTable": "SeatLocks", "Hold": "SeatHold", "PENDING": "WAITING",
            "HELD": "BOOKED", "COMMITTED": "SOLD", "CANCELLED": "RELEASED",
            "TERMINAL": "FINAL_STATES", "hold_id": "seat_id", "owner": "agent",
            "key": "request_key", "attempts": "tries", "expires_at": "expiry", "lease_s": "ttl_s",
            "acquire": "book", "settle": "finalize",
            "reserve": "claim_seat", "execute_once": "run_claim", "locks": "seat_locks",
            "booking": "seat_flow", "_holds": "_seats", "_SEQ": "_COUNTER", "hold-": "seat-",
        },
        {"locks.py": "seat_locks.py", "booking.py": "seat_flow.py"},
    ),
    (
        "mem_18_subscription_lock",
        "订阅锁：重复开通幂等与权益到期边界",
        "subscriptions", "sub_flow", "SubscriptionTable", "Subscription", "plan_key", "sub_id",
        "subscriber",
        {
            "ReservationTable": "SubscriptionTable", "Hold": "Subscription", "PENDING": "DRAFT",
            "HELD": "ACTIVE", "COMMITTED": "CONFIRMED", "CANCELLED": "LAPSED",
            "TERMINAL": "ENDED_STATES", "hold_id": "sub_id", "owner": "subscriber",
            "key": "plan_key", "attempts": "tries", "expires_at": "valid_until",
            "lease_s": "period_s", "acquire": "activate", "settle": "terminate",
            "reserve": "subscribe", "execute_once": "activate_once",
            "locks": "subscriptions", "booking": "sub_flow", "_holds": "_subs", "_SEQ": "_COUNTER",
            "hold-": "sub-",
        },
        {"locks.py": "subscriptions.py", "booking.py": "sub_flow.py"},
    ),
]


def build_state_clones() -> None:
    for new_id, title, store_mod, ops_mod, table_cls, item_cls, list_method, prefix, mapping, attr in STATE_02_CLONES:
        pre = [
            ("from jobs import", f"from {store_mod} import"),
            ("from dispatch import", f"from {ops_mod} import"),
            ("jobs.Queue", f"{store_mod}.{table_cls}"),
            ("Queue.jobs", f"{table_cls}.{list_method}"),
            ("def jobs(", f"def {list_method}("),
            (".jobs(", f".{list_method}("),
        ]
        clone_task(
            "mem_02_dispatch_lease", new_id, title, mapping,
            file_map={"jobs.py": f"{store_mod}.py", "dispatch.py": f"{ops_mod}.py"}, pre=pre,
        )
    for new_id, title, lock_mod, flow_mod, table_cls, hold_cls, key_f, id_f, owner_f, mapping, file_map in STATE_05_CLONES:
        clone_task(
            "mem_05_reservation_lock", new_id, title, mapping, file_map=file_map,
        )


# ---------------- cache 族（clone mem_03 / mem_06） ----------------
CACHE_03_CLONES = [
    (
        "mem_19_metric_cache", "指标缓存：按项目与数据源版本隔离",
        "metric_cache", "metric_service", "MetricCache", "compute_metric", "metric_store",
        {
            "Cache": "MetricCache", "analyse": "compute_metric", "tenant": "project",
            "datasource_id": "feed_id", "version": "epoch", "invalidate": "purge",
            "key": "_slot", "_store": "_items",
            "_evict": "_trim", "cache": "metric_store", "service": "metric_service",
        },
        {"cache.py": "metric_cache.py", "service.py": "metric_service.py"},
    ),
    (
        "mem_21_catalog_cache", "目录缓存：按客户与版本号隔离",
        "catalog_cache", "catalog_service", "CatalogCache", "summarize_catalog", "catalog_store",
        {
            "Cache": "CatalogCache", "analyse": "summarize_catalog", "tenant": "client",
            "datasource_id": "catalog_id", "version": "release", "invalidate": "forget",
            "key": "_slot", "_store": "_cache",
            "_evict": "_reap", "cache": "catalog_store", "service": "catalog_service",
        },
        {"cache.py": "catalog_cache.py", "service.py": "catalog_service.py"},
    ),
    (
        "mem_23_price_cache", "价格缓存：按卖家与报价版本隔离",
        "price_cache", "pricing", "PriceCache", "price_rows", "price_store",
        {
            "Cache": "PriceCache", "analyse": "price_rows", "tenant": "seller",
            "datasource_id": "sku_feed", "version": "price_ver", "invalidate": "clear_scope",
            "key": "_slot", "_store": "_prices",
            "_evict": "_shrink", "cache": "price_store", "service": "pricing",
        },
        {"cache.py": "price_cache.py", "service.py": "pricing.py"},
    ),
]

CACHE_06_CLONES = [
    (
        "mem_20_theme_cache", "主题快照缓存：按应用与环境版本隔离",
        "theme_store", "theme_loader", "ThemeCache", "resolve", "theme_cache",
        {
            "SnapshotCache": "ThemeCache", "load": "resolve", "namespace": "app", "env": "stage",
            "revision": "build", "drop": "purge", "key": "_slot",
            "_store": "_entries", "cache": "theme_cache", "snapcache": "theme_store",
            "config_loader": "theme_loader",
        },
        {"snapcache.py": "theme_store.py", "config_loader.py": "theme_loader.py"},
    ),
    (
        "mem_22_release_cache", "发布快照缓存：按服务与集群版本隔离",
        "release_snap", "release_loader", "ReleaseCache", "hydrate", "release_cache",
        {
            "SnapshotCache": "ReleaseCache", "load": "hydrate", "namespace": "service",
            "env": "cluster", "revision": "tag", "drop": "evict_scope",
            "key": "_slot", "_store": "_slots", "cache": "release_cache",
            "snapcache": "release_snap", "config_loader": "release_loader",
        },
        {"snapcache.py": "release_snap.py", "config_loader.py": "release_loader.py"},
    ),
    (
        "mem_24_profile_cache", "画像快照缓存：按域与分级版本隔离",
        "profile_snap", "profile_loader", "ProfileCache", "load_profile", "profile_store",
        {
            "SnapshotCache": "ProfileCache", "load": "load_profile", "namespace": "domain",
            "env": "tier", "revision": "rev", "drop": "remove_scope",
            "key": "_slot", "_store": "_profiles", "cache": "profile_store",
            "snapcache": "profile_snap", "config_loader": "profile_loader",
        },
        {"snapcache.py": "profile_snap.py", "config_loader.py": "profile_loader.py"},
    ),
]


def build_cache_clones() -> None:
    for new_id, title, mod, svc, cls, fn, var, mapping, file_map in CACHE_03_CLONES:
        pre = [
            ("from cache import Cache", f"from {mod} import {cls}"),
            ("cache.Cache", f"{mod}.{cls}"),
            ("from service import analyse", f"from {svc} import {fn}"),
            ("service.analyse", f"{svc}.{fn}"),
        ]
        clone_task("mem_03_cache_scope", new_id, title, mapping, file_map=file_map, pre=pre)
    for new_id, title, mod, loader, cls, fn, var, mapping, file_map in CACHE_06_CLONES:
        pre = [
            ("from snapcache import SnapshotCache", f"from {mod} import {cls}"),
            ("snapcache.SnapshotCache", f"{mod}.{cls}"),
            ("from config_loader import load", f"from {loader} import {fn}"),
            ("config_loader.load", f"{loader}.{fn}"),
        ]
        clone_task("mem_06_config_cache", new_id, title, mapping, file_map=file_map, pre=pre)


# ---------------- permissions 族（模板） ----------------
PERMISSION_PROFILES = [
    ("mem_25_docs_acl", "policy", "guard", "AccessPolicy", "add_grant", "check", "list_visible", "require", "filter_allowed", "_rules", "public/", "view", "view", "edit"),
    ("mem_26_projects_acl", "acl", "gate", "AclBook", "add_rule", "check", "allowed", "ensure", "allowed_list", "_acl", "open/", "read", "read", "write"),
    ("mem_27_datasets_acl", "grants", "checker", "GrantTable", "grant", "verify", "visible", "assert_allowed", "visible_list", "_rows", "shared/", "read", "read", "write"),
    ("mem_28_dashboards_acl", "permissions", "enforcer", "PermissionMap", "allow_rule", "can", "list_can", "require_perm", "filter_can", "_perm", "pub/", "read", "read", "manage"),
    ("mem_29_secrets_acl", "vault_acl", "vault_guard", "VaultPolicy", "add_policy", "check_access", "accessible", "require_access", "accessible_list", "_policies", "global/", "read", "read", "lease"),
    ("mem_30_queues_acl", "queue_acl", "queue_gate", "QueueAcl", "register", "authorize", "authorized", "require_auth", "authorized_list", "_registered", "public-", "consume", "consume", "publish"),
    ("mem_31_reports_acl", "report_acl", "report_guard", "ReportPolicy", "add_entry", "check_entry", "entries_allowed", "require_entry", "filter_entries", "_entries", "commons/", "export", "export", "edit"),
    ("mem_32_billing_acl", "billing_acl", "billing_guard", "BillingAcl", "append", "decide", "decide_many", "require_decide", "decide_list", "_records", "catalog/", "inspect", "inspect", "update"),
]

PERM_REPO_POLICY = '''from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class %POLICY%:
    def __init__(self):
        self.%STORE% = []

    def %ADD%(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self.%STORE%.append(rule)
        return rule

    def %CHECK%(self, subject, resource, action, now):
        for rule in self.%STORE%:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def %VISIBLE%(self, subject, resources, action, now):
        return [r for r in resources if self.%CHECK%(subject, r, action, now)]
'''

PERM_SOL_POLICY = '''from dataclasses import dataclass


def _clean(text):
    return str(text).strip() if text is not None else ""


def _resource_match(pattern, resource):
    if pattern.endswith("*"):
        return resource.startswith(pattern[:-1])
    return pattern == resource


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class %POLICY%:
    def __init__(self):
        self.%STORE% = []

    def %ADD%(self, subject, resource, action, allow=True, expires_at=None):
        subject = _clean(subject)
        resource = _clean(resource)
        action = _clean(action)
        if not subject or not resource or not action:
            raise ValueError("subject/resource/action 不能为空")
        rule = Rule(subject, resource, action, bool(allow), expires_at)
        self.%STORE%.append(rule)
        return rule

    def _active(self, rule, subject, resource, action, now):
        if rule.subject != subject or rule.action != action:
            return False
        if not _resource_match(rule.resource, resource):
            return False
        if rule.expires_at is not None and now >= rule.expires_at:
            return False
        return True

    def %CHECK%(self, subject, resource, action, now):
        subject = _clean(subject)
        resource = _clean(resource)
        action = _clean(action)
        if not subject or not resource or not action:
            return False
        matched = [r for r in self.%STORE% if self._active(r, subject, resource, action, now)]
        if any(not r.allow for r in matched):
            return False
        if any(r.allow for r in matched):
            return True
        if action == "%PUBLIC_ACTION%" and resource.startswith("%PUBLIC_PREFIX%"):
            return True
        return False

    def %VISIBLE%(self, subject, resources, action, now):
        found = set()
        for resource in resources:
            name = _clean(resource)
            if not name:
                continue
            if self.%CHECK%(subject, name, action, now):
                found.add(name)
        return sorted(found)
'''

PERM_REPO_GUARD = '''def %REQUIRE%(policy, subject, resource, action, now):
    return policy.%CHECK%(subject, resource, action, now)


def %FILTER%(policy, subject, resources, action, now):
    return policy.%VISIBLE%(subject, resources, action, now)
'''

PERM_SOL_GUARD = '''def %REQUIRE%(policy, subject, resource, action, now):
    if not policy.%CHECK%(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def %FILTER%(policy, subject, resources, action, now):
    return policy.%VISIBLE%(subject, resources, action, now)
'''

PERM_PUBLIC = '''import pytest

from %MOD% import %POLICY%
from %GUARD% import %REQUIRE%


def test_explicit_grant_and_deny():
    policy = %POLICY%()
    policy.%ADD%("u1", "doc-1", "%READ%")
    assert policy.%CHECK%("u1", "doc-1", "%READ%", 10.0) is True
    assert policy.%CHECK%("u2", "doc-1", "%READ%", 10.0) is False
    policy.%ADD%("u1", "doc-1", "%READ%", allow=False)
    assert policy.%CHECK%("u1", "doc-1", "%READ%", 10.0) is False


def test_blank_subject_is_rejected_on_add():
    policy = %POLICY%()
    with pytest.raises(ValueError):
        policy.%ADD%("   ", "doc-1", "%READ%")


def test_guard_raises_when_denied():
    policy = %POLICY%()
    policy.%ADD%("u1", "doc-1", "%READ%")
    assert %REQUIRE%(policy, "u1", "doc-1", "%READ%", 10.0) is True
    with pytest.raises(PermissionError):
        %REQUIRE%(policy, "u2", "doc-1", "%READ%", 10.0)
'''

PERM_HIDDEN = '''import pytest

from %MOD% import %POLICY%
from %GUARD% import %FILTER%, %REQUIRE%


def test_deny_beats_allow_and_public_branch():
    p = %POLICY%()
    p.%ADD%("u1", "%PUBLIC_PREFIX%secret", "%PUBLIC_ACTION%")
    p.%ADD%("u1", "%PUBLIC_PREFIX%secret", "%PUBLIC_ACTION%", allow=False)
    assert p.%CHECK%("u1", "%PUBLIC_PREFIX%secret", "%PUBLIC_ACTION%", 1.0) is False
    assert p.%CHECK%("u2", "%PUBLIC_PREFIX%open", "%PUBLIC_ACTION%", 1.0) is True
    assert p.%CHECK%("u2", "%PUBLIC_PREFIX%open", "%WRITE%", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = %POLICY%()
    p.%ADD%("u1", "team*", "%WRITE%")
    assert p.%CHECK%("u1", "team-1", "%WRITE%", 0.0) is True
    assert p.%CHECK%("u1", "other", "%WRITE%", 0.0) is False
    p.%ADD%("u1", "a*b", "%READ%")
    assert p.%CHECK%("u1", "a*b", "%READ%", 0.0) is True
    assert p.%CHECK%("u1", "axb", "%READ%", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = %POLICY%()
    p.%ADD%(" u1 ", " res-1 ", " %READ% ", expires_at=50.0)
    assert p.%CHECK%("u1", "res-1", "%READ%", 49.9) is True
    assert p.%CHECK%(" u1 ", " res-1 ", " %READ% ", 50.0) is False
    assert p.%CHECK%("", "res-1", "%READ%", 1.0) is False
    assert p.%CHECK%("u1", "  ", "%READ%", 1.0) is False
    with pytest.raises(ValueError):
        p.%ADD%("u1", " ", "%READ%")
    with pytest.raises(ValueError):
        p.%ADD%("u1", "res", "")
    assert p.%CHECK%("u1", "res-1", "%READ%", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = %POLICY%()
    p.%ADD%("u1", "b*", "%READ%")
    p.%ADD%("u1", "a*", "%READ%")
    assert p.%VISIBLE%("u1", [" b1 ", "a1", "b1", "", None, "c1"], "%READ%", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = %POLICY%()
    p.%ADD%("u1", "x*", "%READ%")
    assert %REQUIRE%(p, "u1", "x1", "%READ%", 1.0) is True
    with pytest.raises(PermissionError):
        %REQUIRE%(p, "u2", "x1", "%READ%", 1.0)
    assert %FILTER%(p, "u1", ["x2", "y2"], "%READ%", 1.0) == ["x2"]
'''

PERM_DESC = (
    "%POLICY% 维护授权规则表，字段为 subject、resource、action、allow、expires_at。"
    "%ADD%(subject, resource, action, allow=True, expires_at=None) 先对所有文本参数去除首尾空白（None 视为空串），"
    "subject、resource、action 任一为空时抛 ValueError 且不写入规则；allow 按真值保存，expires_at 为 None 或数字时间戳。"
    "资源通配仅支持末尾 * 的前缀匹配（例如 team* 匹配以 team 开头的资源），其他位置的 * 按普通字符精确匹配，* 单独出现可匹配所有资源。"
    "%CHECK%(subject, resource, action, now) 同样先去除参数首尾空白，任一为空返回 False；"
    "判定顺序：1) 在 subject、action 与资源匹配且未过期的规则中，存在 allow=False 的拒绝规则就返回 False（拒绝优先于任何允许与公共前缀）；"
    "2) 否则存在匹配且 allow=True 的规则返回 True；3) 否则若 action 为 \"%PUBLIC_ACTION%\" 且 resource 以 \"%PUBLIC_PREFIX%\" 开头返回 True；4) 其余返回 False。"
    "过期边界：expires_at 不为 None 时仅在 now < expires_at 有效，now >= expires_at 即过期。"
    "%VISIBLE%(subject, resources, action, now) 对 resources 每个元素去除首尾空白（None/空白跳过），用 %CHECK% 判断后去重并按字典序升序返回。"
    "%GUARD%.%REQUIRE%(policy, subject, resource, action, now) 允许时返回 True，不允许抛 PermissionError；"
    "%GUARD%.%FILTER%(policy, subject, resources, action, now) 返回 policy.%VISIBLE% 的结果。"
)


def render(template: str, **kw: str) -> str:
    out = template
    for key, value in kw.items():
        out = out.replace(f"%{key}%", value)
    return out


def build_permissions() -> None:
    for profile in PERMISSION_PROFILES:
        (tid, mod, guard, cls, add, check, vis, req, flt, store_attr, prefix, pub_act, read_act, write_act) = profile
        kw = dict(
            MOD=mod, GUARD=guard, POLICY=cls, ADD=add, CHECK=check, VISIBLE=vis, REQUIRE=req,
            FILTER=flt, STORE=store_attr, PUBLIC_PREFIX=prefix, PUBLIC_ACTION=pub_act,
            READ=read_act, WRITE=write_act,
        )
        files = {
            f"repo/src/{mod}.py": render(PERM_REPO_POLICY, **kw),
            f"repo/src/{guard}.py": render(PERM_REPO_GUARD, **kw),
            f"repo/tests/test_{mod}.py": render(PERM_PUBLIC, **kw),
            f"solution/src/{mod}.py": render(PERM_SOL_POLICY, **kw),
            f"solution/src/{guard}.py": render(PERM_SOL_GUARD, **kw),
            "hidden_tests/test_hidden.py": render(PERM_HIDDEN, **kw),
        }
        desc = render(PERM_DESC, **kw)
        write_task(tid, f"访问控制：{mod} 规则与守卫", desc, ["permissions", "isolation", "multi-file"], files)


# ---------------- numeric 族（模板） ----------------
NUMERIC_PROFILES = [
    ("mem_33_fee_math", "calc", "statement", "apply_rate", "split_total", "weighted_avg", "summarize",
     "gross_cents", "fee_cents", "net_cents", "positive", "avg_net_cents"),
    ("mem_34_tax_math", "tax_math", "tax_report", "tax_on", "allocate_total", "average_weighted", "build_tax_report",
     "total_cents", "tax_cents", "after_tax_cents", "taxable", "avg_after_tax_cents"),
    ("mem_35_rebate_math", "rebate_math", "rebate_report", "rebate_cents", "distribute_total", "weighted_mean", "build_rebate_report",
     "gross", "rebate", "net", "positive_count", "avg_net"),
    ("mem_36_settlement_math", "settle_math", "settle_report", "settlement_fee", "partition_total", "weighted_avg_int", "build_settlement",
     "total_in", "fee_out", "net_out", "positive_rows", "avg_net_out"),
    ("mem_37_revenue_math", "revenue_math", "revenue_report", "share_of", "divide_total", "mean_weighted", "build_revenue_report",
     "total_revenue", "owner_share", "remaining", "positive_entries", "avg_remaining"),
    ("mem_38_commission_math", "commission_math", "commission_report", "commission_on", "split_commission", "weighted_average", "build_commission_report",
     "sales_cents", "commission_cents", "payout_cents", "paying_rows", "avg_payout_cents"),
    ("mem_39_payout_math", "payout_math", "payout_report", "payout_fee", "allocate_payout", "average_weighted_int", "build_payout_report",
     "gross_payout", "fee_due", "net_payout", "earners", "avg_payout"),
    ("mem_40_interest_math", "interest_math", "interest_report", "interest_on", "split_interest", "weighted_rate_avg", "build_interest_report",
     "principal", "interest_due", "balance", "active_accounts", "avg_balance"),
]

NUMERIC_REPO_CALC = '''def %RATE%(amount, bps):
    return int(round(amount * bps / 10000))


def %SPLIT%(total, parts):
    return [total // parts for _ in range(parts)]


def %AVG%(pairs):
    pairs = list(pairs)
    weight = sum(w for _, w in pairs)
    return sum(v for v, _ in pairs) // weight if weight else 0
'''

NUMERIC_SOL_CALC = '''def _require_int(value, name):
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be int")


def %RATE%(amount, bps):
    _require_int(bps, "bps")
    _require_int(amount, "amount")
    if bps < 0:
        raise ValueError("bps must be >= 0")
    sign = -1 if amount < 0 else 1
    return sign * ((abs(amount) * bps + 5000) // 10000)


def %SPLIT%(total, parts):
    _require_int(total, "total")
    _require_int(parts, "parts")
    if parts <= 0:
        raise ValueError("parts must be > 0")
    base, rem = divmod(total, parts)
    return [base + 1 if idx < rem else base for idx in range(parts)]


def %AVG%(pairs):
    total_value = 0
    total_weight = 0
    for value, weight in pairs:
        _require_int(value, "value")
        _require_int(weight, "weight")
        if weight < 0:
            raise ValueError("weight must be >= 0")
        total_value += value * weight
        total_weight += weight
    if total_weight == 0:
        return 0
    return total_value // total_weight
'''

NUMERIC_REPO_STMT = '''from %CALC% import %RATE%


def %SUM%(amounts, bps):
    amounts = list(amounts)
    fees = [%RATE%(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x >= 0)
    avg = int(net / positive) if positive else 0
    return {"%K_TOTAL%": total, "%K_FEE%": fee, "%K_NET%": net, "%K_POS%": positive, "%K_AVG%": avg}
'''

NUMERIC_SOL_STMT = '''from %CALC% import %RATE%


def %SUM%(amounts, bps):
    amounts = list(amounts)
    fees = [%RATE%(x, bps) for x in amounts]
    total = sum(amounts)
    fee = sum(fees)
    net = total - fee
    positive = sum(1 for x in amounts if x > 0)
    avg = net // positive if positive else 0
    return {"%K_TOTAL%": total, "%K_FEE%": fee, "%K_NET%": net, "%K_POS%": positive, "%K_AVG%": avg}
'''

NUMERIC_PUBLIC = '''from %CALC% import %AVG%, %RATE%, %SPLIT%
from %STMT% import %SUM%


def test_rate_half_up_positive():
    assert %RATE%(50, 100) == 1
    assert %RATE%(10000, 250) == 250


def test_split_distributes_remainder():
    assert %SPLIT%(10, 3) == [4, 3, 3]


def test_statement_basic_keys():
    assert %SUM%([1000, 0, -200], 0) == {"%K_TOTAL%": 800, "%K_FEE%": 0, "%K_NET%": 800, "%K_POS%": 1, "%K_AVG%": 800}
'''

NUMERIC_HIDDEN = '''import pytest

from %CALC% import %AVG%, %RATE%, %SPLIT%
from %STMT% import %SUM%


def test_rate_symmetric_half_away_from_zero():
    assert %RATE%(50, 100) == 1
    assert %RATE%(-50, 100) == -1
    assert %RATE%(150, 100) == 2
    assert %RATE%(-150, 100) == -2
    assert %RATE%(49, 100) == 0
    assert %RATE%(0, 500) == 0
    assert %RATE%(12345, 0) == 0


def test_rate_rejects_negative_or_non_int_bps():
    with pytest.raises(ValueError):
        %RATE%(100, -1)
    with pytest.raises(ValueError):
        %RATE%(100, 1.5)
    with pytest.raises(ValueError):
        %RATE%(100, True)


def test_split_preserves_sum_for_positive_and_negative():
    assert %SPLIT%(10, 3) == [4, 3, 3]
    assert %SPLIT%(-5, 2) == [-2, -3]
    assert %SPLIT%(-6, 3) == [-2, -2, -2]
    assert sum(%SPLIT%(7, 4)) == 7
    with pytest.raises(ValueError):
        %SPLIT%(10, 0)
    with pytest.raises(ValueError):
        %SPLIT%(10, -3)
    with pytest.raises(ValueError):
        %SPLIT%(10, 2.0)


def test_weighted_avg_floor_and_zero_weight():
    assert %AVG%([(10, 1), (20, 3)]) == 17
    assert %AVG%([(-1, 1), (0, 2)]) == -1
    assert %AVG%([(5, 0), (100, 0)]) == 0
    assert %AVG%([]) == 0
    with pytest.raises(ValueError):
        %AVG%([(1, -1)])
    with pytest.raises(ValueError):
        %AVG%([(1.5, 1)])


def test_statement_fee_net_positive_and_floor_avg():
    result = %SUM%([1000, 0, -500, 50], 100)
    assert result == {"%K_TOTAL%": 550, "%K_FEE%": 10 + 0 - 5 + 1, "%K_NET%": 544, "%K_POS%": 2, "%K_AVG%": 272}
    empty = %SUM%([], 250)
    assert empty == {"%K_TOTAL%": 0, "%K_FEE%": 0, "%K_NET%": 0, "%K_POS%": 0, "%K_AVG%": 0}


def test_statement_negative_average_floors():
    result = %SUM%([-10, 0], 0)
    assert result["%K_NET%"] == -10 and result["%K_POS%"] == 0 and result["%K_AVG%"] == 0
    result = %SUM%([-1, 0, 0], 0)
    assert result["%K_POS%"] == 0 and result["%K_AVG%"] == 0
'''

NUMERIC_DESC = (
    "%CALC%.%RATE%(amount, bps)：以整数分计算 amount * bps / 10000，按四舍五入（0.5 远离零）取整；"
    "amount 可为负，负值结果与正数对称取反；amount 与 bps 必须是 int（bool 不算）且 bps >= 0，否则抛 ValueError；bps=0 返回 0。"
    "%CALC%.%SPLIT%(total, parts)：把整数 total 拆成 parts 份整数；total/parts 必须是 int（bool 不算），parts <= 0 抛 ValueError；"
    "使用 divmod(total, parts) 向下取整得 base 与余数 rem，返回长度 parts 的列表，前 rem 份为 base+1，其余为 base，保证总和等于 total；"
    "total 为负时同样按该规则（例如 -5 拆 2 份得到 [-2, -3]）。"
    "%CALC%.%AVG%(pairs)：pairs 为 (value, weight) 序列；value/weight 必须是 int（bool 不算），weight < 0 抛 ValueError；"
    "总权重为 0（含空序列）返回 0；否则返回 sum(value*weight) // total_weight（向下取整，负数向负无穷取整）。"
    "%STMT%.%SUM%(amounts, bps)：对 amounts 每个金额调用 %RATE%(x, bps) 求手续费，返回字典："
    "%K_TOTAL%=sum(amounts)，%K_FEE%=手续费之和，%K_NET%=total-fee，%K_POS%=amounts 中严格大于 0 的个数，"
    "%K_AVG%=net // %K_POS%（%K_POS% 为 0 时为 0，向下取整）；空 amounts 返回五项全 0。"
)


def build_numeric() -> None:
    for profile in NUMERIC_PROFILES:
        (tid, calc, stmt, rate, split, avg, summ, k_total, k_fee, k_net, k_pos, k_avg) = profile
        kw = dict(
            CALC=calc, STMT=stmt, RATE=rate, SPLIT=split, AVG=avg, SUM=summ,
            K_TOTAL=k_total, K_FEE=k_fee, K_NET=k_net, K_POS=k_pos, K_AVG=k_avg,
        )
        files = {
            f"repo/src/{calc}.py": render(NUMERIC_REPO_CALC, **kw),
            f"repo/src/{stmt}.py": render(NUMERIC_REPO_STMT, **kw),
            f"repo/tests/test_{calc}.py": render(NUMERIC_PUBLIC, **kw),
            f"solution/src/{calc}.py": render(NUMERIC_SOL_CALC, **kw),
            f"solution/src/{stmt}.py": render(NUMERIC_SOL_STMT, **kw),
            "hidden_tests/test_hidden.py": render(NUMERIC_HIDDEN, **kw),
        }
        desc = render(NUMERIC_DESC, **kw)
        write_task(tid, f"整数精度与分摊：{calc} / {stmt}", desc, ["numeric", "rounding", "multi-file"], files)


# ---------------- manifest ----------------
def build_manifest() -> None:
    entries = [
        ("mem_01_export_contract", "construction", "contract"),
        ("mem_04_ledger_contract", "holdout", "contract"),
        ("mem_02_dispatch_lease", "construction", "state-machine"),
        ("mem_05_reservation_lock", "holdout", "state-machine"),
        ("mem_03_cache_scope", "construction", "cache"),
        ("mem_06_config_cache", "holdout", "cache"),
    ]
    for tid, _split in [
        ("mem_07_payroll_export", "construction"), ("mem_08_shipment_manifest", "construction"),
        ("mem_11_expense_export", "construction"), ("mem_09_invoice_contract", "holdout"),
        ("mem_10_royalty_ledger", "holdout"), ("mem_12_stock_ledger", "holdout"),
        ("mem_13_ticket_lease", "construction"), ("mem_15_job_lease_b", "construction"),
        ("mem_17_review_lease", "construction"), ("mem_14_order_state", "holdout"),
        ("mem_16_booking_lock", "holdout"), ("mem_18_subscription_lock", "holdout"),
        ("mem_19_metric_cache", "construction"), ("mem_21_catalog_cache", "construction"),
        ("mem_23_price_cache", "construction"), ("mem_20_theme_cache", "holdout"),
        ("mem_22_release_cache", "holdout"), ("mem_24_profile_cache", "holdout"),
    ]:
        num = tid.split("_")[1]
        fam = {
            "07": "contract", "08": "contract", "09": "contract", "10": "contract",
            "11": "contract", "12": "contract",
            "13": "state-machine", "14": "state-machine", "15": "state-machine",
            "16": "state-machine", "17": "state-machine", "18": "state-machine",
            "19": "cache", "20": "cache", "21": "cache", "22": "cache",
            "23": "cache", "24": "cache",
        }[num]
        entries.append((tid, _split, fam))
    for tid in ("mem_25_docs_acl", "mem_26_projects_acl", "mem_27_datasets_acl", "mem_28_dashboards_acl",
                "mem_29_secrets_acl", "mem_30_queues_acl", "mem_31_reports_acl", "mem_32_billing_acl"):
        split = "construction" if tid in {
            "mem_25_docs_acl", "mem_26_projects_acl", "mem_27_datasets_acl", "mem_28_dashboards_acl"
        } else "holdout"
        entries.append((tid, split, "permissions"))
    for tid in ("mem_33_fee_math", "mem_34_tax_math", "mem_35_rebate_math", "mem_36_settlement_math",
                "mem_37_revenue_math", "mem_38_commission_math", "mem_39_payout_math", "mem_40_interest_math"):
        split = "construction" if tid in {
            "mem_33_fee_math", "mem_34_tax_math", "mem_35_rebate_math", "mem_36_settlement_math"
        } else "holdout"
        entries.append((tid, split, "numeric"))

    tasks = [
        {"id": tid, "split": split, "level": "L3", "difficulty": "medium", "family": fam, "distance": "D-Same"}
        for tid, split, fam in entries
    ]
    manifest = {
        "suite": "memory_transfer_v2",
        "note": "VARE-CM 记忆迁移题集：5 族 × 8 题 = 40 题，构建集/留出集各 20，严格互斥；逐题 30B 基线见 BASELINE_30B.md。",
        "task_count": len(tasks),
        "tasks": tasks,
    }
    (BENCH / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    for base, new_id, title, mapping, file_map in CONTRACT_CLONES:
        clone_task(base, new_id, title, mapping, file_map=file_map)
    build_state_clones()
    build_cache_clones()
    build_permissions()
    build_numeric()
    build_manifest()
    print(f"generated {len(list(TASKS.iterdir()))} task dirs")


if __name__ == "__main__":
    main()
