#!/usr/bin/env python3
"""vault_lib — gemeinsame Helfer für die Vault-Automation.

Spezifikation: docs/concept/v4.1.md (Policy), docs/plan/v5.md (Phase 2),
docs/skeletons/skeletons-v5.md (kanonische Signaturen).

STAND: erste Scheibe. Enthalten ist das Fundament, auf dem alles andere
aufsetzt — Konstanten, Zeit-Primitive, Pfad-Konvention, Frontmatter-I/O,
Content-Hash, atomarer JSON-Write. Was noch fehlt (Lock, Dirty-Tree,
Decisions, Kandidaten-Finder, Backfill-Kette), steht in scripts/README.md.

MERGE-HINWEIS: Dieses Modul ist eigenständig geschrieben. Volkers bestehende
~/.hermes/scripts/vault_lib.py lag beim Schreiben nicht vor. Alles, was beim
Zusammenführen abzugleichen ist, trägt einen `# MERGE:`-Kommentar.

ABWEICHUNGEN von Plan v5 — begründet in scripts/README.md:
  1. VAULT ist über die Env-Variable VAULT_AUTO_ROOT überschreibbar.
  2. Frontmatter wird zeilenweise chirurgisch geändert, nicht neu serialisiert.

Tests:  python3 vault_lib.py test
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

# ===========================================================================
# Konstanten
# ===========================================================================

TZ = ZoneInfo("Europe/Berlin")

# ABWEICHUNG 1: Plan v5 verdrahtet Path.home()/".hermes"/"vault". Ohne
# Override ist nichts testbar, ohne die echte Vault zu benutzen.
VAULT = Path(os.environ.get("VAULT_AUTO_ROOT", Path.home() / ".hermes" / "vault"))
RUNTIME = VAULT / ".runtime"
NOTES = VAULT / "notes"

# Pfad-Konvention N1: rel-Strings für git-Kommandos, absolute Pfade für I/O.
DECISIONS_FILE = "notes/_meta/vault-automation-decisions.md"
LOCK_PATH = RUNTIME / "vault.lock"
CONTENT_HASHES_PATH = RUNTIME / "content_hashes.json"   # E1: .json, nicht .jsonl

EXCLUDED_TOP_LEVEL = ("notes/_meta", "notes/_archive", "notes/.ruff_cache")
EXCLUDED_DIRTY_PREFIXES = (
    ".runtime/",
    "notes/_meta/",
    "notes/_archive/",
    "notes/.ruff_cache/",
)

# MERGE: Volkers Lib hat diese Listen vermutlich schon. Konzept v4.1 §5/§6 ist
# die Policy, der Code hier der Wert. Doctor prüft die beiden wöchentlich
# gegeneinander (check_policy_drift, noch nicht implementiert).
ALLOWED_STATUS = (
    "aktiv", "archiviert", "entwurf", "hauptprofil",
    "konzept", "pausiert", "plan",
)
ALLOWED_TOPIC = (
    "daily", "domain", "geraet", "haushalt", "hobby",
    "profil", "projekt", "recherche", "system", "thema",
)

# E4: SHA des Phase-1-Snapshots. Wird beim Git-Init einmalig eingetragen;
# solange leer, fällt resolve_stand_backfill() auf die mtime-Stufe durch.
SNAPSHOT_COMMIT = ""

# Felder, die NICHT in den Content-Hash eingehen (Konzept v4.1 §6).
HASH_EXCLUDED_FIELDS = ("stand", "touched")
# Semantische Felder, die eingehen.
HASH_SEMANTIC_FIELDS = ("status", "topic", "tags")

_WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


def vault_root() -> Path:
    """Aktueller Vault-Root. Funktionen lesen VAULT direkt; diese Funktion
    existiert für Aufrufer, die den Wert protokollieren wollen."""
    return VAULT


# ===========================================================================
# Zeit (Opus B5)
# ===========================================================================

def now_dt() -> datetime:
    """tz-aware datetime.now() in Europe/Berlin."""
    return datetime.now(TZ)


def now_iso() -> str:
    """ISO-String für File-Output. NICHT für Arithmetik — dafür now_dt()."""
    return now_dt().isoformat()


def parse_iso(s: str) -> datetime:
    """Gegenstück zu now_iso(). Wirft ValueError bei kaputten Strings.

    Naive Strings (ohne Offset) werden als Europe/Berlin interpretiert. Ohne
    diesen Fallback wirft jede Subtraktion in hours_since() einen TypeError,
    sobald eine ältere .runtime/-Datei ohne Offset gelesen wird (Opus B5).
    """
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TZ)
    return dt


def hours_since(dt: datetime) -> float:
    """Stunden seit dt. tz-aware Subtraktion."""
    return (now_dt() - dt).total_seconds() / 3600.0


# ===========================================================================
# Pfad-Konvention (Opus N1)
# ===========================================================================

def rel(p: Path | str) -> str:
    """Pfad → relativ-zu-VAULT-String, z.B. 'notes/Themen/foo.md'.

    Pfade ausserhalb der Vault kommen unverändert zurück. Alles, was in JSON
    landet, muss durch diese Funktion — json.dump wirft auf Path-Objekten
    einen TypeError (Opus B1).
    """
    s = str(p)
    prefix = str(VAULT) + os.sep
    return s[len(prefix):] if s.startswith(prefix) else s


def is_excluded(rel_path: str) -> bool:
    """Pfade, die Audit und Auto-Apply nicht anfassen (EXCLUDED_TOP_LEVEL)."""
    return rel_path.startswith(tuple(p + "/" for p in EXCLUDED_TOP_LEVEL))


# ===========================================================================
# Atomare Writes (Opus-Punkt 8-v3)
# ===========================================================================

def _fsync_dir(directory: Path) -> None:
    """Verzeichnis-fsync nach os.replace. Ohne das kann ext4 nach einem Crash
    eine Nulldatei zurücklassen, obwohl der Inhalt geschrieben war."""
    fd = os.open(str(directory), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _atomic_write_text(target: Path, text: str) -> None:
    """Atomarer Voll-Rewrite: temp + fsync + os.replace + dir-fsync."""
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, target)
    _fsync_dir(target.parent)


def _atomic_write_json(target_path: Path, content: dict) -> None:
    """Atomarer JSON-Write. Crash-sicher auf ext4."""
    _atomic_write_text(
        target_path,
        json.dumps(content, indent=2, ensure_ascii=False) + "\n",
    )


def write_file_safe(path: Path, text: str) -> None:
    """Atomarer Write für Notizen. Gleiche fsync-Disziplin wie beim JSON —
    eine halb geschriebene Notiz wäre schlimmer als eine halb geschriebene
    Cache-Datei."""
    _atomic_write_text(path, text)


def load_json(path: Path, default=None):
    """JSON laden. Fehlende oder leere Datei → default (nicht Exception).

    Die .runtime/-Dateien fehlen beim Erstlauf systematisch; jeder Aufrufer
    müsste sonst denselben try/except bauen.
    """
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return default
    if not raw.strip():
        return default
    return json.loads(raw)


# ===========================================================================
# Frontmatter-I/O
# ===========================================================================
# ABWEICHUNG 2: chirurgische Zeilen-Änderung statt yaml.dump.
#
# Ein Round-Trip über yaml.safe_load + yaml.dump formatiert das komplette
# Frontmatter um: Quoting, Listen-Stil, Zeilenumbrüche. Der erste
# Auto-Apply-Lauf würde damit JEDE Notiz anfassen statt nur der kaputten —
# ein Diff über die ganze Vault, und Klasse A ist als "still und minimal"
# gedacht (Konzept v4.1 §3).

def split_frontmatter(text: str) -> tuple[str | None, str]:
    """(frontmatter_block_ohne_fences, body). Ohne Frontmatter → (None, text).

    Erkennt nur den kanonischen Fall: '---' in Zeile 1, schliessendes '---'
    auf eigener Zeile. Alles andere gilt als 'kein Frontmatter' und wird
    unverändert durchgereicht, statt zu raten.
    """
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    after = end + len("\n---")
    # Der Fence muss allein auf seiner Zeile stehen.
    if after < len(text) and text[after] not in ("\n", "\r"):
        return None, text
    fm = text[4:end]
    body = text[after:]
    if body.startswith("\n"):
        body = body[1:]
    return fm, body


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """(frontmatter_dict, body). Ohne oder mit kaputtem Frontmatter → ({}, body).

    Kaputtes YAML ist genau der Fall, den das Audit finden soll — deshalb
    hier kein Absturz, sondern ein leeres Dict.
    """
    fm_text, body = split_frontmatter(text)
    if fm_text is None:
        return {}, body
    try:
        data = yaml.safe_load(fm_text)
    except yaml.YAMLError:
        return {}, body
    return (data if isinstance(data, dict) else {}), body


def _yaml_scalar(value) -> str:
    """Serialisiert einen Skalar so knapp wie möglich, aber korrekt.

    Erst bare probieren und gegenprüfen, dass YAML denselben Wert zurückliest.
    Nur wenn das scheitert, wird gequotet. So bleibt 'stand: 2026-07-26 10:00
    MESZ' unquoted wie im Bestand, ohne dass Sonderfälle kaputtgehen.
    """
    if not isinstance(value, str):
        return yaml.safe_dump(value, default_flow_style=True).strip().rstrip("\n")
    candidate = value
    try:
        if yaml.safe_load(f"x: {candidate}") == {"x": value}:
            return candidate
    except yaml.YAMLError:
        pass
    return json.dumps(value, ensure_ascii=False)


def _set_field_in_block(fm_text: str, field: str, value) -> str:
    """Ersetzt oder ergänzt genau eine Frontmatter-Zeile. Rest bleibt exakt."""
    new_line = f"{field}: {_yaml_scalar(value)}"
    lines = fm_text.split("\n")
    key_re = re.compile(rf"^{re.escape(field)}\s*:")

    start = next((i for i, ln in enumerate(lines) if key_re.match(ln)), None)
    if start is None:
        trimmed = [ln for ln in lines if ln.strip() != ""] or []
        return "\n".join(trimmed + [new_line])

    # Mehrzeilige Werte (eingerückte Blöcke, Listen) mit ersetzen.
    end = start + 1
    while end < len(lines):
        ln = lines[end]
        if ln.startswith((" ", "\t")) or ln.lstrip().startswith("- "):
            end += 1
        else:
            break
    return "\n".join(lines[:start] + [new_line] + lines[end:])


def set_frontmatter_field(path: Path, field: str, value) -> None:
    """Setzt ein Frontmatter-Feld und schreibt die Notiz atomar zurück.

    Alle nicht betroffenen Zeilen bleiben byte-identisch. Hat die Datei gar
    kein Frontmatter, wird eines angelegt.
    """
    text = path.read_text(encoding="utf-8")
    fm_text, body = split_frontmatter(text)
    if fm_text is None:
        new_fm = f"{field}: {_yaml_scalar(value)}"
        write_file_safe(path, f"---\n{new_fm}\n---\n{text}")
        return
    write_file_safe(path, f"---\n{_set_field_in_block(fm_text, field, value)}\n---\n{body}")


# ===========================================================================
# Content-Hash (Konzept v4.1 §6)
# ===========================================================================

def _normalize_tags(value) -> list[str]:
    """tags als Liste ODER Komma-String → sortierte Liste. Beide Schreibweisen
    kommen im Bestand vor (siehe Konzept-Frontmatter selbst: 'tags: a,b,c')."""
    if value is None:
        return []
    if isinstance(value, str):
        items = [t.strip() for t in value.split(",")]
    elif isinstance(value, (list, tuple)):
        items = [str(t).strip() for t in value]
    else:
        items = [str(value).strip()]
    return sorted(t for t in items if t)


def extract_wikilinks(body: str) -> list[str]:
    """Wikilink-Targets, sortiert. '[[A/B|Alias]]' und '[[A/B#Abschnitt]]'
    zählen beide als Target 'A/B'."""
    targets = []
    for raw in _WIKILINK_RE.findall(body):
        target = raw.split("|", 1)[0].split("#", 1)[0].strip()
        if target:
            targets.append(target)
    return sorted(targets)


def compute_content_hash(path: Path) -> str:
    """SHA-256 über Body + semantische FM-Felder, ohne stand/touched.

    Eingang, in dieser Reihenfolge:
      - status, topic, tags (tags sortiert)
      - Wikilink-Targets, sortiert
      - Body mit normalisierten Newlines

    Zweck: der Hash ist immun gegen Auto-Apply-Commits, die nur `stand` oder
    `touched` anfassen. Genau darauf baut die Promotion-Regel auf (§6).
    """
    text = path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    body = body.replace("\r\n", "\n").replace("\r", "\n")

    h = hashlib.sha256()
    for field in HASH_SEMANTIC_FIELDS:
        value = _normalize_tags(fm.get(field)) if field == "tags" else fm.get(field)
        h.update(f"{field}\x00{value if value is not None else ''}\x00".encode())
    h.update(("\x00".join(extract_wikilinks(body)) + "\x00").encode())
    h.update(body.encode())
    return "sha256:" + h.hexdigest()


# ===========================================================================
# Tests  —  python3 vault_lib.py test
# ===========================================================================

@contextmanager
def _temp_vault():
    """Setzt VAULT/RUNTIME/NOTES auf ein Temp-Verzeichnis und danach zurück."""
    global VAULT, RUNTIME, NOTES
    saved = (VAULT, RUNTIME, NOTES)
    with tempfile.TemporaryDirectory() as td:
        VAULT = Path(td)
        RUNTIME = VAULT / ".runtime"
        NOTES = VAULT / "notes"
        NOTES.mkdir(parents=True)
        try:
            yield VAULT
        finally:
            VAULT, RUNTIME, NOTES = saved


def _note(root: Path, name: str, text: str) -> Path:
    p = root / "notes" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


_SAMPLE = """---
title: Beispiel
stand: 2026-07-26 10:00 MESZ
touched: 2026-07-26 10:00 MESZ
quelle: session
status: entwurf
topic: thema
tags: a,b
---

Body mit [[Themen/Foo]] und [[Projekte/Bar|Alias]].
"""


def _test_zeit_roundtrip():
    dt = now_dt()
    assert dt.tzinfo is not None, "now_dt muss tz-aware sein"
    assert parse_iso(now_iso()).tzinfo is not None
    assert abs(hours_since(dt)) < 1.0


def _test_parse_iso_naive_fallback():
    """Opus B5: naiver String darf hours_since() nicht sprengen."""
    dt = parse_iso("2026-07-26T04:00:00")
    assert dt.tzinfo is not None, "naiver String muss Europe/Berlin bekommen"
    hours_since(dt)  # würde ohne Fallback TypeError werfen


def _test_rel():
    with _temp_vault() as root:
        assert rel(root / "notes" / "Themen" / "x.md") == "notes/Themen/x.md"
        assert rel("/anderswo/y.md") == "/anderswo/y.md"
        assert is_excluded("notes/_meta/vault-automation-decisions.md")
        assert not is_excluded("notes/Themen/x.md")


def _test_split_und_parse_frontmatter():
    fm, body = parse_frontmatter(_SAMPLE)
    assert fm["status"] == "entwurf"
    assert fm["topic"] == "thema"
    assert body.startswith("\nBody mit") or body.startswith("Body mit")
    # Ohne Frontmatter: Body unverändert, Dict leer.
    assert parse_frontmatter("nur text\n") == ({}, "nur text\n")
    # Kaputtes YAML darf nicht werfen.
    assert parse_frontmatter("---\na: [unclosed\n---\nbody\n")[0] == {}


def _test_set_frontmatter_field_ist_chirurgisch():
    """ABWEICHUNG 2: nur die Zielzeile darf sich ändern."""
    with _temp_vault() as root:
        p = _note(root, "x.md", _SAMPLE)
        before = p.read_text(encoding="utf-8").split("\n")
        set_frontmatter_field(p, "status", "aktiv")
        after = p.read_text(encoding="utf-8").split("\n")

        assert len(before) == len(after), "Zeilenzahl darf sich nicht ändern"
        diff = [(b, a) for b, a in zip(before, after) if b != a]
        assert diff == [("status: entwurf", "status: aktiv")], f"unerwartet: {diff}"


def _test_set_frontmatter_field_ergaenzt_und_legt_an():
    with _temp_vault() as root:
        p = _note(root, "x.md", _SAMPLE)
        set_frontmatter_field(p, "attachment", "vault-attic/images/a.png")
        fm, _ = parse_frontmatter(p.read_text(encoding="utf-8"))
        assert fm["attachment"] == "vault-attic/images/a.png"
        assert fm["status"] == "entwurf", "bestehende Felder bleiben"

        q = _note(root, "y.md", "nur body\n")
        set_frontmatter_field(q, "status", "entwurf")
        fm2, body2 = parse_frontmatter(q.read_text(encoding="utf-8"))
        assert fm2 == {"status": "entwurf"} and body2 == "nur body\n"


def _test_set_frontmatter_field_mehrzeiliger_wert():
    with _temp_vault() as root:
        p = _note(root, "x.md", "---\ntags:\n  - a\n  - b\nstatus: entwurf\n---\nbody\n")
        set_frontmatter_field(p, "tags", "c")
        text = p.read_text(encoding="utf-8")
        fm, _ = parse_frontmatter(text)
        assert fm["tags"] == "c", "alte Listenzeilen müssen weg sein"
        assert fm["status"] == "entwurf"
        assert "- a" not in text


def _test_content_hash_ignoriert_stand_und_touched():
    with _temp_vault() as root:
        a = _note(root, "a.md", _SAMPLE)
        b = _note(root, "b.md", _SAMPLE.replace("10:00 MESZ", "23:59 MESZ"))
        assert compute_content_hash(a) == compute_content_hash(b)


def _test_content_hash_reagiert_auf_semantik():
    with _temp_vault() as root:
        a = _note(root, "a.md", _SAMPLE)
        for changed in ("status: aktiv", "topic: projekt", "tags: a,c"):
            field = changed.split(":")[0]
            other = _note(root, "o.md", re.sub(rf"^{field}: .*$", changed,
                                               _SAMPLE, flags=re.M))
            assert compute_content_hash(a) != compute_content_hash(other), changed


def _test_content_hash_tags_reihenfolge_egal():
    with _temp_vault() as root:
        a = _note(root, "a.md", _SAMPLE)
        b = _note(root, "b.md", _SAMPLE.replace("tags: a,b", "tags: b, a"))
        assert compute_content_hash(a) == compute_content_hash(b)


def _test_extract_wikilinks():
    links = extract_wikilinks("x [[B/z]] y [[A/q|Alias]] z [[A/q#Teil]]")
    assert links == ["A/q", "A/q", "B/z"], links


def _test_atomic_write_json():
    with _temp_vault() as root:
        target = root / ".runtime" / "x.json"
        _atomic_write_json(target, {"a": 1, "ü": "ö"})
        assert load_json(target) == {"a": 1, "ü": "ö"}
        assert not list(target.parent.glob("*.tmp")), "temp-Datei blieb liegen"
        _atomic_write_json(target, {"a": 2})
        assert load_json(target) == {"a": 2}, "Voll-Rewrite, kein Merge"


def _test_load_json_fehlende_datei():
    with _temp_vault() as root:
        assert load_json(root / ".runtime" / "fehlt.json") is None
        assert load_json(root / ".runtime" / "fehlt.json", default={}) == {}


def _run_tests() -> int:
    tests = sorted(
        (name, fn) for name, fn in globals().items()
        if name.startswith("_test_") and callable(fn)
    )
    failed = 0
    for name, fn in tests:
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 — Testlauf soll weiterlaufen
            failed += 1
            print(f"  FAIL  {name}: {type(exc).__name__}: {exc}")
        else:
            print(f"  ok    {name}")
    print(f"\n{len(tests) - failed}/{len(tests)} Tests grün")
    return 1 if failed else 0


def main() -> int:
    print(
        "vault_lib — erste Scheibe (Fundament). "
        "Kein Skript-Entry-Point, nur Bibliothek.\n"
        f"VAULT = {VAULT}\n"
        "Tests: python3 vault_lib.py test"
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("test", "--test"):
        sys.exit(_run_tests())
    sys.exit(main())
