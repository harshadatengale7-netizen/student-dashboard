/* =====================================================================
   SSC Practice Test Dashboard — Global UI Interactions
   Theme toggle, mobile sidebar drawer, marks grid live validation
   ===================================================================== */

(function () {
  const THEME_KEY = 'ssc_theme';

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    document.querySelectorAll('[data-theme-icon]').forEach((el) => {
      el.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
    });
    window.dispatchEvent(new CustomEvent('ssc-theme-changed', { detail: { theme } }));
  }

  const savedTheme = localStorage.getItem(THEME_KEY) || 'light';
  applyTheme(savedTheme);

  document.addEventListener('DOMContentLoaded', function () {
    // Theme toggle buttons
    document.querySelectorAll('[data-toggle-theme]').forEach((btn) => {
      btn.addEventListener('click', function () {
        const current = document.documentElement.getAttribute('data-theme') || 'light';
        const next = current === 'dark' ? 'light' : 'dark';
        localStorage.setItem(THEME_KEY, next);
        applyTheme(next);
      });
    });

    // Mobile sidebar drawer
    const sidebar = document.getElementById('appSidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const openBtn = document.getElementById('sidebarToggleBtn');
    const closeBtn = document.getElementById('sidebarCloseBtn');

    function closeSidebar() {
      sidebar && sidebar.classList.remove('open');
      overlay && overlay.classList.remove('show');
    }

    if (openBtn && sidebar && overlay) {
      openBtn.addEventListener('click', function () {
        sidebar.classList.add('open');
        overlay.classList.add('show');
      });
    }
    overlay && overlay.addEventListener('click', closeSidebar);
    closeBtn && closeBtn.addEventListener('click', closeSidebar);

    // Live marks validation on bulk marks entry grid
    const marksInputs = document.querySelectorAll('.marks-input[data-max]');
    const marksForm = document.getElementById('marksEntryForm');

    function validateMarkInput(input) {
      const raw = input.value.trim();
      const maxVal = parseFloat(input.dataset.max);
      input.classList.remove('is-absent', 'is-invalid');
      input.title = '';

      if (raw === '' || raw === '-' || raw === '—') {
        return true;
      }
      const upper = raw.toUpperCase();
      if (upper === 'AB' || upper === 'ABSENT' || upper === 'गैरहजर' || upper === 'अनुपस्थित') {
        input.classList.add('is-absent');
        return true;
      }
      const num = Number(raw);
      if (Number.isNaN(num) || num < 0 || num > maxVal) {
        input.classList.add('is-invalid');
        input.title = `0 - ${maxVal}`;
        return false;
      }
      return true;
    }

    marksInputs.forEach((input) => {
      validateMarkInput(input);
      input.addEventListener('input', function () {
        validateMarkInput(input);
        updateRowLiveTotal(input.closest('tr'));
      });
    });

    function updateRowLiveTotal(tr) {
      if (!tr) return;
      const totalEl = tr.querySelector('.row-live-total');
      if (!totalEl) return;
      const rowInputs = tr.querySelectorAll('.marks-input[data-max]');
      let sum = 0;
      let evalCount = 0;
      let pendingCount = 0;
      let absentCount = 0;
      rowInputs.forEach((inp) => {
        const raw = inp.value.trim().toUpperCase();
        if (!raw || raw === '-') {
          pendingCount++;
        } else if (raw === 'AB' || raw === 'ABSENT' || raw === 'गैरहजर' || raw === 'अनुपस्थित') {
          absentCount++;
        } else {
          const v = Number(raw);
          if (!Number.isNaN(v) && v >= 0) {
            sum += v;
            evalCount++;
          } else {
            pendingCount++;
          }
        }
      });
      if (pendingCount > 0) {
        totalEl.textContent = evalCount > 0 ? `${sum} *` : '—';
      } else if (absentCount === rowInputs.length) {
        totalEl.textContent = 'AB';
      } else {
        totalEl.textContent = Number.isInteger(sum) ? String(sum) : sum.toFixed(1);
      }
    }

    if (marksForm) {
      marksForm.addEventListener('submit', function (e) {
        let allValid = true;
        marksInputs.forEach((input) => {
          if (!validateMarkInput(input)) {
            allValid = false;
          }
        });
        if (!allValid) {
          e.preventDefault();
          const msg = marksForm.dataset.invalidMsg || 'Please fix invalid marks highlighted in red.';
          alert(msg);
        }
      });
    }
  });
})();
