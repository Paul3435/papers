// Each mark represents one physical site, never a measured quantum state.
for (const figure of document.querySelectorAll('.qubits')) {
  const canvas = figure.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const sample = figure.querySelector('.sample');
  const reset = figure.querySelector('.reset');
  const status = figure.querySelector('[role=status]');
  const points = [];
  const tau = 2 * Math.PI;
  for (let group = 0; group < 63; group++) {
    for (let i = 0; i < 17; i++) {
      const t = i / 16;
      const r = 62 + 149 * t;
      const a = tau * group / 63 + 0.94 * t;
      points.push([r * Math.cos(a), r * Math.sin(a), 2.26 + 1.33 * t, '--green']);
    }
  }
  for (let ring = 0; ring < 6; ring++) {
    for (let i = 0; i < 14; i++) {
      const r = 10 + 7.8 * ring;
      const a = tau * (i + ring * 0.27) / 14;
      points.push([r * Math.cos(a), r * Math.sin(a), 1.85 + 0.2 * ring, '--rust']);
    }
  }
  let lost = [];
  function draw() {
    const colors = getComputedStyle(figure);
    ctx.setTransform(2, 0, 0, 2, 460, 460);
    ctx.clearRect(-230, -230, 460, 460);
    points.forEach(([x, y, radius, color], i) => {
      ctx.fillStyle = colors.getPropertyValue(color).trim();
      ctx.globalAlpha = lost[i] ? 0.14 : 1;
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, tau);
      ctx.fill();
    });
    ctx.globalAlpha = 1;
  }
  sample.addEventListener('click', () => {
    lost = points.map(() => Math.random() < 0.5);
    status.textContent = (points.length - lost.filter(Boolean).length) + ' of 1,155 remain';
    sample.textContent = 'Resample';
    reset.hidden = false;
    draw();
  });
  reset.addEventListener('click', () => {
    lost = [];
    status.textContent = '1,155 physical qubits';
    sample.textContent = 'Sample 50% loss';
    reset.hidden = true;
    sample.focus();
    draw();
  });
  figure.querySelector('.experiment').hidden = false;
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', draw);
  draw();
}

const copy = document.querySelector('#copy');
if (copy) {
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    const code = document.querySelector('#citation code');
    const feedback = document.querySelector('#feedback');
    try {
      await navigator.clipboard.writeText(code.textContent);
      feedback.textContent = 'Copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      feedback.textContent = 'Selected for manual copying';
    }
  });
}
