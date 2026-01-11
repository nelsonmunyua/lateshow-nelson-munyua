import csv
from datetime import datetime
from app import app
from models import db, Episode, Guest, Appearance

CSV_PATH = "/home/nelson/development/code/phase4/code-challenge2/backend/seed.csv"

def seed_from_csv():
    episodes_cache = {}
    guests_cache = {}

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            # -------- EPISODE --------
            show_date = datetime.strptime(row["Show"], "%m/%d/%y")

            if show_date not in episodes_cache:
                episode = Episode(
                    date=show_date,
                    number=len(episodes_cache) + 1
                )
                db.session.add(episode)
                db.session.flush()  # get episode.id

                episodes_cache[show_date] = episode
            else:
                episode = episodes_cache[show_date]

            # -------- GUEST(S) --------
            raw_guests = row["Raw_Guest_List"]
            occupation = row["GoogleKnowlege_Occupation"]

            guest_names = [g.strip() for g in raw_guests.split(",") if g.strip()]

            for name in guest_names:
                if name not in guests_cache:
                    guest = Guest(
                        name=name,
                        occupation=occupation
                    )
                    db.session.add(guest)
                    db.session.flush()  # get guest.id

                    guests_cache[name] = guest
                else:
                    guest = guests_cache[name]

                # -------- APPEARANCE --------
                appearance = Appearance(
                    episode_id=episode.id,
                    guest_id=guest.id,
                    rating=None
                )
                db.session.add(appearance)


with app.app_context():
    print("🌱 Seeding database from CSV...")

    db.drop_all()
    db.create_all()

    seed_from_csv()
    db.session.commit()

    print("✅ Seeding complete!")
