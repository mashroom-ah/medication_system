from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from .models import User
from schedules.models import Schedule


class ScheduleInline(admin.TabularInline):
    model = Schedule
    fk_name = "created_by"
    extra = 0
    fields = ("user", "medicine", "hour", "minute")
    show_change_link = True


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    inlines = (ScheduleInline,)
    add_form = CustomUserCreationForm
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "is_superuser", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "email", "first_name", "last_name")
    add_fieldsets = UserAdmin.add_fieldsets + (("Контактные данные", {"fields": ("email", "first_name", "last_name")}),)
