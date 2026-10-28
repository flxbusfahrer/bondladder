from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import Institution, User


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "deposit_insurance")
    search_fields = ("name",)


@admin.register(User)
class ZinstreppeUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "institution", "is_staff")
    list_filter = ("role", "is_staff", "institution")
    fieldsets = UserAdmin.fieldsets + (("Role", {"fields": ("role", "institution")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Role", {"fields": ("role", "institution")}),)
