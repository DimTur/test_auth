from django.db import migrations

DEMO_PROPERTIES = [
    {
        "title": "Квартира на Арбате",
        "description": "Просторная двухкомнатная квартира в центре Москвы с видом на Арбат.",
        "property_type": "apartment",
        "address": "г. Москва, ул. Арбат, д. 12, кв. 45",
        "area": "68.50",
        "price": "32000000.00",
        "rooms": 2,
        "status": "active",
    },
    {
        "title": "Загородный дом в Подмосковье",
        "description": "Двухэтажный коттедж с участком 15 соток, баня, гараж на 2 машины.",
        "property_type": "house",
        "address": "Московская обл., Одинцовский р-н, пос. Лесной, д. 7",
        "area": "220.00",
        "price": "18500000.00",
        "rooms": 5,
        "status": "active",
    },
    {
        "title": "Студия у метро Парк Культуры",
        "description": "Современная студия с дизайнерским ремонтом, 5 минут до метро.",
        "property_type": "apartment",
        "address": "г. Москва, ул. Остоженка, д. 25, кв. 112",
        "area": "34.00",
        "price": "15800000.00",
        "rooms": 1,
        "status": "sold",
    },
    {
        "title": "Коммерческое помещение на Тверской",
        "description": "Помещение свободного назначения на первом этаже с отдельным входом.",
        "property_type": "commercial",
        "address": "г. Москва, ул. Тверская, д. 18, пом. 1",
        "area": "120.00",
        "price": "45000000.00",
        "rooms": None,
        "status": "active",
    },
    {
        "title": "Земельный участок ИЖС",
        "description": "Участок под строительство в коттеджном посёлке, все коммуникации подведены.",
        "property_type": "land",
        "address": "Московская обл., Истринский р-н, КП «Сосны», уч. 34",
        "area": "1200.00",
        "price": "5200000.00",
        "rooms": None,
        "status": "active",
    },
    {
        "title": "Трёхкомнатная на Ленинском",
        "description": "Квартира с панорамным остеклением, подземный паркинг, консьерж.",
        "property_type": "apartment",
        "address": "г. Москва, Ленинский пр-т, д. 95, кв. 201",
        "area": "105.30",
        "price": "42000000.00",
        "rooms": 3,
        "status": "rented",
    },
]

ADMIN_EMAIL = "admin@example.com"


def seed_properties(apps, schema_editor):
    User = apps.get_model("users", "User")
    Property = apps.get_model("property", "Property")

    try:
        admin = User.objects.get(email=ADMIN_EMAIL)
    except User.DoesNotExist:
        return

    for prop_data in DEMO_PROPERTIES:
        Property.objects.get_or_create(
            title=prop_data["title"],
            owner=admin,
            defaults={
                **prop_data,
                "owner": admin,
                "created_by": admin,
                "updated_by": admin,
            },
        )


def unseed_properties(apps, schema_editor):
    Property = apps.get_model("property", "Property")
    titles = [p["title"] for p in DEMO_PROPERTIES]
    Property.objects.filter(title__in=titles).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("property", "0002_initial"),
        ("roles", "0002_seed_default_roles"),
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_properties, unseed_properties),
    ]
