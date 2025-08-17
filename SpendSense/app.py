import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///expenses.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the app with the extension
db.init_app(app)

with app.app_context():
    # Import models to ensure tables are created
    import models
    
    # Create all tables including new ones
    db.create_all()
    
    # Check if we need to add currency column to existing expenses
    try:
        # Test if currency column exists
        result = db.session.execute(db.text("SELECT currency FROM expense LIMIT 1"))
    except:
        # Column doesn't exist, add it
        try:
            db.session.execute(db.text("ALTER TABLE expense ADD COLUMN currency VARCHAR(3) DEFAULT 'USD'"))
            db.session.execute(db.text("UPDATE expense SET currency = 'USD' WHERE currency IS NULL"))
            db.session.commit()
            app.logger.info("Added currency column to expense table")
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error adding currency column: {e}")
    
    # Ensure user settings table exists and has default entry
    try:
        from models import UserSettings
        settings = UserSettings.query.first()
        if not settings:
            settings = UserSettings()
            db.session.add(settings)
            db.session.commit()
            app.logger.info("Created default user settings")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error creating user settings: {e}")

# Import routes after app creation
import routes
