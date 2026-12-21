from django.db import models

class Prize(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nombre del Premio")
    subtitle = models.CharField(max_length=150, blank=True, default="", verbose_name="Subtítulo / Valor")
    icon = models.CharField(max_length=50, default="🎁", verbose_name="Icono / Emoji")
    color = models.CharField(max_length=20, default="#e63946", verbose_name="Color de Casilla")
    text_color = models.CharField(max_length=20, default="#ffffff", verbose_name="Color de Texto")
    is_bait = models.BooleanField(default=False, verbose_name="¿Es el gancho/anzuelo principal?")
    is_lose = models.BooleanField(default=False, verbose_name="¿Es casilla 'Casi ganas' / Perder?")
    claim_message = models.TextField(
        blank=True,
        default="¡Has sido seleccionado! Para recibir tu premio garantizado a tu domicilio, completa tus datos y cubre el costo de gestión y envío ($4.99 USD).",
        verbose_name="Mensaje de reclamo engañoso"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Posición en la Ruleta")

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Premio"
        verbose_name_plural = "Premios"

    def __str__(self):
        return f"{self.order + 1}. {self.icon} {self.name}"


class ScamConfig(models.Model):
    MODES = [
        ('forced', '🎯 Forzar Ganador Específico (Siempre cae en el premio elegido por el expositor)'),
        ('bait_hook', '🎣 Estrategia Señuelo (1er giro: Casi ganas, 2do giro: iPhone asegurado)'),
        ('near_miss', '💔 Estrategia "Near Miss" (Cae milimétricamente junto al premio mayor)'),
        ('random', '🎲 Aleatorio Real (Modo sin trampa para comparación científica)'),
    ]

    mode = models.CharField(max_length=20, choices=MODES, default='forced', verbose_name="Modo de Manipulación")
    forced_prize = models.ForeignKey(
        Prize,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="Premio Forzado Actual"
    )
    fake_countdown_seconds = models.PositiveIntegerField(default=180, verbose_name="Segundos de Urgencia Falsa")
    fake_remaining_stock = models.PositiveIntegerField(default=3, verbose_name="Unidades Falsas Restantes")
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=4.99, verbose_name="Falsa Tarifa de Envío ($)")
    currency = models.CharField(max_length=10, default="USD", verbose_name="Moneda")
    educational_mode = models.BooleanField(default=True, verbose_name="Activar Explicaciones Académicas")

    class Meta:
        verbose_name = "Configuración del Sorteo"
        verbose_name_plural = "Configuraciones del Sorteo"

    @classmethod
    def get_settings(cls):
        config, created = cls.objects.get_or_create(id=1)
        if not config.forced_prize:
            first_bait = Prize.objects.filter(is_bait=True).first() or Prize.objects.first()
            if first_bait:
                config.forced_prize = first_bait
                config.save(update_fields=['forced_prize'])
        return config

    def __str__(self):
        return f"Configuración Activa - Modo: {self.get_mode_display()}"


class SpinLog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")
    prize = models.ForeignKey(Prize, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Premio Obtenido")
    prize_name_backup = models.CharField(max_length=150, blank=True, default="", verbose_name="Nombre de Respaldo")
    mode_used = models.CharField(max_length=50, verbose_name="Estrategia Aplicada")
    was_rigged = models.BooleanField(default=True, verbose_name="¿Fue Manipulado?")
    claimed_attempt = models.BooleanField(default=False, verbose_name="¿Intentó Reclamar (Víctima)?")
    victim_name = models.CharField(max_length=150, blank=True, default="", verbose_name="Nombre Ingresado")
    victim_email = models.CharField(max_length=150, blank=True, default="", verbose_name="Correo Ingresado")
    victim_phone = models.CharField(max_length=50, blank=True, default="", verbose_name="Teléfono")
    victim_address = models.CharField(max_length=255, blank=True, default="", verbose_name="Dirección de Envío")
    masked_card = models.CharField(max_length=50, blank=True, default="", verbose_name="Tarjeta Enmascarada")
    tracking_code = models.CharField(max_length=50, blank=True, default="", verbose_name="Código de Seguimiento Falso")
    ip_address = models.CharField(max_length=50, blank=True, default="127.0.0.1", verbose_name="IP")
    session_key = models.CharField(max_length=100, blank=True, default="", verbose_name="ID de Sesión")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Registro de Giro"
        verbose_name_plural = "Registros de Giros"

    def __str__(self):
        pname = self.prize.name if self.prize else self.prize_name_backup
        return f"Giro #{self.id} -> {pname} ({'Manipulado' if self.was_rigged else 'Aleatorio'})"
