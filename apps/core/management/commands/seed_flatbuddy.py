from datetime import date, timedelta
from django.core.management.base import BaseCommand
from apps.accounts.models import CustomUser
from apps.properties.models import Property
from apps.flatmates.models import FlatmateListing, FlatmatePreference
from apps.interactions.models import ListingView, Enquiry, Notification
from apps.chat.models import Conversation, Message


class Command(BaseCommand):
    help = "Seeds realistic Indore sample data for FlatBuddy"

    def handle(self, *args, **options):
        admin_user, _ = CustomUser.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@flatbuddy.in', 'first_name': 'FlatBuddy', 'last_name': 'Admin', 'is_staff': True, 'is_superuser': True, 'is_verified': True}
        )
        admin_user.set_password('admin123')
        admin_user.save()

        demo_users = [
            ('mani', 'Mani', 'Patel', 'mani@flatbuddy.in', 'student', 22, True),
            ('rohit', 'Rohit', 'Jain', 'rohit@flatbuddy.in', 'property_owner', 34, True),
            ('akash', 'Akash', 'Verma', 'akash@flatbuddy.in', 'student', 22, True),
            ('priya', 'Priya', 'Sharma', 'priya@flatbuddy.in', 'working_professional', 24, True),
            ('rohitsingh', 'Rohit', 'Singh', 'rohitsingh@flatbuddy.in', 'student', 21, False),
        ]
        users = {}
        for uname, fn, ln, email, occ, age, verified in demo_users:
            u, created = CustomUser.objects.get_or_create(
                username=uname,
                defaults={'email': email, 'first_name': fn, 'last_name': ln, 'is_verified': verified}
            )
            if created:
                u.set_password('demo1234')
                u.save()
            u.profile.occupation = occ
            u.profile.age = age
            u.profile.city = 'Indore'
            u.profile.phone = '+91 98260 12345'
            u.profile.save()
            users[uname] = u

        if Property.objects.count() == 0:
            sample_props = [
                {
                    'owner': users['rohit'],
                    'title': '2 BHK Fully Furnished Flat',
                    'category': 'flat',
                    'city': 'Indore',
                    'locality': 'Vijay Nagar',
                    'private_address': 'Flat 402, Sapphire Heights, Scheme 54, Vijay Nagar, Indore',
                    'monthly_rent': 15000,
                    'security_deposit': 30000,
                    'bedrooms': 2,
                    'bathrooms': 2,
                    'area_sqft': 1200,
                    'furnishing': 'furnished',
                    'available_date': date.today() + timedelta(days=5),
                    'amenities': 'Wi-Fi, AC, Parking, Lift, Power Backup, Modular Kitchen',
                    'description': 'Well-maintained, fully furnished 2 BHK flat with AC, high-speed Wi-Fi, and covered parking. Located near C21 Mall, main market, and BRTS public transport.',
                },
                {
                    'owner': users['rohit'],
                    'title': '1 BHK Semi-Furnished Flat',
                    'category': 'flat',
                    'city': 'Indore',
                    'locality': 'Bhawarkua',
                    'private_address': 'House 18, Vishnupuri Colony, Bhawarkua, Indore',
                    'monthly_rent': 12000,
                    'security_deposit': 12000,
                    'bedrooms': 1,
                    'bathrooms': 1,
                    'area_sqft': 680,
                    'furnishing': 'semi_furnished',
                    'available_date': date.today() + timedelta(days=2),
                    'amenities': 'Wi-Fi, RO Water, Wardrobe, Bike Parking',
                    'description': 'Ideal for college students and working bachelors. Walking distance to DAVV, coaching centers, and Bhawarkua square.',
                },
                {
                    'owner': users['mani'],
                    'title': '3 BHK Spacious Apartment',
                    'category': 'flat',
                    'city': 'Indore',
                    'locality': 'Palasia',
                    'private_address': 'Flat 205, Royal Residency, Old Palasia, Indore',
                    'monthly_rent': 18000,
                    'security_deposit': 36000,
                    'bedrooms': 3,
                    'bathrooms': 2,
                    'area_sqft': 1550,
                    'furnishing': 'furnished',
                    'available_date': date.today() + timedelta(days=10),
                    'amenities': 'Parking, Lift, Security Guard, Balcony, Modular Kitchen',
                    'description': 'Bright and airy 3 BHK family or shared apartment in prime Palasia with 24x7 security and gated parking.',
                },
                {
                    'owner': users['rohit'],
                    'title': '1 RK Studio for Rent',
                    'category': 'independent_room',
                    'city': 'Indore',
                    'locality': 'Rajwada',
                    'private_address': 'Plot 7, Subhash Chowk, Rajwada, Indore',
                    'monthly_rent': 10000,
                    'security_deposit': 10000,
                    'bedrooms': 0,
                    'bathrooms': 1,
                    'area_sqft': 450,
                    'furnishing': 'furnished',
                    'available_date': date.today(),
                    'amenities': 'Wi-Fi, Bed, Study Table, Attached Bath',
                    'description': 'Clean, independent 1 RK room with attached bathroom and open terrace access near Rajwada.',
                },
            ]
            created_props = []
            for p in sample_props:
                prop = Property.objects.create(**p)
                created_props.append(prop)
                for i in range(18):
                    ListingView.objects.create(property=prop, visitor_hash=f"seed_prop_{prop.pk}_{i}")

            Enquiry.objects.create(
                sender=users['mani'],
                recipient=users['rohit'],
                property=created_props[0],
                message="Hi Rohit, is the 2 BHK in Vijay Nagar available for a visit this weekend?"
            )
            Notification.objects.create(
                user=users['mani'],
                title="Welcome to FlatBuddy Indore!",
                message="Explore verified flats or post your flatmate requirement to get started.",
                link="/find-flats/",
            )

            conv = Conversation.objects.create(property=created_props[0])
            conv.participants.add(users['mani'], users['rohit'])
            Message.objects.create(conversation=conv, sender=users['mani'], text="Hi! Is the 2 BHK in Vijay Nagar still available?")
            Message.objects.create(conversation=conv, sender=users['rohit'], text="Yes, it's available. Would you like to schedule a visit?")
            Message.objects.create(conversation=conv, sender=users['mani'], text="Sure! What time works for you?")

        if FlatmateListing.objects.count() == 0:
            fm1 = FlatmateListing.objects.create(
                user=users['priya'],
                request_type='NEED_ROOMMATE',
                title='Need a Female Flatmate for Furnished 2BHK in Vijay Nagar',
                description='I have a spacious 2BHK flat in Vijay Nagar near Brilliant Convention Centre. One private room with attached washroom is available from next month. Rent split is very reasonable.',
                city='Indore',
                locality='Vijay Nagar',
                property_type='2 BHK Flat',
                total_rent=16000,
                budget_min=8000,
                budget_max=12000,
                available_spaces=1,
                bedrooms=2,
                available_from=date.today() + timedelta(days=7),
            )
            FlatmatePreference.objects.create(
                listing=fm1, gender_pref='female', occupation_pref='working_professional',
                food_pref='any', smoking_pref='no', pet_pref='yes',
                lifestyle_tags='Non-Smoker, Pet Friendly, Clean'
            )

            fm2 = FlatmateListing.objects.create(
                user=users['akash'],
                request_type='NEED_ROOM',
                title='Student Looking for Room or Flatmate near Bhawarkua',
                description='I am a B.Tech student looking for a clean room or a compatible flatmate to share a 2BHK near Bhawarkua / Holkar College. My budget is ₹6,000–₹10,000 per month.',
                city='Indore',
                locality='Bhawarkua',
                property_type='Shared Flat / Room',
                budget_min=6000,
                budget_max=10000,
                available_from=date.today() + timedelta(days=3),
            )
            FlatmatePreference.objects.create(
                listing=fm2, gender_pref='male', occupation_pref='student',
                food_pref='veg', smoking_pref='no', pet_pref='no',
                lifestyle_tags='Non-Smoker, Vegetarian, Clean'
            )

            fm3 = FlatmateListing.objects.create(
                user=users['rohitsingh'],
                request_type='NEED_ROOM',
                title='Looking for Budget Shared Flat around Palasia or LIG',
                description='College student seeking a friendly roommate to rent a 1BHK/2BHK together around Palasia or LIG Square. Neat, easygoing, and study-focused.',
                city='Indore',
                locality='Palasia',
                property_type='1 BHK / 2 BHK',
                budget_min=5000,
                budget_max=9000,
                available_from=date.today() + timedelta(days=14),
            )
            FlatmatePreference.objects.create(
                listing=fm3, gender_pref='any', occupation_pref='student',
                food_pref='any', smoking_pref='no', pet_pref='any',
                lifestyle_tags='Non-Smoker, Social, Clean'
            )

            for fm in (fm1, fm2, fm3):
                for i in range(12):
                    ListingView.objects.create(flatmate_listing=fm, visitor_hash=f"seed_fm_{fm.pk}_{i}")

        self.stdout.write(self.style.SUCCESS("FlatBuddy Indore sample data seeded successfully!"))
