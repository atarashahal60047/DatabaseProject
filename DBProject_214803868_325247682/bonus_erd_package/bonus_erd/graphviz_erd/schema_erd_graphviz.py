import argparse
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple


@dataclass
class FKRef:
    columns: List[str]
    ref_table: str
    ref_columns: List[str] = field(default_factory=list)
    not_null: bool = False


@dataclass
class TableDef:
    name: str
    columns: List[str] = field(default_factory=list)
    not_null_cols: Set[str] = field(default_factory=set)
    unique_cols: Set[str] = field(default_factory=set)
    pk_cols: List[str] = field(default_factory=list)
    fks: List[FKRef] = field(default_factory=list)
    kind: str = "regular"
    source: str = "base"


def _clean_ident(raw: str) -> str:
    return raw.strip().strip('"`[]').split(".")[-1]


def _norm_ident(raw: str) -> str:
    return _clean_ident(raw).upper()


def _split_top_level(body: str) -> List[str]:
    parts, buf, depth = [], [], 0
    in_quote: Optional[str] = None
    for ch in body:
        if ch in ("'", '"', "`") and (in_quote is None or in_quote == ch):
            in_quote = None if in_quote == ch else ch
        if in_quote is None:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
                continue
        buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return [p for p in parts if p]


def parse_sql(sql_text: str, source_tag: str = "base") -> Dict[str, TableDef]:
    cleaned = re.sub(r"--[^\n]*", "", sql_text)
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.S)
    tables: Dict[str, TableDef] = {}
    create_pattern = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([`\x22\[]?[\w\.]+[`\x22\]]?)\s*\((.*?)\)\s*(?:ENGINE[^;]*|WITH[^;]*|TABLESPACE[^;]*)?;",
        re.I | re.S,
    )
    for match in create_pattern.finditer(cleaned):
        raw_name = _clean_ident(match.group(1))
        tkey = raw_name.upper()
        t = TableDef(name=raw_name, source=source_tag)
        inline_fks: List[Tuple[str, str, List[str]]] = []
        for item in _split_top_level(match.group(2)):
            upper = item.upper().lstrip()
            if upper.startswith(("CONSTRAINT ", "PRIMARY KEY", "UNIQUE", "FOREIGN KEY", "CHECK", "INDEX", "KEY ")):
                pk_m = re.search(r"PRIMARY\s+KEY\s*\(([^)]+)\)", item, re.I)
                if pk_m:
                    t.pk_cols = [_norm_ident(c) for c in pk_m.group(1).split(",")]
                uq_m = re.search(r"UNIQUE\s*(?:INDEX|KEY)?\s*(?:\w+\s*)?\(([^)]+)\)", item, re.I)
                if uq_m:
                    for c in uq_m.group(1).split(","):
                        t.unique_cols.add(_norm_ident(c))
                fk_m = re.search(
                    r"FOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+([`\x22\[]?[\w\.]+[`\x22\]]?)(?:\s*\(([^)]+)\))?",
                    item,
                    re.I,
                )
                if fk_m:
                    cols = [_norm_ident(c) for c in fk_m.group(1).split(",")]
                    ref_t = _norm_ident(fk_m.group(2))
                    ref_cols = [_norm_ident(c) for c in fk_m.group(3).split(",")] if fk_m.group(3) else []
                    t.fks.append(FKRef(columns=cols, ref_table=ref_t, ref_columns=ref_cols))
            else:
                col_m = re.match(r"^([`\x22\[]?[\w]+[`\x22\]]?)\s+(.*)$", item, re.S)
                if not col_m:
                    continue
                cname = _norm_ident(col_m.group(1))
                rest = col_m.group(2)
                t.columns.append(cname)
                if re.search(r"\bNOT\s+NULL\b", rest, re.I) or re.search(r"\b(SERIAL|BIGSERIAL|SMALLSERIAL)\b", rest, re.I):
                    t.not_null_cols.add(cname)
                if re.search(r"\bPRIMARY\s+KEY\b", rest, re.I) and not t.pk_cols:
                    t.pk_cols = [cname]
                if re.search(r"\bUNIQUE\b", rest, re.I):
                    t.unique_cols.add(cname)
                ref_m = re.search(r"REFERENCES\s+([`\x22\[]?[\w\.]+[`\x22\]]?)(?:\s*\(([^)]+)\))?", rest, re.I)
                if ref_m:
                    inline_fks.append(
                        (
                            cname,
                            _norm_ident(ref_m.group(1)),
                            [_norm_ident(c) for c in ref_m.group(2).split(",")] if ref_m.group(2) else [],
                        )
                    )
        for cname, ref_t, ref_cols in inline_fks:
            t.fks.append(FKRef(columns=[cname], ref_table=ref_t, ref_columns=ref_cols))
        tables[tkey] = t

    for t in tables.values():
        seen, unique_fks = set(), []
        for fk in t.fks:
            key = (tuple(fk.columns), fk.ref_table, tuple(fk.ref_columns))
            if key not in seen:
                seen.add(key)
                fk.not_null = all(c in t.not_null_cols for c in fk.columns)
                unique_fks.append(fk)
        t.fks = unique_fks
        fk_cols = {c for fk in t.fks for c in fk.columns}
        pk_set = set(t.pk_cols)
        fk_parents = {fk.ref_table for fk in t.fks}
        non_fk_cols = [c for c in t.columns if c not in fk_cols]
        if len(fk_parents) >= 2 and pk_set and pk_set.issubset(fk_cols):
            t.kind = "mn_link" if len(non_fk_cols) <= 1 else "associative"
        elif len(t.fks) == 1 and pk_set and pk_set == fk_cols:
            t.kind = "isa"
        elif fk_cols and pk_set.issuperset(fk_cols) and (pk_set - fk_cols):
            t.kind = "weak"
        else:
            t.kind = "regular"
    return tables


def apply_alter_fks(sql_text: str, tables: Dict[str, TableDef]) -> Set[str]:
    cleaned = re.sub(r"--[^\n]*", "", sql_text)
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.S)
    referenced_tables: Set[str] = set()
    alter_fk_re = re.compile(
        r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?([`\x22\[]?[\w\.]+[`\x22\]]?)\s+[^;]*?FOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+([`\x22\[]?[\w\.]+[`\x22\]]?)(?:\s*\(([^)]+)\))?[^;]*;",
        re.I | re.S,
    )
    for m in alter_fk_re.finditer(cleaned):
        tkey = _norm_ident(m.group(1))
        if tkey not in tables:
            continue
        cols = [_norm_ident(c) for c in m.group(2).split(",")]
        ref_t = _norm_ident(m.group(3))
        referenced_tables.add(ref_t)
        ref_cols = [_norm_ident(c) for c in m.group(4).split(",")] if m.group(4) else []
        t = tables[tkey]
        key = (tuple(cols), ref_t, tuple(ref_cols))
        existing = {(tuple(fk.columns), fk.ref_table, tuple(fk.ref_columns)) for fk in t.fks}
        if key not in existing:
            t.fks.append(
                FKRef(
                    columns=cols,
                    ref_table=ref_t,
                    ref_columns=ref_cols,
                    not_null=all(c in t.not_null_cols for c in cols),
                )
            )
    return referenced_tables


def merge_tables(base: Dict[str, TableDef], extra: Dict[str, TableDef]) -> Dict[str, TableDef]:
    merged = dict(base)
    for name, t in extra.items():
        if name not in merged:
            merged[name] = t
            continue
        cur = merged[name]
        for c in t.columns:
            if c not in cur.columns:
                cur.columns.append(c)
        cur.not_null_cols |= t.not_null_cols
        cur.unique_cols |= t.unique_cols
        if t.pk_cols and not cur.pk_cols:
            cur.pk_cols = list(t.pk_cols)
        seen = {(tuple(fk.columns), fk.ref_table, tuple(fk.ref_columns)) for fk in cur.fks}
        for fk in t.fks:
            k = (tuple(fk.columns), fk.ref_table, tuple(fk.ref_columns))
            if k not in seen:
                cur.fks.append(fk)
                seen.add(k)
        if t.kind != "regular":
            cur.kind = t.kind
        if cur.source != t.source:
            cur.source = "shared"
    return merged


def mark_shared_entities(
    tables: Dict[str, TableDef],
    integ_tables: Dict[str, TableDef],
    alter_refs: Set[str],
    shared_overrides: Iterable[str],
    mark_fk_refs: bool = True,
) -> None:
    candidates: Set[str] = {_norm_ident(x) for x in shared_overrides if x.strip()}
    if mark_fk_refs:
        fk_refs = {fk.ref_table.upper() for t in integ_tables.values() for fk in t.fks}
        candidates |= fk_refs | alter_refs
    for key in candidates:
        if key in tables:
            tables[key].source = "shared"


def parse_rel_overrides(raw: str) -> Dict[Tuple[str, str], str]:
    out: Dict[Tuple[str, str], str] = {}
    for item in raw.split(","):
        item = item.strip()
        if not item or "=" not in item or ">" not in item:
            continue
        pair, rel = item.split("=", 1)
        src, dst = [x.strip().upper() for x in pair.split(">", 1)]
        out[(src, dst)] = rel.strip().upper()
    return out


def parse_extra_edges(raw: str) -> List[Tuple[str, str, str, str]]:
    out: List[Tuple[str, str, str, str]] = []
    for item in raw.split(","):
        item = item.strip()
        if not item or ">" not in item:
            continue
        lhs, rhs = item.split(">", 1)
        parts = [x.strip() for x in rhs.split(":")]
        dst = parts[0].upper()
        rel = ":".join(parts[1:3]).upper() if len(parts) >= 3 else "1:N"
        col = parts[3].upper() if len(parts) >= 4 else ""
        out.append((lhs.strip().upper(), dst, rel, col))
    return out


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def build_dot(
    tables: Dict[str, TableDef],
    title: str,
    max_attrs: int = 5,
    show_attrs: bool = True,
    mn_tables: Optional[Set[str]] = None,
    rel_overrides: Optional[Dict[Tuple[str, str], str]] = None,
    extra_edges: Optional[List[Tuple[str, str, str, str]]] = None,
) -> str:
    mn_set = mn_tables or set()
    overrides = rel_overrides or {}
    extras = extra_edges or []

    source_style = {
        "base": ("#dbeafe", "#1d4ed8"),
        "integration": ("#d1fae5", "#047857"),
        "shared": ("#fed7aa", "#c2410c"),
    }
    edge_style = {
        "1:N": ("#0f766e", "solid", "2.0"),
        "1:1": ("#0369a1", "dashed", "2.0"),
        "ID": ("#b45309", "bold", "2.4"),
        "M:N": ("#a16207", "dotted", "2.4"),
        "ISA": ("#6b21a8", "solid", "2.2"),
    }

    lines: List[str] = [
        "digraph ERD {",
        '  graph [rankdir=TB, splines=ortho, nodesep=0.9, ranksep=1.25, pad="0.35", fontname="Arial"];',
        '  node [fontname="Arial", fontsize=10];',
        '  edge [fontname="Arial", fontsize=9];',
        f'  labelloc="t"; label="{_esc(title)}"; fontsize=18;',
    ]

    for key in sorted(tables):
        t = tables[key]
        if key in mn_set or t.kind == "mn_link":
            lines.append(
                f'  "{key}" [shape=diamond, style="filled", fillcolor="#fef3c7", color="#a16207", penwidth=2, label="{_esc(t.name)}"];'
            )
            continue

        fill, border = source_style.get(t.source, source_style["base"])
        peripheries = "2" if (t.source == "shared" or t.kind == "weak") else "1"
        fk_cols = {c for fk in t.fks for c in fk.columns}
        pk_set = set(t.pk_cols)

        if show_attrs:
            rows = [f'<TR><TD BGCOLOR="{border}"><FONT COLOR="#ffffff"><B>{_esc(t.name.upper())}</B></FONT></TD></TR>']
            for col in t.columns[:max_attrs]:
                prefix = "PK " if col in pk_set else ("FK " if col in fk_cols else "")
                rows.append(f'<TR><TD ALIGN="LEFT">{_esc(prefix + col)}</TD></TR>')
            extra = len(t.columns) - max_attrs
            if extra > 0:
                rows.append(f'<TR><TD ALIGN="LEFT"><I>+{extra} more</I></TD></TR>')
            label = f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">{"".join(rows)}</TABLE>>'
            lines.append(
                f'  "{key}" [shape=plain, peripheries={peripheries}, fillcolor="{fill}", color="{border}", style="filled", label={label}];'
            )
        else:
            lines.append(
                f'  "{key}" [shape=box, style="filled,rounded", peripheries={peripheries}, fillcolor="{fill}", color="{border}", penwidth=2, label="{_esc(t.name.upper())}"];'
            )

    for key in sorted(tables):
        t = tables[key]
        for fk in t.fks:
            ref = fk.ref_table
            if ref not in tables:
                continue
            override = overrides.get((key, ref))
            if override in edge_style:
                rel_type = override
                tail_lbl, head_lbl = ("1", "1") if rel_type == "1:1" else ("N", "1")
            elif t.kind == "isa":
                rel_type, tail_lbl, head_lbl = "ISA", "sub", "ISA"
            elif t.kind in ("weak", "associative"):
                rel_type, tail_lbl, head_lbl = "ID", "N", "1"
            elif t.unique_cols and set(fk.columns).issubset(t.unique_cols):
                rel_type, tail_lbl, head_lbl = "1:1", "1", "1"
            elif t.kind == "mn_link" or key in mn_set:
                rel_type, tail_lbl, head_lbl = "M:N", "M", "N"
            else:
                rel_type, tail_lbl, head_lbl = "1:N", "N", "1"

            color, style, penwidth = edge_style[rel_type]
            edge_lbl = f"{rel_type} ({fk.columns[0]})" if fk.columns else rel_type
            lines.append(
                f'  "{key}" -> "{ref}" [color="{color}", style="{style}", penwidth={penwidth}, '
                f'taillabel="{_esc(tail_lbl)}", headlabel="{_esc(head_lbl)}", xlabel="{_esc(edge_lbl)}"];'
            )

    for src, dst, rel_type, col in extras:
        if src not in tables or dst not in tables:
            continue
        color, style, penwidth = edge_style.get(rel_type, edge_style["1:N"])
        lbl = f"{rel_type} ({col} - post-integ)" if col else f"{rel_type} (post-integ)"
        lines.append(
            f'  "{src}" -> "{dst}" [color="{color}", style="dashed", penwidth={penwidth}, '
            f'constraint=false, taillabel="N", headlabel="1"];'
        )

    lines.append("}")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("sql_file", type=Path)
    p.add_argument("--integration", type=Path, default=None)
    p.add_argument("--shared", type=str, default="")
    p.add_argument("--no-fk-shared", action="store_true")
    p.add_argument("--mn-tables", type=str, default="")
    p.add_argument("--rel-overrides", type=str, default="")
    p.add_argument("--extra-edges", type=str, default="")
    p.add_argument("--max-attrs", type=int, default=5)
    p.add_argument("--no-attrs", action="store_true")
    p.add_argument("--out-dir", type=Path, default=Path("."))
    p.add_argument("--name", type=str, default="erd_graphviz")
    p.add_argument("--formats", type=str, default="svg,png")
    a = p.parse_args()

    base_sql = a.sql_file.read_text(encoding="utf-8", errors="replace")
    tables = parse_sql(base_sql, source_tag="base")
    apply_alter_fks(base_sql, tables)

    integ_tables: Dict[str, TableDef] = {}
    alter_refs: Set[str] = set()
    if a.integration is not None:
        integ_sql = a.integration.read_text(encoding="utf-8", errors="replace")
        integ_tables = parse_sql(integ_sql, source_tag="integration")
        tables = merge_tables(tables, integ_tables)
        alter_refs = apply_alter_fks(integ_sql, tables)
        shared_overrides = [s.strip() for s in a.shared.split(",") if s.strip()]
        mark_shared_entities(tables, integ_tables, alter_refs, shared_overrides, mark_fk_refs=not a.no_fk_shared)

    mn_set = {s.strip().upper() for s in a.mn_tables.split(",") if s.strip()}
    overrides = parse_rel_overrides(a.rel_overrides)
    extras = parse_extra_edges(a.extra_edges)

    dot_dir = a.out_dir / "dot"
    out_dir = a.out_dir / "outputs"
    dot_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    dot_path = dot_dir / f"{a.name}.dot"
    dot_path.write_text(
        build_dot(
            tables,
            title=a.name,
            max_attrs=a.max_attrs,
            show_attrs=not a.no_attrs,
            mn_tables=mn_set,
            rel_overrides=overrides,
            extra_edges=extras,
        ),
        encoding="utf-8",
    )
    print("Saved DOT:", dot_path)

    for fmt in [x.strip().lower() for x in a.formats.split(",") if x.strip()]:
        target = out_dir / f"{a.name}.{fmt}"
        subprocess.run(["dot", f"-T{fmt}", str(dot_path), "-o", str(target)], check=True)
        print("Saved:", target)


if __name__ == "__main__":
    main()

