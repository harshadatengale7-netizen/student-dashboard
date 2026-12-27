/* =====================================================================
   Real-Time Live Marks Entry Sheet
   Instant auto-save, keyboard navigation (Enter/Arrows), inline student
   name editing, teacher name attribution, live KPIs, Chart.js histogram,
   and multi-tab polling sync.
   ===================================================================== */

(function () {
  const cfg = window.LIVE_MARKS_CONFIG;
  if (!cfg) return;

  const initialEl = document.getElementById('liveInitialPayload');
  const subjectsEl = document.getElementById('liveSubjectsData');
  let state = initialEl ? JSON.parse(initialEl.textContent) : null;
  const subjects = subjectsEl ? JSON.parse(subjectsEl.textContent) : [];
  const subjectById = {};
  subjects.forEach((s) => {
    subjectById[String(s.id)] = s;
  });

  const isAllMode = cfg.mode === 'all';
  const activeSubject = isAllMode ? null : subjectById[String(cfg.mode)];

  const tbody = document.getElementById('liveTableBody');
  const teacherNameInput = document.getElementById('liveTeacherNameInput');
  const saveTeacherBtn = document.getElementById('saveTeacherNameBtn');
  const updateProfileChk = document.getElementById('updateTeacherProfileChk');
  const teacherNameStatus = document.getElementById('teacherNameStatus');
  const searchInput = document.getElementById('liveSearchInput');
  const statusFilter = document.getElementById('liveStatusFilter');
  const subjectSelect = document.getElementById('liveSubjectSelect');
  const divisionSelect = document.getElementById('liveDivisionSelect');
  const lastSyncEl = document.getElementById('liveLastSync');
  const statusPill = document.getElementById('liveStatusPill');
  const activityFeed = document.getElementById('liveActivityFeed');

  const inFlightKeys = new Set();
  const debounceTimers = new Map();
  let lastFocusedKey = null;
  let distChart = null;

  function getCsrfToken() {
    const inp = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (inp && inp.value) return inp.value;
    const match = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : '';
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatTimeNow() {
    const d = new Date();
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }

  function showLastSync(isError) {
    if (!lastSyncEl) return;
    if (isError) {
      statusPill && statusPill.classList.add('is-error');
      lastSyncEl.textContent = `${cfg.labels.syncError}`;
    } else {
      statusPill && statusPill.classList.remove('is-error');
      lastSyncEl.textContent = `${cfg.labels.lastSynced}: ${formatTimeNow()}`;
    }
  }

  // Update header max marks label in single-subject mode
  const singleSubjMaxLabel = document.getElementById('singleSubjMaxLabel');
  if (singleSubjMaxLabel && activeSubject) {
    singleSubjMaxLabel.textContent = `(/ ${activeSubject.max_display})`;
  }

  // Save Teacher Name
  async function saveTeacherName(silent) {
    const name = (teacherNameInput.value || '').trim();
    if (!name) {
      if (!silent) {
        teacherNameStatus.className = 'small fw-semibold mt-1 text-danger';
        teacherNameStatus.textContent = cfg.labels.teacherRequired;
      }
      return false;
    }
    try {
      const resp = await fetch(cfg.urls.saveTeacherName, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify({
          teacher_name: name,
          update_profile: Boolean(updateProfileChk && updateProfileChk.checked),
        }),
      });
      const data = await resp.json();
      if (data.ok) {
        if (!silent) {
          teacherNameStatus.className = 'small fw-semibold mt-1 text-success';
          teacherNameStatus.textContent = `✓ ${data.message || cfg.labels.teacherSaved}`;
          setTimeout(() => {
            teacherNameStatus.textContent = '';
          }, 3000);
        }
        return true;
      } else {
        teacherNameStatus.className = 'small fw-semibold mt-1 text-danger';
        teacherNameStatus.textContent = data.error || cfg.labels.syncError;
        return false;
      }
    } catch (e) {
      teacherNameStatus.className = 'small fw-semibold mt-1 text-danger';
      teacherNameStatus.textContent = cfg.labels.syncError;
      return false;
    }
  }

  if (saveTeacherBtn) {
    saveTeacherBtn.addEventListener('click', () => saveTeacherName(false));
  }
  if (teacherNameInput) {
    teacherNameInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        saveTeacherName(false);
      }
    });
  }

  // Navigation selectors
  function navigateWithFilters() {
    const params = new URLSearchParams();
    params.set('test', cfg.testId);
    params.set('subject', subjectSelect ? subjectSelect.value : cfg.mode);
    if (divisionSelect && divisionSelect.value) {
      params.set('division', divisionSelect.value);
    }
    window.location.href = `${cfg.urls.page}?${params.toString()}`;
  }
  subjectSelect && subjectSelect.addEventListener('change', navigateWithFilters);
  divisionSelect && divisionSelect.addEventListener('change', navigateWithFilters);

  // Badge helper
  function statusBadgeHtml(status) {
    if (status === 'evaluated') {
      return `<span class="badge bg-success-subtle text-success-emphasis">${escapeHtml(cfg.labels.evaluated)}</span>`;
    }
    if (status === 'absent') {
      return `<span class="badge bg-warning-subtle text-warning-emphasis">${escapeHtml(cfg.labels.absent)}</span>`;
    }
    if (status === 'partial') {
      return `<span class="badge bg-info-subtle text-info-emphasis">${escapeHtml(cfg.labels.partial)}</span>`;
    }
    return `<span class="badge bg-secondary-subtle text-secondary-emphasis">${escapeHtml(cfg.labels.pending)}</span>`;
  }

  // Chart.js Live Histogram
  function updateChart(distribution) {
    const canvas = document.getElementById('liveDistChart');
    if (!canvas || typeof Chart === 'undefined') return;
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const textColor = isDark ? '#cbd5e1' : '#334155';
    const gridColor = isDark ? 'rgba(148,163,184,0.16)' : 'rgba(15,23,42,0.08)';
    const data = distribution || [0, 0, 0, 0, 0];

    if (distChart) {
      distChart.data.datasets[0].data = data;
      distChart.options.scales.x.ticks.color = textColor;
      distChart.options.scales.y.ticks.color = textColor;
      distChart.options.scales.y.grid.color = gridColor;
      distChart.update('none');
      return;
    }

    distChart = new Chart(canvas, {
      type: 'bar',
      data: {
        labels: ['<35%', '35–44%', '45–59%', '60–74%', '75–100%'],
        datasets: [
          {
            label: cfg.lang === 'mr' ? 'विद्यार्थी संख्या' : 'Students',
            data,
            backgroundColor: ['#ef4444', '#f59e0b', '#0ea5e9', '#3b82f6', '#10b981'],
            borderRadius: 8,
            maxBarThickness: 54,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
        },
        scales: {
          x: { ticks: { color: textColor }, grid: { display: false } },
          y: {
            beginAtZero: true,
            ticks: { color: textColor, precision: 0 },
            grid: { color: gridColor },
          },
        },
      },
    });
  }

  window.addEventListener('ssc-theme-changed', () => {
    if (state && state.stats) updateChart(state.stats.distribution);
  });

  // Update KPI Cards
  function updateStats(stats) {
    if (!stats) return;
    const setTxt = (id, v) => {
      const el = document.getElementById(id);
      if (el) el.textContent = v;
    };
    setTxt('kpiTotal', stats.total_students);
    setTxt('kpiEvaluated', stats.evaluated_count);
    setTxt('kpiAbsent', stats.absent_count);
    setTxt('kpiPending', stats.pending_count);

    if (stats.avg_pct !== null && stats.avg_pct !== undefined) {
      setTxt('kpiAvg', !isAllMode && stats.avg_marks !== null ? `${stats.avg_marks} (${stats.avg_pct}%)` : `${stats.avg_pct}%`);
    } else {
      setTxt('kpiAvg', '—');
    }

    if (stats.highest_marks !== null && stats.lowest_marks !== null) {
      setTxt('kpiHighLow', `${stats.highest_marks} / ${stats.lowest_marks}`);
    } else {
      setTxt('kpiHighLow', '—');
    }

    setTxt('kpiPassRate', stats.pass_rate !== null && stats.pass_rate !== undefined ? `${stats.pass_rate}%` : '—');

    const progressBar = document.getElementById('liveProgressBar');
    const progressText = document.getElementById('liveProgressText');
    if (progressBar) progressBar.style.width = `${stats.completion_pct || 0}%`;
    if (progressText) progressText.textContent = `${stats.done_count || 0} / ${stats.total_students || 0} (${stats.completion_pct || 0}%)`;

    updateChart(stats.distribution);
  }

  // Update Activity Feed
  function updateActivityFeed(items) {
    if (!activityFeed) return;
    if (!items || !items.length) {
      activityFeed.innerHTML = `<div class="text-muted small text-center py-4">${escapeHtml(cfg.labels.noActivity)}</div>`;
      return;
    }
    activityFeed.innerHTML = items
      .map((item) => {
        const badgeCls = item.status === 'absent' ? 'bg-warning-subtle text-warning-emphasis' : 'bg-primary-subtle text-primary-emphasis';
        return `
          <div class="live-activity-item">
            <div class="d-flex align-items-center gap-2 overflow-hidden">
              <span class="badge bg-secondary-subtle text-secondary-emphasis">#${escapeHtml(item.roll_number || '?')}</span>
              <div class="text-truncate small">
                <strong>${escapeHtml(item.teacher_name)}</strong>
                <span class="text-muted"> • ${escapeHtml(item.student_name)} (${escapeHtml(item.subject_name)})</span>
              </div>
            </div>
            <div class="d-flex align-items-center gap-2 text-nowrap">
              <span class="badge ${badgeCls}">${escapeHtml(item.value)}</span>
              <span class="text-muted" style="font-size:0.72rem;">${escapeHtml(item.time)}</span>
            </div>
          </div>
        `;
      })
      .join('');
  }

  // Filter matching
  function rowMatchesFilter(row) {
    const q = (searchInput ? searchInput.value : '').trim().toLowerCase();
    const stFilt = statusFilter ? statusFilter.value : 'all';

    if (q) {
      const hay = `${row.roll_number} ${row.display_name || ''} ${row.full_name || ''} ${row.full_name_mr || ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }

    if (stFilt !== 'all') {
      const curStatus = isAllMode
        ? (row.summary ? row.summary.result_status : 'pending')
        : ((row.marks && row.marks[String(activeSubject.id)]) ? row.marks[String(activeSubject.id)].status : 'pending');
      if (curStatus !== stFilt) return false;
    }
    return true;
  }

  function renderTable() {
    if (!tbody || !state) return;
    const rows = state.rows || [];
    const visible = rows.filter(rowMatchesFilter);

    if (!visible.length) {
      tbody.innerHTML = `<tr><td colspan="14" class="text-center text-muted py-4">${escapeHtml(cfg.labels.noData)}</td></tr>`;
      return;
    }

    if (!isAllMode && activeSubject) {
      tbody.innerHTML = visible.map((row) => renderSingleSubjectRow(row)).join('');
    } else {
      tbody.innerHTML = visible.map((row) => renderAllSubjectsRow(row)).join('');
    }
    bindRowEvents();
  }

  function renderSingleSubjectRow(row) {
    const sid = String(activeSubject.id);
    const m = (row.marks && row.marks[sid]) || { value: '', status: 'pending', max_marks: activeSubject.max_marks, updated_by: '', updated_time: '' };
    const pct = (m.status === 'evaluated' && m.value !== '' && activeSubject.max_marks > 0)
      ? `${((parseFloat(m.value) / activeSubject.max_marks) * 100).toFixed(1)}%`
      : '—';
    const isAbs = m.status === 'absent';
    const meta = m.updated_by
      ? `<span class="fw-semibold">${escapeHtml(m.updated_by)}</span>${m.updated_time ? `<div class="text-muted" style="font-size:0.7rem;">${escapeHtml(m.updated_time)}</div>` : ''}`
      : '<span class="text-muted">—</span>';

    return `
      <tr data-student-id="${row.student_id}" data-roll="${row.roll_number}">
        <td class="sticky-col text-center fw-bold">${row.roll_number}</td>
        <td>
          <input type="text"
                 class="inline-name-input"
                 data-student-id="${row.student_id}"
                 value="${escapeHtml(row.display_name)}"
                 placeholder="${escapeHtml(cfg.labels.studentNamePlaceholder || '')}"
                 aria-label="Student name roll ${row.roll_number}">
        </td>
        ${cfg.showDivision ? `<td class="text-center small text-muted">${escapeHtml(row.division)}</td>` : ''}
        <td class="text-center">
          <div class="d-flex flex-column align-items-center">
            <input type="text"
                   class="marks-input live-mark-input ${isAbs ? 'is-absent' : ''}"
                   data-student-id="${row.student_id}"
                   data-subject-id="${activeSubject.id}"
                   data-max="${activeSubject.max_marks}"
                   data-cell-key="${row.student_id}_${activeSubject.id}"
                   value="${escapeHtml(m.value)}"
                   placeholder="—"
                   ${cfg.isLocked ? 'disabled' : ''}
                   inputmode="decimal">
            <span class="cell-save-status" data-status-key="${row.student_id}_${activeSubject.id}"></span>
          </div>
        </td>
        <td class="text-center text-nowrap no-print">
          <button type="button" class="btn btn-outline-warning btn-xs fw-bold live-ab-btn"
                  data-student-id="${row.student_id}" data-subject-id="${activeSubject.id}"
                  ${cfg.isLocked ? 'disabled' : ''}>${escapeHtml(cfg.labels.abShort)}</button>
          <button type="button" class="btn btn-outline-secondary btn-xs live-clear-btn ms-1"
                  data-student-id="${row.student_id}" data-subject-id="${activeSubject.id}"
                  title="${escapeHtml(cfg.labels.clear)}"
                  ${cfg.isLocked ? 'disabled' : ''}><i class="bi bi-x-lg"></i></button>
        </td>
        <td class="text-center fw-semibold text-primary" data-pct-cell="${row.student_id}">${pct}</td>
        <td class="text-center" data-badge-cell="${row.student_id}">${statusBadgeHtml(m.status)}</td>
        <td class="small" data-meta-cell="${row.student_id}">${meta}</td>
      </tr>
    `;
  }

  function renderAllSubjectsRow(row) {
    const sum = row.summary || { total_display: '—', percentage: null, result_status: 'pending' };
    const cells = subjects
      .map((s) => {
        const m = (row.marks && row.marks[String(s.id)]) || { value: '', status: 'pending' };
        const isAbs = m.status === 'absent';
        return `
          <td class="text-center">
            <input type="text"
                   class="marks-input live-mark-input ${isAbs ? 'is-absent' : ''}"
                   data-student-id="${row.student_id}"
                   data-subject-id="${s.id}"
                   data-max="${s.max_marks}"
                   data-cell-key="${row.student_id}_${s.id}"
                   value="${escapeHtml(m.value)}"
                   placeholder="—"
                   ${cfg.isLocked ? 'disabled' : ''}
                   inputmode="decimal">
            <span class="cell-save-status" data-status-key="${row.student_id}_${s.id}"></span>
          </td>
        `;
      })
      .join('');

    return `
      <tr data-student-id="${row.student_id}" data-roll="${row.roll_number}">
        <td class="sticky-col text-center fw-bold">${row.roll_number}</td>
        <td style="min-width:175px;">
          <input type="text"
                 class="inline-name-input"
                 data-student-id="${row.student_id}"
                 value="${escapeHtml(row.display_name)}"
                 placeholder="${escapeHtml(cfg.labels.studentNamePlaceholder || '')}"
                 aria-label="Student name roll ${row.roll_number}">
        </td>
        ${cells}
        <td class="text-center fw-bold" data-total-cell="${row.student_id}">${escapeHtml(sum.total_display)}</td>
        <td class="text-center fw-semibold text-primary" data-pct-cell="${row.student_id}">${sum.percentage !== null && sum.percentage !== undefined ? `${sum.percentage}%` : '—'}</td>
        <td class="text-center" data-badge-cell="${row.student_id}">${statusBadgeHtml(sum.result_status)}</td>
      </tr>
    `;
  }

  function setCellStatus(key, text, cls) {
    const el = tbody.querySelector(`[data-status-key="${key}"]`);
    if (!el) return;
    el.className = `cell-save-status ${cls || ''}`;
    el.textContent = text || '';
  }

  function updateLocalStateMark(studentId, subjectId, markObj, summaryObj) {
    if (!state || !state.rows) return;
    const row = state.rows.find((r) => String(r.student_id) === String(studentId));
    if (!row) return;
    if (!row.marks) row.marks = {};
    row.marks[String(subjectId)] = markObj;
    if (summaryObj) row.summary = summaryObj;

    // Update row visual cells without re-rendering full table (keeps focus intact!)
    if (!isAllMode && activeSubject && String(activeSubject.id) === String(subjectId)) {
      const pctCell = tbody.querySelector(`[data-pct-cell="${studentId}"]`);
      if (pctCell) {
        if (markObj.status === 'evaluated' && markObj.value !== '' && activeSubject.max_marks > 0) {
          pctCell.textContent = `${((parseFloat(markObj.value) / activeSubject.max_marks) * 100).toFixed(1)}%`;
        } else {
          pctCell.textContent = '—';
        }
      }
      const badgeCell = tbody.querySelector(`[data-badge-cell="${studentId}"]`);
      if (badgeCell) badgeCell.innerHTML = statusBadgeHtml(markObj.status);
      const metaCell = tbody.querySelector(`[data-meta-cell="${studentId}"]`);
      if (metaCell) {
        metaCell.innerHTML = markObj.updated_by
          ? `<span class="fw-semibold">${escapeHtml(markObj.updated_by)}</span>${markObj.updated_time ? `<div class="text-muted" style="font-size:0.7rem;">${escapeHtml(markObj.updated_time)}</div>` : ''}`
          : '<span class="text-muted">—</span>';
      }
    } else if (isAllMode && summaryObj) {
      const totalCell = tbody.querySelector(`[data-total-cell="${studentId}"]`);
      if (totalCell) totalCell.textContent = summaryObj.total_display;
      const pctCell = tbody.querySelector(`[data-pct-cell="${studentId}"]`);
      if (pctCell) pctCell.textContent = summaryObj.percentage !== null && summaryObj.percentage !== undefined ? `${summaryObj.percentage}%` : '—';
      const badgeCell = tbody.querySelector(`[data-badge-cell="${studentId}"]`);
      if (badgeCell) badgeCell.innerHTML = statusBadgeHtml(summaryObj.result_status);
    }
  }

  async function saveMarkCell(inputEl, overrideValue) {
    if (cfg.isLocked) return;
    const studentId = inputEl.dataset.studentId;
    const subjectId = inputEl.dataset.subjectId;
    const key = inputEl.dataset.cellKey;
    const maxVal = parseFloat(inputEl.dataset.max);
    const val = overrideValue !== undefined ? String(overrideValue) : inputEl.value.trim();

    if (overrideValue !== undefined) {
      inputEl.value = val;
    }

    // Quick client-side validation
    inputEl.classList.remove('is-invalid', 'is-absent');
    if (val !== '' && val !== '-' && val !== '—') {
      const up = val.toUpperCase();
      if (up === 'AB' || up === 'ABSENT' || up === 'गैरहजर' || up === 'अनुपस्थित') {
        inputEl.classList.add('is-absent');
      } else {
        const num = Number(val);
        if (Number.isNaN(num) || num < 0 || num > maxVal) {
          inputEl.classList.add('is-invalid');
          setCellStatus(key, `0–${maxVal}`, 'is-err');
          return;
        }
      }
    }

    inFlightKeys.add(key);
    setCellStatus(key, cfg.labels.saving, 'is-saving');

    try {
      const resp = await fetch(cfg.urls.saveMark, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify({
          test_id: cfg.testId,
          student_id: studentId,
          subject_id: subjectId,
          value: val,
          teacher_name: teacherNameInput ? teacherNameInput.value.trim() : '',
          division: cfg.division,
          stats_subject_id: isAllMode ? 'all' : String(activeSubject.id),
        }),
      });
      const data = await resp.json();
      if (resp.ok && data.ok) {
        inputEl.classList.remove('is-invalid');
        if (data.mark.status === 'absent') {
          inputEl.classList.add('is-absent');
        } else {
          inputEl.classList.remove('is-absent');
        }
        if (document.activeElement !== inputEl) {
          inputEl.value = data.mark.value;
        }
        inputEl.classList.add('flash-saved');
        setTimeout(() => inputEl.classList.remove('flash-saved'), 650);
        setCellStatus(key, `✓ ${cfg.labels.saved}`, 'is-ok');
        setTimeout(() => {
          if (!inFlightKeys.has(key)) setCellStatus(key, '', '');
        }, 1800);

        updateLocalStateMark(studentId, subjectId, data.mark, data.summary);
        updateStats(data.stats);
        updateActivityFeed(data.activity);
        showLastSync(false);
      } else {
        inputEl.classList.add('is-invalid');
        setCellStatus(key, data.error || cfg.labels.syncError, 'is-err');
      }
    } catch (e) {
      setCellStatus(key, cfg.labels.syncError, 'is-err');
      showLastSync(true);
    } finally {
      inFlightKeys.delete(key);
    }
  }

  function focusVertical(currentInput, dir) {
    const subjectId = currentInput.dataset.subjectId;
    const allSameSubj = Array.from(tbody.querySelectorAll(`.live-mark-input[data-subject-id="${subjectId}"]:not(:disabled)`));
    const idx = allSameSubj.indexOf(currentInput);
    if (idx === -1) return;
    const nextIdx = idx + dir;
    if (nextIdx >= 0 && nextIdx < allSameSubj.length) {
      allSameSubj[nextIdx].focus();
      allSameSubj[nextIdx].select();
    }
  }

  function bindRowEvents() {
    // Mark inputs
    tbody.querySelectorAll('.live-mark-input').forEach((inp) => {
      const key = inp.dataset.cellKey;
      inp.addEventListener('focus', () => {
        lastFocusedKey = key;
        inp.select();
      });
      inp.addEventListener('blur', () => {
        if (lastFocusedKey === key) lastFocusedKey = null;
        if (debounceTimers.has(key)) {
          clearTimeout(debounceTimers.get(key));
          debounceTimers.delete(key);
          saveMarkCell(inp);
        }
      });
      inp.addEventListener('input', () => {
        if (debounceTimers.has(key)) clearTimeout(debounceTimers.get(key));
        const timer = setTimeout(() => {
          debounceTimers.delete(key);
          saveMarkCell(inp);
        }, 420);
        debounceTimers.set(key, timer);
      });
      inp.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === 'ArrowDown') {
          e.preventDefault();
          if (debounceTimers.has(key)) {
            clearTimeout(debounceTimers.get(key));
            debounceTimers.delete(key);
          }
          saveMarkCell(inp);
          focusVertical(inp, 1);
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          if (debounceTimers.has(key)) {
            clearTimeout(debounceTimers.get(key));
            debounceTimers.delete(key);
          }
          saveMarkCell(inp);
          focusVertical(inp, -1);
        }
      });
    });

    // Quick AB buttons
    tbody.querySelectorAll('.live-ab-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const sid = btn.dataset.studentId;
        const subId = btn.dataset.subjectId;
        const inp = tbody.querySelector(`.live-mark-input[data-student-id="${sid}"][data-subject-id="${subId}"]`);
        if (inp) saveMarkCell(inp, 'AB');
      });
    });

    // Quick Clear buttons
    tbody.querySelectorAll('.live-clear-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const sid = btn.dataset.studentId;
        const subId = btn.dataset.subjectId;
        const inp = tbody.querySelector(`.live-mark-input[data-student-id="${sid}"][data-subject-id="${subId}"]`);
        if (inp) saveMarkCell(inp, '');
      });
    });

    // Inline student name editor
    tbody.querySelectorAll('.inline-name-input').forEach((nameInp) => {
      let origVal = nameInp.value;
      nameInp.addEventListener('focus', () => {
        origVal = nameInp.value;
      });
      async function commitName() {
        const val = nameInp.value.trim();
        if (!val) {
          nameInp.value = origVal;
          return;
        }
        if (val === origVal) return;
        try {
          const resp = await fetch(cfg.urls.saveStudentName, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'X-CSRFToken': getCsrfToken(),
            },
            body: JSON.stringify({
              student_id: nameInp.dataset.studentId,
              name: val,
            }),
          });
          const data = await resp.json();
          if (data.ok) {
            origVal = data.display_name;
            nameInp.value = data.display_name;
            nameInp.classList.add('flash-saved');
            setTimeout(() => nameInp.classList.remove('flash-saved'), 650);
            const row = state.rows.find((r) => String(r.student_id) === String(data.student_id));
            if (row) {
              row.display_name = data.display_name;
              row.full_name = data.full_name;
              row.full_name_mr = data.full_name_mr;
            }
          } else {
            nameInp.value = origVal;
          }
        } catch (e) {
          nameInp.value = origVal;
        }
      }
      nameInp.addEventListener('blur', commitName);
      nameInp.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          nameInp.blur();
        } else if (e.key === 'Escape') {
          nameInp.value = origVal;
          nameInp.blur();
        }
      });
    });
  }

  // Search & status filters
  searchInput && searchInput.addEventListener('input', renderTable);
  statusFilter && statusFilter.addEventListener('change', renderTable);

  // Real-time background polling (keeps multiple tabs/teachers synced live)
  async function pollServerState() {
    if (document.hidden) return;
    try {
      const params = new URLSearchParams();
      params.set('test', cfg.testId);
      params.set('subject', cfg.mode);
      if (cfg.division) params.set('division', cfg.division);
      const resp = await fetch(`${cfg.urls.state}?${params.toString()}`, { cache: 'no-store' });
      if (!resp.ok) {
        showLastSync(true);
        return;
      }
      const fresh = await resp.json();
      if (!fresh.ok) return;

      // Merge marks gently without overwriting focused or in-flight inputs
      if (state && fresh.rows) {
        fresh.rows.forEach((fRow) => {
          const localRow = state.rows.find((r) => r.student_id === fRow.student_id);
          if (!localRow) return;
          Object.keys(fRow.marks || {}).forEach((subId) => {
            const key = `${fRow.student_id}_${subId}`;
            if (inFlightKeys.has(key) || lastFocusedKey === key || debounceTimers.has(key)) return;
            const prevMark = localRow.marks ? localRow.marks[subId] : null;
            const newMark = fRow.marks[subId];
            const changed = !prevMark || prevMark.value !== newMark.value || prevMark.status !== newMark.status || prevMark.updated_by !== newMark.updated_by;
            if (changed) {
              localRow.marks[subId] = newMark;
              localRow.summary = fRow.summary;
              const inp = tbody.querySelector(`.live-mark-input[data-cell-key="${key}"]`);
              if (inp && document.activeElement !== inp) {
                inp.value = newMark.value;
                inp.classList.toggle('is-absent', newMark.status === 'absent');
                inp.classList.add('flash-remote');
                setTimeout(() => inp.classList.remove('flash-remote'), 700);
              }
              updateLocalStateMark(fRow.student_id, subId, newMark, fRow.summary);
            }
          });
        });
        updateStats(fresh.stats);
        updateActivityFeed(fresh.activity);
        showLastSync(false);
      }
    } catch (e) {
      showLastSync(true);
    }
  }

  // Bulk Generate Students (1–60)
  const bulkForm = document.getElementById('bulkStudentsForm');
  const bulkMsg = document.getElementById('bulkStudentsMsg');
  const bulkSubmitBtn = document.getElementById('bulkSubmitBtn');
  if (bulkForm) {
    bulkForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      bulkSubmitBtn.disabled = true;
      bulkMsg.className = 'mt-3 small text-muted';
      bulkMsg.textContent = cfg.labels.saving;
      try {
        const resp = await fetch(cfg.urls.bulkStudents, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken(),
          },
          body: JSON.stringify({
            start_roll: document.getElementById('bulkStartRoll').value,
            end_roll: document.getElementById('bulkEndRoll').value,
            class_name: document.getElementById('bulkClassName').value,
            division: document.getElementById('bulkDivision').value,
            default_password: document.getElementById('bulkPassword').value,
          }),
        });
        const data = await resp.json();
        if (resp.ok && data.ok) {
          bulkMsg.className = 'mt-3 small fw-semibold text-success';
          bulkMsg.textContent = `✓ ${data.message}`;
          setTimeout(() => window.location.reload(), 900);
        } else {
          bulkMsg.className = 'mt-3 small fw-semibold text-danger';
          bulkMsg.textContent = data.error || cfg.labels.syncError;
          bulkSubmitBtn.disabled = false;
        }
      } catch (err) {
        bulkMsg.className = 'mt-3 small fw-semibold text-danger';
        bulkMsg.textContent = cfg.labels.syncError;
        bulkSubmitBtn.disabled = false;
      }
    });
  }

  // Initial render
  if (state) {
    renderTable();
    updateStats(state.stats);
    updateActivityFeed(state.activity);
    showLastSync(false);
  }

  // Start real-time sync loop every 4 seconds
  setInterval(pollServerState, 4000);
})();
