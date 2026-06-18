/* =========================================================
   OBS SİSTEMİ - JAVASCRIPT
   Animasyonlar, Partiküller, UI Etkileşimleri
   ========================================================= */

'use strict';

// ── PARTICLE SYSTEM ──────────────────────────────────────────────────────────

class ParticleSystem {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.particles = [];
    this.count = 60;
    this.resize();
    this.init();
    this.animate();
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  }

  init() {
    this.particles = [];
    for (let i = 0; i < this.count; i++) {
      this.particles.push(this.createParticle());
    }
  }

  createParticle() {
    const colors = ['rgba(139,92,246,', 'rgba(6,182,212,', 'rgba(236,72,153,', 'rgba(16,185,129,'];
    const color = colors[Math.floor(Math.random() * colors.length)];
    return {
      x: Math.random() * this.canvas.width,
      y: Math.random() * this.canvas.height,
      vx: (Math.random() - 0.5) * 0.4,
      vy: (Math.random() - 0.5) * 0.4,
      r: Math.random() * 2 + 0.5,
      alpha: Math.random() * 0.4 + 0.1,
      color
    };
  }

  animate() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    // Draw connections
    for (let i = 0; i < this.particles.length; i++) {
      for (let j = i + 1; j < this.particles.length; j++) {
        const dx = this.particles[i].x - this.particles[j].x;
        const dy = this.particles[i].y - this.particles[j].y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 120) {
          const alpha = (1 - dist / 120) * 0.15;
          this.ctx.beginPath();
          this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
          this.ctx.lineTo(this.particles[j].x, this.particles[j].y);
          this.ctx.strokeStyle = `rgba(139,92,246,${alpha})`;
          this.ctx.lineWidth = 0.5;
          this.ctx.stroke();
        }
      }
    }

    // Draw & move particles
    this.particles.forEach(p => {
      p.x += p.vx;
      p.y += p.vy;

      if (p.x < 0) p.x = this.canvas.width;
      if (p.x > this.canvas.width) p.x = 0;
      if (p.y < 0) p.y = this.canvas.height;
      if (p.y > this.canvas.height) p.y = 0;

      this.ctx.beginPath();
      this.ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      this.ctx.fillStyle = `${p.color}${p.alpha})`;
      this.ctx.fill();
    });

    requestAnimationFrame(() => this.animate());
  }
}

// ── COUNTER ANIMATION ─────────────────────────────────────────────────────────

function animateCounter(el, target, duration = 1500) {
  const start = performance.now();
  const isFloat = target % 1 !== 0;

  function update(time) {
    const elapsed = time - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3); // ease out cubic
    const current = eased * target;
    el.textContent = isFloat ? current.toFixed(2) : Math.floor(current);
    if (progress < 1) requestAnimationFrame(update);
    else el.textContent = isFloat ? target.toFixed(2) : target;
  }

  requestAnimationFrame(update);
}

function initCounters() {
  const counters = document.querySelectorAll('[data-counter]');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const target = parseFloat(el.getAttribute('data-counter'));
        animateCounter(el, target);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.5 });

  counters.forEach(el => observer.observe(el));
}

// ── PROGRESS BARS ─────────────────────────────────────────────────────────────

function animateProgressBars() {
  const bars = document.querySelectorAll('.progress-bar[data-width]');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const bar = entry.target;
        const width = bar.getAttribute('data-width');
        setTimeout(() => { bar.style.width = width + '%'; }, 100);
        observer.unobserve(bar);
      }
    });
  }, { threshold: 0.5 });
  bars.forEach(b => { b.style.width = '0%'; observer.observe(b); });
}

// ── MODALS ────────────────────────────────────────────────────────────────────

function openModal(id) {
  const overlay = document.getElementById(id);
  if (!overlay) return;
  overlay.classList.add('active');
  document.body.style.overflow = 'hidden';
  // Focus first input
  const firstInput = overlay.querySelector('input:not([type=hidden]), select');
  if (firstInput) setTimeout(() => firstInput.focus(), 300);
}

function closeModal(id) {
  const overlay = document.getElementById(id);
  if (!overlay) return;
  overlay.classList.remove('active');
  document.body.style.overflow = '';
}

function initModals() {
  // Close on overlay click
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', e => {
      if (e.target === overlay) closeModal(overlay.id);
    });
  });
  // Close on Escape
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      document.querySelectorAll('.modal-overlay.active').forEach(m => {
        closeModal(m.id);
      });
    }
  });
  // Open buttons
  document.querySelectorAll('[data-modal-open]').forEach(btn => {
    btn.addEventListener('click', () => openModal(btn.getAttribute('data-modal-open')));
  });
  // Close buttons
  document.querySelectorAll('[data-modal-close]').forEach(btn => {
    btn.addEventListener('click', () => closeModal(btn.getAttribute('data-modal-close')));
  });
}

// ── FLASH MESSAGES ────────────────────────────────────────────────────────────

function initFlashMessages() {
  const flashes = document.querySelectorAll('.flash');
  flashes.forEach((flash, i) => {
    // Auto-dismiss
    setTimeout(() => dismissFlash(flash), 5000 + i * 500);
    flash.addEventListener('click', () => dismissFlash(flash));
  });
}

function dismissFlash(el) {
  el.style.transition = 'all 0.3s ease';
  el.style.opacity = '0';
  el.style.transform = 'translateX(40px)';
  setTimeout(() => el.remove(), 300);
}

// ── LOGIN PAGE ────────────────────────────────────────────────────────────────

function initLoginPage() {
  const tabs = document.querySelectorAll('.role-tab');
  const roleInput = document.getElementById('role-input');
  if (!tabs.length) return;

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      if (roleInput) roleInput.value = tab.getAttribute('data-role');
      // Animate tab switch
      tab.style.transform = 'scale(0.95)';
      setTimeout(() => { tab.style.transform = ''; }, 150);
    });
  });
}

// ── SIDEBAR TOGGLE ────────────────────────────────────────────────────────────

function initSidebar() {
  const toggleBtn = document.getElementById('sidebar-toggle');
  const sidebar = document.querySelector('.sidebar');
  if (!toggleBtn || !sidebar) return;

  toggleBtn.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });
}

// ── GRADE CALCULATOR ──────────────────────────────────────────────────────────

function initGradeCalculator() {
  const inputs = document.querySelectorAll('.score-input');
  if (!inputs.length) return;

  function recalculate() {
    const vize  = parseFloat(document.getElementById('inp-vize')?.value) || 0;
    const final = parseFloat(document.getElementById('inp-final')?.value) || 0;
    const proje = parseFloat(document.getElementById('inp-proje')?.value) || 0;
    const sunum = parseFloat(document.getElementById('inp-sunum')?.value) || 0;

    const hasVize  = document.getElementById('inp-vize')?.value !== '';
    const hasFinal = document.getElementById('inp-final')?.value !== '';
    const hasProje = document.getElementById('inp-proje')?.value !== '';
    const hasSunum = document.getElementById('inp-sunum')?.value !== '';

    let score = 0, weight = 0;
    if (hasVize)  { score += vize * 0.30;  weight += 0.30; }
    if (hasFinal) { score += final * 0.40; weight += 0.40; }
    if (hasProje) { score += proje * 0.20; weight += 0.20; }
    if (hasSunum) { score += sunum * 0.10; weight += 0.10; }

    const raw = weight > 0 ? Math.round(score / weight * 10) / 10 : 0;
    const letter = getLetter(raw);

    const scoreEl = document.getElementById('calc-score-val');
    const letterEl = document.getElementById('calc-letter-val');

    if (scoreEl) {
      scoreEl.textContent = weight > 0 ? raw.toFixed(1) : '—';
    }
    if (letterEl) {
      letterEl.textContent = weight > 0 ? letter : '—';
      letterEl.className = `grade-badge grade-${letter}`;
    }
  }

  inputs.forEach(inp => inp.addEventListener('input', recalculate));
}

function getLetter(score) {
  if (score >= 90) return 'AA';
  if (score >= 85) return 'BA';
  if (score >= 80) return 'BB';
  if (score >= 75) return 'CB';
  if (score >= 70) return 'CC';
  if (score >= 65) return 'DC';
  if (score >= 60) return 'DD';
  if (score >= 50) return 'FD';
  return 'FF';
}

// ── STAGGER ANIMATION ─────────────────────────────────────────────────────────

function initStaggerAnimations() {
  const items = document.querySelectorAll('.stagger-item');
  items.forEach((item, i) => {
    item.style.animationDelay = `${i * 0.08}s`;
    item.classList.add('page-enter');
  });
}

// ── TOOLTIP ───────────────────────────────────────────────────────────────────

function initTooltips() {
  document.querySelectorAll('[data-tip]').forEach(el => {
    el.setAttribute('title', el.getAttribute('data-tip'));
  });
}

// ── CONFIRM DELETE ────────────────────────────────────────────────────────────

function confirmDelete(formId, name) {
  if (confirm(`"${name}" silinecek. Bu işlem geri alınamaz. Devam etmek istiyor musunuz?`)) {
    document.getElementById(formId).submit();
  }
}

// ── CHART RENDERING ───────────────────────────────────────────────────────────

function renderGradeChart(canvasId, labels, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || typeof Chart === 'undefined') return;

  const ctx = canvas.getContext('2d');
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Ham Not',
        data,
        backgroundColor: data.map(v => {
          if (v >= 80) return 'rgba(16,185,129,0.6)';
          if (v >= 60) return 'rgba(139,92,246,0.6)';
          return 'rgba(239,68,68,0.6)';
        }),
        borderColor: data.map(v => {
          if (v >= 80) return '#10b981';
          if (v >= 60) return '#8b5cf6';
          return '#ef4444';
        }),
        borderWidth: 2,
        borderRadius: 8,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: 'rgba(15,15,46,0.95)',
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          borderColor: 'rgba(139,92,246,0.3)',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: ctx => ` ${ctx.parsed.y.toFixed(1)} — ${getLetter(ctx.parsed.y)}`
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(255,255,255,0.05)' },
          ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 12 } }
        },
        y: {
          min: 0, max: 100,
          grid: { color: 'rgba(255,255,255,0.05)' },
          ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 12 } }
        }
      }
    }
  });
}

function renderDonutChart(canvasId, data, labels, colors) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || typeof Chart === 'undefined') return;
  const ctx = canvas.getContext('2d');
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: colors,
        borderColor: 'rgba(10,10,26,0.8)',
        borderWidth: 3,
        hoverOffset: 10
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: {
        legend: {
          position: 'right',
          labels: {
            color: '#94a3b8',
            font: { family: 'Outfit', size: 12 },
            padding: 14,
            usePointStyle: true,
            pointStyleWidth: 8
          }
        },
        tooltip: {
          backgroundColor: 'rgba(15,15,46,0.95)',
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          borderColor: 'rgba(139,92,246,0.3)',
          borderWidth: 1,
          padding: 12,
        }
      }
    }
  });
}

// ── ROLE FORM SWITCHER (Admin - Add User) ─────────────────────────────────────

function initRoleFormSwitcher() {
  const roleSelect = document.getElementById('add-user-role');
  if (!roleSelect) return;

  roleSelect.addEventListener('change', function() {
    document.querySelectorAll('.role-specific-field').forEach(f => {
      f.style.display = 'none';
    });
    const target = document.querySelector(`.role-field-${this.value}`);
    if (target) target.style.display = 'block';
  });
}

// ── RIPPLE EFFECT ─────────────────────────────────────────────────────────────

function initRipple() {
  document.querySelectorAll('.btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      const ripple = document.createElement('span');
      const rect = btn.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      ripple.style.cssText = `
        position:absolute; border-radius:50%; pointer-events:none;
        width:${size}px; height:${size}px;
        left:${e.clientX - rect.left - size/2}px;
        top:${e.clientY - rect.top - size/2}px;
        background:rgba(255,255,255,0.25);
        transform:scale(0); animation:rippleAnim 0.6s ease-out forwards;
      `;
      btn.style.position = 'relative';
      btn.style.overflow = 'hidden';
      btn.appendChild(ripple);
      setTimeout(() => ripple.remove(), 700);
    });
  });

  // Add ripple keyframe if not present
  if (!document.getElementById('ripple-style')) {
    const style = document.createElement('style');
    style.id = 'ripple-style';
    style.textContent = `
      @keyframes rippleAnim {
        to { transform: scale(4); opacity: 0; }
      }
    `;
    document.head.appendChild(style);
  }
}

// ── SMOOTH PAGE TRANSITIONS ───────────────────────────────────────────────────

function initPageTransitions() {
  // Add fade-out to internal links
  document.querySelectorAll('a[href]:not([href^="#"]):not([target="_blank"])').forEach(link => {
    link.addEventListener('click', function(e) {
      const href = this.getAttribute('href');
      if (href.startsWith('http') || href.startsWith('javascript')) return;
      e.preventDefault();
      document.body.style.transition = 'opacity 0.2s ease';
      document.body.style.opacity = '0';
      setTimeout(() => { window.location.href = href; }, 200);
    });
  });

  // Fade in on load
  document.body.style.opacity = '0';
  requestAnimationFrame(() => {
    document.body.style.transition = 'opacity 0.3s ease';
    document.body.style.opacity = '1';
  });
}

// ── SEARCH / FILTER ───────────────────────────────────────────────────────────

function initTableSearch() {
  const searchInput = document.getElementById('table-search');
  if (!searchInput) return;
  const tableBody = document.querySelector('.data-table tbody');
  if (!tableBody) return;

  searchInput.addEventListener('input', function() {
    const q = this.value.toLowerCase();
    tableBody.querySelectorAll('tr').forEach(row => {
      const text = row.textContent.toLowerCase();
      row.style.display = text.includes(q) ? '' : 'none';
    });
  });
}

// ── NOTIFICATION BADGE ────────────────────────────────────────────────────────

function showToast(message, type = 'info') {
  const container = document.querySelector('.flash-container') ||
    (() => {
      const div = document.createElement('div');
      div.className = 'flash-container';
      document.body.appendChild(div);
      return div;
    })();

  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  const toast = document.createElement('div');
  toast.className = `flash ${type}`;
  toast.innerHTML = `<span>${icons[type] || icons.info}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => dismissFlash(toast), 4000);
}

// ── INIT ─────────────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  new ParticleSystem('particles-canvas');
  initCounters();
  animateProgressBars();
  initModals();
  initFlashMessages();
  initLoginPage();
  initSidebar();
  initGradeCalculator();
  initStaggerAnimations();
  initTooltips();
  initRoleFormSwitcher();
  initRipple();
  initPageTransitions();
  initTableSearch();
});
