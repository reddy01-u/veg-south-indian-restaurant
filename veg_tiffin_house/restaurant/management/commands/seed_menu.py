from django.core.management.base import BaseCommand

from restaurant.models import MenuItem


MENU_ITEMS = [
    {
        "name": "Idly with Sambar and Chutney",
        "slug": "idly-with-sambar-and-chutney",
        "category": "tiffin",
        "description": "Soft idlies with piping hot sambar and coconut chutney.",
        "price": "50.00",
        "image_url": "/static/images/menu/idly-with-sambar-and-chutney.jpeg",
        "prep_time_minutes": 10,
        "is_featured": True,
    },
    {
        "name": "Dosa with Chutney",
        "slug": "dosa-with-chutney",
        "category": "tiffin",
        "description": "Crisp dosa with coconut chutney and optional side sambar.",
        "price": "70.00",
        "image_url": "/static/images/menu/dosa-with-chutney.jpeg",
        "prep_time_minutes": 14,
        "is_featured": True,
    },
    {
        "name": "Vada with Sambar and Chutney",
        "slug": "vada-with-sambar-and-chutney",
        "category": "tiffin",
        "description": "Crispy medu vada served with hot sambar and coconut chutney.",
        "price": "65.00",
        "image_url": "/static/images/menu/vada-with-sambar-and-chutney.jpeg",
        "prep_time_minutes": 12,
        "is_featured": True,
    },
    {
        "name": "Veg Full Meals",
        "slug": "veg-full-meals",
        "category": "meal",
        "description": "A festive full meal with rice, dal, curry, fry, sambar, rasam, curd, and papad.",
        "price": "160.00",
        "image_url": "/static/images/menu/veg-full-meals.jpeg",
        "prep_time_minutes": 18,
        "is_featured": True,
    },
    {
        "name": "Curd Rice",
        "slug": "curd-rice",
        "category": "rice",
        "description": "Comforting curd rice topped with mustard tempering, curry leaves, and pomegranate.",
        "price": "70.00",
        "image_url": "/static/images/menu/curd-rice.jpeg",
        "prep_time_minutes": 10,
        "is_featured": True,
    },
    {
        "name": "Pulihora",
        "slug": "pulihora",
        "category": "rice",
        "description": "Tangy tamarind rice with peanuts and traditional South Indian seasoning.",
        "price": "75.00",
        "image_url": "/static/images/menu/pulihora.jpeg",
        "prep_time_minutes": 10,
        "is_featured": False,
    },
    {
        "name": "Puri with Kurma",
        "slug": "puri-with-kurma",
        "category": "tiffin",
        "description": "Puffy puris paired with a mildly spiced vegetable kurma.",
        "price": "80.00",
        "image_url": "/static/images/menu/puri-with-kurma.jpeg",
        "prep_time_minutes": 15,
        "is_featured": True,
    },
    {
        "name": "Punugulu",
        "slug": "punugulu",
        "category": "snack",
        "description": "Andhra-style crispy punugulu served with peanut and coconut chutneys.",
        "price": "55.00",
        "image_url": "/static/images/menu/punugulu.jpeg",
        "prep_time_minutes": 12,
        "is_featured": True,
    },
    {
        "name": "Pakoda with Chilli",
        "slug": "pakoda-with-chilli",
        "category": "snack",
        "description": "Crunchy onion pakoda served with fried green chilli and chutney.",
        "price": "50.00",
        "image_url": "/static/images/menu/pakoda-with-chilli.jpeg",
        "prep_time_minutes": 10,
        "is_featured": False,
    },
    {
        "name": "Mirchi Bajji",
        "slug": "mirchi-bajji",
        "category": "snack",
        "description": "Street-style mirchi bajji with tangy masala and onion topping.",
        "price": "45.00",
        "image_url": "/static/images/menu/mirchi-bajji.jpeg",
        "prep_time_minutes": 10,
        "is_featured": False,
    },
    {
        "name": "Samosa with Green Chutney",
        "slug": "samosa-with-green-chutney",
        "category": "snack",
        "description": "Golden samosas with spiced potato filling and fresh coriander-mint chutney.",
        "price": "40.00",
        "image_url": "/static/images/menu/samosa-with-green-chutney.jpeg",
        "prep_time_minutes": 10,
        "is_featured": False,
    },
    {
        "name": "Gulab Jamun",
        "slug": "gulab-jamun",
        "category": "dessert",
        "description": "Soft gulab jamuns soaked in fragrant sugar syrup.",
        "price": "45.00",
        "image_url": "/static/images/menu/gulab-jamun.jpeg",
        "prep_time_minutes": 5,
        "is_featured": False,
    },
    {
        "name": "Payasam",
        "slug": "payasam",
        "category": "dessert",
        "description": "Creamy festive payasam enriched with cashews, raisins, and cardamom.",
        "price": "60.00",
        "image_url": "/static/images/menu/payasam.jpeg",
        "prep_time_minutes": 8,
        "is_featured": False,
    },
]


class Command(BaseCommand):
    help = "Seed the menu with South Indian vegetarian items and average prices."

    def handle(self, *args, **options):
        created = 0
        updated = 0

        for item in MENU_ITEMS:
            _, was_created = MenuItem.objects.update_or_create(slug=item["slug"], defaults=item)
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(f"Menu seeded successfully. Created: {created}, Updated: {updated}")
        )
