from medicines.models import Medicine


def room_context(request):
    """Адаптация room_context из методички: общие сведения приложения «Мой приём»."""
    return {
        "app_title": "Мой приём",
        "medicines_count": Medicine.objects.count(),
    }


def medication_permissions(request):
    user = request.user
    return {
        "can_manage_all_schedules": (
            user.is_authenticated and user.has_perm("schedules.view_all_schedules")
        ),
    }
