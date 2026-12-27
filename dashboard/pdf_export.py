"""
Server-side PDF generation with FULL Marathi (Devanagari) shaping and vector SVG charts.
Uses headless Microsoft Edge or Google Chrome (installed on Windows) so Devanagari
conjuncts render accurately with Nirmala UI / Noto Sans Devanagari — completely offline!
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape


def find_chromium_executable():
    candidates = [
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    for name in ('msedge', 'google-chrome', 'chromium', 'chromium-browser', 'chrome'):
        found = shutil.which(name)
        if found:
            return found
    return None


def render_html_to_pdf_bytes(html_content):
    """
    Convert self-contained HTML string to PDF bytes using headless Edge/Chrome.
    Returns bytes on success, or None if no headless browser is available or fails.
    """
    browser = find_chromium_executable()
    if not browser:
        return None

    with tempfile.TemporaryDirectory(prefix='ssc_pdf_') as tmpdir:
        html_path = Path(tmpdir) / 'report.html'
        pdf_path = Path(tmpdir) / 'report.pdf'
        profile_dir = Path(tmpdir) / 'profile'
        profile_dir.mkdir(exist_ok=True)
        html_path.write_text(html_content, encoding='utf-8')

        cmd = [
            browser,
            '--headless=new',
            '--disable-gpu',
            '--no-sandbox',
            '--disable-software-rasterizer',
            '--disable-dev-shm-usage',
            f'--user-data-dir={profile_dir}',
            '--no-pdf-header-footer',
            '--run-all-compositor-stages-before-draw',
            f'--print-to-pdf={pdf_path}',
            html_path.as_uri(),
        ]
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=30, check=False)
            if proc.returncode == 0 and pdf_path.exists() and pdf_path.stat().st_size > 500:
                return pdf_path.read_bytes()
        except (subprocess.SubprocessError, OSError):
            # Fallback to older --headless flag
            cmd[1] = '--headless'
            try:
                proc = subprocess.run(cmd, capture_output=True, timeout=30, check=False)
                if proc.returncode == 0 and pdf_path.exists() and pdf_path.stat().st_size > 500:
                    return pdf_path.read_bytes()
            except (subprocess.SubprocessError, OSError):
                return None
    return None


def build_line_chart_svg(labels, values, target_pct=60.0, width=540, height=205, color='#1d4ed8'):
    """Build a crisp inline SVG line chart for test-wise percentage trend."""
    pad_l, pad_r, pad_t, pad_b = 42, 18, 18, 42
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    def y_pos(pct):
        clamped = max(0.0, min(100.0, float(pct)))
        return pad_t + plot_h - (clamped / 100.0) * plot_h

    n = max(len(labels), 1)
    step = plot_w / max(n - 1, 1) if n > 1 else plot_w / 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" style="max-width:{width}px;display:block;">',
        '<rect width="100%" height="100%" fill="#f8fafc" rx="8"/>',
    ]

    # Grid lines
    for tick in (0, 25, 50, 75, 100):
        yt = y_pos(tick)
        parts.append(f'<line x1="{pad_l}" y1="{yt:.1f}" x2="{width - pad_r}" y2="{yt:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{pad_l - 8}" y="{yt + 4:.1f}" font-size="10" fill="#64748b" text-anchor="end">{tick}%</text>')

    # Target line
    ty = y_pos(target_pct)
    parts.append(
        f'<line x1="{pad_l}" y1="{ty:.1f}" x2="{width - pad_r}" y2="{ty:.1f}" stroke="#10b981" stroke-width="1.4" stroke-dasharray="4,3"/>'
    )

    # Data points
    pts = []
    for i, val in enumerate(values):
        x = pad_l + (plot_w / 2 if n == 1 else i * step)
        label_short = xml_escape(str(labels[i]))
        if len(label_short) > 12:
            label_short = label_short.replace('Practice ', '').replace('सराव ', '')
        parts.append(
            f'<text x="{x:.1f}" y="{height - 14}" font-size="9.5" fill="#475569" text-anchor="middle">{label_short}</text>'
        )
        if val is not None:
            y = y_pos(val)
            pts.append((x, y, float(val)))

    if len(pts) >= 2:
        poly_pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y, _ in pts)
        area_pts = f'{pts[0][0]:.1f},{y_pos(0):.1f} {poly_pts} {pts[-1][0]:.1f},{y_pos(0):.1f}'
        parts.append(f'<polygon points="{area_pts}" fill="{color}" fill-opacity="0.10"/>')
        parts.append(f'<polyline points="{poly_pts}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>')

    for x, y, v in pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#ffffff" stroke="{color}" stroke-width="2.2"/>')
        label_y = max(pad_t + 10, y - 9)
        parts.append(f'<text x="{x:.1f}" y="{label_y:.1f}" font-size="9.5" font-weight="bold" fill="#0f172a" text-anchor="middle">{v:.1f}%</text>')

    parts.append('</svg>')
    return ''.join(parts)


def build_bar_chart_svg(labels, values, width=540, height=205, target_pct=60.0):
    """Build a crisp inline SVG vertical bar chart for subject-wise percentages."""
    pad_l, pad_r, pad_t, pad_b = 40, 14, 18, 48
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    def y_pos(pct):
        clamped = max(0.0, min(100.0, float(pct)))
        return pad_t + plot_h - (clamped / 100.0) * plot_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" style="max-width:{width}px;display:block;">',
        '<rect width="100%" height="100%" fill="#f8fafc" rx="8"/>',
    ]

    for tick in (0, 25, 50, 75, 100):
        yt = y_pos(tick)
        parts.append(f'<line x1="{pad_l}" y1="{yt:.1f}" x2="{width - pad_r}" y2="{yt:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{pad_l - 6}" y="{yt + 4:.1f}" font-size="10" fill="#64748b" text-anchor="end">{tick}%</text>')

    n = max(len(labels), 1)
    slot_w = plot_w / n
    bar_w = min(30, slot_w * 0.58)

    for i, label in enumerate(labels):
        cx = pad_l + i * slot_w + slot_w / 2
        val = values[i]
        safe_lbl = xml_escape(str(label))
        parts.append(f'<text x="{cx:.1f}" y="{height - 18}" font-size="9" fill="#334155" text-anchor="middle">{safe_lbl}</text>')
        if val is not None:
            v = float(val)
            bar_h = (max(0.0, min(100.0, v)) / 100.0) * plot_h
            yt = y_pos(v)
            fill = '#059669' if v >= 75 else ('#2563eb' if v >= target_pct else ('#d97706' if v >= 45 else '#dc2626'))
            parts.append(
                f'<rect x="{cx - bar_w / 2:.1f}" y="{yt:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="4" fill="{fill}"/>'
            )
            parts.append(
                f'<text x="{cx:.1f}" y="{max(pad_t + 9, yt - 5):.1f}" font-size="8.5" font-weight="bold" fill="#0f172a" text-anchor="middle">{v:.0f}%</text>'
            )

    ty = y_pos(target_pct)
    parts.append(
        f'<line x1="{pad_l}" y1="{ty:.1f}" x2="{width - pad_r}" y2="{ty:.1f}" stroke="#059669" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )
    parts.append('</svg>')
    return ''.join(parts)
