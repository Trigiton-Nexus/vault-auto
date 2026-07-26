"""Code-Skeletons für v4-Plan — Signaturen + Docstrings, kein vollständiger Code.

Diese Skeletons zeigen die genaue API, die in Phase 3 implementiert wird.
Damit kann Opus prüfen, ob die Architektur zusammenhält.
"""

# === vault_lib.py Erweiterungen ===

# Stale-Protection
def now_dt() -> datetime:
    """tz-aware datetime.now() in Europe/Berlin."""

def now_iso() -> str:
    """ISO-Format-String — nur für File-Output, NICHT für Arithmetik."""

def parse_iso(s: str) -> datetime:
    """Gegenstück zu now_iso()."""

def hours_since(dt: datetime) -> float:
    """Sekunden → Stunden, tz-aware."""


# Content-Hash
def compute_content_hash(path: Path) -> str:
    """SHA-256 über Body + semantische FM-Felder, ohne stand/touched.
    Wikilinks+Tags sortiert. Body mit normalisierten Newlines."""

def load_content_hashes() -> dict[str, dict]:
    """{rel-path-str: {"hash": str, "first_seen": iso-str}}.
    Path-Keys als Strings (JSON-serialisierbar)."""

def save_content_hashes(hashes: dict[str, dict]) -> None:
    """Atomar via _atomic_write_json. Reset-on-change-Logik IN dieser Funktion."""


# Atomic Write mit fsync
def _atomic_write_json(target_path: Path, content: dict) -> None:
    """flush + fsync(file) + os.replace + fsync(dir). Crash-sicher auf ext4."""


# Lockfile
def with_vault_lock(func):
    """Decorator: flock auf .runtime/vault.lock, timeout 30s, exit 2 bei timeout."""


# Audit + Policy
def audit() -> dict:
    """vault-audit.py --json Output, einmal pro Lauf gecached."""

def check_policy_drift() -> list[str]:
    """ALLOWED_TOPIC/STATUS aus vault_lib vs. fenced-YAML-Block im Konzept.
    KEIN Markdown-Regex (Opus-Punkt 13-v3)."""

def find_aggregation_candidates() -> list[tuple[str, list[str]]]:
    """(YYYY-MM, [rel-paths]). Kandidat wenn letzter Tag des Monats >365d."""

def find_auto_remove_candidates() -> list[str]:
    """Rel-paths zu Files >730d mit existierendem YYYY-MM-rollup.md im _archive."""

def find_promotion_candidates() -> list[str]:
    """Rel-paths zu entwurf-Notes mit Hash first_seen > 14 Tage."""


# Item-State (versioniert, NICHT Frontmatter)
def make_item_id(problem_type: str, path: str, field: str) -> str:
    """sha256(problem_type + \x00 + path + \x00 + field)[:12]."""

def load_item_decisions() -> dict[str, dict]:
    """Lädt Item-State aus fenced YAML-Block in vault-automation-decisions.md."""

def save_item_decisions(decisions: dict[str, dict]) -> None:
    """Atomar via _atomic_write_yaml_block — nicht vault-add-note.py."""

def increment_pushed_weeks(decisions: dict, item_id: str) -> int:
    """decisions-Mutation in-place. Bei 4 → state=wontfix."""

def mark_erledigt(decisions: dict, item_id: str) -> None:
    """decisions[item_id]["state"] = "erledigt"."""


# Stats
def stats_diff() -> dict:
    """Vergleicht aktuellen vault-stats.py Output mit letztem Snapshot."""

def save_stats_snapshot(snapshot: dict) -> None:
    """Atomar in .runtime/vault_stats_snapshot.json."""


# Dirty-Tree
def get_dirty_tree() -> list[Path]:
    """Alle Files mit M/??/A/D/R, _meta/vault-automation-decisions.md und
    .runtime/* ausgeschlossen. -z + core.quotepath=false."""


# === vault_auto_apply.py ===

@with_vault_lock
def main() -> int:
    """Klassen-A-Fixes + Foreign-Edit-Isolation."""

    # 1. Foreign-Edits
    dirty = get_dirty_tree()
    if dirty:
        foreign_commit(dirty)  # Falls subprocess-failure → exit 2 mit Telegram

    # 2-4. Audit + Fixes
    fixes = build_class_a_fixes(audit())
    just_fixed = apply_fixes(fixes)

    # 5. Content-Hashes (Paths als rel-strings)
    content_hashes = load_content_hashes()
    for path in just_fixed:
        rel = str(path.relative_to(VAULT))
        h = compute_content_hash(path)
        if not content_hashes.get(rel) or content_hashes[rel]["hash"] != h:
            content_hashes[rel] = {"hash": h, "first_seen": now_iso()}
    save_content_hashes(content_hashes)

    # 6. KORRIGIERT — add vor check
    fixed_rels = [str(p.relative_to(VAULT)) for p in just_fixed]
    if fixed_rels:
        git_add(fixed_rels)
    if not git_diff_cached_quiet():
        git_commit(f"auto-apply {now_dt():%Y-%m-%d} ({len(fixed_rels)} files)")
    else:
        log("Ruhige Woche")
    return 0


def build_class_a_fixes(audit_data: dict) -> list[Fix]:
    """Pure-Function: Audit-JSON → Liste von Fix-Specs."""

def apply_fixes(fixes: list[Fix]) -> list[Path]:
    """Wendet Fixes auf Working-Tree an. Backfill nach Konzept §6.1."""


# === vault_doctor_collect.py ===

@with_vault_lock
def main() -> int:
    """Deterministischer Fakten-Sammler (kein LLM)."""

    facts = {
        "doctor_run_at": now_iso(),
        "doctor_version": "4.0",
        "growth": stats_diff(),
        "dirty_tree": [str(p.relative_to(VAULT)) for p in get_dirty_tree()],
        "class_a_audit": audit(),
        "policy_drift": check_policy_drift(),
        "aggregation_candidates": find_aggregation_candidates(),
        "auto_remove_candidates": find_auto_remove_candidates(),
        "promotion_candidates": find_promotion_candidates(),
        "new_files_since_last_digest": ...,
    }
    _atomic_write_json(RUNTIME / "vault_digest_facts.json", facts)
    save_stats_snapshot(current_stats())
    return 0


# === vault_doctor_classify.py ===

@with_vault_lock
def main() -> int:
    """LLM-Klassifizierung. doctor_run_at UNVERÄNDERT durchgereicht."""

    facts = load_json(RUNTIME / "vault_digest_facts.json")
    facts_age_hours = hours_since(parse_iso(facts["doctor_run_at"]))

    if facts_age_hours > 1.0:
        facts["degraded"] = True
        facts["degraded_reason"] = f"stale facts ({facts_age_hours:.1f}h old)"
    else:
        try:
            classified = llm_call(prompt_classify, facts)
            classified["doctor_run_at"] = facts["doctor_run_at"]  # UNVERÄNDERT
            classified["degraded"] = False
            classified["degraded_reason"] = None
            facts = classified
        except LLMCallError as e:
            facts["degraded"] = True
            facts["degraded_reason"] = f"LLM-Fehler: {e}"

    _atomic_write_json(RUNTIME / "vault_digest_input.json", facts)
    return 0


# === vault_sunday_digest.py ===

@with_vault_lock
def main() -> int:
    """Read-only für Notes — schreibt nur .runtime/ + commit."

    data = load_json(RUNTIME / "vault_digest_input.json")

    # Stale via doctor_run_at-Feld, nicht mtime
    if hours_since(parse_iso(data["doctor_run_at"])) > 6.0:
        return telegram_send(render_alarm(data))

    items_for_render = build_numbered_items(data)

    # 1. Decisions-Update VOR Push (Opus B2: Digest commit selbst)
    decisions = load_item_decisions()
    for item in items_for_render:
        if decisions.get(item["id"], {}).get("state") == "erledigt":
            continue
        increment_pushed_weeks(decisions, item["id"])
    save_item_decisions(decisions)

    # 2. Render + Senden
    msg = render_7_section_digest(data, items_for_render,
                                  degraded=data.get("degraded", False),
                                  degraded_reason=data.get("degraded_reason"))
    sent_ok = telegram_send(msg)

    # 3. Opus B2 Fix — commit Decisions-Datei (auch wenn Push failed!)
    git_commit_decisions_file()

    if not sent_ok:
        return msg + "\n\n⚠️ Telegram-Push fehlgeschlagen"

    # 4. Item-Rendering für apply_approved speichern
    save_digest_rendering(items_for_render)
    return 0


def git_commit_decisions_file():
    """Commitet die Decisions-Datei nach jedem Digest-Lauf."""


# === vault_apply_approved.py ===

@with_vault_lock
def main(args) -> int:
    """Anwenden von approved Items, aggregations, auto-removes."""

    # 1. Foreign-Edits zuerst
    dirty = get_dirty_tree()
    if dirty:
        foreign_commit(dirty)

    # 2. Item-Resolution via last_digest_items.json
    rendered = load_digest_rendering()
    decisions = load_item_decisions()

    # 3. Aktion + State-Update (alle in-place)
    if args.target == "klasse-c":
        for num in args.indices:
            item_id = rendered[num]["id"]
            mark_erledigt(decisions, item_id)
            apply_item_change(rendered[num])
    elif args.target == "aggregation":
        mark_erledigt(decisions, args.month_hash)
        aggregate_month(args.month)
    elif args.target == "auto-remove":
        git_rm(args.path)

    # 4. EINMAL speichern, nicht pro Item
    save_item_decisions(decisions)

    # 5. git commit
    git_commit_changes("applied YYYY-MM-DD")
    return 0


# === vault_apply_revert.py ===

@with_vault_lock
def main(args) -> int:
    """Revertiert Auto-Apply-Commits der letzten N Tage."""

    # Dirty-Check ZUERST
    dirty = get_dirty_tree()
    if dirty:
        log("Working Tree dirty — bitte committen")
        sys.exit(2)

    # Aufsteigende Sortierung garantiert (Opus-Punkt 10-v3)
    commits = sorted(
        git_log_since_with_prefix("auto-apply", args.days),
        reverse=True,  # neueste zuerst
    )
    for commit in commits:
        try:
            subprocess.run(["git", "revert", "--no-edit", commit],
                          check=True, cwd=VAULT)
        except subprocess.CalledProcessError:
            subprocess.run(["git", "revert", "--abort"], cwd=VAULT)
            send_alarm_telegram(f"Revert-Konflikt bei {commit[:8]}")
            return 2
    return 0


# === vault_add_touched_helper.py ===

def main() -> int:
    """Manuell: Setzt touched: stand auf alle bestehenden Notes."""
    for path in VAULT.glob("**/*.md"):
        fm = parse_frontmatter(path.read_text())
        if "touched" not in fm[0]:
            fm[0]["touched"] = fm[0]["stand"]  # take existing
            write_file_safe(path, render_fm(fm[0]) + body)
    return 0
