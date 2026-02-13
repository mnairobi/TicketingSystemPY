# app/__init__.py
from flask import Flask
from services.extensions import db, cors, jwt, mail
from .config import config_by_name
from routes import register_routes
from flask_migrate import Migrate   # <-- add this

migrate = Migrate()  # migration engine

def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app)
    migrate.init_app(app, db)    # <-- connect Migrate with app + db
    mail.init_app(app)

    # Import models so Alembic sees them
    with app.app_context():
        from models.user import User
        from models.event import Event
        from models.ticketType import TicketType
        from models.order import Order
        from models.orderItem import OrderItem
        from models.payment import Payment
        from models.ticket import Ticket
        from models.mpesaTransaction import MpesaTransaction
        from models.checkIn import CheckIn
     

    register_routes(app)
    return app