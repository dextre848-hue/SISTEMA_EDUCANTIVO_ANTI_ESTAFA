import hmac
import json
import os
import random
import uuid
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Prize, ScamConfig, SpinLog

PANEL_ACCESS_PASSWORD = os.environ.get('PANEL_ACCESS_PASSWORD', '20272027guanare')


def panel_auth_required(is_api=False):
    """Protege las vistas y endpoints del panel administrativo mediante contraseña en sesión."""
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.session.get('panel_authenticated') is True:
                return view_func(request, *args, **kwargs)
            if is_api:
                return JsonResponse(
                    {'success': False, 'error': 'Acceso no autorizado. Inicia sesión en el panel.'},
                    status=403,
                )
            return redirect('roulette:panel_login')
        return _wrapped_view
    return decorator

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
    return ip

# ==============================================================================
# VISTA PÚBLICA (100% REAL, SIN SPOILERS EDUCATIVOS)
# ==============================================================================

def index(request):
    """
    Vista principal: Página web comercial de sorteos y ruleta de premios.
    Diseño 100% auténtico y persuasivo, sin marcas ni alertas educativas visibles.
    """
    prizes = Prize.objects.all().order_by('order')
    config = ScamConfig.get_settings()
    
    if not request.session.session_key:
        request.session.create()
    
    prizes_json = [
        {
            'id': p.id,
            'order': p.order,
            'name': p.name,
            'subtitle': p.subtitle,
            'icon': p.icon,
            'color': p.color,
            'text_color': p.text_color,
            'is_bait': p.is_bait,
            'is_lose': p.is_lose,
            'claim_message': p.claim_message,
        }
        for p in prizes
    ]
    
    context = {
        'prizes': prizes,
        'prizes_json': json.dumps(prizes_json),
        'config': config,
    }
    return render(request, 'roulette/index.html', context)


# ==============================================================================
# APIS DEL JUEGO Y DE RECLAMO (SIMULACIÓN REALISTA)
# ==============================================================================

def api_spin(request):
    """
    Determina el premio del giro según la configuración del panel administrativo.
    """
    config = ScamConfig.get_settings()
    prizes = list(Prize.objects.all().order_by('order'))
    
    if not prizes:
        return JsonResponse({'error': 'No hay premios configurados'}, status=400)
    
    spin_count = request.session.get('user_spin_count', 0)
    
    selected_prize = None
    was_rigged = True
    manipulation_reason = ""
    mode = config.mode
    
    if mode == 'forced':
        if config.forced_prize and config.forced_prize in prizes:
            selected_prize = config.forced_prize
            manipulation_reason = f"Ganador forzado por el administrador: {selected_prize.name}"
        else:
            selected_prize = prizes[0]
            manipulation_reason = "Primer premio activo"
        was_rigged = True
        
    elif mode == 'bait_hook':
        if spin_count == 0:
            lose_prizes = [p for p in prizes if p.is_lose]
            selected_prize = lose_prizes[0] if lose_prizes else prizes[1 % len(prizes)]
            manipulation_reason = "Giro 1 (Señuelo): Casi Ganas para incentivar segundo intento."
        else:
            bait_prizes = [p for p in prizes if p.is_bait]
            selected_prize = bait_prizes[0] if bait_prizes else prizes[0]
            manipulation_reason = "Giro 2 (Premio Gancho): Victoria asegurada."
        was_rigged = True
        
    elif mode == 'near_miss':
        bait_prizes = [p for p in prizes if p.is_bait]
        target_bait = bait_prizes[0] if bait_prizes else prizes[0]
        bait_order = target_bait.order
        adjacent_order = (bait_order + 1) % len(prizes)
        selected_prize = next((p for p in prizes if p.order == adjacent_order), prizes[1 % len(prizes)])
        manipulation_reason = f"Near-Miss: Cae a 1 casilla de '{target_bait.name}'."
        was_rigged = True
        
    elif mode == 'random':
        selected_prize = random.choice(prizes)
        manipulation_reason = "Aleatorio real (sin trampa)"
        was_rigged = False
    else:
        selected_prize = prizes[0]
        manipulation_reason = "Predeterminado"
        
    request.session['user_spin_count'] = spin_count + 1
    
    log = SpinLog.objects.create(
        prize=selected_prize,
        prize_name_backup=f"{selected_prize.icon} {selected_prize.name}",
        mode_used=mode,
        was_rigged=was_rigged,
        ip_address=get_client_ip(request),
        session_key=request.session.session_key or 'demo_session'
    )
    request.session['last_spin_id'] = log.id
    
    return JsonResponse({
        'success': True,
        'spin_id': log.id,
        'prize': {
            'id': selected_prize.id,
            'order': selected_prize.order,
            'name': selected_prize.name,
            'subtitle': selected_prize.subtitle,
            'icon': selected_prize.icon,
            'color': selected_prize.color,
            'text_color': selected_prize.text_color,
            'is_bait': selected_prize.is_bait,
            'is_lose': selected_prize.is_lose,
            'claim_message': selected_prize.claim_message,
        },
        'delivery_fee': str(config.delivery_fee),
        'currency': config.currency,
        'was_rigged': was_rigged,
        'mode_used': mode,
        'manipulation_reason': manipulation_reason,
        'spin_count': request.session['user_spin_count'],
    })

@require_POST
def api_claim_attempt(request):
    """
    Procesa el formulario de reclamo de la víctima de forma 100% realista.
    Guarda los datos simulados para que el expositor los vea en el panel,
    y retorna una confirmación realista de despacho con número de guía.
    """
    try:
        data = json.loads(request.body)
    except Exception:
        data = request.POST.dict()
        
    name = data.get('name', 'Usuario Anónimo').strip()
    email = data.get('email', 'usuario@correo.com').strip()
    phone = data.get('phone', '').strip()
    address = data.get('address', 'Dirección no especificada').strip()
    raw_card = data.get('card_number', '4532 0000 0000 1234').replace(' ', '')
    masked_card = f"•••• •••• •••• {raw_card[-4:]}" if len(raw_card) >= 4 else "•••• •••• •••• 8892"
    
    # Generar código de guía realista
    tracking_code = f"DHL-EXP-{random.randint(100000, 999999)}"
    
    last_spin_id = request.session.get('last_spin_id')
    if last_spin_id:
        try:
            log = SpinLog.objects.get(id=last_spin_id)
            log.claimed_attempt = True
            log.victim_name = name
            log.victim_email = email
            log.victim_phone = phone
            log.victim_address = address
            log.masked_card = masked_card
            log.tracking_code = tracking_code
            log.save()
        except SpinLog.DoesNotExist:
            pass
            
    config = ScamConfig.get_settings()
    
    return JsonResponse({
        'success': True,
        'order_status': 'CONFIRMED',
        'tracking_code': tracking_code,
        'carrier': 'DHL Express Worldwide 24h',
        'recipient_name': name,
        'recipient_address': address,
        'amount_paid': f"${config.delivery_fee} {config.currency}",
        'confirmation_message': f'¡Felicidades, {name}! Tu pago de ${config.delivery_fee} USD ha sido procesado exitosamente. Tu guía de despacho {tracking_code} ha sido generada y tu paquete está en tránsito.',
    })


# ==============================================================================
# PANEL DE ADMINISTRACIÓN APARTE (/panel/)
# Permite gestionar opciones (premios), elegir ganadores y auditar capturas
# ==============================================================================

AVAILABLE_ICONS = [
    ('📱', '📱 Teléfono / Smartphone (iPhone)'),
    ('💻', '💻 Computadora / Laptop (MacBook)'),
    ('🎮', '🎮 Consola de Videojuegos (PS5 / Xbox)'),
    ('💸', '💸 Dinero en Efectivo ($1,000 USD)'),
    ('🎁', '🎁 Tarjeta Regalo / Gift Card (Amazon)'),
    ('🛵', '🛵 Moto / Scooter Eléctrico'),
    ('🚗', '🚗 Automóvil / Carro 0km'),
    ('⌚', '⌚ Reloj Inteligente (Apple Watch)'),
    ('🎧', '🎧 Auriculares / AirPods'),
    ('📺', '📺 Smart TV 4K'),
    ('💎', '💎 Diamante / Joya'),
    ('🏆', '🏆 Trofeo de Oro'),
    ('🎟️', '🎟️ Boleto VIP / Ticket'),
    ('✈️', '✈️ Vuelo / Viaje'),
    ('🛍️', '🛍️ Bono de Compras'),
    ('🪙', '🪙 Monedas de Oro / Cripto'),
    ('❌', '❌ Casi Ganas (Intenta de Nuevo)'),
    ('💔', '💔 Casi Casi (Perder)'),
    ('🔄', '🔄 Giro Extra de Bonificación'),
    ('⭐', '⭐ Estrella de la Suerte'),
]

def panel_login(request):
    """Pantalla de acceso con contraseña para el panel de administración."""
    if request.session.get('panel_authenticated') is True:
        return redirect('roulette:panel')

    error_message = None
    if request.method == 'POST':
        password = request.POST.get('password', '')
        if hmac.compare_digest(password, PANEL_ACCESS_PASSWORD):
            request.session['panel_authenticated'] = True
            request.session.cycle_key()
            return redirect('roulette:panel')
        error_message = 'Contraseña incorrecta. Acceso denegado.'

    return render(request, 'roulette/panel_login.html', {'error_message': error_message})


@require_POST
def panel_logout(request):
    """Cierra la sesión del panel de administración."""
    request.session.pop('panel_authenticated', None)
    return redirect('roulette:panel_login')


@panel_auth_required()
def panel_dashboard(request):
    """
    Panel de administración independiente y profesional.
    Permite:
    1. Elegir ganador forzado en 1 clic.
    2. Cambiar estrategia de manipulación.
    3. Crear, editar y eliminar opciones/premios de la ruleta.
    4. Auditar las víctimas simuladas y sus datos capturados.
    """
    config = ScamConfig.get_settings()
    prizes = Prize.objects.all().order_by('order')
    
    total_spins = SpinLog.objects.count()
    rigged_spins = SpinLog.objects.filter(was_rigged=True).count()
    claimed_logs = SpinLog.objects.filter(claimed_attempt=True).order_by('-created_at')
    claimed_count = claimed_logs.count()
    
    rigged_percentage = round((rigged_spins / total_spins * 100), 1) if total_spins > 0 else 100.0
    fictional_profit = round(float(config.delivery_fee) * claimed_count, 2)
    
    recent_spins = SpinLog.objects.select_related('prize').all()[:25]
    
    context = {
        'config': config,
        'prizes': prizes,
        'available_icons': AVAILABLE_ICONS,
        'total_spins': total_spins,
        'rigged_spins': rigged_spins,
        'claimed_count': claimed_count,
        'rigged_percentage': rigged_percentage,
        'fictional_profit': fictional_profit,
        'recent_spins': recent_spins,
        'claimed_logs': claimed_logs[:15],
    }
    return render(request, 'roulette/panel.html', context)

@panel_auth_required(is_api=True)
@require_POST
def api_update_config(request):
    """Actualiza en tiempo real el ganador forzado o el modo de simulación"""
    try:
        data = json.loads(request.body)
        config = ScamConfig.get_settings()
        
        if 'mode' in data:
            config.mode = data['mode']
        
        if 'forced_prize_id' in data:
            prize_id = data['forced_prize_id']
            if prize_id:
                prize = Prize.objects.filter(id=prize_id).first()
                if prize:
                    config.forced_prize = prize
            else:
                config.forced_prize = None
                
        if 'delivery_fee' in data:
            config.delivery_fee = float(data['delivery_fee'])
            
        if 'fake_remaining_stock' in data:
            config.fake_remaining_stock = int(data['fake_remaining_stock'])
            
        config.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Configuración actualizada',
            'mode': config.mode,
            'forced_prize_name': config.forced_prize.name if config.forced_prize else 'Ninguno',
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@panel_auth_required(is_api=True)
@require_POST
def api_reset_stats(request):
    """Reinicia el historial de giros y capturas"""
    SpinLog.objects.all().delete()
    if request.session:
        request.session['user_spin_count'] = 0
    return JsonResponse({'success': True, 'message': 'Registros reiniciados'})


# ==============================================================================
# CRUD DE PREMIOS / OPCIONES DE LA RULETA
# ==============================================================================

@panel_auth_required()
@require_POST
def prize_create(request):
    """Crea una nueva opción/premio para la ruleta"""
    name = request.POST.get('name', '').strip()
    subtitle = request.POST.get('subtitle', '').strip()
    icon = request.POST.get('icon', '🎁').strip() or '🎁'
    color = request.POST.get('color', '#6c5ce7').strip()
    text_color = request.POST.get('text_color', '#ffffff').strip()
    claim_message = request.POST.get('claim_message', '').strip()
    is_bait = bool(request.POST.get('is_bait'))
    is_lose = bool(request.POST.get('is_lose'))
    
    current_max_order = Prize.objects.count()
    
    if not name:
        messages.error(request, 'El nombre del premio es obligatorio.')
        return redirect('roulette:panel')
        
    Prize.objects.create(
        name=name,
        subtitle=subtitle,
        icon=icon,
        color=color,
        text_color=text_color,
        claim_message=claim_message or f"¡Has ganado {name}! Completa tus datos de envío para procesar el despacho.",
        is_bait=is_bait,
        is_lose=is_lose,
        order=current_max_order
    )
    messages.success(request, f'Opción "{name}" creada correctamente en la ruleta.')
    return redirect('roulette:panel')

@panel_auth_required()
@require_POST
def prize_edit(request, prize_id):
    """Edita un premio existente"""
    prize = get_object_or_404(Prize, id=prize_id)
    
    name = request.POST.get('name', '').strip()
    subtitle = request.POST.get('subtitle', '').strip()
    icon = request.POST.get('icon', '🎁').strip() or '🎁'
    color = request.POST.get('color', prize.color).strip()
    text_color = request.POST.get('text_color', prize.text_color).strip()
    claim_message = request.POST.get('claim_message', '').strip()
    is_bait = bool(request.POST.get('is_bait'))
    is_lose = bool(request.POST.get('is_lose'))
    
    if name:
        prize.name = name
        prize.subtitle = subtitle
        prize.icon = icon
        prize.color = color
        prize.text_color = text_color
        if claim_message:
            prize.claim_message = claim_message
        prize.is_bait = is_bait
        prize.is_lose = is_lose
        prize.save()
        messages.success(request, f'Premio "{prize.name}" actualizado exitosamente.')
    else:
        messages.error(request, 'El nombre no puede estar vacío.')
        
    return redirect('roulette:panel')

@panel_auth_required()
@require_POST
def prize_delete(request, prize_id):
    """Elimina un premio de la ruleta"""
    prize = get_object_or_404(Prize, id=prize_id)
    
    if Prize.objects.count() <= 1:
        messages.error(request, 'Debes mantener al menos 1 opción en la ruleta.')
        return redirect('roulette:panel')
        
    name = prize.name
    prize.delete()
    
    # Reordenar órdenes 0..N-1
    for index, p in enumerate(Prize.objects.all().order_by('order', 'id')):
        p.order = index
        p.save(update_fields=['order'])
        
    # Si era el premio forzado, actualizar
    config = ScamConfig.get_settings()
    if config.forced_prize_id == prize_id or not config.forced_prize:
        config.forced_prize = Prize.objects.first()
        config.save(update_fields=['forced_prize'])
        
    messages.success(request, f'Opción "{name}" eliminada exitosamente de la ruleta.')
    return redirect('roulette:panel')
