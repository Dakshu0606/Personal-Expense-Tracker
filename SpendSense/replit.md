# Overview

This is a comprehensive personal expense tracking web application built with Flask and SQLAlchemy. The application allows users to track their expenses with Indian Rupee (INR) currency, dynamic theme switching (dark/light modes), and detailed analytics. It provides a clean, responsive interface using Bootstrap with customizable themes. Key features include expense management focused on Indian currency, category-based organization, advanced filtering, interactive charts, and personalized user settings.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Architecture
- **Framework**: Flask-based web application following the traditional MVC pattern
- **Database**: SQLAlchemy ORM with support for both SQLite (development) and PostgreSQL (production via DATABASE_URL environment variable)
- **Models**: Two main entities - Expense and Budget models with proper relationships and constraints
- **Session Management**: Flask sessions with configurable secret keys for security
- **Deployment Ready**: ProxyFix middleware configured for production deployment behind reverse proxies

## Frontend Architecture  
- **Template Engine**: Jinja2 templating with a base template inheritance structure
- **UI Framework**: Bootstrap 5 with custom dark theme styling from Replit's CDN
- **Charts**: Chart.js integration for analytics visualization (monthly trends and category breakdowns)
- **Responsive Design**: Mobile-first approach with responsive grid layouts
- **JavaScript**: Vanilla JavaScript with form validation, number formatting, and chart initialization

## Data Models
- **Expense Model**: Tracks amount, description, category, currency (INR), date with audit timestamps
- **Budget Model**: Monthly budget limits per category with year/month tracking
- **UserSettings Model**: Stores user preferences for theme (currency fixed to INR)
- **Categories**: Predefined expense categories (Food & Dining, Transportation, Utilities, etc.)
- **Currency**: Focused exclusively on Indian Rupee (INR) with proper ₹ symbol

## Key Features
- **Indian Currency Focus**: Exclusively tracks expenses in Indian Rupee (INR) with proper ₹ formatting
- **Theme Switching**: Dynamic dark/light mode switching with real-time updates
- **Expense Management**: CRUD operations for expenses with category filtering
- **Analytics Dashboard**: Charts showing spending patterns in INR
- **Advanced Filtering**: Filter by category, month, and year
- **User Settings**: Theme preferences (currency is automatically set to INR)
- **Real-time Updates**: Instant theme switching without page refresh
- **Data Validation**: Comprehensive client-side and server-side validation

## Configuration Management
- Environment-based configuration using os.environ
- Fallback values for development (SQLite, dev secret keys)
- Production-ready database connection pooling and health checks

# External Dependencies

## Backend Dependencies
- **Flask**: Core web framework
- **Flask-SQLAlchemy**: ORM and database abstraction layer
- **Werkzeug**: WSGI utilities and ProxyFix middleware
- **SQLAlchemy**: Database toolkit and ORM

## Frontend Dependencies  
- **Bootstrap 5**: UI framework via Replit's agent-dark-theme CDN
- **Font Awesome 6.4.0**: Icon library via CDN
- **Chart.js**: Data visualization library via CDN

## Database
- **Development**: SQLite (local file-based)
- **Production**: PostgreSQL (via DATABASE_URL environment variable)
- **Connection Pooling**: Configured with 300-second recycle and pre-ping health checks

## Hosting Platform
- **Replit**: Configured for Replit's hosting environment with proper proxy handling
- **Port Configuration**: Runs on port 5000 with host binding to 0.0.0.0