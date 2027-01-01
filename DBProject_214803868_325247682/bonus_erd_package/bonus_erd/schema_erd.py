import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple
from PIL import Image, ImageDraw, ImageFont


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


def _load_font(size: int, bold: bool = False):
    candidates = (
        [
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    )
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font) -> Tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


COLORS = {
    "bg": (248, 250, 252),
    "ink": (15, 23, 42),
    # High-contrast fills per system/bridge (3 groups)
    "base_fill": (147, 197, 253),
    "base_border": (30, 64, 175),
    "integ_fill": (110, 231, 183),
    "integ_border": (6, 95, 70),
    "shared_fill": (253, 186, 116),
    "shared_border": (154, 52, 18),
    # Attributes
    "attr_fill": (255, 255, 255),
    "attr_border": (71, 85, 105),
    "pk_attr_fill": (253, 224, 71),
    "fk_attr_fill": (186, 230, 253),
    # Unified relationship colors across ALL schemas
    "rel_1n_fill": (153, 246, 228),
    "rel_1n_border": (15, 118, 110),
    "rel_11_fill": (186, 230, 253),
    "rel_11_border": (3, 105, 161),
    "rel_weak_fill": (254, 215, 170),
    "rel_weak_border": (180, 83, 9),
    "rel_isa_fill": (233, 213, 255),
    "rel_isa_border": (107, 33, 168),
    "rel_mn_fill": (254, 240, 138),
    "rel_mn_border": (161, 98, 7),
}


def _rel_name(fk: FKRef, kind: str) -> str:
    if kind == "isa":
        return "IS_A"
    if fk.columns:
        col = fk.columns[0]
        upper = col.upper()
        if upper.endswith("ID"):
            return f"BY_{col[:-2]}"
        if upper.endswith("CODE"):
            return f"BY_{col[:-4]}"
        return col
    return f"HAS_{fk.ref_table}"


def _boxes_overlap(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int], pad: int = 28) -> bool:
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])


def _segment_intersects_box(
    p1: Tuple[int, int], p2: Tuple[int, int], box: Tuple[int, int, int, int], pad: int = 16
) -> bool:
    x1, y1 = p1
    x2, y2 = p2
    bx1, by1, bx2, by2 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    if x1 == x2:
        sx = x1
        if not (bx1 <= sx <= bx2):
            return False
        ymin, ymax = min(y1, y2), max(y1, y2)
        return not (ymax < by1 or ymin > by2)
    if y1 == y2:
        sy = y1
        if not (by1 <= sy <= by2):
            return False
        xmin, xmax = min(x1, x2), max(x1, x2)
        return not (xmax < bx1 or xmin > bx2)
    return False


def _draw_arrowhead(
    draw: ImageDraw.ImageDraw,
    pts: List[Tuple[int, int]],
    color: Tuple[int, int, int],
    size: int = 12,
) -> None:
    if len(pts) < 2:
        return
    x2, y2 = pts[-1]
    x1, y1 = pts[-2]
    if x1 == x2 and y1 == y2:
        return
    if abs(x2 - x1) >= abs(y2 - y1):
        dx = size if x2 > x1 else -size
        poly = [(x2, y2), (x2 - dx, y2 - size // 2), (x2 - dx, y2 + size // 2)]
    else:
        dy = size if y2 > y1 else -size
        poly = [(x2, y2), (x2 - size // 2, y2 - dy), (x2 + size // 2, y2 - dy)]
    draw.polygon(poly, fill=color)


def _compute_layout(entity_tables: Dict[str, TableDef]) -> Tuple[Dict[str, Tuple[int, int]], int, int]:
    centers: Dict[str, Tuple[int, int]] = {}
    if not entity_tables:
        return centers, 1200, 800

    isa_by_parent: Dict[str, List[str]] = {}
    isa_children: Set[str] = set()
    for name, t in entity_tables.items():
        if t.kind == "isa" and t.fks:
            parent = t.fks[0].ref_table
            if parent in entity_tables:
                isa_by_parent.setdefault(parent, []).append(name)
                isa_children.add(name)

    primary = [n for n in entity_tables if n not in isa_children]
    indegree: Dict[str, int] = {n: 0 for n in primary}
    children_map: Dict[str, List[str]] = {n: [] for n in primary}
    for n in primary:
        for fk in entity_tables[n].fks:
            if fk.ref_table in indegree and fk.ref_table != n:
                indegree[n] += 1
                children_map[fk.ref_table].append(n)

    layer_of: Dict[str, int] = {}
    queue = sorted([n for n, d in indegree.items() if d == 0])
    for n in queue:
        layer_of[n] = 0
    idx = 0
    while idx < len(queue):
        u = queue[idx]
        idx += 1
        for v in sorted(children_map[u]):
            cand = layer_of[u] + 1
            if cand > layer_of.get(v, -1):
                layer_of[v] = cand
            indegree[v] -= 1
            if indegree[v] == 0 and v not in layer_of:
                queue.append(v)

    for n in sorted(primary):
        if n not in layer_of:
            layer_of[n] = 0

    layers: Dict[int, List[str]] = {}
    for n, l in layer_of.items():
        layers.setdefault(l, []).append(n)
    for l in layers:
        layers[l].sort()

    col_w = 780
    row_h = 720
    margin_x, margin_y = 320, 260

    for l in sorted(layers):
        nodes = layers[l]
        y = margin_y + 180 + l * row_h
        for i, name in enumerate(nodes):
            centers[name] = (margin_x + i * col_w + col_w // 2, y)

    for parent, subs in isa_by_parent.items():
        if parent not in centers:
            continue
        px, py = centers[parent]
        subs = sorted(subs)
        span = 460
        for i, child in enumerate(subs):
            offset = (i - (len(subs) - 1) / 2.0) * span
            centers[child] = (int(px + offset), py + 500)

    max_x = max((p[0] for p in centers.values()), default=1600) + 560
    max_y = max((p[1] for p in centers.values()), default=1400) + 480
    return centers, max_x, max_y


def _border_anchor(cx: int, cy: int, side: str, offset: int) -> Tuple[int, int]:
    hw, hh = 112, 36
    if side == "top":
        return (cx + offset, cy - hh)
    if side == "bottom":
        return (cx + offset, cy + hh)
    if side == "left":
        return (cx - hw, cy + offset)
    return (cx + hw, cy + offset)


def _choose_sides(u_pos: Tuple[int, int], v_pos: Tuple[int, int], kind: str) -> Tuple[str, str]:
    if kind == "isa":
        return ("top", "bottom")
    ux, uy = u_pos
    vx, vy = v_pos
    if abs(uy - vy) < 180:
        return ("right", "left") if ux < vx else ("left", "right")
    return ("bottom", "top") if uy < vy else ("top", "bottom")


def _auto_crop_image(img: Image.Image, bg: Tuple[int, int, int], pad: int = 80) -> Image.Image:
    w, h = img.size
    bg_layer = Image.new("RGB", (w, h), bg)
    diff = Image.new("RGB", (w, h))
    px_a = img.load()
    px_b = bg_layer.load()
    px_d = diff.load()
    min_x, min_y, max_x, max_y = w, h, 0, 0
    found = False
    for y in range(h):
        for x in range(w):
            if px_a[x, y] != px_b[x, y]:
                found = True
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y
    if not found:
        return img
    left = max(0, min_x - pad)
    top = max(0, min_y - pad)
    right = min(w, max_x + pad)
    bottom = min(h, max_y + pad)
    return img.crop((left, top, right, bottom))


def render_erd_image(
    tables: Dict[str, TableDef],
    out_path: Path,
    fmt: str = "png",
    max_attrs: int = 4,
    show_attrs: bool = True,
    highlight_integration: bool = False,
    auto_crop: bool = True,
) -> None:
    mn_tables = {k: v for k, v in tables.items() if v.kind == "mn_link"}
    entity_tables = {k: v for k, v in tables.items() if v.kind != "mn_link"}

    centers, width, height = _compute_layout(entity_tables)
    img = Image.new("RGB", (width, height), COLORS["bg"])
    draw = ImageDraw.Draw(img)

    font_title = _load_font(34, True)
    font_leg = _load_font(16, True)
    font_ent = _load_font(17, True)
    font_attr = _load_font(12, False)
    font_rel = _load_font(12, True)

    draw.text((100, 32), "ERD Diagram (Integrated Schema)", fill=COLORS["ink"], font=font_title)

    legend = [
        ("Base System", COLORS["base_fill"], COLORS["base_border"]),
        ("Integration System", COLORS["integ_fill"], COLORS["integ_border"]),
        ("Shared Bridge", COLORS["shared_fill"], COLORS["shared_border"]),
        ("1:N (Unified)", COLORS["rel_1n_fill"], COLORS["rel_1n_border"]),
        ("1:1 (Unified)", COLORS["rel_11_fill"], COLORS["rel_11_border"]),
        ("Weak / ID", COLORS["rel_weak_fill"], COLORS["rel_weak_border"]),
        ("M:N Link", COLORS["rel_mn_fill"], COLORS["rel_mn_border"]),
        ("ISA", COLORS["rel_isa_fill"], COLORS["rel_isa_border"]),
    ]
    lx = 100
    for lbl, fill, border in legend:
        draw.rectangle([lx, 88, lx + 28, 114], fill=fill, outline=border, width=3)
        draw.text((lx + 36, 92), lbl, fill=COLORS["ink"], font=font_leg)
        tw, _ = _text_size(draw, lbl, font_leg)
        lx += max(210, tw + 80)

    isa_children_by_parent: Dict[str, List[str]] = {}
    for n, t in entity_tables.items():
        if t.kind == "isa" and t.fks:
            p = t.fks[0].ref_table
            if p in entity_tables:
                isa_children_by_parent.setdefault(p, []).append(n)
    for p in isa_children_by_parent:
        isa_children_by_parent[p].sort()
    all_isa_subs = {c for chs in isa_children_by_parent.values() for c in chs}

    edges = []
    for mn_name, mn in mn_tables.items():
        refs = [fk.ref_table for fk in mn.fks if fk.ref_table in centers]
        if len(refs) >= 2:
            edges.append((refs[0], refs[1], mn_name, "M:N", COLORS["rel_mn_fill"], COLORS["rel_mn_border"], 4, "mn"))

    for name, t in entity_tables.items():
        for fk in t.fks:
            if fk.ref_table not in centers:
                continue
            is_isa = t.kind == "isa"
            is_weak = t.kind in ("weak", "associative")
            is_11 = bool(t.unique_cols and set(fk.columns).issubset(t.unique_cols))
            if is_isa:
                rel_type, fill, border, w, kind = "ISA", COLORS["rel_isa_fill"], COLORS["rel_isa_border"], 3, "isa"
            elif is_weak:
                rel_type, fill, border, w, kind = "ID", COLORS["rel_weak_fill"], COLORS["rel_weak_border"], 4, "fk"
            elif is_11:
                rel_type, fill, border, w, kind = "1:1", COLORS["rel_11_fill"], COLORS["rel_11_border"], 3, "fk"
            else:
                rel_type, fill, border, w, kind = "1:N", COLORS["rel_1n_fill"], COLORS["rel_1n_border"], 3, "fk"
            edges.append((name, fk.ref_table, _rel_name(fk, t.kind), rel_type, fill, border, w, kind))

    entity_boxes: Dict[str, Tuple[int, int, int, int]] = {
        name: (cx - 112, cy - 36, cx + 112, cy + 36) for name, (cx, cy) in centers.items()
    }
    occupied: List[Tuple[int, int, int, int]] = [
        (cx - 155, cy - 64, cx + 155, cy + 64) for cx, cy in centers.values()
    ]
    fk_col_map = {n: {c for fk in t.fks for c in fk.columns} for n, t in entity_tables.items()}
    attr_records = []

    if show_attrs:
        for name, t in entity_tables.items():
            cx, cy = centers[name]
            shown = t.columns[:max_attrs]
            extra = len(t.columns) - len(shown)
            items = list(shown) + ([f"+{extra} more"] if extra > 0 else [])
            pk_set, fk_set = set(t.pk_cols), fk_col_map.get(name, set())

            for side, col_list in ((-1, items[::2]), (1, items[1::2])):
                for i, col in enumerate(col_list):
                    oy = int((i - (len(col_list) - 1) / 2.0) * 34)
                    ax = cx + side * 228
                    ay = cy + oy
                    box = (ax - 68, ay - 14, ax + 68, ay + 14)
                    occupied.append(box)
                    attr_records.append((cx, cy, side, oy, ax, ay, box, col, col in pk_set, col in fk_set))

    side_slots: Dict[Tuple[str, str], List[int]] = {}
    for u, v, _, _, _, _, _, kind in edges:
        su, sv = _choose_sides(centers[u], centers[v], kind)
        side_slots.setdefault((u, su), []).append(0)
        side_slots.setdefault((v, sv), []).append(0)

    slot_cursor: Dict[Tuple[str, str], int] = {}
    sub_entry_count: Dict[str, int] = {}
    used_lanes: List[int] = []
    drawn_edges: List[Tuple[List[Tuple[int, int]], Tuple[int, int], int, str]] = []
    diamonds: List[Tuple[Tuple[int, int], int, int, Tuple[int, int], Tuple[int, int], str, str]] = []

    for idx, (u, v, label, rel_type, fill, border, w, kind) in enumerate(edges):
        x1, y1 = centers[u]
        x2, y2 = centers[v]
        su, sv = _choose_sides((x1, y1), (x2, y2), kind)

        cu = slot_cursor.get((u, su), 0)
        cv = slot_cursor.get((v, sv), 0)
        slot_cursor[(u, su)] = cu + 1
        slot_cursor[(v, sv)] = cv + 1

        nu = len(side_slots[(u, su)])
        nv = len(side_slots[(v, sv)])
        off_u = int(((cu + 0.5) / max(1, nu) - 0.5) * 170) if su in ("top", "bottom") else int((cu - (nu - 1) / 2.0) * 20)
        off_v = int(((cv + 0.5) / max(1, nv) - 0.5) * 170) if sv in ("top", "bottom") else int((cv - (nv - 1) / 2.0) * 20)

        p_start = _border_anchor(x1, y1, su, off_u)
        p_end = _border_anchor(x2, y2, sv, off_v)

        t1 = label[:18]
        t2 = f"[{rel_type}]"
        tw1, _ = _text_size(draw, t1, font_rel)
        tw2, _ = _text_size(draw, t2, font_rel)
        rx = max(72, max(tw1, tw2) // 2 + 28)
        ry = 28

        if kind == "isa":
            px, py = centers[v]
            cx_sub, cy_sub = centers[u]
            circle_y = py + 104
            mid_y = circle_y + 72 + (idx % 3) * 34
            while any(abs(mid_y - ly) < 38 for ly in used_lanes):
                mid_y += 40
            used_lanes.append(mid_y)
            pts = [(px, py + 36), (px, circle_y), (px, mid_y), (cx_sub, mid_y), (cx_sub, cy_sub - 36)]
            drawn_edges.append((pts, border, w, "ISA"))
            diamonds.append(((px, circle_y), 26, 20, fill, border, "ISA", ""))
            continue

        dir_s = -1 if (idx % 2 == 0) else 1
        if kind == "mn":
            base_my = max(p_start[1], p_end[1]) + 118 + (idx % 4) * 52
        else:
            base_my = (p_start[1] + p_end[1]) // 2 + dir_s * (92 + (idx % 4) * 52)

        my = base_my
        while any(abs(my - ly) < 46 for ly in used_lanes):
            my += 48
        used_lanes.append(my)

        mx = (p_start[0] + p_end[0]) // 2
        pts = [p_start, (p_start[0], my), (mx, my), (p_end[0], my), p_end]

        def _path_hits_boxes(path_pts: List[Tuple[int, int]]) -> bool:
            for a, b in zip(path_pts, path_pts[1:]):
                for ename, ebox in entity_boxes.items():
                    if ename not in (u, v) and _segment_intersects_box(a, b, ebox, pad=18):
                        return True
            return False

        dia_box = (mx - rx, my - ry, mx + rx, my + ry)
        for attempt in range(45):
            cand_pts = [p_start, (p_start[0], my), (mx, my), (p_end[0], my), p_end]
            if not any(_boxes_overlap(dia_box, o, pad=20) for o in occupied) and not _path_hits_boxes(cand_pts):
                pts = cand_pts
                break
            step = ((attempt // 2) + 1) * 50 * (-1 if attempt % 2 == 0 else 1)
            cand_y = max(180, my + step)
            cand_box = (mx - rx, cand_y - ry, mx + rx, cand_y + ry)
            cand_pts = [p_start, (p_start[0], cand_y), (mx, cand_y), (p_end[0], cand_y), p_end]
            if not any(_boxes_overlap(cand_box, o, pad=20) for o in occupied) and not _path_hits_boxes(cand_pts):
                my = cand_y
                dia_box = cand_box
                pts = cand_pts
                break

        occupied.append(dia_box)

        if v in all_isa_subs and len(pts) >= 2:
            k_cnt = sub_entry_count.get(v, 0)
            sub_entry_count[v] = k_cnt + 1
            shift_x = -74 if (k_cnt % 2 == 0) else 74
            ex, ey = pts[-1]
            elbow_y = min(pts[-2][1], ey) - 42 - (k_cnt * 20)
            pts = pts[:-1] + [(pts[-2][0], elbow_y), (ex + shift_x, elbow_y), (ex + shift_x, ey)]

        drawn_edges.append((pts, border, w, rel_type))
        diamonds.append(((mx, my), rx, ry, fill, border, t1, t2))

        card_map = {"1:N": ("N", "1"), "1:1": ("1", "1"), "ID": ("N", "1"), "M:N": ("M", "N")}
        if rel_type in card_map:
            lbl_start, lbl_end = card_map[rel_type]
            for pt, lbl in ((pts[0], lbl_start), (pts[-1], lbl_end)):
                dx = 14 if pt[0] <= mx else -36
                dy = -26 if pt[1] >= my else 12
                bx = max(8, min(width - 52, pt[0] + dx))
                by = max(8, min(height - 34, pt[1] + dy))
                bw, bh = _text_size(draw, lbl, font_rel)
                draw.rectangle([bx, by, bx + bw + 10, by + bh + 6], fill=(255, 255, 255), outline=border, width=2)
                draw.text((bx + 5, by + 3), lbl, fill=border, font=font_rel)

    # Layer 1: edges & direction markers
    for pts, border, w, rel_type in drawn_edges:
        draw.line(pts, fill=border, width=w)
        if rel_type != "ISA":
            _draw_arrowhead(draw, pts, border, size=12)

    # Layer 2: attribute connectors & ellipses
    for cx, cy, side, oy, ax, ay, box, col, is_pk, is_fk in attr_records:
        draw.line([(cx + side * 112, cy + int(oy * 0.25)), (ax - side * 68, ay)], fill=(148, 163, 184), width=2)
        fill = COLORS["pk_attr_fill"] if is_pk else (COLORS["fk_attr_fill"] if is_fk else COLORS["attr_fill"])
        draw.ellipse(box, fill=fill, outline=COLORS["attr_border"], width=2 if is_pk else 1)
        lbl = col[:16]
        lw, lh = _text_size(draw, lbl, font_attr)
        draw.text((ax - lw // 2, ay - lh // 2), lbl, fill=COLORS["ink"], font=font_attr)

    # Layer 3: relationship diamonds
    for (mx, my), rx, ry, fill, border, t1, t2 in diamonds:
        if not t2:
            draw.ellipse([mx - rx, my - ry, mx + rx, my + ry], fill=fill, outline=border, width=3)
            iw, ih = _text_size(draw, t1, font_rel)
            draw.text((mx - iw // 2, my - ih // 2), t1, fill=border, font=font_rel)
            continue
        dia = [(mx, my - ry), (mx + rx, my), (mx, my + ry), (mx - rx, my)]
        draw.polygon(dia, fill=fill, outline=border)
        draw.line(dia + [dia[0]], fill=border, width=3)
        tw1, _ = _text_size(draw, t1, font_rel)
        tw2, _ = _text_size(draw, t2, font_rel)
        draw.text((mx - tw1 // 2, my - 15), t1, fill=COLORS["ink"], font=font_rel)
        draw.text((mx - tw2 // 2, my + 2), t2, fill=border, font=font_rel)

    # Layer 4: entity boxes (3-group fill priority + bridge marker)
    for name, t in entity_tables.items():
        cx, cy = centers[name]
        if t.source == "shared":
            fill, border = COLORS["shared_fill"], COLORS["shared_border"]
        elif t.source == "integration":
            fill, border = COLORS["integ_fill"], COLORS["integ_border"]
        else:
            fill, border = COLORS["base_fill"], COLORS["base_border"]

        width_px = 4 if (highlight_integration and t.source in ("shared", "integration")) else 3
        draw.rectangle([cx - 112, cy - 36, cx + 112, cy + 36], fill=fill, outline=border, width=width_px)
        if t.source == "shared":
            draw.rectangle([cx - 106, cy - 30, cx + 106, cy + 30], outline=border, width=2)
        elif t.kind == "weak":
            draw.rectangle([cx - 105, cy - 29, cx + 105, cy + 29], outline=border, width=2)

        label = t.name[:18]
        lw, lh = _text_size(draw, label, font_ent)
        draw.text((cx - lw // 2, cy - lh // 2), label, fill=COLORS["ink"], font=font_ent)

    if auto_crop:
        img = _auto_crop_image(img, COLORS["bg"], pad=80)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    ext = fmt.lower()
    if ext in ("jpg", "jpeg"):
        img.save(out_path, format="JPEG", quality=95)
    else:
        img.save(out_path, format="PNG", optimize=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("sql_file", type=Path)
    p.add_argument("--out", type=Path, default=Path("outputs"))
    p.add_argument("--name", type=str, default="erd_diagram")
    p.add_argument("--format", type=str, choices=["png", "jpg", "jpeg"], default="png")
    p.add_argument("--max-attrs", type=int, default=4)
    p.add_argument("--no-attrs", action="store_true")
    p.add_argument("--no-crop", action="store_true")
    p.add_argument("--integration", type=Path, default=None)
    p.add_argument("--highlight-integration", action="store_true")
    p.add_argument("--shared", type=str, default="", help="Comma-separated shared entity names")
    p.add_argument("--no-fk-shared", action="store_true", help="Do not auto-mark FK-referenced base tables as shared")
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
        mark_shared_entities(
            tables,
            integ_tables,
            alter_refs,
            shared_overrides,
            mark_fk_refs=not a.no_fk_shared,
        )

    unresolved = [
        (tname, fk.ref_table)
        for tname, t in tables.items()
        for fk in t.fks
        if fk.ref_table not in tables
    ]
    if unresolved:
        print("Warning - unresolved FK references:", sorted(set(unresolved)))

    shared_names = sorted(k for k, t in tables.items() if t.source == "shared")
    if shared_names:
        print("Shared entities:", shared_names)

    ext = "jpg" if a.format.lower() == "jpeg" else a.format.lower()
    out = a.out / f"{a.name}.{ext}"
    render_erd_image(
        tables,
        out,
        fmt=ext,
        max_attrs=a.max_attrs,
        show_attrs=not a.no_attrs,
        highlight_integration=a.highlight_integration,
        auto_crop=not a.no_crop,
    )
    print("Saved:", out)


if __name__ == "__main__":
    main()