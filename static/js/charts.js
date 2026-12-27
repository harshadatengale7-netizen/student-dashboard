/* =====================================================================
   SSC Practice Test Dashboard — Chart.js Builders
   Supports Marathi & English labels + Light/Dark themes
   ===================================================================== */

window.SSCCharts = (function () {
  const instances = {};

  function palette() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
      text: isDark ? '#cbd5e1' : '#334155',
      muted: isDark ? '#94a3b8' : '#64748b',
      grid: isDark ? 'rgba(148, 163, 184, 0.16)' : 'rgba(148, 163, 184, 0.25)',
      primary: isDark ? '#60a5fa' : '#1d4ed8',
      primaryFill: isDark ? 'rgba(96, 165, 250, 0.18)' : 'rgba(29, 78, 216, 0.10)',
      sky: isDark ? '#38bdf8' : '#0284c7',
      green: isDark ? '#34d399' : '#059669',
      amber: isDark ? '#fbbf24' : '#d97706',
      red: isDark ? '#f87171' : '#dc2626',
      purple: isDark ? '#a78bfa' : '#6366f1',
      font: '"Noto Sans Devanagari", "Nirmala UI", "Inter", system-ui, sans-serif',
    };
  }

  function destroyIfExists(id) {
    if (instances[id]) {
      instances[id].destroy();
      delete instances[id];
    }
  }

  function barColorForPct(val, targetPct, supportPct, p) {
    if (val === null || val === undefined) return 'rgba(148,163,184,0.3)';
    if (val >= 75) return p.green;
    if (val >= targetPct) return p.primary;
    if (val >= supportPct) return p.amber;
    return p.red;
  }

  function initStudentCharts(data, labels) {
    if (typeof Chart === 'undefined' || !data) return;
    const p = palette();
    Chart.defaults.font.family = p.font;
    Chart.defaults.color = p.text;

    // 1. Test-wise overall percentage line chart
    const trendCanvas = document.getElementById('studentTrendChart');
    if (trendCanvas) {
      destroyIfExists('studentTrendChart');
      const targetLine = data.testLabels.map(() => data.targetPct);
      instances['studentTrendChart'] = new Chart(trendCanvas, {
        type: 'line',
        data: {
          labels: data.testLabels,
          datasets: [
            {
              label: labels.percentage || 'Percentage (%)',
              data: data.testPercentages,
              borderColor: p.primary,
              backgroundColor: p.primaryFill,
              borderWidth: 3,
              fill: true,
              tension: 0.32,
              spanGaps: true,
              pointRadius: 5,
              pointHoverRadius: 7,
              pointBackgroundColor: '#fff',
              pointBorderColor: p.primary,
              pointBorderWidth: 2.5,
            },
            {
              label: `${labels.target || 'Target'} (${data.targetPct}%)`,
              data: targetLine,
              borderColor: p.green,
              borderWidth: 1.8,
              borderDash: [6, 5],
              pointRadius: 0,
              fill: false,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { position: 'bottom', labels: { usePointStyle: true, padding: 14 } },
            tooltip: {
              callbacks: {
                label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.y !== null ? ctx.parsed.y.toFixed(1) + '%' : '—'}`,
              },
            },
          },
          scales: {
            y: { min: 0, max: 100, grid: { color: p.grid }, ticks: { callback: (v) => v + '%' } },
            x: { grid: { display: false } },
          },
        },
      });
    }

    // 2. Subject-wise average comparison bar chart
    const subjCanvas = document.getElementById('studentSubjectChart');
    if (subjCanvas) {
      destroyIfExists('studentSubjectChart');
      instances['studentSubjectChart'] = new Chart(subjCanvas, {
        type: 'bar',
        data: {
          labels: data.subjectLabels,
          datasets: [
            {
              label: labels.avgPct || 'Average (%)',
              data: data.subjectAverages,
              backgroundColor: data.subjectAverages.map((v) =>
                barColorForPct(v, data.targetPct, data.supportPct, p)
              ),
              borderRadius: 8,
              maxBarThickness: 42,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                title: (items) => data.subjectFullLabels[items[0].dataIndex] || items[0].label,
                label: (ctx) => `${labels.avgPct || 'Average'}: ${ctx.parsed.y !== null ? ctx.parsed.y.toFixed(1) + '%' : '—'}`,
              },
            },
          },
          scales: {
            y: { min: 0, max: 100, grid: { color: p.grid }, ticks: { callback: (v) => v + '%' } },
            x: { grid: { display: false } },
          },
        },
      });
    }

    // 3. Subject-wise improvement delta chart
    const impCanvas = document.getElementById('studentImprovementChart');
    if (impCanvas) {
      destroyIfExists('studentImprovementChart');
      instances['studentImprovementChart'] = new Chart(impCanvas, {
        type: 'bar',
        data: {
          labels: data.improvementLabels,
          datasets: [
            {
              label: labels.change || 'Change (%)',
              data: data.improvementDeltas,
              backgroundColor: data.improvementDeltas.map((d) =>
                d >= 0 ? p.green : p.amber
              ),
              borderRadius: 7,
              maxBarThickness: 38,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: (ctx) => {
                  const v = ctx.parsed.y;
                  return `${v > 0 ? '+' : ''}${v.toFixed(1)}%`;
                },
              },
            },
          },
          scales: {
            y: {
              grid: { color: p.grid },
              ticks: { callback: (v) => (v > 0 ? '+' : '') + v + '%' },
            },
            x: { grid: { display: false } },
          },
        },
      });
    }

    // 4. Strongest & weakest horizontal bar chart
    const strengthCanvas = document.getElementById('studentStrengthChart');
    if (strengthCanvas) {
      destroyIfExists('studentStrengthChart');
      instances['studentStrengthChart'] = new Chart(strengthCanvas, {
        type: 'bar',
        data: {
          labels: data.strengthLabels,
          datasets: [
            {
              label: labels.avgPct || 'Average (%)',
              data: data.strengthValues,
              backgroundColor: data.strengthValues.map((v) =>
                barColorForPct(v, data.targetPct, data.supportPct, p)
              ),
              borderRadius: 6,
              barThickness: 18,
            },
          ],
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: (ctx) => `${ctx.parsed.x.toFixed(1)}%`,
              },
            },
          },
          scales: {
            x: { min: 0, max: 100, grid: { color: p.grid }, ticks: { callback: (v) => v + '%' } },
            y: { grid: { display: false } },
          },
        },
      });
    }

    // 5. Individual test performance comparison (dropdown selectors)
    const cmpCanvas = document.getElementById('studentCompareChart');
    const selA = document.getElementById('compareTestA');
    const selB = document.getElementById('compareTestB');
    function renderCompare() {
      if (!cmpCanvas || !selA || !selB) return;
      const aData = data.testSubjectMatrix[selA.value];
      const bData = data.testSubjectMatrix[selB.value];
      if (!aData) return;
      destroyIfExists('studentCompareChart');
      const datasets = [
        {
          label: aData.title,
          data: aData.pcts,
          backgroundColor: p.sky,
          borderRadius: 6,
        },
      ];
      if (bData && selB.value !== selA.value) {
        datasets.push({
          label: bData.title,
          data: bData.pcts,
          backgroundColor: p.primary,
          borderRadius: 6,
        });
      }
      instances['studentCompareChart'] = new Chart(cmpCanvas, {
        type: 'bar',
        data: { labels: data.subjectLabels, datasets },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { position: 'bottom', labels: { usePointStyle: true } },
            tooltip: {
              callbacks: {
                title: (items) => data.subjectFullLabels[items[0].dataIndex] || items[0].label,
                label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.y !== null ? ctx.parsed.y.toFixed(1) + '%' : '—'}`,
              },
            },
          },
          scales: {
            y: { min: 0, max: 100, grid: { color: p.grid }, ticks: { callback: (v) => v + '%' } },
            x: { grid: { display: false } },
          },
        },
      });
    }
    if (cmpCanvas && selA && selB) {
      renderCompare();
      selA.onchange = renderCompare;
      selB.onchange = renderCompare;
    }
  }

  function initClassCharts(data, labels) {
    if (typeof Chart === 'undefined' || !data) return;
    const p = palette();
    Chart.defaults.font.family = p.font;
    Chart.defaults.color = p.text;

    const trendCanvas = document.getElementById('classTrendChart');
    if (trendCanvas) {
      destroyIfExists('classTrendChart');
      instances['classTrendChart'] = new Chart(trendCanvas, {
        type: 'line',
        data: {
          labels: data.testLabels,
          datasets: [
            {
              label: labels.classAvg || 'Class Average (%)',
              data: data.testAverages,
              borderColor: p.primary,
              backgroundColor: p.primaryFill,
              borderWidth: 3,
              fill: true,
              tension: 0.3,
              spanGaps: true,
              pointRadius: 5,
              pointBackgroundColor: '#fff',
              pointBorderColor: p.primary,
              pointBorderWidth: 2.5,
            },
            {
              label: `${labels.target || 'Target'} (${data.targetPct}%)`,
              data: data.testLabels.map(() => data.targetPct),
              borderColor: p.green,
              borderWidth: 1.8,
              borderDash: [6, 5],
              pointRadius: 0,
              fill: false,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { position: 'bottom', labels: { usePointStyle: true } },
          },
          scales: {
            y: { min: 0, max: 100, grid: { color: p.grid }, ticks: { callback: (v) => v + '%' } },
            x: { grid: { display: false } },
          },
        },
      });
    }

    const subjCanvas = document.getElementById('classSubjectChart');
    if (subjCanvas) {
      destroyIfExists('classSubjectChart');
      instances['classSubjectChart'] = new Chart(subjCanvas, {
        type: 'bar',
        data: {
          labels: data.subjectLabels,
          datasets: [
            {
              label: labels.avgPct || 'Average (%)',
              data: data.subjectAverages,
              backgroundColor: data.subjectAverages.map((v) =>
                barColorForPct(v, data.targetPct, data.supportPct, p)
              ),
              borderRadius: 8,
              maxBarThickness: 42,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                title: (items) => data.subjectFullLabels[items[0].dataIndex] || items[0].label,
                label: (ctx) => `${ctx.parsed.y !== null ? ctx.parsed.y.toFixed(1) + '%' : '—'}`,
              },
            },
          },
          scales: {
            y: { min: 0, max: 100, grid: { color: p.grid }, ticks: { callback: (v) => v + '%' } },
            x: { grid: { display: false } },
          },
        },
      });
    }

    const gradeCanvas = document.getElementById('classGradeChart');
    if (gradeCanvas) {
      destroyIfExists('classGradeChart');
      instances['classGradeChart'] = new Chart(gradeCanvas, {
        type: 'doughnut',
        data: {
          labels: data.gradeLabels,
          datasets: [
            {
              data: data.gradeCounts,
              backgroundColor: [p.green, p.primary, p.sky, p.amber, p.red],
              borderWidth: 2,
              borderColor: document.documentElement.getAttribute('data-theme') === 'dark' ? '#131c2e' : '#ffffff',
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '58%',
          plugins: {
            legend: { position: 'bottom', labels: { usePointStyle: true, padding: 12 } },
          },
        },
      });
    }
  }

  return { initStudentCharts, initClassCharts };
})();
