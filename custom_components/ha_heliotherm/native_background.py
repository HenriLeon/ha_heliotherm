"""Opt-in native catalogue readings. No control, service or write dispatch."""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic

from .native_polling import Parameter


def public_points(index):
    rows = json.loads(Path(__file__).with_name("parameter_catalogue.json").read_text(
        encoding="utf-8"))["parameters"]
    existing = {p.address: p for p in index.values()}
    points = {}
    for row in rows:
        kind, n = row["type"], row["number"]
        if ((kind, n) == ("SP", 415) or row["exposure"] == "excluded_sensitive"
                or row["category_proposed"] == "credentials"):
            continue
        if (kind not in ("MP", "SP") or type(n) is not int or not 0 <= n <= 999
                or row["protocol_verified"] is not True or row["write_policy"] != "read_only"):
            raise ValueError("Invalid read-only catalogue")
        code = f"{kind}{n}"
        if code in points:
            raise ValueError("Duplicate catalogue code")
        points[code] = existing.get((kind, n)) or Parameter(
            kind, n, row["controller_name"], row["controller_id"], "raw_" + code, False,
            label=row.get("description_en") or row["controller_name"],
            label_de=row.get("description_de") or row["controller_name"],
            unit=row.get("unit_proposed"))
    if len(points) != 575:
        raise ValueError("Incomplete public catalogue")
    return points


class Background:
    def __init__(self, engine):
        self.engine = engine
        self.points = public_points(engine.index)
        self.values = {}
        self.stamps = {}
        self.pending = []
        self.plan = ()
        self.limit = min(80, max(1, int(engine.settings.interval * .17 /
                                         (.05 + engine.settings.delay_ms / 1000))))
        self.stats = dict(sweeps=0, failed_batches=0, partial_batches=0, deferred=0,
                          last_batch_seconds=None, last_error=None, missing=[],
                          last_full_sweep=None, complete_sweeps=0, max_batch_seconds=0)

    def invalidate(self):
        """Discard pre-outage readings without starving later batches on repeated drops."""
        self.values.clear()
        self.stamps.clear()
        self.stats.update(target=len(self.plan), received=0, missing=sorted(self.plan),
                          remaining=len(self.pending))

    def diagnostics(self):
        return {**self.stats, "fresh": sum(self.fresh(c) for c in self.values)}

    def fresh(self, code):
        age = monotonic() - self.stamps.get(code, float("-inf"))
        return age < self.engine.settings.interval * (math.ceil(len(self.plan) / self.limit) + 2)

    async def refresh(self, hass, active, duration):
        plan = tuple(c for c, p in self.points.items() if not p.legacy and p.key not in active)
        if self.plan != plan:
            self.plan = plan
            self.pending = []
            self.invalidate()
        if not plan:
            return
        if duration > self.engine.settings.interval * .6:
            self.stats["deferred"] += 1
            return
        if not self.pending:
            self.pending = list(plan)
        batch = self.pending[:self.limit]
        result = await hass.async_add_executor_job(
            self.engine.poll_points, tuple(self.points[c] for c in batch))
        if result.status == "skipped":
            self.stats["deferred"] += 1
            return
        self.stats["last_batch_seconds"] = round(result.duration, 3)
        self.stats["max_batch_seconds"] = max(self.stats["max_batch_seconds"],
                                               self.stats["last_batch_seconds"])
        missing = []
        for code in batch:
            p = self.points[code]
            raw = result.values.get(p.key)
            try:
                value = float(raw)
                if not math.isfinite(value):
                    raise ValueError
            except (TypeError, ValueError):
                self.values.pop(code, None)
                self.stamps.pop(code, None)
                missing.append(code)
            else:
                self.values[code] = int(value) if value.is_integer() else value
                self.stamps[code] = monotonic()
        if missing:
            self.stats["failed_batches" if result.status == "failed" else "partial_batches"] += 1
            self.stats["last_error"] = result.error_type or "UnsupportedOrNonNumeric"
        del self.pending[:len(batch)]
        if not self.pending:
            self.stats["sweeps"] += 1
            if all(self.fresh(c) for c in plan):
                self.stats["complete_sweeps"] += 1
                self.stats["last_full_sweep"] = datetime.now(timezone.utc).isoformat()
        self.stats.update(target=len(plan), received=len(self.values), remaining=len(self.pending),
                          missing=sorted(set(plan) - self.values.keys()))
