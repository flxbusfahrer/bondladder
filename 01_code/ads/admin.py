from django.contrib import admin, messages

from ads.models import AdEvent, Campaign, Offer


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ("name", "institution", "product_type", "rate_pa", "term_months", "promo_end")
    list_filter = ("institution", "product_type")


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ("name", "institution", "placement", "status", "pricing", "start_date", "end_date")
    list_filter = ("status", "placement", "pricing")
    # Status changes go through the actions so approved_at is always set.
    readonly_fields = ("status", "approved_at")
    actions = ["approve", "reject"]

    def _apply(self, request, queryset, method):
        done = 0
        for campaign in queryset:
            try:
                getattr(campaign, method)()
                done += 1
            except ValueError as e:
                self.message_user(request, f"{campaign}: {e}", messages.WARNING)
        self.message_user(request, f"{done} campaign(s) updated.")

    @admin.action(description="Approve selected (pending) campaigns")
    def approve(self, request, queryset):
        self._apply(request, queryset, "approve")

    @admin.action(description="Reject selected (pending) campaigns back to draft")
    def reject(self, request, queryset):
        self._apply(request, queryset, "reject")


@admin.register(AdEvent)
class AdEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "type", "campaign")
    list_filter = ("type",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
