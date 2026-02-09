from django.db import migrations
from django.contrib.auth.hashers import make_password

PASSWORD = make_password("password123")

DEMO_USERS = [
    {
        "email": "ivan@example.com",
        "first_name": "Иван",
        "last_name": "Петров",
        "phone": "+79161234567",
        "roles": ["user"],
        "properties": [
            {
                "title": "Однокомнатная на Бауманской",
                "description": "Уютная квартира после ремонта, рядом метро и парк.",
                "property_type": "apartment",
                "address": "г. Москва, ул. Бауманская, д. 33, кв. 18",
                "area": "42.00",
                "price": "14500000.00",
                "rooms": 1,
                "status": "active",
            },
            {
                "title": "Дача в Тверской области",
                "description": "Деревянный дом на 6 сотках, рядом озеро.",
                "property_type": "house",
                "address": "Тверская обл., Конаковский р-н, д. Вахонино, д. 5",
                "area": "85.00",
                "price": "2800000.00",
                "rooms": 3,
                "status": "active",
            },
        ],
    },
    {
        "email": "maria@example.com",
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79037654321",
        "roles": ["user", "moderator"],
        "properties": [
            {
                "title": "Пентхаус на Пресне",
                "description": "Двухуровневый пентхаус с террасой и видом на Москва-Сити.",
                "property_type": "apartment",
                "address": "г. Москва, Пресненская наб., д. 8, кв. 150",
                "area": "180.50",
                "price": "95000000.00",
                "rooms": 4,
                "status": "active",
            },
            {
                "title": "Офис в БЦ Белая Площадь",
                "description": "Офисное помещение класса А, open space + 2 переговорные.",
                "property_type": "commercial",
                "address": "г. Москва, ул. Лесная, д. 5, оф. 401",
                "area": "95.00",
                "price": "28000000.00",
                "rooms": None,
                "status": "rented",
            },
            {
                "title": "Участок на Новой Риге",
                "description": "Участок ИЖС в охраняемом посёлке, лес, 25 км от МКАД.",
                "property_type": "land",
                "address": "Московская обл., Истринский р-н, КП «Риверсайд», уч. 12",
                "area": "1500.00",
                "price": "8900000.00",
                "rooms": None,
                "status": "active",
            },
        ],
    },
    {
        "email": "alex@example.com",
        "first_name": "Алексей",
        "last_name": "Козлов",
        "phone": "",
        "roles": ["user"],
        "properties": [],
    },
]


def seed_users(apps, schema_editor):
    User = apps.get_model("users", "User")
    Role = apps.get_model("roles", "Role")
    UserRole = apps.get_model("roles", "UserRole")
    Property = apps.get_model("property", "Property")

    for user_data in DEMO_USERS:
        user, created = User.objects.get_or_create(
            email=user_data["email"],
            defaults={
                "password": PASSWORD,
                "first_name": user_data["first_name"],
                "last_name": user_data["last_name"],
                "phone": user_data["phone"],
            },
        )

        for codename in user_data["roles"]:
            role = Role.objects.get(codename=codename)
            UserRole.objects.get_or_create(user=user, role=role)

        for prop_data in user_data["properties"]:
            Property.objects.get_or_create(
                title=prop_data["title"],
                owner=user,
                defaults={
                    **prop_data,
                    "owner": user,
                    "created_by": user,
                    "updated_by": user,
                },
            )


def unseed_users(apps, schema_editor):
    User = apps.get_model("users", "User")
    emails = [u["email"] for u in DEMO_USERS]
    User.objects.filter(email__in=emails).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0001_initial"),
        ("roles", "0002_seed_default_roles"),
        ("property", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(seed_users, unseed_users),
    ]
