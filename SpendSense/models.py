from datetime import datetime
from app import db

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default='INR')
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date())
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Expense {self.id}: {self.description} - {self.currency} {self.amount}>'

    def to_dict(self):
        return {
            'id': self.id,
            'amount': self.amount,
            'description': self.description,
            'category': self.category,
            'currency': self.currency,
            'date': self.date.strftime('%Y-%m-%d'),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class UserSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    default_currency = db.Column(db.String(3), nullable=False, default='USD')
    theme = db.Column(db.String(10), nullable=False, default='dark')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<UserSettings: {self.default_currency}, {self.theme}>'

class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False, unique=True)
    amount = db.Column(db.Float, nullable=False)
    month = db.Column(db.Integer, nullable=False)  # Month (1-12)
    year = db.Column(db.Integer, nullable=False)   # Year
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Budget {self.category}: ${self.amount} for {self.month}/{self.year}>'

# Categories configuration
EXPENSE_CATEGORIES = [
    'Food & Dining',
    'Transportation',
    'Utilities',
    'Entertainment',
    'Healthcare',
    'Shopping',
    'Housing',
    'Education',
    'Personal Care',
    'Other'
]

# Currency configuration - Indian Rupee only
CURRENCY = {'code': 'INR', 'name': 'Indian Rupee', 'symbol': '₹'}

# Theme configuration
THEMES = [
    {'value': 'dark', 'name': 'Dark Mode', 'icon': 'fa-moon'},
    {'value': 'light', 'name': 'Light Mode', 'icon': 'fa-sun'}
]
