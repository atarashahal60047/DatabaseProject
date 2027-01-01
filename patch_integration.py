from pathlib import Path

target = Path(r"DBProject_214803868_325247682/bonus_erd_package/bonus_erd/schema_erd.py")
src = target.read_text(encoding="utf-8")

alter_helper = r'''
def apply_alter_fks(sql_text: str, tables: Dict[str, TableDef]) -> None:
    cleaned = re.sub(r"--[^\n]*", "", sql_text)
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.S)
    alter_fk_re = re.compile(
        r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?([`"\[]?[\w\.]+[`"\]]?)\s+[^;]*?FOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+([`"\[]?[\w\.]+[`"\]]?)(?:\s*\(([^)]+)\))?[^;]*;",
        re.I | re.S,
    )
    for m in alter_fk_re.finditer(cleaned):
        tname = _clean_ident(m.group(1))
        if tname not in tables:
            continue
        cols = [_clean_ident(c) for c in m.group(2).split(",")]
        ref_t = _clean_ident(m.group(3))
        ref_cols = [_clean_ident(c) for c in m.group(4).split(",")] if m.group(4) else []
        t = tables[tname]
        key = (tuple(cols), ref_t, tuple(ref_cols))
        existing = {(tuple(fk.columns), fk.ref_table, tuple(fk.ref_columns)) for fk in t.fks}
        if key not in existing:
            t.fks.append(FKRef(columns=cols, ref_table=ref_t, ref_columns=ref_cols, not_null=all(c in t.not_null_cols for c in cols)))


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
    return merged
'''

anchor = "def _load_font("
if "def apply_alter_fks(" not in src:
    if anchor not in src:
        raise RuntimeError("Anchor def _load_font( not found")
    src = src.replace(anchor, alter_helper + "\n\n" + anchor, 1)

old_main = '    p.add_argument("--no-attrs", action="store_true")\n    a = p.parse_args()\n    tables = parse_sql(a.sql_file.read_text(encoding="utf-8", errors="replace"))'
new_main = (
    '    p.add_argument("--no-attrs", action="store_true")\n'
    '    p.add_argument("--integration", type=Path, default=None)\n'
    '    a = p.parse_args()\n'
    '    base_sql = a.sql_file.read_text(encoding="utf-8", errors="replace")\n'
    '    tables = parse_sql(base_sql, source_tag="base")\n'
    '    apply_alter_fks(base_sql, tables)\n'
    '    if a.integration is not None:\n'
    '        integ_sql = a.integration.read_text(encoding="utf-8", errors="replace")\n'
    '        integ_tables = parse_sql(integ_sql, source_tag="integration")\n'
    '        tables = merge_tables(tables, integ_tables)\n'
    '        apply_alter_fks(integ_sql, tables)'
)

if old_main in src:
    src = src.replace(old_main, new_main, 1)

target.write_text(src, encoding="utf-8")
print("Patched OK")
