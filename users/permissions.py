from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from schedules.models import Schedule

MANAGER_GROUP = "Кураторы учёта"


def configure_medication_managers():
    group, _ = Group.objects.get_or_create(name=MANAGER_GROUP)
    ct = ContentType.objects.get_for_model(Schedule)
    perms = Permission.objects.filter(content_type=ct, codename__in=(
        "view_schedule", "change_schedule", "view_all_schedules", "change_all_schedules"))
    group.permissions.set(perms)
    return group


def grant_individual_schedule_permission(user):
    ct = ContentType.objects.get_for_model(Schedule)
    permission = Permission.objects.get(content_type=ct, codename="view_all_schedules")
    user.user_permissions.add(permission)
    return permission


def revoke_individual_schedule_permission(user):
    ct = ContentType.objects.get_for_model(Schedule)
    permission = Permission.objects.get(content_type=ct, codename="view_all_schedules")
    user.user_permissions.remove(permission)
