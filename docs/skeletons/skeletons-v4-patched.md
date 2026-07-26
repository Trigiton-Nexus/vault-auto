"""Code-Skeletons für v4-Plan — Signaturen + Docstrings, kein vollständiger Code.

Diese Skeletons zeigen die genaue API, die in Phase 3 implementiert wird.
Damit kann Opus prüfen, ob die Architektur zusammenhält.

KANONISCHE PUNKTE für die Implementation (Opus-v4-Review):
  - Pfad-Konvention: alles relativ zu VAULT = ~/.hermes/vault (Repo-Root)
  - notes/_meta/vault-automation-decisions.md, rel-Pfade als Strings
  - Digest Persist NUR bei push_ok (Opus N3)
  - git add VOR check (Opus N2)
  - git_log_since_with_prefix returnt NEWEST FIRST, kein sort() am Aufrufer (Opus N4)
  - Skeletons sind KANONISCH, Plan referenziert sie
"""

# === vault_lib.py Erweiterungen ===

# Stale-Protection
def now_dt() -> datetime:
    """tz-aware datetime.now() in Europe/Berlin."""

def now_iso() -> str:
    """ISO-Format-String — nur für File-Output, NICHT für Arithmetik."""

def parse_iso(s: str) -> datetime:
    """Gegenstück zu now_iso(). Wirft ValueError bei kaputten Strings.
    Naive → wird als Europe/Berlin interpretiert.
    """

def hours_since(dt: datetime) -> float:
    """Sekunden → Stunden, tz-aware."""


# Pfad-Konvention (Opus N1, KANONISCH)
def rel(p: Path | str) -> str:
    """Pfad-Pfad → relativ-zu-VAULT-String.
    Resultat: 'notes/<subdir>/<file>' für VAULT-Inputs, sonst unverändert."""
    s = str(p)
    prefix = str(VAULT) + "/"
    if s.startswith(prefix):
        return s.removeprefix(prefix)
    return s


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


def _atomic_write_yaml_block(target_path: Path, body_yaml: str) -> None:
    """13. Helper. Atomar: ersetzt ```yaml-Block im Body, bumpt touched, lässt FM statisch.
    
    Frontmatter bleibt statisch (Validators erkennen dynamische Keys im FM nicht).
    `touched:` wird gebumpt (sonst wäre der File-Inhalt selbst mit unverändertem
    Block nicht git-diff-bar).
    body_yaml: Inhalt OHNE ```yaml-Fences, nur reines YAML.
    """


# Lockfile
def _acquire_vault_lock(timeout_sec: float = 30.0) -> contextlib.AbstractContextManager:
    """flock auf LOCK_PATH. .runtime/ muss vorher existieren — parent.mkdir."""
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    ...

def with_vault_lock(func):
    """Decorator: lockt LOCK_PATH, bricht ab bei Timeout."""
    ...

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
    """Files mit M/??/A/D/R/C/U. U = Merge-Konflikt (Opus: auch aufnehmen).
    
    Excluded: notes/_meta/vault-automation-decisions.md, .runtime/*,
              notes/_archive/*, notes/.ruff_cache/* (KANONISCH N1).
    
    Uses git status --porcelain=v1 -z + core.quotepath=false.
    Filter-Reihenfolge ist kritisch: erst i_advance berechnen, dann filtern.
    """
    ...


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
    just_fixed = apply_fixes(fixes)               # ← KANONISCH: Zuweisung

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
    """Liest Facts, sendet Digest. Decisions nur bei erfolgreichem Push speichern.
    ← KANONISCH (Opus N3+N5 Fix): keine Persistenz bei Push-Fail.
    """
    data = load_json(RUNTIME / "vault_digest_input.json")

    is_stale = hours_since(parse_iso(data["doctor_run_at"])) > 6.0
    if is_stale:
        # Opus N5: pusht Alarm, kein silent return
        sent = telegram_send(render_alarm(data))
        return 0 if sent else 2

    items_for_render = build_numbered_items(data)

    # 1. Zähler im Memory inkrementieren (nicht persistiert)
    decisions = load_item_decisions()
    for item in items_for_render:
        if decisions.get(item["id"], {}).get("state") == "erledigt":
            continue
        increment_pushed_weeks(decisions, item["id"])

    # 2. Render + Senden
    msg = render_7_section_digest(
        data, items_for_render,
        degraded=data.get("degraded", False),
        degraded_reason=data.get("degraded_reason"),
    )
    sent_ok = telegram_send(msg)

    # 3. PERSIST NUR bei Erfolg (Opus N3)
    if not sent_ok:
        return 2  # KEIN save, KEIN commit, KEIN rendering-cache

    save_item_decisions(decisions)     # 4. EINMAL persist
    git_commit_decisions_file()        # 5. add-vor-check, korrekt
    save_digest_rendering(items_for_render)  # 6. für apply_approved
    return 0


def git_commit_decisions_file() -> None:
    """Commitet notes/_meta/vault-automation-decisions.md.
    ← KANONISCH (Opus N2 Fix): git add VOR git diff --cached --quiet.
    """
    rel_path = "notes/_meta/vault-automation-decisions.md"
    subprocess.run(["git", "add", rel_path], check=True, cwd=VAULT)
    result = subprocess.run(
        ["git", "diff", "--cached", "--quiet"],
        cwd=VAULT, capture_output=True,
    )
    if result.returncode == 0:
        subprocess.run(["git", "reset", "HEAD", rel_path], cwd=VAULT)
        return
    subprocess.run(
        ["git", "commit", "-m", f"digest {now_dt():%Y-%m-%d} (decisions update)"],
        check=True, cwd=VAULT,
    )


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

    # 3. Aktionen + State-Update (Opus-KANONISCH: alle mark_erledigt)
    if args.target == "klasse-c":
        for num in args.indices:
            item_id = rendered[num]["id"]
            mark_erledigt(decisions, item_id)
            apply_item_change(rendered[num])
    elif args.target == "aggregation":
        month_id = make_item_id("aggregation", args.month, "month")
        mark_erledigt(decisions, month_id)
        aggregate_month(args.month, decisions)
    elif args.target == "auto-remove":
        remove_id = make_item_id("auto-remove", args.path, "file")
        mark_erledigt(decisions, remove_id)
        git_rm(args.path)

    # 4. EINMAL speichern
    save_item_decisions(decisions)

    # 5. git commit (Opus: f-string)
    git_commit_changes(f"applied {now_dt():%Y-%m-%d}")
    return 0


# === vault_apply_revert.py ===

@with_vault_lock
def main(args) -> int:
    """Revertiert Auto-Apply-Commits der letzten N Tage.
    ← KANONISCH (Opus N4 Fix): git_log_since_with_prefix returnt NEWEST FIRST.
    KEIN sort() am Aufrufer.
    """

    dirty = get_dirty_tree()
    if dirty:
        log("Working Tree dirty — bitte committen")
        sys.exit(2)

    commits = git_log_since_with_prefix("auto-apply", args.days)  # doc-gemäss sortiert
    for commit in commits:
        try:
            subprocess.run(["git", "revert", "--no-edit", commit],
                          check=True, cwd=VAULT)
        except subprocess.CalledProcessError:
            subprocess.run(["git", "revert", "--abort"], cwd=VAULT)
            send_alarm_telegram(f"Revert-Konflikt bei {commit[:8]}")
            return 2
    return 0


def git_log_since_with_prefix(prefix: str, days: int) -> list[str]:
    """Returns commits NEWEST FIRST (git log native order).
    
    Doc: git log liefert Commits in umgekehrter chronologischer Reihenfolge,
    also neueste zuerst. Diese Reihenfolge wird hier erwartet — neuerste
    zuerst revertieren, weil spätere Reverts unabhängig sind.
    
    Test: assert commits == sorted(commits, key=commit_time, reverse=True)
    """
    ...


# === vault_add_touched_helper.py ===

def main() -> int:
    """Manuell: Setzt touched: stand auf alle bestehenden Notes."""
    for path in VAULT.glob("**/*.md"):
        fm = parse_frontmatter(path.read_text())
        if "touched" not in fm[0]:
            fm[0]["touched"] = fm[0]["stand"]  # take existing
            write_file_safe(path, render_fm(fm[0]) + body)
    return 0
