# Restaurant Management System

A comprehensive restaurant management system with SQL database, REST API, and CSV import/export functionality for managing menus, categories, ingredients, and more.

## Features

- **SQL Database**: SQLite database with tables for menu items, categories, ingredients, and nutritional information
- **REST API**: FastAPI-based REST API with full CRUD operations
- **CSV Import/Export**: Import and export menu data via CSV files
- **Search & Filter**: Search menu items and filter by dietary restrictions
- **Data Validation**: Comprehensive validation for all data inputs
- **CLI Interface**: Command-line interface for easy management
- **Documentation**: Auto-generated API documentation with Swagger UI

## Project Structure

```
restaurant-management/
├── api/
│   └── main.py                 # FastAPI REST API server
├── database/
│   ├── schema.sql             # Database schema
│   └── db_manager.py          # Database operations class
├── models/
│   └── schemas.py             # Pydantic data models
├── utils/
│   └── csv_handler.py         # CSV import/export utilities
├── data/
│   └── sample_menu.csv        # Sample menu data
├── cli.py                     # Command line interface
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
python cli.py init
```

This will:
- Create the SQLite database
- Set up all necessary tables
- Import sample menu data from `data/sample_menu.csv`

### 3. Start the API Server

```bash
python cli.py server
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **Interactive Documentation**: http://localhost:8000/docs
- **Alternative Documentation**: http://localhost:8000/redoc

## CLI Usage

The command-line interface provides easy access to all functionality:

### Database Management

```bash
# Initialize database with sample data
python cli.py init

# Show database statistics
python cli.py stats
```

### Menu Management

```bash
# List all menu items
python cli.py list menu

# List menu items in specific category
python cli.py list menu --category "Main Courses"

# List all items including unavailable ones
python cli.py list menu --all

# Search menu items
python cli.py search "salmon"

# Add new menu item interactively
python cli.py add
```

### Category Management

```bash
# List all categories
python cli.py list categories
```

### CSV Operations

```bash
# Import menu items from CSV
python cli.py import menu_items.csv

# Import and update existing items
python cli.py import menu_items.csv --update

# Export all menu items to CSV
python cli.py export exported_menu.csv

# Export specific category
python cli.py export appetizers.csv --category "Appetizers"

# Export all items including unavailable ones
python cli.py export all_items.csv --all
```

## API Endpoints

### Categories

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/categories` | Get all categories |
| GET | `/categories/{id}` | Get specific category |
| POST | `/categories` | Create new category |
| PUT | `/categories/{id}` | Update category |
| DELETE | `/categories/{id}` | Deactivate category |

### Menu Items

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/menu-items` | Get menu items (paginated) |
| GET | `/menu-items/{id}` | Get specific menu item |
| POST | `/menu-items` | Create new menu item |
| PUT | `/menu-items/{id}` | Update menu item |
| DELETE | `/menu-items/{id}` | Delete/deactivate menu item |
| GET | `/menu-items/by-category/{id}` | Get items by category |
| GET | `/menu-items/dietary` | Filter by dietary restrictions |

### Search & Utility

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/search` | Search menu items |
| GET | `/stats` | Get database statistics |
| POST | `/menu-items/import-csv` | Import from CSV file |
| GET | `/menu-items/export-csv` | Export to CSV file |

## API Examples

### Create a New Menu Item

```bash
curl -X POST "http://localhost:8000/menu-items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Grilled Chicken Breast",
    "description": "Juicy grilled chicken breast with herbs",
    "price": 18.99,
    "category_id": 3,
    "is_vegetarian": false,
    "is_gluten_free": true,
    "calories": 350,
    "prep_time_minutes": 25
  }'
```

### Get Menu Items with Filters

```bash
# Get all menu items (paginated)
curl "http://localhost:8000/menu-items?page=1&page_size=10"

# Get items by category
curl "http://localhost:8000/menu-items?category_id=1"

# Search menu items
curl "http://localhost:8000/search?q=chicken"

# Get vegetarian items
curl "http://localhost:8000/menu-items/dietary?vegetarian=true"
```

### Update a Menu Item

```bash
curl -X PUT "http://localhost:8000/menu-items/1" \
  -H "Content-Type: application/json" \
  -d '{
    "price": 19.99,
    "is_available": true
  }'
```

## Database Schema

### Tables

- **categories**: Menu categories (Appetizers, Main Courses, etc.)
- **menu_items**: Individual menu items with prices and details
- **ingredients**: Ingredient information for recipes
- **menu_item_ingredients**: Many-to-many relationship between menu items and ingredients
- **nutrition_info**: Nutritional information for menu items

### Key Features

- **Foreign Key Constraints**: Ensures data integrity
- **Indexes**: Optimized for fast queries
- **Soft Deletes**: Items are deactivated, not permanently deleted
- **Timestamps**: Automatic creation and update timestamps
- **Data Validation**: Price constraints, required fields

## CSV Format

The CSV files should have the following headers:

### Menu Items CSV Format

```csv
name,description,price,category,is_available,is_vegetarian,is_vegan,is_gluten_free,calories,prep_time_minutes
```

### Example CSV Row

```csv
"Grilled Salmon","Atlantic salmon with lemon",24.99,"Seafood",TRUE,FALSE,FALSE,TRUE,420,20
```

### CSV Import Rules

- **Required fields**: `name`, `price`, `category`
- **Boolean fields**: Use TRUE/FALSE, 1/0, YES/NO, or Y/N
- **Category**: Must match existing category name exactly
- **Price**: Must be positive decimal number
- **Duplicate handling**: By default, existing items are skipped

## Development

### Adding New Features

1. **Database Changes**: Update `database/schema.sql`
2. **Data Models**: Update `models/schemas.py`
3. **Database Operations**: Update `database/db_manager.py`
4. **API Endpoints**: Update `api/main.py`
5. **CLI Commands**: Update `cli.py`

### Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests (when test files are created)
pytest
```

### Code Formatting

```bash
# Format code
black .

# Sort imports
isort .

# Check code style
flake8 .
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure all required Python packages are installed
2. **Database Issues**: Delete `restaurant.db` and run `python cli.py init` again
3. **CSV Import Problems**: Check CSV format and ensure categories exist
4. **API Server Issues**: Make sure port 8000 is not in use by another application

### Database Location

The SQLite database file (`restaurant.db`) is created in the project root directory. You can change this by modifying the database path in the relevant files.

### Logs

API server logs are displayed in the console when running in development mode. For production deployment, configure appropriate logging.

## Production Deployment

For production deployment:

1. Use a production ASGI server like Gunicorn
2. Configure proper CORS origins
3. Use environment variables for configuration
4. Set up proper logging
5. Consider using PostgreSQL instead of SQLite for better performance
6. Implement authentication and authorization
7. Add rate limiting and security measures

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).
