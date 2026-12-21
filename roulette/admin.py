from django.contrib import admin
from .models import Prize, ScamConfig, SpinLog

@admin.register(Prize)
class PrizeAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'icon', 'name', 'subtitle', 'color', 'is_bait', 'is_lose')
    list_display_links = ('id', 'name')
    list_editable = ('order', 'is_bait', 'is_lose')
    ordering = ('order',)

@admin.register(ScamConfig)
class ScamConfigAdmin(admin.ModelAdmin):
    list_display = ('mode', 'forced_prize', 'delivery_fee', 'educational_mode')

@admin.register(SpinLog)
class SpinLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'prize', 'mode_used', 'was_rigged', 'claimed_attempt', 'ip_address')
    list_filter = ('was_rigged', 'claimed_attempt', 'mode_used')
    readonly_fields = ('created_at',)
