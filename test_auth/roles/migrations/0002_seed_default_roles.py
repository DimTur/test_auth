from django.db import migrations

DEFAULT_ROLES = [
    {
        "name": "Administrator",
        "codename": "admin",
        "description": "Full system access. Can manage users, roles, and all resources.",
    },
    {
        "name": "Moderator",
        "codename": "moderator",
        "description": "Can review and moderate content.",
    },
    {
        "name": "User",
        "codename": "user",
        "description": "Default role. Can manage own resources.",
    },
]


def seed_roles(apps, schema_editor):
    Role = apps.get_model("roles", "Role")
    for role_data in DEFAULT_ROLES:
        Role.objects.get_or_create(
            codename=role_data["codename"],
            defaults={
                "name": role_data["name"],
                "description": role_data["description"],
            },
        )


def unseed_roles(apps, schema_editor):
    Role = apps.get_model("roles", "Role")
    Role.objects.filter(codename__in=["admin", "moderator", "user"]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_roles, unseed_roles),
    ]
