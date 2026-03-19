"""
BioPath Structural Diagram Generator v7
Generates Fischer projections (sugars/amino acids) and vertical chain
structural diagrams (glycolysis/TCA intermediates).
Run from project root: python generate_fischer.py
Outputs SVG files to assets/projections/
"""

import os
import math

OUTPUT_DIR = "assets/projections"
FONT = "Arial,sans-serif"
FS = 40
BL = 160
CW = FS * 0.62

CANVAS_W = 1320
CANVAS_H = 1200  # was 1800
BACKBONE_X = 660

def cy(y):
    return y - FS * 0.35

def cx_first(x, label, anchor='middle'):
    w = len(label) * CW
    if anchor == 'middle':
        return x - w/2 + CW/2
    elif anchor == 'start':
        return x + CW/2
    else:
        return x - w + CW/2

def cx_last(x, label, anchor='middle'):
    w = len(label) * CW
    if anchor == 'middle':
        return x + w/2 - CW/2
    elif anchor == 'start':
        return x + w - CW/2
    else:
        return x - CW/2

def rect_behind(x, y, label, anchor='middle'):
    w = len(label) * CW + 8
    h = FS * 1.15
    if anchor == 'middle':
        rx = x - w/2
    elif anchor == 'start':
        rx = x - 4
    else:
        rx = x - w + 4
    ry = y - h + 4
    return f'  <rect x="{rx:.1f}" y="{ry:.1f}" width="{w:.1f}" height="{h:.1f}" fill="white"/>'

def text_el(x, y, label, anchor='middle', fill='#111'):
    return (f'  <text font-family="{FONT}" font-size="{FS}" font-weight="bold" '
            f'x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}">{label}</text>')

def text_el_charged(x, y, anchor='middle', fill='#111'):
    return [
        f'  <text font-family="{FONT}" font-size="{FS}" font-weight="bold" '
        f'x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}">O</text>',
        f'  <text font-family="{FONT}" font-size="32" font-weight="bold" '
        f'x="{x+22:.1f}" y="{y-16}" text-anchor="start" fill="{fill}">\u207b</text>'
    ]

def num_el(x, y, n):
    nx = BACKBONE_X - 32 if x != BACKBONE_X else x - 32
    return [
        f'  <rect x="{nx-14:.1f}" y="{y+4:.1f}" width="28" height="28" fill="white"/>',
        f'  <text font-family="{FONT}" font-size="24" x="{nx}" y="{y+28}" '
        f'text-anchor="middle" fill="#cc0000">{n}</text>'
    ]

def bond_lines(x1, y1, x2, y2, order=1):
    if order == 1:
        return [f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#111" stroke-width="4" stroke-linecap="round"/>']
    dx, dy_ = x2-x1, y2-y1
    length = math.sqrt(dx*dx + dy_*dy_)
    if length == 0:
        return []
    px_, py_ = -dy_/length*6, dx/length*6
    return [
        f'  <line x1="{x1-px_:.1f}" y1="{y1-py_:.1f}" '
        f'x2="{x2-px_:.1f}" y2="{y2-py_:.1f}" '
        f'stroke="#111" stroke-width="4" stroke-linecap="round"/>',
        f'  <line x1="{x1+px_:.1f}" y1="{y1+py_:.1f}" '
        f'x2="{x2+px_:.1f}" y2="{y2+py_:.1f}" '
        f'stroke="#111" stroke-width="4" stroke-linecap="round"/>'
    ]

class Node:
    def __init__(self, id_, label, x, y, anchor='middle', number=None, base_label=None):
        self.id = id_
        self.label = label
        self.x = x
        self.y = y
        self.anchor = anchor
        self.number = number
        bl = base_label if base_label is not None else label
        self.vc_y = cy(y)
        self.first_cx = cx_first(x, bl, anchor)
        self.last_cx = cx_last(x, bl, anchor)
        self._rect_label = bl

    def render(self):
        out = [rect_behind(self.x, self.y, self._rect_label, self.anchor)]
        if self.label == 'O\u207b':
            out += text_el_charged(self.x, self.y, self.anchor)
        else:
            out.append(text_el(self.x, self.y, self.label, self.anchor))
        if self.number is not None:
            out += num_el(self.x, self.y, self.number)
        return out

def build_svg(title, nodes, bonds_list, width=None, height=None):
    """
    All SVGs use a fixed CANVAS_W x CANVAS_H viewBox.
    Content is vertically centered within the canvas.
    Title is omitted so it doesn't appear in quiz cards.
    """
    if nodes:
        all_y = [n.y for n in nodes]
        min_y = min(all_y) - BL
        max_y = max(all_y) + BL
    else:
        min_y, max_y = 0, CANVAS_H

    content_h = max_y - min_y
    top_pad = (CANVAS_H - content_h) / 2
    shift = -min_y + top_pad

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {CANVAS_W} {CANVAS_H}" width="100%">',
        f'  <g transform="translate(0,{shift:.0f})">'
    ]
    for b in bonds_list:
        out += b
    for n in nodes:
        out += n.render()
    out.append('  </g>')
    out.append('</svg>')
    return '\n'.join(out)

# ─── BOND HELPERS ─────────────────────────────────────────────────────────────

def h_bond(left_node, right_node, order=1):
    return bond_lines(
        left_node.last_cx + 4, left_node.vc_y,
        right_node.first_cx - 4, right_node.vc_y,
        order
    )

def v_bond(top_node, bot_node, order=1):
    gap = FS * 0.6
    return bond_lines(
        BACKBONE_X, top_node.vc_y + gap,
        BACKBONE_X, bot_node.vc_y - gap,
        order
    )

def v_bond_x(top_node, bot_node, order=1):
    gap = FS * 0.6
    x = top_node.x
    return bond_lines(x, top_node.vc_y + gap, x, bot_node.vc_y - gap, order)

def diag_bond(n1, n2, order=1):
    return bond_lines(n1.x, n1.vc_y, n2.x, n2.vc_y, order)

def raw_bond(x1, y1, x2, y2, order=1):
    return bond_lines(x1, cy(y1), x2, cy(y2), order)

# ─── SUGAR HELPERS ────────────────────────────────────────────────────────────

def c1_aldehyde(c1x, c1y):
    hx = round(c1x + BL * math.cos(math.radians(150)))
    hy = round(c1y - BL * math.sin(math.radians(150)))
    ox = round(c1x + BL * math.cos(math.radians(30)))
    oy = round(c1y - BL * math.sin(math.radians(30)))
    H1 = Node('H1', 'H', hx, hy)
    C1 = Node('C1', 'C', c1x, c1y, number=1)
    O1 = Node('O1', 'O', ox, oy)
    bonds = [
        diag_bond(H1, C1),
        diag_bond(C1, O1, order=2),
        # raw_bond removed — v_bond handles C1→C2
    ]
    return [H1, C1, O1], bonds

def terminal_carboxylate(id_, cx, cy_val):
    o2x = round(cx + BL * math.cos(math.radians(30)))
    o2y = round(cy_val - BL * math.sin(math.radians(30)))
    om_x = round(cx + BL * math.cos(math.radians(150)))
    om_y = round(cy_val - BL * math.sin(math.radians(150)))
    C  = Node(id_+'_c',  'C',       cx,   cy_val)
    O2 = Node(id_+'_o2', 'O',       o2x,  o2y)
    Om = Node(id_+'_om', 'O\u207b', om_x, om_y, base_label='O')
    bonds = [diag_bond(C, O2, order=2), diag_bond(C, Om)]
    return [C, O2, Om], bonds

def terminal_carboxylate_bottom(id_, cx, cy_val):
    o2x = round(cx + BL * math.cos(math.radians(-30)))
    o2y = round(cy_val - BL * math.sin(math.radians(-30)))
    om_x = round(cx + BL * math.cos(math.radians(-150)))
    om_y = round(cy_val - BL * math.sin(math.radians(-150)))
    C  = Node(id_+'_c',  'C',       cx,   cy_val)
    O2 = Node(id_+'_o2', 'O',       o2x,  o2y)
    Om = Node(id_+'_om', 'O\u207b', om_x, om_y, base_label='O')
    bonds = [diag_bond(C, O2, order=2), diag_bond(C, Om)]
    return [C, O2, Om], bonds

def chiral_rows(config, base_y, start_cn=2):
    nodes = []
    bonds = []
    spacing = BL + 40
    for i, (left, right) in enumerate(config):
        cn = start_cn + i
        row_y = base_y + i * spacing
        L = Node(f'L{cn}', left,  BACKBONE_X - BL, row_y)
        C = Node(f'C{cn}', 'C',   BACKBONE_X,       row_y, number=cn)
        R = Node(f'R{cn}', right, BACKBONE_X + BL,  row_y)
        nodes += [L, C, R]
        bonds.append(h_bond(L, C))
        bonds.append(h_bond(C, R))
        if i < len(config) - 1:
            bonds.append(raw_bond(BACKBONE_X, row_y, BACKBONE_X, row_y + spacing))
    return nodes, bonds

def last_row_y(base_y, num_rows):
    return base_y + (num_rows - 1) * (BL + 40)

def terminal_ch2oh(from_y, number, label='CH\u2082OH'):
    to_y = from_y + BL
    C = Node(f'C{number}', label, BACKBONE_X - 18, to_y, anchor='start', number=number)
    bonds = [raw_bond(BACKBONE_X, from_y, BACKBONE_X, to_y)]
    return [C], bonds

def terminal_phosphate_c6(from_y, number):
    c6y = from_y + BL
    c6x = BACKBONE_X
    ob_x = c6x + BL
    px   = c6x + BL * 2
    py   = c6y
    C6  = Node(f'C{number}', 'C',       c6x,      c6y,      number=number)
    H6l = Node('H6l',        'H',       c6x - BL, c6y)
    H6d = Node('H6d',        'H',       c6x,      c6y + BL)
    Ob  = Node('Ob',         'O',       ob_x,     c6y)
    P   = Node('Pc6',        'P',       px,       py)
    Pu  = Node('Pu',  'O\u207b', px,       py - BL,  base_label='O')
    Pr  = Node('Pr',  'O\u207b', px + BL,  py,       base_label='O')
    Pd  = Node('Pd',         'O',       px,       py + BL)
    nodes = [C6, H6l, H6d, Ob, P, Pu, Pr, Pd]
    bonds = [
        raw_bond(c6x, from_y, c6x, c6y),
        h_bond(H6l, C6),
        v_bond(C6, H6d),
        h_bond(C6, Ob),
        h_bond(Ob, P),
        v_bond_x(Pu, P),
        h_bond(P, Pr),
        v_bond_x(P, Pd, order=2),
    ]
    return nodes, bonds

def terminal_phosphate_c1(number):
    c1y = 80
    c1x = BACKBONE_X
    ob_x = c1x + BL
    px   = c1x + BL * 2
    py   = c1y
    C1  = Node(f'C{number}', 'C',       c1x,      c1y,      number=number)
    H1l = Node('H1l',        'H',       c1x - BL, c1y)
    H1u = Node('H1u',        'H',       c1x,      c1y - BL)
    Ob  = Node('Ob1',        'O',       ob_x,     c1y)
    P   = Node('Pc1',        'P',       px,       py)
    Pu  = Node('Pu1', 'O\u207b', px,       py - BL,  base_label='O')
    Pr  = Node('Pr1', 'O\u207b', px + BL,  py,       base_label='O')
    Pd  = Node('Pd1',        'O',       px,       py + BL)
    nodes = [C1, H1l, H1u, Ob, P, Pu, Pr, Pd]
    bonds = [
        h_bond(H1l, C1),
        v_bond_x(H1u, C1),
        h_bond(C1, Ob),
        h_bond(Ob, P),
        v_bond_x(Pu, P),
        h_bond(P, Pr),
        v_bond_x(P, Pd, order=2),
    ]
    return nodes, bonds

# ─── ORGANIC ACID HELPERS ─────────────────────────────────────────────────────

def coo_minus(id_, x, y, anchor='middle'):
    start_x = x - CW/2
    n = Node(id_, 'COO\u207b', start_x, y, anchor='start', base_label='C')
    n.first_cx = x
    n.last_cx = x
    return n

def cooh(id_, x, y, anchor='middle'):
    return Node(id_, 'COOH', x, y, anchor=anchor)

def ch2(id_, x, y, number=None):
    start_x = x - CW/2
    n = Node(id_, 'CH\u2082', start_x, y, anchor='start', base_label='C', number=number)
    n.first_cx = x
    n.last_cx = x
    return n

def ch(id_, x, y, number=None):
    return Node(id_, 'C', x, y, number=number)

def c_keto(id_, x, y, number=None):
    C = Node(id_, 'C', x, y, number=number)
    O = Node(id_+'o', 'O', x + BL, y)
    bond = h_bond(C, O, order=2)
    return C, O, bond

def phosphate_group(cx, cy_val):
    ob_x = cx
    px   = cx + BL
    py   = cy_val
    Ob = Node('Ob_ph', 'O',       ob_x,      py)
    P  = Node('P_ph',  'P',       px,        py)
    Pu = Node('Pu_ph', 'O\u207b', px,        py - BL, base_label='O')
    Pr = Node('Pr_ph', 'O\u207b', px + BL,   py,      base_label='O')
    Pd = Node('Pd_ph', 'O',       px,        py + BL)
    nodes = [Ob, P, Pu, Pr, Pd]
    bonds = [
        h_bond(Ob, P),
        v_bond_x(Pu, P),
        h_bond(P, Pr),
        v_bond_x(P, Pd, order=2),
    ]
    return nodes, bonds, Ob

# ─── SUGAR MOLECULE BUILDERS ──────────────────────────────────────────────────

def make_aldohexose(title, c2, c3, c4, c5):
    c1x, c1y = BACKBONE_X, 140
    row1_y = c1y + BL
    nodes, bonds = c1_aldehyde(c1x, c1y)
    rn, rb = chiral_rows([c2,c3,c4,c5], base_y=row1_y)
    nodes += rn; bonds += rb
    bonds.append(raw_bond(BACKBONE_X, c1y, BACKBONE_X, row1_y))
    last_y = last_row_y(row1_y, 4)
    tn, tb = terminal_ch2oh(last_y, 6)
    nodes += tn; bonds += tb
    return build_svg(title, nodes, bonds)

def make_aldopentose(title, c2, c3, c4):
    c1x, c1y = BACKBONE_X, 140
    row1_y = c1y + BL
    nodes, bonds = c1_aldehyde(c1x, c1y)
    rn, rb = chiral_rows([c2,c3,c4], base_y=row1_y)
    nodes += rn; bonds += rb
    bonds.append(raw_bond(BACKBONE_X, c1y, BACKBONE_X, row1_y))
    last_y = last_row_y(row1_y, 3)
    tn, tb = terminal_ch2oh(last_y, 5)
    nodes += tn; bonds += tb
    return build_svg(title, nodes, bonds)

def make_fructose():
    nodes, bonds = [], []
    c1y = 60
    c2y = c1y + BL
    c3y = c2y + BL
    C1 = Node('C1', 'CH\u2082OH', BACKBONE_X - 18, c1y, anchor='start', number=1)
    C2 = Node('C2', 'C', BACKBONE_X, c2y, number=2)
    O2 = Node('O2', 'O', BACKBONE_X + BL, c2y)
    nodes += [C1, C2, O2]
    bonds += [raw_bond(BACKBONE_X, c1y, BACKBONE_X, c2y),
              bond_lines(C2.last_cx, C2.vc_y, O2.first_cx, O2.vc_y, order=2),
              raw_bond(BACKBONE_X, c2y, BACKBONE_X, c3y)]
    rn, rb = chiral_rows([('HO','H'),('H','OH'),('H','OH')], base_y=c3y, start_cn=3)
    nodes += rn; bonds += rb
    last_y = last_row_y(c3y, 3)
    tn, tb = terminal_ch2oh(last_y, 6)
    nodes += tn; bonds += tb
    return build_svg('D-Fructose', nodes, bonds)

def make_g6p():
    c1x, c1y = BACKBONE_X, 140
    row1_y = c1y + BL
    nodes, bonds = c1_aldehyde(c1x, c1y)
    rn, rb = chiral_rows([('H','OH'),('HO','H'),('H','OH'),('H','OH')], base_y=row1_y)
    nodes += rn; bonds += rb
    bonds.append(raw_bond(BACKBONE_X, c1y, BACKBONE_X, row1_y))
    last_y = last_row_y(row1_y, 4)
    pn, pb = terminal_phosphate_c6(last_y, 6)
    nodes += pn; bonds += pb
    return build_svg('Glucose-6-phosphate', nodes, bonds)

def make_f6p():
    nodes, bonds = [], []
    c1y = 60
    c2y = c1y + BL
    c3y = c2y + BL
    C1 = Node('C1', 'CH\u2082OH', BACKBONE_X - 18, c1y, anchor='start', number=1)
    C2 = Node('C2', 'C', BACKBONE_X, c2y, number=2)
    O2 = Node('O2', 'O', BACKBONE_X + BL, c2y)
    nodes += [C1, C2, O2]
    bonds += [raw_bond(BACKBONE_X, c1y, BACKBONE_X, c2y),
              bond_lines(C2.last_cx, C2.vc_y, O2.first_cx, O2.vc_y, order=2),
              raw_bond(BACKBONE_X, c2y, BACKBONE_X, c3y)]
    rn, rb = chiral_rows([('HO','H'),('H','OH'),('H','OH')], base_y=c3y, start_cn=3)
    nodes += rn; bonds += rb
    last_y = last_row_y(c3y, 3)
    pn, pb = terminal_phosphate_c6(last_y, 6)
    nodes += pn; bonds += pb
    return build_svg('Fructose-6-phosphate', nodes, bonds)

def make_f16bp():
    nodes, bonds = [], []
    pn1, pb1 = terminal_phosphate_c1(1)
    nodes += pn1; bonds += pb1
    c2y = 80 + BL
    c3y = c2y + BL
    C2 = Node('C2', 'C', BACKBONE_X, c2y, number=2)
    O2 = Node('O2k', 'O', BACKBONE_X + BL, c2y)
    nodes += [C2, O2]
    bonds += [raw_bond(BACKBONE_X, 80, BACKBONE_X, c2y),
              bond_lines(C2.last_cx, C2.vc_y, O2.first_cx, O2.vc_y, order=2),
              raw_bond(BACKBONE_X, c2y, BACKBONE_X, c3y)]
    rn, rb = chiral_rows([('HO','H'),('H','OH'),('H','OH')], base_y=c3y, start_cn=3)
    nodes += rn; bonds += rb
    last_y = last_row_y(c3y, 3)
    pn6, pb6 = terminal_phosphate_c6(last_y, 6)
    nodes += pn6; bonds += pb6
    return build_svg('Fructose-1,6-bisphosphate', nodes, bonds)

# ─── GLYCOLYSIS INTERMEDIATE BUILDERS ────────────────────────────────────────

def make_dhap():
    nodes, bonds = [], []
    spacing = BL + 40
    C1  = Node('C1',  'C',       BACKBONE_X,          80)
    H1l = Node('H1l', 'H',       BACKBONE_X - BL,     80)
    H1u = Node('H1u', 'H',       BACKBONE_X,          80 - BL)
    Ob  = Node('Ob',  'O',       BACKBONE_X + BL,     80)
    P   = Node('P',   'P',       BACKBONE_X + BL*2,   80)
    Pu  = Node('Pu',  'O\u207b', BACKBONE_X + BL*2,   80 - BL, base_label='O')
    Pr  = Node('Pr',  'O\u207b', BACKBONE_X + BL*3,   80,      base_label='O')
    Pd  = Node('Pd',  'O',       BACKBONE_X + BL*2,   80 + BL)
    c2y = 80 + spacing
    C2, O2, kb = c_keto('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = Node('C3', 'CH\u2082OH', BACKBONE_X - 18, c3y, anchor='start')
    nodes += [C1, H1l, H1u, Ob, P, Pu, Pr, Pd, C2, O2, C3]
    bonds += [
        h_bond(H1l, C1),
        v_bond(H1u, C1),
        h_bond(C1, Ob),
        h_bond(Ob, P),
        v_bond(Pu, P),
        h_bond(P, Pr),
        v_bond(P, Pd, order=2),
        v_bond(C1, C2),
        kb,
        v_bond(C2, C3),
    ]
    return build_svg('DHAP', nodes, bonds)

def make_g3p():
    nodes, bonds = [], []
    spacing = BL + 40
    c1x, c1y = BACKBONE_X, 100
    hx = round(c1x + BL * math.cos(math.radians(150)))
    hy = round(c1y - BL * math.sin(math.radians(150)))
    ox = round(c1x + BL * math.cos(math.radians(30)))
    oy = round(c1y - BL * math.sin(math.radians(30)))
    H1 = Node('H1', 'H', hx, hy)
    C1 = Node('C1', 'C', c1x, c1y, number=1)
    O1 = Node('O1', 'O', ox, oy)
    c2y = c1y + spacing
    C2  = Node('C2',  'C',  BACKBONE_X,          c2y, number=2)
    OH2 = Node('OH2', 'OH', BACKBONE_X + BL,     c2y)
    H2  = Node('H2',  'H',  BACKBONE_X - BL,     c2y)
    c3y = c2y + spacing
    C3  = Node('C3',  'C',       BACKBONE_X,          c3y, number=3)
    H3l = Node('H3l', 'H',       BACKBONE_X - BL,     c3y)
    H3d = Node('H3d', 'H',       BACKBONE_X,          c3y + BL)
    Ob  = Node('Ob',  'O',       BACKBONE_X + BL,     c3y)
    P   = Node('P',   'P',       BACKBONE_X + BL*2,   c3y)
    Pu  = Node('Pu',  'O\u207b', BACKBONE_X + BL*2,   c3y - BL, base_label='O')
    Pr  = Node('Pr',  'O\u207b', BACKBONE_X + BL*3,   c3y,      base_label='O')
    Pd  = Node('Pd',  'O',       BACKBONE_X + BL*2,   c3y + BL)
    nodes += [H1, C1, O1, C2, OH2, H2, C3, H3l, H3d, Ob, P, Pu, Pr, Pd]
    bonds += [
        diag_bond(H1, C1),
        diag_bond(C1, O1, order=2),
        v_bond(C1, C2),
        h_bond(H2, C2),
        h_bond(C2, OH2),
        v_bond(C2, C3),
        h_bond(H3l, C3),
        v_bond(C3, H3d),
        h_bond(C3, Ob),
        h_bond(Ob, P),
        v_bond(Pu, P),
        h_bond(P, Pr),
        v_bond(P, Pd, order=2),
    ]
    return build_svg('Glyceraldehyde-3-phosphate', nodes, bonds)

def make_13bpg():
    nodes, bonds = [], []
    spacing = BL + 40
    c1y = 120
    C1  = Node('C1',  'C',       BACKBONE_X,          c1y, number=1)
    O1l = Node('O1l', 'O',       BACKBONE_X - BL,     c1y)
    Ob1 = Node('Ob1', 'O',       BACKBONE_X + BL,     c1y)
    P1  = Node('P1',  'P',       BACKBONE_X + BL*2,   c1y)
    Pu1 = Node('Pu1', 'O\u207b', BACKBONE_X + BL*2,   c1y - BL, base_label='O')
    Pr1 = Node('Pr1', 'O\u207b', BACKBONE_X + BL*3,   c1y,      base_label='O')
    Pd1 = Node('Pd1', 'O',       BACKBONE_X + BL*2,   c1y + BL)
    c2y = c1y + spacing
    C2  = Node('C2',  'C',  BACKBONE_X,          c2y, number=2)
    OH2 = Node('OH2', 'OH', BACKBONE_X + BL,     c2y)
    H2  = Node('H2',  'H',  BACKBONE_X - BL,     c2y)
    c3y = c2y + spacing
    C3  = Node('C3',  'C',       BACKBONE_X,          c3y, number=3)
    H3l = Node('H3l', 'H',       BACKBONE_X - BL,     c3y)
    H3d = Node('H3d', 'H',       BACKBONE_X,          c3y + BL)
    Ob3 = Node('Ob3', 'O',       BACKBONE_X + BL,     c3y)
    P3  = Node('P3',  'P',       BACKBONE_X + BL*2,   c3y)
    Pu3 = Node('Pu3', 'O\u207b', BACKBONE_X + BL*2,   c3y - BL, base_label='O')
    Pr3 = Node('Pr3', 'O\u207b', BACKBONE_X + BL*3,   c3y,      base_label='O')
    Pd3 = Node('Pd3', 'O',       BACKBONE_X + BL*2,   c3y + BL)
    nodes += [C1, O1l, Ob1, P1, Pu1, Pr1, Pd1,
              C2, OH2, H2,
              C3, H3l, H3d, Ob3, P3, Pu3, Pr3, Pd3]
    bonds += [
        h_bond(O1l, C1, order=2),
        h_bond(C1, Ob1),
        h_bond(Ob1, P1),
        v_bond(Pu1, P1),
        h_bond(P1, Pr1),
        v_bond(P1, Pd1, order=2),
        v_bond(C1, C2),
        h_bond(H2, C2),
        h_bond(C2, OH2),
        v_bond(C2, C3),
        h_bond(H3l, C3),
        v_bond(C3, H3d),
        h_bond(C3, Ob3),
        h_bond(Ob3, P3),
        v_bond(Pu3, P3),
        h_bond(P3, Pr3),
        v_bond(P3, Pd3, order=2),
    ]
    return build_svg('1,3-Bisphosphoglycerate', nodes, bonds)

def make_3pg():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = Node('C2',  'C',  BACKBONE_X,          c2y, number=2)
    OH2 = Node('OH2', 'OH', BACKBONE_X + BL,     c2y)
    H2  = Node('H2',  'H',  BACKBONE_X - BL,     c2y)
    c3y = c2y + spacing
    C3  = Node('C3',  'C',       BACKBONE_X,          c3y, number=3)
    H3l = Node('H3l', 'H',       BACKBONE_X - BL,     c3y)
    H3d = Node('H3d', 'H',       BACKBONE_X,          c3y + BL)
    Ob  = Node('Ob',  'O',       BACKBONE_X + BL,     c3y)
    P   = Node('P',   'P',       BACKBONE_X + BL*2,   c3y)
    Pu  = Node('Pu',  'O\u207b', BACKBONE_X + BL*2,   c3y - BL, base_label='O')
    Pr  = Node('Pr',  'O\u207b', BACKBONE_X + BL*3,   c3y,      base_label='O')
    Pd  = Node('Pd',  'O',       BACKBONE_X + BL*2,   c3y + BL)
    nodes += [Top, C2, OH2, H2, C3, H3l, H3d, Ob, P, Pu, Pr, Pd]
    bonds += [
        v_bond(Top, C2),
        h_bond(H2, C2),
        h_bond(C2, OH2),
        v_bond(C2, C3),
        h_bond(H3l, C3),
        v_bond(C3, H3d),
        h_bond(C3, Ob),
        h_bond(Ob, P),
        v_bond(Pu, P),
        h_bond(P, Pr),
        v_bond(P, Pd, order=2),
    ]
    return build_svg('3-Phosphoglycerate', nodes, bonds)

def make_2pg():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = Node('C2',  'C',       BACKBONE_X,          c2y, number=2)
    H2  = Node('H2',  'H',       BACKBONE_X - BL,     c2y)
    Ob  = Node('Ob',  'O',       BACKBONE_X + BL,     c2y)
    P   = Node('P',   'P',       BACKBONE_X + BL*2,   c2y)
    Pu  = Node('Pu',  'O\u207b', BACKBONE_X + BL*2,   c2y - BL, base_label='O')
    Pr  = Node('Pr',  'O\u207b', BACKBONE_X + BL*3,   c2y,      base_label='O')
    Pd  = Node('Pd',  'O',       BACKBONE_X + BL*2,   c2y + BL)
    c3y = c2y + spacing
    C3  = Node('C3', 'CH\u2082OH', BACKBONE_X - 18, c3y, anchor='start', number=3)
    nodes += [Top, C2, H2, Ob, P, Pu, Pr, Pd, C3]
    bonds += [
        v_bond(Top, C2),
        h_bond(H2, C2),
        h_bond(C2, Ob),
        h_bond(Ob, P),
        v_bond(Pu, P),
        h_bond(P, Pr),
        v_bond(P, Pd, order=2),
        v_bond(C2, C3),
    ]
    return build_svg('2-Phosphoglycerate', nodes, bonds)

def make_pep():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = Node('C2',  'C',       BACKBONE_X,          c2y, number=2)
    Ob2 = Node('Ob2', 'O',       BACKBONE_X + BL,     c2y)
    P2  = Node('P2',  'P',       BACKBONE_X + BL*2,   c2y)
    Pu2 = Node('Pu2', 'O\u207b', BACKBONE_X + BL*2,   c2y - BL, base_label='O')
    Pr2 = Node('Pr2', 'O\u207b', BACKBONE_X + BL*3,   c2y,      base_label='O')
    Pd2 = Node('Pd2', 'O',       BACKBONE_X + BL*2,   c2y + BL)
    c3y = c2y + spacing
    C3  = Node('C3',  'C',  BACKBONE_X,          c3y, number=3)
    H3l = Node('H3l', 'H',  BACKBONE_X - BL,     c3y)
    H3r = Node('H3r', 'H',  BACKBONE_X + BL,     c3y)
    nodes += [Top, C2, Ob2, P2, Pu2, Pr2, Pd2, C3, H3l, H3r]
    bonds += [
        v_bond(Top, C2),
        h_bond(C2, Ob2),
        h_bond(Ob2, P2),
        v_bond(Pu2, P2),
        h_bond(P2, Pr2),
        v_bond(P2, Pd2, order=2),
        v_bond(C2, C3, order=2),
        h_bond(H3l, C3),
        h_bond(C3, H3r),
    ]
    return build_svg('Phosphoenolpyruvate', nodes, bonds)

def make_pyruvate():
    nodes, bonds = [], []
    spacing = BL + 40
    c1y = 80
    top_nodes, top_bonds = terminal_carboxylate('c1', BACKBONE_X, c1y)
    C1 = top_nodes[0]
    c2y = c1y + spacing
    C2, O2, kb = c_keto('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3 = Node('C3', 'CH\u2083', BACKBONE_X - 18, c3y, anchor='start')
    nodes += top_nodes + [C2, O2, C3]
    bonds += top_bonds + [v_bond(C1, C2), kb, v_bond(C2, C3)]
    return build_svg('Pyruvate', nodes, bonds)

def make_lactate():
    nodes, bonds = [], []
    spacing = BL + 40
    c1y = 80
    top_nodes, top_bonds = terminal_carboxylate('c1', BACKBONE_X, c1y)
    C1 = top_nodes[0]
    c2y = c1y + spacing
    C2  = Node('C2',  'C',  BACKBONE_X,          c2y, number=2)
    OH2 = Node('OH2', 'OH', BACKBONE_X + BL,     c2y)
    H2  = Node('H2',  'H',  BACKBONE_X - BL,     c2y)
    c3y = c2y + spacing
    C3  = Node('C3', 'CH\u2083', BACKBONE_X - 18, c3y, anchor='start')
    nodes += top_nodes + [C2, OH2, H2, C3]
    bonds += top_bonds + [v_bond(C1, C2), h_bond(H2, C2), h_bond(C2, OH2), v_bond(C2, C3)]
    return build_svg('Lactate', nodes, bonds)

# ─── TCA CYCLE INTERMEDIATE BUILDERS ─────────────────────────────────────────

def make_oxaloacetate():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2, O2, kb = c_keto('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = ch2('C3', BACKBONE_X, c3y)
    c4y = c3y + spacing
    Bot = coo_minus('bot', BACKBONE_X, c4y)
    nodes += [Top, C2, O2, C3, Bot]
    bonds += [v_bond(Top, C2), kb, v_bond(C2, C3), v_bond(C3, Bot)]
    return build_svg('Oxaloacetate', nodes, bonds)

def make_acetyl_coa():
    nodes, bonds = [], []
    spacing = BL + 40
    C1 = Node('C1', 'CH\u2083', BACKBONE_X - 18, 80, anchor='start')
    c2y = 80 + spacing
    C2, O2, kb = c_keto('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    S   = Node('S',   'S',   BACKBONE_X,          c3y)
    CoA = Node('CoA', 'CoA', BACKBONE_X + BL,     c3y)
    nodes += [C1, C2, O2, S, CoA]
    bonds += [v_bond(C1, C2), kb, v_bond(C2, S), h_bond(S, CoA)]
    return build_svg('Acetyl-CoA', nodes, bonds)

def make_citrate():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = ch2('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = Node('C3',  'C',   BACKBONE_X,          c3y)
    OH3 = Node('OH3', 'HO',  BACKBONE_X - BL,     c3y)
    Br3 = coo_minus('br3', BACKBONE_X + BL, c3y)
    c4y = c3y + spacing
    C4  = ch2('C4', BACKBONE_X, c4y)
    c5y = c4y + spacing
    Bot = coo_minus('bot', BACKBONE_X, c5y)
    nodes += [Top, C2, C3, OH3, Br3, C4, Bot]
    bonds += [v_bond(Top, C2), v_bond(C2, C3),
              h_bond(OH3, C3), h_bond(C3, Br3),
              v_bond(C3, C4), v_bond(C4, Bot)]
    return build_svg('Citrate', nodes, bonds)

def make_isocitrate():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = ch2('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = Node('C3', 'C',  BACKBONE_X,          c3y)
    Br3 = coo_minus('br3', BACKBONE_X + BL, c3y)
    H3  = Node('H3', 'H',  BACKBONE_X - BL,     c3y)
    c4y = c3y + spacing
    C4  = Node('C4',  'C',  BACKBONE_X,          c4y)
    OH4 = Node('OH4', 'HO', BACKBONE_X - BL,     c4y)
    H4  = Node('H4',  'H',  BACKBONE_X + BL,     c4y)
    c5y = c4y + spacing
    Bot = coo_minus('bot', BACKBONE_X, c5y)
    nodes += [Top, C2, C3, Br3, H3, C4, OH4, H4, Bot]
    bonds += [v_bond(Top, C2), v_bond(C2, C3),
              h_bond(H3, C3), h_bond(C3, Br3),
              v_bond(C3, C4),
              h_bond(OH4, C4), h_bond(C4, H4),
              v_bond(C4, Bot)]
    return build_svg('Isocitrate', nodes, bonds)

def make_alpha_ketoglutarate():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2, O2, kb = c_keto('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = ch2('C3', BACKBONE_X, c3y)
    c4y = c3y + spacing
    C4  = ch2('C4', BACKBONE_X, c4y)
    c5y = c4y + spacing
    Bot = coo_minus('bot', BACKBONE_X, c5y)
    nodes += [Top, C2, O2, C3, C4, Bot]
    bonds += [v_bond(Top, C2), kb, v_bond(C2, C3), v_bond(C3, C4), v_bond(C4, Bot)]
    return build_svg('\u03b1-Ketoglutarate', nodes, bonds)

def make_succinyl_coa():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = ch2('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = ch2('C3', BACKBONE_X, c3y)
    c4y = c3y + spacing
    C4, O4, kb = c_keto('C4', BACKBONE_X, c4y)
    c5y = c4y + spacing
    S   = Node('S',   'S',   BACKBONE_X,          c5y)
    CoA = Node('CoA', 'CoA', BACKBONE_X + BL,     c5y)
    nodes += [Top, C2, C3, C4, O4, S, CoA]
    bonds += [v_bond(Top, C2), v_bond(C2, C3), v_bond(C3, C4), kb, v_bond(C4, S), h_bond(S, CoA)]
    return build_svg('Succinyl-CoA', nodes, bonds)

def make_succinate():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = ch2('C2', BACKBONE_X, c2y)
    c3y = c2y + spacing
    C3  = ch2('C3', BACKBONE_X, c3y)
    c4y = c3y + spacing
    Bot = coo_minus('bot', BACKBONE_X, c4y)
    nodes += [Top, C2, C3, Bot]
    bonds += [v_bond(Top, C2), v_bond(C2, C3), v_bond(C3, Bot)]
    return build_svg('Succinate', nodes, bonds)

def make_fumarate():
    nodes, bonds = [], []
    spacing = BL + 40
    c1y = 80
    Top = coo_minus('top', BACKBONE_X, c1y)
    nodes.append(Top)
    bonds.append(raw_bond(BACKBONE_X, c1y, BACKBONE_X, c1y + spacing))
    c2y = c1y + spacing
    c3y = c2y + spacing
    C2 = Node('C2', 'C', BACKBONE_X,          c2y)
    C3 = Node('C3', 'C', BACKBONE_X,          c3y)
    H2 = Node('H2', 'H', BACKBONE_X - BL,     c2y)
    H3 = Node('H3', 'H', BACKBONE_X + BL,     c3y)
    nodes += [C2, C3, H2, H3]
    bonds.append(h_bond(H2, C2))
    bonds.append(h_bond(C3, H3))
    bonds.append(bond_lines(BACKBONE_X, cy(c2y), BACKBONE_X, cy(c3y), order=2))
    bonds.append(raw_bond(BACKBONE_X, c3y, BACKBONE_X, c3y + spacing))
    Bot = coo_minus('bot', BACKBONE_X, c3y + spacing)
    nodes.append(Bot)
    return build_svg('Fumarate', nodes, bonds)

def make_malate():
    nodes, bonds = [], []
    spacing = BL + 40
    Top = coo_minus('top', BACKBONE_X, 80)
    c2y = 80 + spacing
    C2  = Node('C2',  'C',  BACKBONE_X,          c2y, number=2)
    OH2 = Node('OH2', 'HO', BACKBONE_X - BL,     c2y)
    H2  = Node('H2',  'H',  BACKBONE_X + BL,     c2y)
    c3y = c2y + spacing
    C3  = ch2('C3', BACKBONE_X, c3y)
    c4y = c3y + spacing
    Bot = coo_minus('bot', BACKBONE_X, c4y)
    nodes += [Top, C2, OH2, H2, C3, Bot]
    bonds += [v_bond(Top, C2), h_bond(OH2, C2), h_bond(C2, H2), v_bond(C2, C3), v_bond(C3, Bot)]
    return build_svg('Malate', nodes, bonds)

# ─── MOLECULE REGISTRY ────────────────────────────────────────────────────────

molecules = [
    # Sugars — Fischer projections
    ('glucose-fischer.svg',
     make_aldohexose('D-Glucose', ('H','OH'),('HO','H'),('H','OH'),('H','OH'))),
    ('galactose-fischer.svg',
     make_aldohexose('D-Galactose', ('H','OH'),('HO','H'),('HO','H'),('H','OH'))),
    ('mannose-fischer.svg',
     make_aldohexose('D-Mannose', ('HO','H'),('HO','H'),('H','OH'),('H','OH'))),
    ('ribose-fischer.svg',
     make_aldopentose('D-Ribose', ('H','OH'),('H','OH'),('H','OH'))),
    ('deoxyribose-fischer.svg',
     make_aldopentose('D-2-Deoxyribose', ('H','H'),('H','OH'),('H','OH'))),
    ('fructose-fischer.svg',             make_fructose()),
    ('glucose-6-phosphate-fischer.svg',  make_g6p()),
    ('fructose-6-phosphate-fischer.svg', make_f6p()),
    ('fructose-16bp-fischer.svg',        make_f16bp()),

    # Glycolysis intermediates
    ('dhap-structural.svg',           make_dhap()),
    ('g3p-structural.svg',            make_g3p()),
    ('13bpg-structural.svg',          make_13bpg()),
    ('3pg-structural.svg',            make_3pg()),
    ('2pg-structural.svg',            make_2pg()),
    ('pep-structural.svg',            make_pep()),
    ('pyruvate-structural.svg',       make_pyruvate()),
    ('lactate-structural.svg',        make_lactate()),

    # TCA cycle intermediates
    ('oxaloacetate-structural.svg',        make_oxaloacetate()),
    ('acetyl-coa-structural.svg',          make_acetyl_coa()),
    ('citrate-structural.svg',             make_citrate()),
    ('isocitrate-structural.svg',          make_isocitrate()),
    ('alpha-ketoglutarate-structural.svg', make_alpha_ketoglutarate()),
    ('succinyl-coa-structural.svg',        make_succinyl_coa()),
    ('succinate-structural.svg',           make_succinate()),
    ('fumarate-structural.svg',            make_fumarate()),
    ('malate-structural.svg',              make_malate()),
]

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for filename, svg in molecules:
        path = os.path.join(OUTPUT_DIR, filename)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(svg)
        print(f'Written: {path}')
    print(f'\nDone. {len(molecules)} files written to {OUTPUT_DIR}/')

if __name__ == '__main__':
    main()