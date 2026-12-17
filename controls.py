"""Deterministic checks for curated public-source extracts. No network."""
import hashlib
import math
import re
from datetime import date


def digest(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def iso(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD")
    return day


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(case):
    """Only pass explicit fields. Never forward the original dict or exclusion log."""
    cutoff = iso(case["cutoff"])
    key = ("product", "version", "approval", "indication")
    target = {k: case[k] for k in key}
    require(all(isinstance(x, str) and x.strip() for x in target.values()), "Missing identity")
    facts, sponsor, audit, seen = [], [], [], set()
    for r in case["records"]:
        rid = r["id"]
        require(re.fullmatch(r'[A-Z][0-9]{1,5}', rid) and rid not in seen, "Invalid or duplicate ID")
        seen.add(rid)
        kind = r["kind"]
        require(kind in ("source", "sponsor", "coverage", "outcome"), "Unknown record type")
        published = iso(r["available"])
        effective = iso(r["effective"]) if "effective" in r else published
        if kind == "outcome" or max(published, effective) > cutoff:
            audit.append([rid, "withheld"])
            continue
        if kind == "coverage":
            require("effective" in r and r.get("decision"), "Coverage metadata incomplete")
            if any(r.get(k) != v for k, v in target.items()):
                audit.append([rid, "identity mismatch"])
                continue
        if kind == "sponsor":
            require(isinstance(r["text"], str) and r["text"].strip(), "Empty sponsor input")
            sponsor.append(dict(id=rid, text=r["text"], available=r["available"]))
            audit.append([rid, "finance and later only"])
            continue
        snap = r["snapshot"]
        require(digest(snap) == r["sha256"], rid+" snapshot changed")
        require(r["quote"].strip() and r["quote"] in snap, rid+" quote missing")
        require(r["url"].startswith("https://") and r["locator"].strip(), rid+" citation incomplete")
        item = {k: r[k] for k in ("id","url","locator","quote","available")}
        if kind == "coverage":
            require(r["decision"] in r["quote"] and target["approval"] in r["quote"],
                    rid+" unmatched decision or approval")
            item.update(decision=r["decision"], effective=r["effective"])
        facts.append(item)
        audit.append([rid, "exact extract"])
    require(facts, "No admissible evidence")
    base = dict(target, cutoff=case["cutoff"], evidence=facts)
    return base, sponsor, audit


def numbers(n):
    """Arithmetic checks on investigator inputs, never inferred from model prose."""
    def num(v):
        require(type(v) in (int, float) and math.isfinite(v), "Invalid number")
        return v
    out = {}
    if "rates" in n:
        a,b = map(num,n["rates"])
        require(0 <= min(a,b) <= max(a,b) <= 100,"Rates must be percentages")
        out["difference_pp"] = round(a-b, 8)
    if "cohorts" in n:
        total, overlap, additional = map(num,n["cohorts"])
        require(all(type(x)==int for x in (total,overlap,additional)) and
                total >= overlap >= 0 and additional >= 0, "Bad cohorts")
        out.update(unique=total+additional, local=overlap+additional)
    if "prices" in n:
        a,b = map(num,n["prices"])
        require(min(a,b)>=0, "Negative price")
        out["schedule_gap_jpy"] = a-b
    if "cash" in n:
        rate = num(n["discount"])
        require(rate > -1 and n["cash"], "Invalid cash flow assumptions")
        pv=0
        for year,probability,flow in n["cash"]:
            require(type(year)==int and year>=0 and 0<=num(probability)<=1, "Invalid year or probability")
            pv += num(flow)*probability/(1+rate)**year
        out["rnpv_jpy"] = round(pv, 2)
    return out
