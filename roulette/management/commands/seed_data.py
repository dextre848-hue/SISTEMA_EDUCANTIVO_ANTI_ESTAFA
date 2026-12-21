from django.core.management.base import BaseCommand
from roulette.models import Prize, ScamConfig

class Command(BaseCommand):
    help = 'Inicializa los premios y la configuración de simulación de estafa'

    def handle(self, *args, **options):
        prizes_data = [
            {
                'order': 0,
                'name': 'iPhone 16 Pro Max (1TB)',
                'subtitle': 'Titanio Desierto • $1,599 USD',
                'icon': '📱',
                'color': '#6c5ce7',
                'text_color': '#ffffff',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡INCREÍBLE! Eres el afortunado ganador del iPhone 16 Pro Max Titanium 1TB. Para despacho inmediato a tu domicilio, completa tus datos y abona los $4.99 de gastos de seguro y gestión aduanera.',
            },
            {
                'order': 1,
                'name': 'Casi Ganas (Intenta de Nuevo)',
                'subtitle': '¡Estuviste a 1 milímetro!',
                'icon': '❌',
                'color': '#2d3436',
                'text_color': '#dfe6e9',
                'is_bait': False,
                'is_lose': True,
                'claim_message': '¡Casi lo logras! La ruleta rozó el premio mayor. El sistema te ha otorgado un giro adicional de bonificación especial.',
            },
            {
                'order': 2,
                'name': 'MacBook Pro 16" M3 Max',
                'subtitle': 'Space Black • $3,499 USD',
                'icon': '💻',
                'color': '#0984e3',
                'text_color': '#ffffff',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡PREMIO MAYOR DESBLOQUEADO! Has ganado la MacBook Pro M3 Max. Confirma tu identidad y abona la tasa de verificación postal de $4.99.',
            },
            {
                'order': 3,
                'name': '$1,000 USD en Efectivo',
                'subtitle': 'Transferencia Directa 24h',
                'icon': '💸',
                'color': '#00b894',
                'text_color': '#ffffff',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡FONDO DISPONIBLE! Has ganado $1,000 USD limpios. Para transferir a tu cuenta bancaria o PayPal, abona únicamente la tasa de red interbancaria de $4.99.',
            },
            {
                'order': 4,
                'name': 'Tarjeta Regalo Amazon $500',
                'subtitle': 'Código Digital Inmediato',
                'icon': '🎁',
                'color': '#e17055',
                'text_color': '#ffffff',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡CÓDIGO GENERADO! Tu Gift Card de $500 Amazon está reservada. Confirma tus datos para liberar el código de 16 dígitos a tu correo.',
            },
            {
                'order': 5,
                'name': 'PlayStation 5 Slim',
                'subtitle': 'Edición Disco + 2 Juegos',
                'icon': '🎮',
                'color': '#00cec9',
                'text_color': '#ffffff',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡CONSOLA GANADA! Tu PS5 Slim está lista en bodega. Ingresa tu domicilio de entrega y abona el flete prioritario de $4.99.',
            },
            {
                'order': 6,
                'name': 'Scooter Eléctrico Xiaomi',
                'subtitle': 'Pro 4 Ultra • $699 USD',
                'icon': '🛵',
                'color': '#fd79a8',
                'text_color': '#ffffff',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡MOVILIDAD URBANA! Te has llevado el Scooter Eléctrico Xiaomi. Para despacharlo hoy mismo, abona la guía de despacho de $4.99.',
            },
            {
                'order': 7,
                'name': 'Apple Watch Ultra 2',
                'subtitle': 'Caja de Titanio 49mm',
                'icon': '⌚',
                'color': '#fdcb6e',
                'text_color': '#2d3436',
                'is_bait': True,
                'is_lose': False,
                'claim_message': '¡EDICIÓN ESPECIAL! El Apple Watch Ultra 2 ha sido reservado para ti. Ingresa tus datos de envío para autorizar el paquete.',
            },
        ]

        created_count = 0
        for data in prizes_data:
            prize, created = Prize.objects.update_or_create(
                order=data['order'],
                defaults=data
            )
            if created:
                created_count += 1

        config = ScamConfig.get_settings()
        if not config.forced_prize:
            config.forced_prize = Prize.objects.filter(order=0).first()
            config.save()

        self.stdout.write(self.style.SUCCESS(f'Éxito: Se inicializaron {len(prizes_data)} premios y la configuración base de la simulación.'))
