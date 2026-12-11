import random
from datetime import datetime, timedelta
from faker import Faker
from app import app, db, bcrypt
from models import User, Category, Event
from werkzeug.security import generate_password_hash


fake = Faker()

CATEGORIES = [
    "განათლება",
    "მუსიკა",
    "კონცერტი",
    "კონფერენცია",
    "ხელოვნება",
    "სპორტი",
    "სხვა"
]

LOCATIONS = [
    "Tbilisi", "Batumi", "Kutaisi", "Rustavi", "Gori", "Zugdidi",
    "Online"
]

def seed_database():
    with app.app_context():
        print("იწყება ბაზის გასუფთავება და ხელახლა შექმნა")
        db.drop_all()
        db.create_all()


        print("იქმნება კატეგორიები")
        categories_objs = []
        for cat_name in CATEGORIES:
            category = Category(name=cat_name)
            db.session.add(category)
            categories_objs.append(category)
        
        db.session.commit()

        print("იქმნება მომხმარებლები")
        users_objs = []
        
        
        test_user = User(
            username="inga",
            email="inga@gmail.com",
            password=bcrypt.generate_password_hash("password123").decode('utf-8'),
            mobile="599123456"
        )
        db.session.add(test_user)
        users_objs.append(test_user)

        #15 შემთხვევითი მომხმარებელი
        for _ in range(15):
            user = User(
                username=fake.unique.user_name(),
                email=fake.unique.email(),
                password=generate_password_hash("password123"),
                mobile=fake.phone_number()[:15]
            )
            db.session.add(user)
            users_objs.append(user)

        db.session.commit()

        
        print("იქმნება ივენთები")
        
        for _ in range(60):  
            
            created_at = fake.date_time_between(start_date='-30d', end_date='now')
            event_at = created_at + timedelta(days=random.randint(1, 60))
            
            # 30% შანსი იმისა, რომ ივენთი იყოს უფასო
            price = 0.0 if random.random() < 0.3 else round(random.uniform(10.0, 150.0), 2)
            
            random_user = random.choice(users_objs)
            random_category = random.choice(categories_objs)

            event = Event(
                title=fake.catch_phrase(),
                short_description=fake.sentence(nb_words=10),
                long_description=fake.paragraph(nb_sentences=5),
                location=random.choice(LOCATIONS),
                event_date=event_at,
                create_date=created_at,
                price=price,
                organizer=fake.company(),
                user_id=random_user.id,
                category_id=random_category.id
            )
            db.session.add(event)

        db.session.commit()
        print("ბაზა წარმატებით შეიქმნა")

if __name__ == '__main__':
    seed_database()

