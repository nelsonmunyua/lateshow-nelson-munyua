from flask import Flask, request
from flask_migrate import Migrate
from flask_restful import Api, Resource
from models import db, Appearance, Episode, Guest

# initialize flask
app = Flask(__name__)

# link flask + flask-restful

api = Api(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lateshow.db"

app.config["SQLALCHEMY_ECHO"] = True

# create a migration object to manage migrations
migrate = Migrate(app, db)

# link our db to the flask instance
db.init_app(app)

class EpisodesResource(Resource):
    def get(self):
        episodes = Episode.query.all()
        
        if not episodes:
            raise ValueError("No episodes available")
        return [e.to_dict(only=("id", "date", "number")) for e in episodes], 200

class EpisodeResource(Resource):
    def get(self, id):
        episode = Episode.query.get(id)

        if not episode:
            return {"error": "Episode not found"}
        return episode.to_dict(only=("id", "date", "number",
                                     "appearances.episode_id", "appearances.guest.id", "appearances.guest.name", "appearances.guest.occupation", "appearances.guest_id", "appearances.id", "appearances.rating"))  

class GuestsResource(Resource):
    def get(self):
        guests = Guest.query.all()

        if not guests:
            return {"error": "Guest not found"}
        return [g.to_dict(only=("id", "name", "occupation")) for g in guests]   

class AppearanceResource(Resource):
    def post(self):
        data = request.get_json() 

        if not data:
            return {"error": "No input data is provided"}, 400
        
        rating = data.get('rating')
        episode_id = data.get('episode_id')
        guest_id = data.get('guest_id')

        # Validate required fields
        if not all([rating, episode_id, guest_id]):
            return {"errors" : ["Missing required fields"]}, 400
        
        # Check if episode and guest exists
        episode = Episode.query.get(episode_id)
        guest = Guest.query.get(guest_id)

        if not episode or not guest:
            return {"error": "Episode or Guest not found"}, 404
        
        appearance = Appearance(rating=rating, episode_id=episode_id, guest_id=guest_id)

        try:
            db.session.add(appearance)
            db.session.commit()
            return appearance.to_dict(only=("id", "rating", "guest_id", "episode_id", "episode.date", "episode.id", "episode.number", "guest.id", "guest.name", "guest.occupation")
                                      ), 201
        except ValueError as e:
            db.session.rollback()
            return {"errors": [str(e)]}, 400
        except Exception as e:
            db.session.rollback()
            return {"errors": ["Invalid input"]}, 400
        






    
api.add_resource(EpisodesResource, '/episodes')
api.add_resource(EpisodeResource, '/episodes/<int:id>')
api.add_resource(GuestsResource, '/guests')
api.add_resource(AppearanceResource, '/appearances')

