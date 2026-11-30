"""Utilidades para escribir la memoria sobre la plantilla DOCX del profesor (python-docx)."""
from __future__ import annotations

import copy
import re
from pathlib import Path

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = 'Calibri'
CODE_FONT = 'Consolas'
BULLET_NUM_ID = 90


def setup_styles(doc) -> None:
    normal = doc.styles['Normal']
    # La plantilla marca «Normal» con nivel de esquema 1: cualquier párrafo acabaría en el índice.
    for lvl in normal.element.xpath('./w:pPr/w:outlineLvl'):
        lvl.getparent().remove(lvl)
    normal.font.name = FONT
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for name, size, before, after in (('Heading 1', 14, 18, 8), ('Heading 2', 12.5, 14, 6), ('Heading 3', 11.5, 10, 4)):
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
        rpr = st.element.get_or_add_rPr()
        fonts = rpr.find(qn('w:rFonts'))
        if fonts is None:
            fonts = OxmlElement('w:rFonts')
            rpr.append(fonts)
        for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            fonts.set(qn(attr), FONT)
        for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
            fonts.attrib.pop(qn(attr), None)
        ppr = st.element.get_or_add_pPr()
        for old in ppr.xpath('./w:outlineLvl'):
            ppr.remove(old)
        ol = OxmlElement('w:outlineLvl')
        ol.set(qn('w:val'), str(int(name[-1]) - 1))
        ppr.append(ol)
        pf = st.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = True
    _add_bullet_numbering(doc)


def _add_bullet_numbering(doc) -> None:
    numbering = doc.part.numbering_part.element
    abstract = OxmlElement('w:abstractNum')
    abstract.set(qn('w:abstractNumId'), str(BULLET_NUM_ID))
    for lvl, (char, indent) in enumerate((('•', 540), ('–', 900))):
        l = OxmlElement('w:lvl')
        l.set(qn('w:ilvl'), str(lvl))
        for tag, val in (('w:start', '1'), ('w:numFmt', 'bullet'), ('w:lvlText', char), ('w:lvlJc', 'left')):
            e = OxmlElement(tag)
            e.set(qn('w:val'), val)
            l.append(e)
        ppr = OxmlElement('w:pPr')
        ind = OxmlElement('w:ind')
        ind.set(qn('w:left'), str(indent))
        ind.set(qn('w:hanging'), '270')
        ppr.append(ind)
        l.append(ppr)
        abstract.append(l)
    first_num = numbering.find(qn('w:num'))
    if first_num is not None:
        first_num.addprevious(abstract)
    else:
        numbering.append(abstract)
    num = OxmlElement('w:num')
    num.set(qn('w:numId'), str(BULLET_NUM_ID))
    an = OxmlElement('w:abstractNumId')
    an.set(qn('w:val'), str(BULLET_NUM_ID))
    num.append(an)
    numbering.append(num)


_INLINE = re.compile(r'(\*\*.+?\*\*|`.+?`|_.+?_)')
_URL = re.compile(r'(https?://[^\s)»"<>`]+[^\s)»"<>`.,;:])')
LINK_COLOR = RGBColor(0x05, 0x63, 0xC1)


def _add_hyperlink(par, url: str, text: str):
    """Hipervínculo externo real (clicable en Word y en el PDF exportado)."""
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.text.run import Run

    r_id = par.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), r_id)
    r = OxmlElement('w:r')
    link.append(r)
    par._p.append(link)
    run = Run(r, par)
    run.text = text
    run.font.color.rgb = LINK_COLOR
    run.font.underline = True
    return run


def _add_text(par, text: str):
    """Añade texto convirtiendo las URL en hipervínculos; devuelve los runs creados."""
    runs = []
    for chunk in _URL.split(text):
        if not chunk:
            continue
        runs.append(_add_hyperlink(par, chunk, chunk) if _URL.fullmatch(chunk) else par.add_run(chunk))
    return runs


def add_inline(par, text: str, size: float | None = None) -> None:
    """Markdown mínimo: **negrita**, `código`, _cursiva_. Las URL se convierten en enlaces."""
    for part in _INLINE.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            runs = _add_text(par, part[2:-2])
            for run in runs:
                run.bold = True
        elif part.startswith('`') and part.endswith('`'):
            for run in _add_text(par, part[1:-1]):
                run.font.name = CODE_FONT
                run.font.size = Pt((size or 11) - 1.5)
                if run.font.color.rgb != LINK_COLOR:
                    run.font.color.rgb = RGBColor(0x9C, 0x1C, 0x4F)
            continue
        elif part.startswith('_') and part.endswith('_') and len(part) > 2:
            runs = _add_text(par, part[1:-1])
            for run in runs:
                run.italic = True
        else:
            runs = _add_text(par, part)
        if size:
            for run in runs:
                run.font.size = Pt(size)


class Writer:
    def __init__(self, doc, root: Path):
        self.doc = doc
        self.root = root
        self.fig = 0
        self.tab = 0

    # --- texto ---
    def h1(self, text):
        self.doc.add_paragraph(text, style='Heading 1')

    def h2(self, text):
        self.doc.add_paragraph(text, style='Heading 2')

    def h3(self, text):
        self.doc.add_paragraph(text, style='Heading 3')

    def p(self, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, italic=False):
        par = self.doc.add_paragraph()
        par.alignment = align
        add_inline(par, text, size)
        if italic:
            for r in par.runs:
                r.italic = True
        return par

    def bullets(self, items, level=0):
        for item in items:
            par = self.doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            ppr = par._p.get_or_add_pPr()
            numpr = OxmlElement('w:numPr')
            ilvl = OxmlElement('w:ilvl')
            ilvl.set(qn('w:val'), str(level))
            nid = OxmlElement('w:numId')
            nid.set(qn('w:val'), str(BULLET_NUM_ID))
            numpr.append(ilvl)
            numpr.append(nid)
            ppr.append(numpr)
            par.paragraph_format.space_after = Pt(3)
            add_inline(par, item)

    def quote(self, text):
        par = self.p(text)
        par.paragraph_format.left_indent = Cm(1)
        par.paragraph_format.right_indent = Cm(0.5)
        _shade(par, 'EEF2F7')
        _border_left(par, '1F4E8C')
        return par

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # --- código ---
    def code(self, caption: str, text: str, lang: str = 'TypeScript'):
        cap = self.doc.add_paragraph()
        cap.paragraph_format.keep_with_next = True
        cap.paragraph_format.space_after = Pt(2)
        r = cap.add_run('Código fuente: ')
        r.bold = True
        r.font.size = Pt(10)
        add_inline(cap, caption, 10)
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT  # con justificado, Word estira las líneas que acaban en salto
        par.paragraph_format.space_after = Pt(10)
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.left_indent = Cm(0.2)
        _shade(par, 'F3F4F6')
        lines = text.rstrip('\n').split('\n')
        label = par.add_run(lang)
        label.font.size = Pt(7.5)
        label.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)
        label.add_break()
        for i, line in enumerate(lines):
            run = par.add_run(line.replace('\t', '  '))
            run.font.name = CODE_FONT
            run._element.rPr.rFonts.set(qn('w:hAnsi'), CODE_FONT)
            run.font.size = Pt(8)
            if i < len(lines) - 1:
                run.add_break()

    def code_file(self, caption: str, rel: str, start: int | None = None, end: int | None = None, lang='TypeScript'):
        lines = (self.root / rel).read_text(encoding='utf-8').replace('\r', '').split('\n')
        chunk = lines[(start or 1) - 1 : end]
        self.code(f'{caption} (`{rel}`)', '\n'.join(chunk), lang)

    # --- figuras y tablas ---
    def figure(self, rel: str, caption: str, width_cm: float = 15.0):
        self.fig += 1
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(str(self.root / rel), width=Cm(width_cm))
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f'Figura {self.fig}. ')
        r.bold = True
        r.font.size = Pt(9.5)
        add_inline(cap, caption, 9.5)
        for run in cap.runs[1:]:
            run.italic = True

    def figures_row(self, items: list[tuple[str, str]], width_cm: float = 7.2):
        """Dos o tres capturas móviles en una fila (tabla sin bordes)."""
        table = self.doc.add_table(rows=2, cols=len(items))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, (rel, caption) in enumerate(items):
            self.fig += 1
            c0 = table.cell(0, i).paragraphs[0]
            c0.alignment = WD_ALIGN_PARAGRAPH.CENTER
            c0.add_run().add_picture(str(self.root / rel), width=Cm(width_cm))
            c1 = table.cell(1, i).paragraphs[0]
            c1.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = c1.add_run(f'Figura {self.fig}. ')
            r.bold = True
            r.font.size = Pt(9)
            add_inline(c1, caption, 9)
            for run in c1.runs[1:]:
                run.italic = True
        self.doc.add_paragraph()

    def table(self, header: list[str], rows: list[list[str]], widths_cm: list[float], caption: str | None = None, size=9):
        if caption:
            self.tab += 1
            cap = self.doc.add_paragraph()
            cap.paragraph_format.keep_with_next = True
            r = cap.add_run(f'Tabla {self.tab}. ')
            r.bold = True
            r.font.size = Pt(9.5)
            add_inline(cap, caption, 9.5)
            for run in cap.runs[1:]:
                run.italic = True
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _table_borders(t)
        for j, h in enumerate(header):
            cell = t.cell(0, j)
            cell.width = Cm(widths_cm[j])
            par = cell.paragraphs[0]
            run = par.add_run(h)
            run.bold = True
            run.font.size = Pt(size)
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            _cell_shade(cell, '1F2A44')
        _repeat_header(t.rows[0])
        for i, row in enumerate(rows, start=1):
            for j, val in enumerate(row):
                cell = t.cell(i, j)
                cell.width = Cm(widths_cm[j])
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                add_inline(par, val, size)
                if i % 2 == 0:
                    _cell_shade(cell, 'F3F5F9')
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def toc(self):
        par = self.doc.add_paragraph()
        run = par.add_run()
        for tag, text in (('begin', None), (None, 'TOC \\o "1-3" \\h \\z \\u'), ('separate', None), (None, None), ('end', None)):
            if tag:
                fld = OxmlElement('w:fldChar')
                fld.set(qn('w:fldCharType'), tag)
                run._r.append(fld)
            elif text:
                instr = OxmlElement('w:instrText')
                instr.set(qn('xml:space'), 'preserve')
                instr.text = text
                run._r.append(instr)
            else:
                t = OxmlElement('w:t')
                t.text = 'Índice: se actualiza al abrir el documento.'
                run._r.append(t)

    def bibliography(self, entries: list[str]):
        for e in entries:
            par = self.doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            par.paragraph_format.left_indent = Cm(1.27)
            par.paragraph_format.first_line_indent = Cm(-1.27)  # sangría francesa
            par.paragraph_format.space_after = Pt(6)
            add_inline(par, e)


def _shade(par, color):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    ppr.append(shd)


def _border_left(par, color):
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    for k, v in (('w:val', 'single'), ('w:sz', '18'), ('w:space', '8'), ('w:color', color)):
        left.set(qn(k), v)
    bdr.append(left)
    ppr.append(bdr)


def _cell_shade(cell, color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tcpr.append(shd)


def _table_borders(table):
    tblpr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{edge}')
        for k, v in (('w:val', 'single'), ('w:sz', '4'), ('w:space', '0'), ('w:color', 'B8C0CC')):
            e.set(qn(k), v)
        borders.append(e)
    tblpr.append(borders)


def _repeat_header(row):
    trpr = row._tr.get_or_add_trPr()
    h = OxmlElement('w:tblHeader')
    h.set(qn('w:val'), 'true')
    trpr.append(h)


def set_paragraph_text(par, text):
    """Sustituye el texto conservando el formato del primer run de la plantilla."""
    runs = par.runs
    if not runs:
        par.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def clone_paragraph_after(par, text):
    new = copy.deepcopy(par._p)
    par._p.addnext(new)
    from docx.text.paragraph import Paragraph

    p2 = Paragraph(new, par._parent)
    set_paragraph_text(p2, text)
    return p2
