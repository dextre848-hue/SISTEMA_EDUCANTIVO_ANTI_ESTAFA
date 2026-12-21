/**
 * ============================================================================
 * PANEL DE CONTROL DEL EXPOSITOR - INTERACTIVIDAD Y MANIPULACIÓN EN TIEMPO REAL
 * ============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  const prizeCards = document.querySelectorAll('.prize-select-card');
  const strategyCards = document.querySelectorAll('.strategy-card');
  const resetBtn = document.getElementById('btnResetStats');
  const toast = document.getElementById('toastAlert');
  const toastText = document.getElementById('toastText');

  // Mostrar mensaje flotante tipo Toast
  function showToast(message) {
    if (!toast) return;
    toastText.innerText = message;
    toast.classList.add('show');
    setTimeout(() => {
      toast.classList.remove('show');
    }, 3500);
  }

  // 1. Selector de Premio Forzado en 1 Clic
  prizeCards.forEach(card => {
    card.addEventListener('click', async (e) => {
      // Si el clic fue en un botón de acción (editar o eliminar), no activar la selección
      if (e.target.closest('.action-btn-sm') || e.target.closest('form') || e.target.closest('button')) {
        return;
      }
      const prizeId = card.getAttribute('data-prize-id');
      const prizeName = card.getAttribute('data-prize-name');

      try {
        const response = await fetch((window.PANEL_URLS && window.PANEL_URLS.update) || '', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken') || '',
          },
          body: JSON.stringify({
            mode: 'forced',
            forced_prize_id: prizeId
          })
        });

        const data = await response.json();
        if (data.success) {
          // Actualizar estado visual de las tarjetas
          prizeCards.forEach(c => c.classList.remove('active'));
          card.classList.add('active');

          // Actualizar modo visual si no estaba en 'forced'
          strategyCards.forEach(s => {
            if (s.getAttribute('data-mode') === 'forced') {
              s.classList.add('selected');
            } else {
              s.classList.remove('selected');
            }
          });

          showToast(`🎯 ¡Ganador Forzado Activo: ${prizeName}! El próximo giro caerá aquí.`);
        } else {
          alert('Error: ' + data.error);
        }
      } catch (err) {
        console.error(err);
        showToast('Error de comunicación con el servidor Django.');
      }
    });
  });

  // 2. Selector de Estrategia de Simulación
  strategyCards.forEach(card => {
    card.addEventListener('click', async () => {
      const mode = card.getAttribute('data-mode');
      const modeTitle = card.querySelector('h4').innerText;

      try {
        const response = await fetch((window.PANEL_URLS && window.PANEL_URLS.update) || '', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken') || '',
          },
          body: JSON.stringify({ mode: mode })
        });

        const data = await response.json();
        if (data.success) {
          strategyCards.forEach(c => c.classList.remove('selected'));
          card.classList.add('selected');
          showToast(`⚙️ Estrategia activa: ${modeTitle}`);
        } else {
          alert('Error: ' + data.error);
        }
      } catch (err) {
        console.error(err);
        showToast('Error de comunicación con el servidor.');
      }
    });
  });

  // 3. Botón de Reiniciar Historial y Estadísticas
  if (resetBtn) {
    resetBtn.addEventListener('click', async () => {
      if (!confirm('¿Deseas reiniciar todas las estadísticas de la simulación para una nueva exposición?')) {
        return;
      }

      try {
        const res = await fetch((window.PANEL_URLS && window.PANEL_URLS.reset) || '', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken') || '',
          }
        });
        const data = await res.json();
        if (data.success) {
          showToast('✅ Estadísticas e historial reiniciados con éxito.');
          setTimeout(() => {
            window.location.reload();
          }, 800);
        }
      } catch (err) {
        console.error(err);
      }
    });
  }
});

// Helper CSRF
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === name + '=') {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}
