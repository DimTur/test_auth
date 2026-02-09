from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from roles.models import Role, UserRole

User = get_user_model()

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


class Command(BaseCommand):
    help = "Seed default roles and optionally create an admin user"

    def add_arguments(self, parser):
        parser.add_argument(
            "--create-admin",
            type=str,
            metavar="EMAIL",
            help="Create a test admin user with this email (password: admin123456)",
        )

    def handle(self, *args, **options):
        for role_data in DEFAULT_ROLES:
            role, created = Role.objects.get_or_create(
                codename=role_data["codename"],
                defaults={
                    "name": role_data["name"],
                    "description": role_data["description"],
                },
            )
            status = "Created" if created else "Already exists"
            self.stdout.write(f"  {status}: {role.name} ({role.codename})")

        admin_email = options.get("create_admin")
        if admin_email:
            user, created = User.objects.get_or_create(
                email=admin_email,
                defaults={
                    "first_name": "Admin",
                    "last_name": "User",
                },
            )
            if created:
                user.set_password("admin123456")
                user.save()
                self.stdout.write(f"  Created admin user: {admin_email} (password: admin123456)")
            else:
                self.stdout.write(f"  Admin user already exists: {admin_email}")

            admin_role = Role.objects.get(codename="admin")
            _, role_created = UserRole.objects.get_or_create(user=user, role=admin_role)
            if role_created:
                self.stdout.write(f"  Assigned admin role to {admin_email}")

            user_role = Role.objects.get(codename="user")
            UserRole.objects.get_or_create(user=user, role=user_role)

        self.stdout.write(self.style.SUCCESS("Done."))
