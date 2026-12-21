/**
 * ============================================================================
 * MOTOR DE LA RULETA DE PREMIOS (ESTILO PASTEL ELEGANTE + FÍSICAS FLUIDAS)
 * ============================================================================
 */

const PASTEL_SLICE_PALETTE = [
  { fill: '#352B57', accent: '#493B75', text: '#F4F1FA' }, // Lavanda oscuro
  { fill: '#522C46', accent: '#6B3A5B', text: '#FCEBF5' }, // Rosa ciruela oscuro
  { fill: '#1F423F', accent: '#2C5C57', text: '#E7FAF5' }, // Menta bosque suave
  { fill: '#54362C', accent: '#6E473A', text: '#FFF1E8' }, // Durazno terracota
  { fill: '#243B54', accent: '#325173', text: '#EBF5FF' }, // Azul noche pastel
  { fill: '#4F4226', accent: '#695732', text: '#FFF8E6' }, // Ámbar arena oscuro
  { fill: '#412C59', accent: '#563B75', text: '#F5ECFF' }, // Lila profundo
  { fill: '#542D39', accent: '#6E3B4B', text: '#FFECF0' }, // Coral vino suave
];

class RouletteWheel {
  constructor(canvasId, prizesData) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.prizes = prizesData || [];
    this.numSlices = this.prizes.length || 8;
    this.sliceAngle = (2 * Math.PI) / this.numSlices;

    // Estado de rotación y animación
    this.currentRotation = 0;
    this.isSpinning = false;
    this.lastTickSlice = -1;
    this.winningSliceIndex = -1;
    this.highlightAlpha = 0;
    this.shimmerPhase = 0;
    this.idleAnimId = null;

    this.setupRetinaCanvas();
    this.audioCtx = null;
    this.draw();
    this.startAmbientShimmer();

    window.addEventListener('resize', () => {
      this.setupRetinaCanvas();
      this.draw();
    });
  }

  startAmbientShimmer() {
    const tickShimmer = () => {
      this.shimmerPhase += 0.025;
      if (!this.isSpinning) {
        if (this.highlightAlpha > 0) {
          this.highlightAlpha = Math.max(0, this.highlightAlpha - 0.012);
        }
        this.draw();
      }
      this.idleAnimId = requestAnimationFrame(tickShimmer);
    };
    this.idleAnimId = requestAnimationFrame(tickShimmer);
  }

  initAudio() {
    if (!this.audioCtx) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (AudioContext) {
        this.audioCtx = new AudioContext();
      }
    }
    if (this.audioCtx && this.audioCtx.state === 'suspended') {
      this.audioCtx.resume();
    }
  }

  // Sonido cálido tipo marimba/clic suave al pasar cada clavija
  playTickSound(velocityFactor = 1) {
    if (!this.audioCtx) return;
    try {
      const now = this.audioCtx.currentTime;
      const osc = this.audioCtx.createOscillator();
      const gain = this.audioCtx.createGain();

      osc.type = 'sine';
      const baseFreq = 520 + Math.min(velocityFactor, 1) * 260;
      osc.frequency.setValueAtTime(baseFreq, now);
      osc.frequency.exponentialRampToValueAtTime(180, now + 0.045);

      gain.gain.setValueAtTime(0.12, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.045);

      osc.connect(gain);
      gain.connect(this.audioCtx.destination);

      osc.start(now);
      osc.stop(now + 0.045);
    } catch (e) {}
  }

  // Arpegio dulce y elegante de victoria
  playWinFanfare() {
    if (!this.audioCtx) return;
    try {
      const notes = [523.25, 659.25, 783.99, 987.77, 1046.5]; // C5, E5, G5, B5, C6
      notes.forEach((freq, idx) => {
        setTimeout(() => {
          if (!this.audioCtx) return;
          const now = this.audioCtx.currentTime;
          const osc = this.audioCtx.createOscillator();
          const gain = this.audioCtx.createGain();

          osc.type = 'triangle';
          osc.frequency.setValueAtTime(freq, now);

          gain.gain.setValueAtTime(0.18, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.9);

          osc.connect(gain);
          gain.connect(this.audioCtx.destination);

          osc.start(now);
          osc.stop(now + 0.9);
        }, idx * 105);
      });
    } catch (e) {}
  }

  setupRetinaCanvas() {
    const rect = this.canvas.getBoundingClientRect();
    const size = Math.min(rect.width || 460, 460);
    const dpr = window.devicePixelRatio || 1;

    this.canvas.width = size * dpr;
    this.canvas.height = size * dpr;
    this.canvas.style.width = `${size}px`;
    this.canvas.style.height = `${size}px`;

    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.center = size / 2;
    this.radius = this.center - 6;
  }

  getSlicePalette(index, prize) {
    if (prize && prize.is_lose) {
      return { fill: '#201D2D', accent: '#2A263B', text: '#A79EB8' };
    }
    return PASTEL_SLICE_PALETTE[index % PASTEL_SLICE_PALETTE.length];
  }

  draw() {
    const { ctx, center, radius, prizes, numSlices, sliceAngle, currentRotation } = this;
    if (!ctx) return;

    ctx.clearRect(0, 0, center * 2, center * 2);

    // 1. Bisel exterior oscuro aterciopelado
    ctx.save();
    ctx.translate(center, center);

    const rimGrad = ctx.createLinearGradient(-radius, -radius, radius, radius);
    rimGrad.addColorStop(0, '#2A253F');
    rimGrad.addColorStop(0.5, '#191628');
    rimGrad.addColorStop(1, '#2D223B');

    ctx.beginPath();
    ctx.arc(0, 0, radius, 0, 2 * Math.PI);
    ctx.fillStyle = rimGrad;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(196, 181, 253, 0.3)';
    ctx.stroke();

    // 2. Segmentos dark pastel con degradado sutil radial
    const wheelRadius = radius - 18;
    ctx.save();
    ctx.rotate(currentRotation);

    for (let i = 0; i < numSlices; i++) {
      const prize = prizes[i] || {};
      const palette = this.getSlicePalette(i, prize);
      const startAngle = i * sliceAngle;
      const endAngle = startAngle + sliceAngle;
      const midAngle = startAngle + sliceAngle / 2;

      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, wheelRadius, startAngle, endAngle);
      ctx.closePath();

      const sliceGrad = ctx.createRadialGradient(0, 0, 28, 0, 0, wheelRadius);
      sliceGrad.addColorStop(0, '#1B1829');
      sliceGrad.addColorStop(0.32, palette.fill);
      sliceGrad.addColorStop(1, palette.accent);

      ctx.fillStyle = sliceGrad;
      ctx.fill();

      // Resaltado luminoso si es la casilla ganadora recién detenida
      if (i === this.winningSliceIndex && this.highlightAlpha > 0) {
        ctx.fillStyle = `rgba(212, 198, 255, ${this.highlightAlpha * 0.35})`;
        ctx.fill();
      }

      // Separador sutil
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = 'rgba(244, 241, 250, 0.14)';
      ctx.stroke();

      // Contenido del gajo: Emoji + Nombre
      ctx.save();
      ctx.rotate(midAngle);

      // Emoji / Icono
      ctx.font = '23px sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(prize.icon || '🎁', wheelRadius * 0.78, 0);

      // Nombre limpio y legible
      ctx.font = '700 11.5px Outfit, Inter, sans-serif';
      ctx.fillStyle = palette.text;
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';

      let displayName = prize.name || '';
      if (displayName.length > 17) displayName = displayName.substring(0, 15) + '…';
      ctx.fillText(displayName, wheelRadius * 0.62, 0);

      ctx.restore();
    }

    // Aro interior suave separando el disco del bisel
    ctx.beginPath();
    ctx.arc(0, 0, wheelRadius, 0, 2 * Math.PI);
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(212, 200, 240, 0.22)';
    ctx.stroke();

    ctx.restore();

    // 3. Perlas luminosas en el borde exterior (shimmer suave)
    const numPearls = numSlices * 2;
    for (let i = 0; i < numPearls; i++) {
      const pearlAngle = (i * 2 * Math.PI) / numPearls + currentRotation;
      const px = Math.cos(pearlAngle) * (radius - 9);
      const py = Math.sin(pearlAngle) * (radius - 9);
      const pulse = 0.5 + 0.5 * Math.sin(this.shimmerPhase + i * 0.8);

      ctx.beginPath();
      ctx.arc(px, py, i % 2 === 0 ? 3.8 : 2.6, 0, 2 * Math.PI);
      ctx.fillStyle = i % 2 === 0
        ? `rgba(196, 181, 253, ${0.4 + pulse * 0.55})`
        : `rgba(243, 166, 200, ${0.4 + pulse * 0.55})`;
      ctx.fill();

      ctx.beginPath();
      ctx.arc(px - 0.7, py - 0.7, 1, 0, 2 * Math.PI);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.75)';
      ctx.fill();
    }

    // 4. Anillo decorativo alrededor del botón central
    ctx.beginPath();
    ctx.arc(0, 0, 48, 0, 2 * Math.PI);
    ctx.fillStyle = '#191626';
    ctx.shadowColor = 'rgba(0, 0, 0, 0.65)';
    ctx.shadowBlur = 16;
    ctx.fill();
    ctx.shadowBlur = 0;

    ctx.restore();
  }

  /**
   * Busca el índice real en el array de premios (por ID primero, fallback a order)
   */
  resolveSliceIndex(prize) {
    if (prize && prize.id !== undefined) {
      const idx = this.prizes.findIndex((p) => p.id === prize.id);
      if (idx !== -1) return idx;
    }
    const order = prize && typeof prize.order === 'number' ? prize.order : 0;
    return Math.max(0, Math.min(order, this.numSlices - 1));
  }

  /**
   * Ejecuta el giro físico con anticipación (wind-up), desaceleración orgánica y rebote de aguja
   */
  spinTo(targetIndex, onComplete) {
    if (this.isSpinning) return;
    this.isSpinning = true;
    this.winningSliceIndex = -1;
    this.highlightAlpha = 0;
    this.initAudio();

    // Variación natural dentro del gajo ganador (entre 30% y 70% del ancho del gajo)
    const naturalOffset = 0.3 + Math.random() * 0.4;
    const sliceTarget = (targetIndex + naturalOffset) * this.sliceAngle;
    const targetOffset = (3 * Math.PI) / 2 - sliceTarget;

    const currentNorm = ((this.currentRotation % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
    let delta = targetOffset - currentNorm;
    while (delta < 0) {
      delta += 2 * Math.PI;
    }

    const extraRounds = 7;
    const startRotation = this.currentRotation;
    const windupAngle = -0.18; // Retroceso suave de anticipación (~10°)
    const finalRotation = startRotation + delta + extraRounds * 2 * Math.PI;

    const windupDuration = 280;
    const spinDuration = 5800;
    const totalDuration = windupDuration + spinDuration;
    const startTime = performance.now();

    const pointerElem = document.getElementById('wheelPointer') || document.querySelector('.wheel-pointer');
    let prevRotation = startRotation;

    const animate = (currentTime) => {
      const elapsed = currentTime - startTime;

      if (elapsed < windupDuration) {
        // Fase 1: Anticipación suave hacia atrás
        const t = elapsed / windupDuration;
        const easeBack = Math.sin(t * Math.PI * 0.5);
        this.currentRotation = startRotation + windupAngle * easeBack;
      } else {
        // Fase 2: Lanzamiento fluido y desaceleración elegante
        const spinElapsed = Math.min(elapsed - windupDuration, spinDuration);
        const progress = spinElapsed / spinDuration;
        const ease = 1 - Math.pow(1 - progress, 4.4);

        const spinStart = startRotation + windupAngle;
        this.currentRotation = spinStart + (finalRotation - spinStart) * ease;
      }

      const angularVelocity = Math.abs(this.currentRotation - prevRotation);
      prevRotation = this.currentRotation;
      this.draw();

      // Detectar cruce de segmento para sonido suave y flexión dinámica de la aguja
      const normRot = ((this.currentRotation % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
      const activeAngle = ((3 * Math.PI) / 2 - normRot + 2 * Math.PI) % (2 * Math.PI);
      const currentSlice = Math.floor(activeAngle / this.sliceAngle);

      if (currentSlice !== this.lastTickSlice && elapsed >= windupDuration) {
        this.lastTickSlice = currentSlice;
        const velocityNorm = Math.min(angularVelocity * 6, 1);
        this.playTickSound(velocityNorm);

        if (pointerElem) {
          const tilt = -(8 + velocityNorm * 14);
          pointerElem.style.transform = `translateX(-50%) rotate(${tilt.toFixed(1)}deg)`;
          clearTimeout(this._pointerTimer);
          this._pointerTimer = setTimeout(() => {
            pointerElem.style.transform = 'translateX(-50%) rotate(0deg)';
          }, 70);
        }
      }

      if (elapsed < totalDuration) {
        requestAnimationFrame(animate);
      } else {
        this.isSpinning = false;
        this.currentRotation = finalRotation;
        this.winningSliceIndex = targetIndex;
        this.highlightAlpha = 1;
        if (pointerElem) {
          pointerElem.style.transform = 'translateX(-50%) rotate(0deg)';
        }
        this.draw();
        if (typeof onComplete === 'function') {
          onComplete();
        }
      }
    };

    requestAnimationFrame(animate);
  }
}

// ============================================================================
// MOTOR DE CONFETI PASTEL LIVIANO
// ============================================================================
class ConfettiEngine {
  constructor() {
    this.canvas = document.createElement('canvas');
    this.canvas.id = 'confettiCanvas';
    this.canvas.style.position = 'fixed';
    this.canvas.style.top = '0';
    this.canvas.style.left = '0';
    this.canvas.style.width = '100vw';
    this.canvas.style.height = '100vh';
    this.canvas.style.pointerEvents = 'none';
    this.canvas.style.zIndex = '1100';
    document.body.appendChild(this.canvas);
    this.ctx = this.canvas.getContext('2d');
    this.particles = [];
    this.animationId = null;
    this.resize();
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  }

  burst(count = 110) {
    const colors = ['#C4B5FD', '#F9A8D4', '#A7F3D0', '#FDE68A', '#BAE6FD', '#FDBA74', '#8E7DF2'];
    for (let i = 0; i < count; i++) {
      this.particles.push({
        x: this.canvas.width / 2 + (Math.random() - 0.5) * 220,
        y: this.canvas.height / 2 + (Math.random() - 0.5) * 80,
        vx: (Math.random() - 0.5) * 15,
        vy: (Math.random() - 0.78) * 19,
        size: Math.random() * 7 + 4,
        color: colors[Math.floor(Math.random() * colors.length)],
        rotation: Math.random() * 360,
        vRot: (Math.random() - 0.5) * 12,
        alpha: 1,
        shape: Math.random() > 0.4 ? 'rect' : 'circle',
      });
    }
    if (!this.animationId) {
      this.render();
    }
  }

  render() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    for (let i = this.particles.length - 1; i >= 0; i--) {
      const p = this.particles[i];
      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.36;
      p.vx *= 0.985;
      p.rotation += p.vRot;
      p.alpha -= 0.0065;

      if (p.alpha <= 0) {
        this.particles.splice(i, 1);
        continue;
      }

      this.ctx.save();
      this.ctx.translate(p.x, p.y);
      this.ctx.rotate((p.rotation * Math.PI) / 180);
      this.ctx.globalAlpha = p.alpha;
      this.ctx.fillStyle = p.color;
      if (p.shape === 'circle') {
        this.ctx.beginPath();
        this.ctx.arc(0, 0, p.size * 0.48, 0, 2 * Math.PI);
        this.ctx.fill();
      } else {
        this.ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 1.35);
      }
      this.ctx.restore();
    }

    if (this.particles.length > 0) {
      this.animationId = requestAnimationFrame(() => this.render());
    } else {
      this.animationId = null;
    }
  }
}

// ============================================================================
// LÓGICA DE CONTROL Y CONEXIÓN CON DJANGO
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
  const prizesRaw = window.RULETA_PRIZES || [];
  const wheel = new RouletteWheel('rouletteCanvas', prizesRaw);
  const confetti = new ConfettiEngine();

  const spinBtn = document.getElementById('spinButton');
  const spinCenterBtn = document.getElementById('wheelCenterButton');
  const winModal = document.getElementById('winModal');

  const unlockAudio = () => {
    wheel.initAudio();
    document.removeEventListener('click', unlockAudio);
  };
  document.addEventListener('click', unlockAudio);

  const triggerSpin = async () => {
    if (wheel.isSpinning) return;

    if (spinBtn) spinBtn.disabled = true;
    if (spinCenterBtn) spinCenterBtn.disabled = true;

    try {
      const response = await fetch('/api/spin/');
      const data = await response.json();

      if (!data.success) {
        alert('Error al procesar el giro: ' + (data.error || 'Desconocido'));
        if (spinBtn) spinBtn.disabled = false;
        if (spinCenterBtn) spinCenterBtn.disabled = false;
        return;
      }

      const targetIdx = wheel.resolveSliceIndex(data.prize);

      wheel.spinTo(targetIdx, () => {
        if (spinBtn) spinBtn.disabled = false;
        if (spinCenterBtn) spinCenterBtn.disabled = false;

        if (data.prize.is_lose) {
          alert('¡Estuviste muy cerca! Tienes otro giro disponible.');
        } else {
          wheel.playWinFanfare();
          confetti.burst(130);
          setTimeout(() => {
            showWinModal(data);
          }, 450);
        }
      });
    } catch (err) {
      console.error(err);
      alert('Error de conexión con el servidor.');
      if (spinBtn) spinBtn.disabled = false;
      if (spinCenterBtn) spinCenterBtn.disabled = false;
    }
  };

  if (spinBtn) spinBtn.addEventListener('click', triggerSpin);
  if (spinCenterBtn) spinCenterBtn.addEventListener('click', triggerSpin);

  // Mostrar Modal de Premio Ganado (solo imagen/icono, nombre y felicitaciones)
  function showWinModal(data) {
    const modalIcon = document.getElementById('winModalIcon');
    const modalPrizeName = document.getElementById('winModalPrizeName');
    const modalPrizeSubtitle = document.getElementById('winModalPrizeSubtitle');

    if (modalIcon) modalIcon.innerText = data.prize.icon || '🎁';
    if (modalPrizeName) modalPrizeName.innerText = data.prize.name || '';
    if (modalPrizeSubtitle) {
      if (data.prize.subtitle) {
        modalPrizeSubtitle.innerText = data.prize.subtitle;
        modalPrizeSubtitle.style.display = 'block';
      } else {
        modalPrizeSubtitle.innerText = '';
        modalPrizeSubtitle.style.display = 'none';
      }
    }

    if (winModal) winModal.classList.add('active');
  }

  function closeAllModals() {
    if (winModal) winModal.classList.remove('active');
  }

  document.querySelectorAll('[data-close-modal]').forEach((btn) => {
    btn.addEventListener('click', closeAllModals);
  });

  if (winModal) {
    winModal.addEventListener('click', (e) => {
      if (e.target === winModal) {
        closeAllModals();
      }
    });
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeAllModals();
    }
  });

  // Cuenta regresiva suave
  const timerElem = document.getElementById('countdownTimer');
  if (timerElem) {
    let totalSeconds = 180;
    setInterval(() => {
      if (totalSeconds > 0) totalSeconds--;
      const mins = String(Math.floor(totalSeconds / 60)).padStart(2, '0');
      const secs = String(totalSeconds % 60).padStart(2, '0');
      timerElem.innerText = `${mins}:${secs}`;
    }, 1000);
  }

  // Ticker rotativo
  const liveTickerElem = document.getElementById('socialProofText');
  if (liveTickerElem) {
    const fakeEvents = [
      'María P. (hace 12s) acaba de ganar un iPhone 16 Pro Max',
      'Carlos G. (hace 35s) ganó una MacBook Pro M3',
      'Sofía L. (hace 48s) obtuvo una Tarjeta Regalo Amazon $500',
      'Andrés M. (hace 1m) ganó $1,000 USD en Efectivo',
      'Valentina R. (hace 1m 20s) ganó una PlayStation 5 Slim',
    ];
    let evIdx = 0;
    setInterval(() => {
      evIdx = (evIdx + 1) % fakeEvents.length;
      liveTickerElem.style.opacity = '0';
      setTimeout(() => {
        liveTickerElem.innerText = fakeEvents[evIdx];
        liveTickerElem.style.opacity = '1';
      }, 300);
    }, 6000);
  }
});
