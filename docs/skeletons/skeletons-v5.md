"""Code-Skeletons für v5 — Signaturen + Docstrings, kein vollständiger Code.

Diese Skeletons zeigen die genaue API, die in Phase 3 implementiert wird.
Damit kann Opus prüfen, ob die Architektur zusammenhält.

Vorgänger: skeletons-v4-patched.md (eingefroren). v5 übernimmt alles davon
und behebt zusätzlich drei Bugs im Skeleton-Code selbst sowie eine
Namenskollision — siehe Abschnitt "Was v5 ändert" am Ende.

Policy-Grundlage: docs/concept/v4.1.md (enthält die Entscheidungen E1–E4).

KANONISCHE PUNKTE für die Implementation (Opus-v4-Review):
  - Pfad-Konvention: alles relativ zu VAULT = ~/.hermes/vault (Repo-Root)
  - notes/_meta/vault-automation-decisions.md, rel-Pfade als Strings
  - Digest persistiert NUR bei push_ok (Opus N3)
  - git add VOR check (Opus N2)
  - git_log_since_with_prefix returnt NEWEST FIRST, kein sort() am Aufrufer (Opus N4)
  - Staleness-Alarm wird gepusht, main() gibt immer int (Opus N5)
  - Skeletons sind KANONISCH, der Plan referenziert sie
"""

# === vault_lib.py Erweiterungen ===

# Stale-Protection
def now_dt() -> datetime:
    """tz-aware datetime.now() in Europe/Berlin."""

def now_iso() -> str:
    """ISO-Format-String — nur für File-Output, NICHT für Arithmetik."""

def parse_iso(s: str) -> datetime:
    """Gegenstück zu now_iso(). Wirft ValueError bei kaputten Strings.
    Naive Strings werden als Europe/Berlin interpretiert, sonst wirft
    jede Subtraktion in hours_since() einen TypeError.
    """

def hours_since(dt: datetime) -> float:
    """Sekunden → Stunden, tz-aware."""


# Pfad-Konvention (Opus N1, KANONISCH)
def rel(p: Path | str) -> str:
    """Pfad → relativ-zu-VAULT-String.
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
    """Atomar via _atomic_write_json nach .runtime/content_hashes.json.
    Reine Schreibfunktion — first_seen setzt ausschliesslich
    refresh_content_hashes()."""

def refresh_content_hashes() -> dict[str, dict]:
    """Hasht ALLE Notizen und schreibt den Cache neu. Owner: Doctor (E1).

    Reset-on-change: neuer Pfad → first_seen=jetzt; gleicher Hash →
    unverändert; anderer Hash → Reset; Datei weg → Eintrag raus.
    Ausgeschlossen: EXCLUDED_TOP_LEVEL.

    MUSS vor find_promotion_candidates() laufen — die liest first_seen aus
    genau diesem Cache. Auto-Apply schreibt ihn seit v4.1 nicht mehr.
    """


# Atomic Write mit fsync
def _atomic_write_json(target_path: Path, content: dict) -> None:
    """flush + fsync(file) + os.replace + fsync(dir). Crash-sicher auf ext4."""


def _atomic_write_yaml_block(target_path: Path, body_yaml: str) -> None:
    """Atomar: ersetzt ```yaml-Block im Body, bumpt touched,
    lässt FM statisch.

    Frontmatter bleibt statisch (Validatoren erkennen dynamische Keys im FM
    nicht und würden sie wegreparieren).
    `touched:` wird gebumpt (sonst wäre der File-Inhalt selbst mit
    unverändertem Block nicht git-diff-bar).
    body_yaml: Inhalt OHNE ```yaml-Fences, nur reines YAML.
    """


# Lockfile
def _acquire_vault_lock(timeout_sec: float = 30.0) -> contextlib.AbstractContextManager:
    """flock auf LOCK_PATH. .runtime/ ist gitignored und fehlt beim Erstlauf —
    deshalb parent.mkdir hier und nicht beim Aufrufer."""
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
    """Rel-paths zu entwurf-Notes mit Hash first_seen > 14 Tage.
    Liest den Cache, den refresh_content_hashes() geschrieben hat."""


# stand-Backfill (E4)
SNAPSHOT_COMMIT = "…"   # SHA aus Phase 1, dort einmalig eingetragen

def resolve_stand_backfill(path: Path) -> tuple[str, str]:
    """Ermittelt einen `stand`-Wert für eine Notiz ohne Pflichtfeld.

    Kette, erster Treffer gewinnt (Konzept v4.1 §6.1):
      1. Dateiname matcht YYYY-MM-DD          → dieses Datum (Daily-Notes)
      2. git log --diff-filter=A -1 <file>    → NUR wenn != SNAPSHOT_COMMIT
      3. stat -c %y <file>                    → mtime
      4. "unbekannt"                          → Flag, Doctor pusht es als C

    Stufe 2 braucht die Bedingung, weil Phase 1 die gesamte bestehende Vault
    in EINEM Snapshot committet — ohne sie liefert --diff-filter=A für jede
    Altnotiz den Init-Tag, also faktisch "jetzt".

    Returnt (wert, quelle) mit quelle aus
    {"dateiname", "commit", "mtime", "unbekannt"} fürs vault_apply.log.
    """


# Item-State (versioniert, NICHT Frontmatter)
def make_item_id(problem_type: str, path: str, field: str) -> str:
    """sha256(problem_type + \\x00 + path + \\x00 + field)[:12].
    Der NUL-Separator verhindert Kollisionen zwischen ("fm","ab","c")
    und ("fm","a","bc")."""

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
EXCLUDED_DIRTY_PREFIXES = (
    ".runtime/",
    "notes/_meta/",
    "notes/_archive/",
    "notes/.ruff_cache/",
)


def _is_excluded_from_dirty(path_str: str) -> bool:
    """Pfade, die kein Fremd-Edit sind, weil legitime Akteure sie schreiben."""
    return path_str.startswith(EXCLUDED_DIRTY_PREFIXES)


def get_dirty_tree() -> list[Path]:
    """Files mit M/A/D/R/C/U oder ??. U = Merge-Konflikt (Opus: auch aufnehmen).

    Excluded: EXCLUDED_DIRTY_PREFIXES — mit notes/-Präfix, weil VAULT das
    Repo-Root ist und notes/ nur ein Unterverzeichnis (KANONISCH N1).

    Uses git status --porcelain=v1 -z + core.quotepath=false.

    Filter-Reihenfolge ist kritisch: erst i_advance berechnen, dann filtern.
    R/C tragen den Quellpfad als eigenen NUL-Eintrag nach; ein früher
    `continue` würde ihn als Status-Eintrag lesen und den Parser aus dem
    Takt bringen.
    """
    ...


# === vault_auto_apply.py ===

@with_vault_lock
def main() -> int:
    """Klassen-A-Fixes + Foreign-Edit-Isolation."""

    # 1. Foreign-Edits
    dirty = get_dirty_tree()
    if dirty:
        foreign_commit(dirty)  # bei subprocess-failure → return 2 mit Telegram

    # 2-4. Audit + Fixes (Backfill via resolve_stand_backfill, E4)
    fixes = build_class_a_fixes(audit())
    just_fixed = apply_fixes(fixes)               # ← KANONISCH: Zuweisung

    # 5. KORRIGIERT — add vor check
    #    KEIN Content-Hash-Update (E1): der Cache gehört doctor_collect.
    fixed_rels = [rel(p) for p in just_fixed]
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
    """Wendet Fixes auf den Working-Tree an. Für fehlendes `stand`:
    resolve_stand_backfill(), Quelle mit ins vault_apply.log (§6.1, E4).
    Returnt die tatsächlich geänderten Pfade — der Aufrufer braucht sie
    für git add."""


# === vault_doctor_collect.py ===

@with_vault_lock
def main() -> int:
    """Deterministischer Fakten-Sammler (kein LLM). Owner des Hash-Caches."""

    # E1: MUSS vor find_promotion_candidates() stehen — die liest first_seen
    # aus genau diesem Cache. Umgedreht liefert sie die Kandidaten der
    # Vorwoche. Als eigene Anweisung, nicht im Dict-Literal versteckt.
    refresh_content_hashes()

    facts = {
        "doctor_run_at": now_iso(),
        "doctor_version": "5.0",
        "growth": stats_diff(),
        "dirty_tree": [rel(p) for p in get_dirty_tree()],
        "class_a_audit": audit(),
        "policy_drift": check_policy_drift(),
        "promotion_candidates": find_promotion_candidates(),   # nach refresh
        "aggregation_candidates": find_aggregation_candidates(),
        "auto_remove_candidates": find_auto_remove_candidates(),
        "new_files_since_last_digest": ...,
    }
    _atomic_write_json(RUNTIME / "vault_digest_facts.json", facts)
    save_stats_snapshot(current_stats())
    return 0


# === vault_doctor_classify.py ===

@with_vault_lock
def main() -> int:
    """LLM-Klassifizierung. doctor_run_at UNVERÄNDERT durchgereicht.

    Liefert pro Klasse-C-Item zusätzlich einen `proposal` (E2) — einen Wert
    aus ALLOWED_STATUS bzw. ALLOWED_TOPIC, nie freier Text. Wert ausserhalb
    der Liste → proposal: null, Item wird ohne Vorschlag gerendert.
    """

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

    # 1. Zähler im Memory inkrementieren (nicht persistiert).
    #    Darf naiv über alles laufen: build_numbered_items() hat bereits
    #    gekürzt, Overflow-Items sind gar nicht erst dabei (E3).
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


def build_numbered_items(data: dict) -> list[dict]:
    """Nummerierte Items für den Digest — BEREITS GEKÜRZT (E3).

    Liefert Top 10 Klasse A und Top 20 Klasse C (Konzept v4.1 §9). Items
    darüber hinaus bekommen keine Nummer und keine Item-ID und tauchen in
    der Rückgabe nicht auf; sie werden separat als Zähl-Angabe gerendert
    ("📚 7 weitere ...").

    Dass hier gekürzt wird und nicht beim Rendern, ist der Grund, warum die
    Zähler-Schleife im Digest naiv über alles laufen darf: "Overflow zählt
    nicht im Wochen-Zähler" ist damit strukturell erfüllt statt durch eine
    Bedingung, die beim nächsten Umbau vergessen wird.
    """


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

    # 2a. E2-Guard: Nummern gelten nur für den Digest, der sie vergeben hat.
    if rendered["digest_date"] != expected_digest_date(args):
        log(f"Rendering vom {rendered['digest_date']} — Abbruch")
        return 2

    # 3. Aktionen + State-Update (Opus-KANONISCH: alle mark_erledigt)
    if args.target == "klasse-c":
        for num, override in args.items:       # override: str | None
            item = rendered["items"][num]
            mark_erledigt(decisions, item["id"])
            apply_item_change(item, override)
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


ALLOWED_BY_FIELD = {"status": ALLOWED_STATUS, "topic": ALLOWED_TOPIC}


def apply_item_change(item: dict, override: str | None) -> None:
    """Setzt item["field"] in item["path"] auf den approvten Wert (E2).

    Wert = override, sonst item["proposal"].

    Validiert IMMER gegen ALLOWED_BY_FIELD — auch den Override, auch den
    LLM-Vorschlag. Zwischen Vorschlag (So 04:15) und Approval liegt bis zu
    eine Woche; in der Zeit kann sich die Liste geändert haben.

    ValueError bei ungültigem oder fehlendem Wert — kein Schreibzugriff.
    """
    value = override if override is not None else item.get("proposal")
    if value is None:
        raise ValueError(f"Item {item['id']}: kein Vorschlag, kein Override")
    if value not in ALLOWED_BY_FIELD[item["field"]]:
        raise ValueError(f"Item {item['id']}: '{value}' nicht erlaubt")
    set_frontmatter_field(VAULT / item["path"], item["field"], value)


def parse_approve_args(raw: str) -> list[tuple[str, str | None]]:
    """"2, 4=aktiv, 7" → [("2", None), ("4", "aktiv"), ("7", None)].

    "alle" → alle Items mit nicht-null proposal; Items ohne Vorschlag werden
    übersprungen und am Ende gemeldet, sie brauchen einen expliziten Override.
    """


# Schema von .runtime/last_digest_items.json (E2)
#
# {
#   "digest_date": "2026-07-26",
#   "doctor_run_at": "2026-07-26T04:00:00+02:00",
#   "items": {
#     "2": {
#       "id": "a1b2c3d4e5f6",
#       "problem_type": "invalid-status",
#       "path": "notes/Projekte/foo.md",
#       "field": "status",
#       "current": "plan v1.2 — Architektur-Korrektur",
#       "proposal": "plan",
#       "proposal_source": "llm-classify"
#     }
#   }
# }
#
# items ist ein Objekt mit der Digest-Nummer als Schluessel, keine Liste —
# damit ist die Aufloesung von `approve klasse-c 2` ein direkter Lookup und
# verschiebt sich nicht, wenn Items fehlen. Datei liegt in .runtime/ und ist
# gitignored; die dauerhafte Spur ist der Commit aus git_commit_changes().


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
        return 2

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
    also neueste zuerst. Diese Reihenfolge wird hier erwartet — neueste
    zuerst revertieren, weil spätere Reverts unabhängig sind.

    Test: assert commits == sorted(commits, key=commit_time, reverse=True)
    """
    ...


# === vault_add_touched_helper.py ===

def main() -> int:
    """Manuell: Setzt touched auf den Wert von stand für alle bestehenden Notes.

    Drei Korrekturen gegenüber v4-patched:
      1. `body` war nie gebunden → NameError beim ersten Treffer.
      2. fm["stand"] warf KeyError genau bei Notizen ohne Pflichtfelder,
         also bei der Zielgruppe dieses Skripts. Fehlt `stand`, kann
         `touched` nicht daraus abgeleitet werden — die Notiz wird
         übersprungen und gemeldet; Auto-Apply setzt beide Felder später
         gemeinsam nach Konzept §6.1.
      3. VAULT.glob("**/*.md") lief über notes/_meta/ und notes/_archive/
         und hätte die Decisions-Datei umgeschrieben. Jetzt gegen
         EXCLUDED_TOP_LEVEL gefiltert.
    """
    skipped: list[str] = []
    for path in VAULT.glob("**/*.md"):
        rel_path = rel(path)
        if rel_path.startswith(tuple(p + "/" for p in EXCLUDED_TOP_LEVEL)):
            continue

        fm, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        if "touched" in fm:
            continue
        if "stand" not in fm:
            skipped.append(rel_path)   # Auto-Apply backfillt beides später
            continue

        fm["touched"] = fm["stand"]
        write_file_safe(path, render_fm(fm) + body)

    if skipped:
        log(f"{len(skipped)} Notes ohne `stand` übersprungen", paths=skipped)
    return 0


# ============================================================
# Noch zu spezifizieren
# ============================================================
#
# Die Skript-Bodies oben benutzen Symbole, die weder hier noch im Plan
# deklariert sind. Sie müssen vor Phase 3 eine Signatur bekommen — die
# 300-min-Schätzung für Phase 2 deckt nur die 26 deklarierten Funktionen ab.
#
#   Git-Wrapper:      foreign_commit, git_add, git_commit, git_commit_changes,
#                     git_rm, git_diff_cached_quiet
#   Digest-Rendering: render_7_section_digest, render_alarm,
#                     save_digest_rendering, load_digest_rendering
#   Telegram:         telegram_send, send_alarm_telegram
#   Apply-Logik:      aggregate_month, set_frontmatter_field,
#                     expected_digest_date
#   Frontmatter-I/O:  parse_frontmatter, render_fm, write_file_safe
#   Stats/IO:         current_stats, load_json, log
#   LLM:              llm_call, LLMCallError, prompt_classify
#   Typen:            Fix
#
# Eine Signatur ist inzwischen deklariert und hier raus: apply_item_change
# (E2), dazu neu parse_approve_args. build_numbered_items steht unten.
#
# Ein Teil davon existiert vermutlich schon in Volkers bestehender
# vault_lib.py / telegram_table.py — das ist vor Schritt C zu prüfen,
# statt es neu zu schreiben.


# ============================================================
# Was v5 gegenüber v4-patched ändert
# ============================================================
#
# 1. vault_add_touched_helper.main(): drei Bugs behoben (siehe Docstring).
# 2. vault_auto_apply.main(): Schleifenvariable `rel` → `rel_path`, damit sie
#    den Modul-Helper rel() nicht überschattet.
# 3. get_dirty_tree(): EXCLUDED_DIRTY_PREFIXES + _is_excluded_from_dirty()
#    ausgeschrieben statt nur im Docstring beschrieben.
# 4. Abschnitt "Noch zu spezifizieren" ergänzt.
# 5. Entscheidungen E1–E4 eingearbeitet (Volker, 2026-07-26):
#      E1  refresh_content_hashes() als Owner-Funktion; der Hash-Block in
#          vault_auto_apply.main() ist ersatzlos raus
#      E2  apply_item_change() + parse_approve_args() deklariert,
#          digest_date-Guard in vault_apply_approved, Schema für
#          last_digest_items.json, proposal im classify-Output
#      E3  build_numbered_items() deklariert und kürzt selbst
#      E4  resolve_stand_backfill() + SNAPSHOT_COMMIT
#
# Unverändert: alle Opus-N1–N5-Fixes aus v4-patched.
#
# Policy-Grundlage ist ab hier docs/concept/v4.1.md, nicht mehr v4.
