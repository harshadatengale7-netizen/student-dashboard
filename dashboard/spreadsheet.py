"""
CSV and Excel (.xlsx) import/export utilities.
Uses openpyxl automatically if installed, and includes a clean pure-Python
ZIP/XML (.xlsx) reader/writer fallback using defusedxml so Excel works everywhere!
"""
import csv
import io
import zipfile
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

try:
    from defusedxml import ElementTree as SafeET
except ImportError:
    SafeET = ET

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

from .models import MarksAuditLog, Student, StudentTestResult, Subject, SubjectMarks


def _col_letter(idx):
    """0-indexed column number -> Excel column letters (A, B, ..., AA)."""
    letters = ''
    n = idx + 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def _col_index(ref):
    """Excel cell reference like 'C12' -> 0-indexed column index."""
    col = 0
    for ch in ref:
        if ch.isalpha():
            col = col * 26 + (ord(ch.upper()) - 64)
        else:
            break
    return max(0, col - 1)


def generate_xlsx_bytes(sheet_title, headers, rows):
    """Generate a valid .xlsx workbook in memory."""
    if HAS_OPENPYXL:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = (sheet_title or 'Sheet1')[:31]
        ws.append(headers)
        for row in rows:
            ws.append(row)
        # Auto-fit approximate column widths
        for col_idx, header in enumerate(headers, start=1):
            max_len = len(str(header))
            for r in rows[:200]:
                if col_idx - 1 < len(r) and r[col_idx - 1] is not None:
                    max_len = max(max_len, len(str(r[col_idx - 1])))
            ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = min(max_len + 4, 38)
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    # Pure-Python OOXML .xlsx writer
    safe_title = xml_escape((sheet_title or 'Sheet1')[:31])
    sheet_rows_xml = []

    all_rows = [headers] + list(rows)
    for r_idx, row in enumerate(all_rows, start=1):
        cells_xml = []
        style_attr = ' s="1"' if r_idx == 1 else ''
        for c_idx, val in enumerate(row):
            if val is None or val == '':
                continue
            ref = f'{_col_letter(c_idx)}{r_idx}'
            if isinstance(val, bool):
                v_str = '1' if val else '0'
                cells_xml.append(f'<c r="{ref}" t="b"{style_attr}><v>{v_str}</v></c>')
            elif isinstance(val, (int, float, Decimal)):
                cells_xml.append(f'<c r="{ref}"{style_attr}><v>{val}</v></c>')
            else:
                text = xml_escape(str(val))
                cells_xml.append(
                    f'<c r="{ref}" t="inlineStr"{style_attr}><is><t xml:space="preserve">{text}</t></is></c>'
                )
        sheet_rows_xml.append(f'<row r="{r_idx}">{"".join(cells_xml)}</row>')

    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<sheetViews><sheetView workbookViewId="0"/></sheetViews>'
        f'<sheetData>{"".join(sheet_rows_xml)}</sheetData>'
        '</worksheet>'
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
        '</fonts>'
        '<fills count="3">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF1D4ED8"/></patternFill></fill>'
        '</fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
        '</cellXfs>'
        '</styleSheet>'
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets><sheet name="{safe_title}" sheetId="1" r:id="rId1"/></sheets>'
        '</workbook>'
    )
    wb_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '</Relationships>'
    )
    root_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>'
    )
    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '</Types>'
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('[Content_Types].xml', content_types_xml)
        zf.writestr('_rels/.rels', root_rels_xml)
        zf.writestr('xl/workbook.xml', workbook_xml)
        zf.writestr('xl/_rels/workbook.xml.rels', wb_rels_xml)
        zf.writestr('xl/styles.xml', styles_xml)
        zf.writestr('xl/worksheets/sheet1.xml', sheet_xml)
    return buf.getvalue()


def generate_csv_bytes(headers, rows):
    """Generate UTF-8 with BOM CSV so Excel opens Marathi Unicode cleanly."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for row in rows:
        writer.writerow(['' if v is None else v for v in row])
    return buf.getvalue().encode('utf-8-sig')


def read_tabular_file(uploaded_file):
    """
    Read rows from an uploaded .csv or .xlsx file.
    Returns (headers: list[str], rows: list[list[str]]).
    """
    filename = (uploaded_file.name or '').lower()
    raw = uploaded_file.read()

    if filename.endswith('.csv'):
        text = None
        for enc in ('utf-8-sig', 'utf-8', 'cp1252', 'latin-1'):
            try:
                text = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            raise ValueError('Could not decode CSV file encoding.')
        reader = csv.reader(io.StringIO(text))
        all_rows = [row for row in reader if any(str(c).strip() for c in row)]
        if not all_rows:
            return [], []
        return [str(h).strip() for h in all_rows[0]], all_rows[1:]

    if filename.endswith('.xlsx'):
        if HAS_OPENPYXL:
            wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
            ws = wb.active
            all_rows = []
            for row in ws.iter_rows(values_only=True):
                str_row = ['' if c is None else str(c).strip() for c in row]
                if any(str_row):
                    all_rows.append(str_row)
            if not all_rows:
                return [], []
            return all_rows[0], all_rows[1:]

        # Pure-Python OOXML .xlsx reader (uses defusedxml for safety)
        ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        with zipfile.ZipFile(io.BytesIO(raw), 'r') as zf:
            shared_strings = []
            if 'xl/sharedStrings.xml' in zf.namelist():
                ss_root = SafeET.fromstring(zf.read('xl/sharedStrings.xml'))
                for si in ss_root.findall('m:si', ns):
                    parts = [t.text or '' for t in si.findall('.//m:t', ns)]
                    shared_strings.append(''.join(parts))

            sheet_name = 'xl/worksheets/sheet1.xml'
            if sheet_name not in zf.namelist():
                candidates = [n for n in zf.namelist() if n.startswith('xl/worksheets/sheet') and n.endswith('.xml')]
                if not candidates:
                    raise ValueError('No worksheet found inside .xlsx file.')
                sheet_name = sorted(candidates)[0]

            root = SafeET.fromstring(zf.read(sheet_name))
            all_rows = []
            for row_el in root.findall('.//m:sheetData/m:row', ns):
                cell_dict = {}
                max_col = -1
                for c_el in row_el.findall('m:c', ns):
                    ref = c_el.get('r', '')
                    c_idx = _col_index(ref) if ref else (max_col + 1)
                    max_col = max(max_col, c_idx)
                    c_type = c_el.get('t', '')
                    val = ''
                    if c_type == 's':
                        v_el = c_el.find('m:v', ns)
                        if v_el is not None and v_el.text is not None:
                            s_idx = int(v_el.text)
                            val = shared_strings[s_idx] if s_idx < len(shared_strings) else ''
                    elif c_type == 'inlineStr':
                        parts = [t.text or '' for t in c_el.findall('.//m:t', ns)]
                        val = ''.join(parts)
                    else:
                        v_el = c_el.find('m:v', ns)
                        if v_el is not None and v_el.text is not None:
                            val = v_el.text
                    cell_dict[c_idx] = str(val).strip()

                if max_col >= 0:
                    row_vals = [cell_dict.get(i, '') for i in range(max_col + 1)]
                    if any(row_vals):
                        all_rows.append(row_vals)
            if not all_rows:
                return [], []
            return all_rows[0], all_rows[1:]

    raise ValueError('Unsupported file format. Please upload .csv or .xlsx.')


def _normalize_header(h):
    return ''.join(ch for ch in str(h).lower() if ch.isalnum())


def build_marks_template_data(practice_test):
    """Return (headers, rows) for a downloadable blank/prefilled marks import template."""
    config_map = practice_test.get_subject_config_map()
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    headers = ['Roll Number', 'Student Name']
    for subj in subjects:
        cfg = config_map[subj.id]
        max_val = int(cfg.max_marks) if cfg.max_marks == int(cfg.max_marks) else float(cfg.max_marks)
        headers.append(f'{subj.code} ({max_val})')

    students = Student.objects.filter(
        school=practice_test.school,
        academic_year=practice_test.academic_year,
        is_active=True,
    ).order_by('roll_number')

    existing_results = {
        r.student_id: {m.subject_id: m for m in r.subject_marks.all()}
        for r in StudentTestResult.objects.filter(practice_test=practice_test).prefetch_related('subject_marks')
    }

    rows = []
    for st in students:
        row = [st.roll_number, st.full_name]
        st_marks = existing_results.get(st.id, {})
        for subj in subjects:
            m = st_marks.get(subj.id)
            if not m or m.status == SubjectMarks.STATUS_PENDING:
                row.append('')
            elif m.status == SubjectMarks.STATUS_ABSENT:
                row.append('AB')
            else:
                val = m.marks_obtained
                row.append(int(val) if val == int(val) else float(val))
        rows.append(row)
    return headers, rows


def import_marks_for_test(practice_test, uploaded_file, user):
    """
    Parse and validate CSV/XLSX marks for a given PracticeTest.
    Returns dict: {'updated': int, 'errors': list[str], 'students_affected': int}.
    Never converts missing/blank values to zero!
    """
    headers, rows = read_tabular_file(uploaded_file)
    if not headers:
        return {'updated': 0, 'errors': ['The uploaded file is empty.'], 'students_affected': 0}

    norm_headers = [_normalize_header(h) for h in headers]

    # Find roll number column
    roll_idx = None
    for idx, nh in enumerate(norm_headers):
        if nh in ('rollnumber', 'rollno', 'roll', 'hajarikramank', 'क्र', 'हजेरीक्रमांक'):
            roll_idx = idx
            break
    if roll_idx is None:
        return {'updated': 0, 'errors': ['Missing required column: "Roll Number".'], 'students_affected': 0}

    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    config_map = practice_test.get_subject_config_map()

    # Map subject columns by code or English/Marathi name prefix
    subject_col_map = {}
    for subj in subjects:
        aliases = {
            _normalize_header(subj.code),
            _normalize_header(subj.name_en),
            _normalize_header(subj.short_name_en),
            _normalize_header(subj.name_mr),
            _normalize_header(subj.short_name_mr),
        }
        for idx, nh in enumerate(norm_headers):
            if nh in aliases or any(nh.startswith(a) and a for a in aliases):
                if subj.id not in subject_col_map:
                    subject_col_map[subj.id] = idx
                    break

    if not subject_col_map:
        return {'updated': 0, 'errors': ['No matching SSC subject columns found in the file.'], 'students_affected': 0}

    students_by_roll = {
        s.roll_number: s
        for s in Student.objects.filter(
            school=practice_test.school,
            academic_year=practice_test.academic_year,
            is_active=True,
        )
    }

    errors = []
    updated_count = 0
    affected_students = set()

    for line_no, row in enumerate(rows, start=2):
        raw_roll = row[roll_idx].strip() if roll_idx < len(row) else ''
        if not raw_roll:
            continue
        try:
            roll_num = int(float(raw_roll))
        except ValueError:
            errors.append(f'Row {line_no}: Invalid roll number "{raw_roll}".')
            continue

        student = students_by_roll.get(roll_num)
        if not student:
            errors.append(f'Row {line_no}: Student with roll number {roll_num} not found.')
            continue

        result_obj, _ = StudentTestResult.objects.get_or_create(
            student=student,
            practice_test=practice_test,
            defaults={'max_total': practice_test.total_max_marks, 'is_locked': practice_test.is_locked},
        )
        student_changed = False

        for subj in subjects:
            col_idx = subject_col_map.get(subj.id)
            if col_idx is None:
                continue
            raw_val = row[col_idx].strip() if col_idx < len(row) else ''
            cfg = config_map[subj.id]

            if raw_val == '' or raw_val in ('-', '—'):
                new_status = SubjectMarks.STATUS_PENDING
                new_marks = None
            elif raw_val.upper() in ('AB', 'ABSENT', 'A', 'गैरहजर', 'अनुपस्थित'):
                new_status = SubjectMarks.STATUS_ABSENT
                new_marks = None
            else:
                try:
                    num = Decimal(raw_val)
                except InvalidOperation:
                    errors.append(f'Row {line_no} ({subj.name_en}): Invalid mark "{raw_val}". Use a number or AB.')
                    continue
                if num < Decimal('0'):
                    errors.append(f'Row {line_no} ({subj.name_en}): Negative mark ({num:g}) is not allowed.')
                    continue
                if num > cfg.max_marks:
                    errors.append(
                        f'Row {line_no} ({subj.name_en}): Mark {num:g} exceeds maximum {cfg.max_marks:g}.'
                    )
                    continue
                new_status = SubjectMarks.STATUS_EVALUATED
                new_marks = num.quantize(Decimal('0.01'))

            mark_obj = SubjectMarks.objects.filter(result=result_obj, subject=subj).first()
            if mark_obj:
                if (
                    mark_obj.marks_obtained != new_marks
                    or mark_obj.status != new_status
                    or mark_obj.max_marks != cfg.max_marks
                ):
                    old_marks = mark_obj.marks_obtained
                    old_status = mark_obj.status
                    mark_obj.marks_obtained = new_marks
                    mark_obj.max_marks = cfg.max_marks
                    mark_obj.status = new_status
                    mark_obj.entered_by = user
                    mark_obj.save()
                    MarksAuditLog.objects.create(
                        subject_mark=mark_obj,
                        student=student,
                        practice_test=practice_test,
                        subject=subj,
                        action='import',
                        old_marks=old_marks,
                        new_marks=new_marks,
                        old_status=old_status,
                        new_status=new_status,
                        changed_by=user,
                        note=f'Imported from {uploaded_file.name}',
                    )
                    updated_count += 1
                    student_changed = True
            else:
                mark_obj = SubjectMarks.objects.create(
                    result=result_obj,
                    subject=subj,
                    marks_obtained=new_marks,
                    max_marks=cfg.max_marks,
                    status=new_status,
                    entered_by=user,
                )
                if new_status != SubjectMarks.STATUS_PENDING:
                    MarksAuditLog.objects.create(
                        subject_mark=mark_obj,
                        student=student,
                        practice_test=practice_test,
                        subject=subj,
                        action='import',
                        old_marks=None,
                        new_marks=new_marks,
                        old_status='',
                        new_status=new_status,
                        changed_by=user,
                        note=f'Imported from {uploaded_file.name}',
                    )
                    updated_count += 1
                student_changed = True

        if student_changed:
            result_obj.recalculate(save=True)
            affected_students.add(student.id)

    return {
        'updated': updated_count,
        'errors': errors,
        'students_affected': len(affected_students),
    }
