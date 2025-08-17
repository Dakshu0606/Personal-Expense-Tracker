from datetime import datetime, date
from calendar import monthrange
from flask import render_template, request, redirect, url_for, flash, jsonify, session
from sqlalchemy import func, extract, and_
from app import app, db
from models import Expense, Budget, UserSettings, EXPENSE_CATEGORIES, CURRENCY, THEMES

def get_user_settings():
    """Get or create user settings"""
    settings = UserSettings.query.first()
    if not settings:
        settings = UserSettings()
        db.session.add(settings)
        db.session.commit()
    return settings

def get_currency_symbol():
    """Get Indian Rupee symbol"""
    return CURRENCY['symbol']

def format_amount(amount):
    """Format amount with INR currency symbol"""
    symbol = CURRENCY['symbol']
    return f"{symbol}{amount:.2f}"

@app.context_processor
def inject_global_vars():
    """Inject global variables into all templates"""
    settings = get_user_settings()
    return {
        'user_settings': settings,
        'currency': CURRENCY,
        'themes': THEMES,
        'get_currency_symbol': get_currency_symbol,
        'format_amount': format_amount
    }

@app.route('/')
def index():
    """Display expenses with filtering options"""
    # Get filter parameters
    category_filter = request.args.get('category', '')
    month_filter = request.args.get('month', '')
    year_filter = request.args.get('year', str(datetime.now().year))
    
    # Build query
    query = Expense.query
    
    if category_filter:
        query = query.filter(Expense.category == category_filter)
    
    if month_filter and year_filter:
        query = query.filter(
            extract('month', Expense.date) == int(month_filter),
            extract('year', Expense.date) == int(year_filter)
        )
    elif year_filter:
        query = query.filter(extract('year', Expense.date) == int(year_filter))
    
    # Order by date descending
    expenses = query.order_by(Expense.date.desc()).all()
    
    # Calculate total for current filter
    total_amount = sum(expense.amount for expense in expenses)
    
    # Get available years for filter dropdown
    available_years = db.session.query(
        extract('year', Expense.date).label('year')
    ).distinct().order_by('year').all()
    available_years = [int(year.year) for year in available_years]
    
    return render_template('index.html', 
                         expenses=expenses, 
                         categories=EXPENSE_CATEGORIES,
                         total_amount=total_amount,
                         current_category=category_filter,
                         current_month=month_filter,
                         current_year=year_filter,
                         available_years=available_years)

@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    """Add a new expense"""
    settings = get_user_settings()
    
    if request.method == 'POST':
        try:
            amount = float(request.form['amount'])
            description = request.form['description'].strip()
            category = request.form['category']
            currency = 'INR'  # Always use INR
            expense_date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
            
            # Validation
            if amount <= 0:
                flash('Amount must be greater than 0', 'danger')
                return render_template('add_expense.html', categories=EXPENSE_CATEGORIES)
            
            if not description:
                flash('Description is required', 'danger')
                return render_template('add_expense.html', categories=EXPENSE_CATEGORIES)
            
            if category not in EXPENSE_CATEGORIES:
                flash('Please select a valid category', 'danger')
                return render_template('add_expense.html', categories=EXPENSE_CATEGORIES)
            
            # Create and save expense
            expense = Expense(
                amount=amount,
                description=description,
                category=category,
                currency=currency,
                date=expense_date
            )
            
            db.session.add(expense)
            db.session.commit()
            
            flash(f'Expense "₹{amount:.2f}" added successfully!', 'success')
            return redirect(url_for('index'))
            
        except ValueError:
            flash('Please enter a valid amount', 'danger')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the expense', 'danger')
            app.logger.error(f"Error adding expense: {e}")
    
    return render_template('add_expense.html', categories=EXPENSE_CATEGORIES)

@app.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    """Edit an existing expense"""
    expense = Expense.query.get_or_404(expense_id)
    
    if request.method == 'POST':
        try:
            expense.amount = float(request.form['amount'])
            expense.description = request.form['description'].strip()
            expense.category = request.form['category']
            expense.currency = 'INR'  # Always use INR
            expense.date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
            
            # Validation
            if expense.amount <= 0:
                flash('Amount must be greater than 0', 'danger')
                return render_template('edit_expense.html', expense=expense, categories=EXPENSE_CATEGORIES)
            
            if not expense.description:
                flash('Description is required', 'danger')
                return render_template('edit_expense.html', expense=expense, categories=EXPENSE_CATEGORIES)
            
            if expense.category not in EXPENSE_CATEGORIES:
                flash('Please select a valid category', 'danger')
                return render_template('edit_expense.html', expense=expense, categories=EXPENSE_CATEGORIES)
            
            # Validate currency
            valid_currencies = [curr['code'] for curr in CURRENCIES]
            if expense.currency not in valid_currencies:
                flash('Please select a valid currency', 'danger')
                return render_template('edit_expense.html', expense=expense, categories=EXPENSE_CATEGORIES)
            
            db.session.commit()
            flash('Expense updated successfully!', 'success')
            return redirect(url_for('index'))
            
        except ValueError:
            flash('Please enter a valid amount', 'danger')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the expense', 'danger')
            app.logger.error(f"Error updating expense: {e}")
    
    return render_template('edit_expense.html', expense=expense, categories=EXPENSE_CATEGORIES)

@app.route('/delete/<int:expense_id>')
def delete_expense(expense_id):
    """Delete an expense"""
    try:
        expense = Expense.query.get_or_404(expense_id)
        db.session.delete(expense)
        db.session.commit()
        flash('Expense deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the expense', 'danger')
        app.logger.error(f"Error deleting expense: {e}")
    
    return redirect(url_for('index'))

@app.route('/analytics')
def analytics():
    """Display expense analytics and charts"""
    current_year = datetime.now().year
    current_month = datetime.now().month
    
    # Monthly expenses for current year
    monthly_data = db.session.query(
        extract('month', Expense.date).label('month'),
        func.sum(Expense.amount).label('total')
    ).filter(
        extract('year', Expense.date) == current_year
    ).group_by(extract('month', Expense.date)).all()
    
    # Category breakdown for current month
    category_data = db.session.query(
        Expense.category,
        func.sum(Expense.amount).label('total')
    ).filter(
        extract('year', Expense.date) == current_year,
        extract('month', Expense.date) == current_month
    ).group_by(Expense.category).all()
    
    # Recent expenses (last 10)
    recent_expenses = Expense.query.order_by(Expense.date.desc()).limit(10).all()
    
    # Total expenses
    total_all_time = db.session.query(func.sum(Expense.amount)).scalar() or 0
    total_this_month = db.session.query(func.sum(Expense.amount)).filter(
        extract('year', Expense.date) == current_year,
        extract('month', Expense.date) == current_month
    ).scalar() or 0
    
    return render_template('analytics.html',
                         monthly_data=monthly_data,
                         category_data=category_data,
                         recent_expenses=recent_expenses,
                         total_all_time=total_all_time,
                         total_this_month=total_this_month,
                         current_year=current_year,
                         current_month=current_month)

@app.route('/api/chart-data')
def chart_data():
    """API endpoint for chart data"""
    chart_type = request.args.get('type', 'monthly')
    year = int(request.args.get('year', datetime.now().year))
    
    if chart_type == 'monthly':
        # Monthly expenses for the specified year
        data = db.session.query(
            extract('month', Expense.date).label('month'),
            func.sum(Expense.amount).label('total')
        ).filter(
            extract('year', Expense.date) == year
        ).group_by(extract('month', Expense.date)).all()
        
        # Create 12-month array with zeros
        monthly_totals = [0] * 12
        for month_data in data:
            monthly_totals[int(month_data.month) - 1] = float(month_data.total)
        
        return jsonify({
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            'data': monthly_totals
        })
    
    elif chart_type == 'category':
        month = int(request.args.get('month', datetime.now().month))
        
        data = db.session.query(
            Expense.category,
            func.sum(Expense.amount).label('total')
        ).filter(
            extract('year', Expense.date) == year,
            extract('month', Expense.date) == month
        ).group_by(Expense.category).all()
        
        return jsonify({
            'labels': [item.category for item in data],
            'data': [float(item.total) for item in data]
        })
    
    return jsonify({'error': 'Invalid chart type'}), 400

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    """User settings page"""
    user_settings = get_user_settings()
    
    if request.method == 'POST':
        try:
            new_theme = request.form['theme']
            
            # Validate theme
            valid_themes = [theme['value'] for theme in THEMES]
            if new_theme not in valid_themes:
                flash('Please select a valid theme', 'danger')
                return render_template('settings.html', settings=user_settings)
            
            # Update settings (currency is always INR)
            user_settings.default_currency = 'INR'
            user_settings.theme = new_theme
            db.session.commit()
            
            flash('Settings updated successfully!', 'success')
            return redirect(url_for('settings'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating settings', 'danger')
            app.logger.error(f"Error updating settings: {e}")
    
    return render_template('settings.html', settings=user_settings)

@app.route('/api/theme/<theme_name>')
def set_theme(theme_name):
    """API endpoint to set theme via JavaScript"""
    try:
        valid_themes = [theme['value'] for theme in THEMES]
        if theme_name not in valid_themes:
            return jsonify({'error': 'Invalid theme'}), 400
        
        settings = get_user_settings()
        settings.theme = theme_name
        db.session.commit()
        
        return jsonify({'success': True, 'theme': theme_name})
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error setting theme: {e}")
        return jsonify({'error': 'Failed to update theme'}), 500
