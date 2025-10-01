# Sustainability Case Study - Product Sustainability Scoring System

A Flask-based web application for calculating sustainability scores of products based on various environmental factors including Global Warming Potential (GWP), circularity, and cost.

## Features

- **Product Sustainability Scoring**: Calculate sustainability scores using GWP, circularity, and cost metrics
- **AI-Powered Suggestions**: Get intelligent suggestions for improving product sustainability using OpenAI GPT
- **Dashboard Analytics**: Visual dashboard showing product ratings, common issues, and statistics
- **Database Storage**: SQLite database for persistent storage of product data
- **RESTful API**: JSON API endpoints for programmatic access
- **Responsive UI**: Clean, responsive web interface

## Prerequisites

- Python 3.8 or higher
- OpenAI API key (optional, for AI suggestions)
- Git (for cloning the repository)

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd sustainability-case-study
```

### 2. Set Up Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your-openai-api-key-here
```

**Note**: The application will work without an OpenAI API key, but AI-powered suggestions will be disabled.

### 5. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage

### Web Interface
1. Open your browser and navigate to `http://localhost:5000`
2. The dashboard will show existing products and analytics
3. Use the scoring interface to submit new product data

### API Endpoints

#### Submit Product Score
```http
POST /score
Content-Type: application/json

{
  "product_name": "Product Name",
  "materials": ["material1", "material2"],
  "transport": "air",
  "packaging": "plastic",
  "gwp": 25.5,
  "cost": 15.99,
  "circularity": 75.0,
  "weight_grams": 500
}
```

#### Get Dashboard Data
```http
GET /dashboard
```

#### Get Recent Submissions
```http
GET /history
```

#### Get Score Summary Statistics
```http
GET /score-summary
```

## Project Structure

```
sustainability-case-study/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   └── dashboard.html     # Web dashboard template
├── products.db           # SQLite database (auto-created)
└── README.md             # This file
```

## Configuration

### Sustainability Score Calculation
The sustainability score is calculated using weighted factors:
- **GWP (40%)**: Global Warming Potential (lower is better)
- **Circularity (40%)**: Product circularity score (higher is better)
- **Cost (20%)**: Product cost (lower is better)

### Rating System
- **A**: 80+ points (Excellent)
- **B**: 65-79 points (Good)
- **C**: 50-64 points (Average)
- **D**: Below 50 points (Poor)

## Development

### Adding New Features
1. Modify `app.py` for backend changes
2. Update `templates/dashboard.html` for frontend changes
3. Add new dependencies to `requirements.txt`

### Database Schema
```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    sustainability_score REAL,
    rating TEXT,
    issues TEXT
);
```

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port in `app.py`:
   ```python
   app.run(debug=True, port=5001)
   ```

2. **OpenAI API errors**: Check your API key in the `.env` file

3. **Database locked errors**: Ensure no other instances of the app are running

4. **Missing dependencies**: Run `pip install -r requirements.txt`

### Logs and Debugging
The application runs in debug mode by default, showing detailed error messages in the console.

## API Error Handling

The application includes comprehensive error handling for:
- Invalid input data
- Missing required fields
- Database connection errors
- OpenAI API failures
- Malformed JSON requests

## License

[Add your license information here]

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions, please [create an issue](link-to-issues) in the repository.
