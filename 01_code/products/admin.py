from django.contrib import admin

from products.models import AffiliateLink, Broker, Product, Snapshot, UserBroker


@admin.register(Snapshot)
class SnapshotAdmin(admin.ModelAdmin):
    list_display = ["as_of", "kind", "row_count", "is_active", "loaded_at"]
    readonly_fields = ["content_hash", "report", "loaded_at"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "issuer", "type", "yield_pa", "term_months", "maturity_date", "eligible", "snapshot"]
    list_filter = ["type", "eligible", "tax_auto", "snapshot"]
    search_fields = ["name", "issuer", "isin", "product_id"]


@admin.register(Broker)
class BrokerAdmin(admin.ModelAdmin):
    list_display = ["name", "order_fee_fixed", "order_fee_pct", "cash_rate", "cash_rate_cap", "verified"]


@admin.register(UserBroker)
class UserBrokerAdmin(admin.ModelAdmin):
    list_display = ["user", "broker", "current_fsa"]


@admin.register(AffiliateLink)
class AffiliateLinkAdmin(admin.ModelAdmin):
    list_display = ["product_key", "url", "network", "active"]
