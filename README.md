# Sentiment Analysis Service

A Flask-based REST API for performing sentiment analysis on data from multiple social media sources including Twitter, YouTube, Facebook, Instagram, and Google News.

## Features

- **Multi-source Analysis**: Analyze sentiment across Twitter, YouTube, Facebook, Instagram, and Google News
- **Real-time Analysis**: Fetch and analyze recent posts and comments
- **Historical Analysis**: Analyze data from specific date ranges
- **Trend Tracking**: Get trending searches and track interest over time
- **Sentiment Classification**: Classify content as POSITIVO (positive), NEUTRAL, or NEGATIVO (negative)
- **Database Storage**: Store analysis results in PostgreSQL database

## Project Structure

```
ia-service-public/
├── src/                         # Source code package
│   ├── __init__.py
│   ├── service.py               # Flask application and API endpoints
│   ├── analisis.py              # Oracle database sentiment analysis
│   ├── analisis_postgresql.py   # PostgreSQL sentiment analysis
│   └── trends.py                # Google Trends analysis
├── config/                      # Configuration package
│   ├── __init__.py
│   ├── config.py                # Configuration management
│   └── .env.example             # Environment variables template
├── docs/                        # Documentation
│   ├── README.md                # Documentation index
│   ├── API_DOCUMENTATION.md     # API endpoints reference
│   ├── SETUP_GUIDE.md           # Installation and setup
│   └── SECURITY.md              # Security guidelines
├── scripts/                     # Utility scripts
│   └── setup.sh                 # Automated setup script
├── tests/                       # Unit and integration tests
│   └── __init__.py
├── __main__.py                  # Application entry point
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore rules
├── LICENSE                      # MIT License
└── README.md                    # This file
```

## Prerequisites

- Python 3.7+
- PostgreSQL (for database storage)
- API Keys:
  - Twitter API v2 Bearer Token
  - YouTube Data API Key
  - Facebook Graph API Access Token (optional)
  - Instagram Business Account credentials (optional)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ia-service-public
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your API keys and database configuration:

```env
# Twitter API Configuration
TWITTER_BEARER_TOKEN=your_twitter_bearer_token
TWITTER_COOKIE_GUEST_ID=your_guest_id
TWITTER_COOKIE_PERSONALIZATION_ID=your_personalization_id

# YouTube API Configuration
YOUTUBE_API_KEY=your_youtube_api_key

# Database Configuration
DATABASE_URL=postgresql+pg8000://username:password@localhost:5432/sentiment_analysis

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=False
SECRET_KEY=your_secret_key_here

# Facebook/Instagram (optional)
FACEBOOK_ACCESS_TOKEN=your_access_token
FACEBOOK_PAGE_ID=your_page_id
```

## Running the Application

### Development Mode

```bash
python __main__.py
```

The API will be available at `http://localhost:5000`

### Production Mode

Set `FLASK_ENV` to `production` in your `.env` file and use a production WSGI server:

```bash
gunicorn "src.service:app"
```

## API Endpoints

### 1. Start First Search (Twitter, YouTube, Google News)

**POST** `/startFirstSearch`

Search for recent posts and comments from Twitter, YouTube, and Google News.

**Request:**
```json
{
  "keywords": ["keyword1", "keyword2"],
  "lang": "es",
  "atmsc_proj_id": 1,
  "atmsc_ss_id": 1,
  "atmsc_rct_id": 1
}
```

**Response:**
```json
{
  "status": "ok",
  "new_mentions": 50
}
```

### 2. Start Facebook & Instagram Search

**POST** `/startFirstFbIgSearch`

Search for recent posts from Facebook and Instagram.

**Request:**
```json
{
  "keywords": ["keyword1", "keyword2"],
  "lang": "es",
  "atmsc_proj_id": 1,
  "atmsc_ss_id": 1,
  "atmsc_rct_id": 1,
  "extra_value": "facebook_token|page_id"
}
```

**Response:**
```json
{
  "status": "ok",
  "new_mentions": 30
}
```

### 3. Start Automatic Search (All Sources with Date Range)

**POST** `/startAutomaticSearch`

Search across all sources for a specific date range.

**Request:**
```json
{
  "keywords": ["keyword1", "keyword2"],
  "lang": "es",
  "atmsc_proj_id": 1,
  "atmsc_ss_id": 1,
  "atmsc_rct_id": 1,
  "from_date": "2024-01-01T00:00:00Z",
  "extra_value": null
}
```

**Response:**
```json
{
  "status": "ok",
  "new_mentions": 100
}
```

### 4. Get Trending Searches

**POST** `/trendingSearches`

Get current trending searches for a location.

**Request:**
```json
{
  "location": "CO"
}
```

**Response:**
```json
[
  "trending_keyword_1",
  "trending_keyword_2",
  "trending_keyword_3"
]
```

### 5. Get Trends Data

**POST** `/trends`

Get interest over time for specific keywords.

**Request:**
```json
{
  "keywords": ["keyword1", "keyword2"],
  "location": "CO",
  "from_date": "",
  "to_date": "",
  "date_range": 1
}
```

Date Range Values:
- 1: Last 12 months
- 2: Last 1 hour
- 3: Last 4 hours
- 4: Last 1 day
- 5: Last 7 days
- 6: Last 1 month
- 7: Last 3 months
- 8: Last 5 years
- 9: All time

### 6. Get Trends by Region

**POST** `/trendsByRegion`

Get interest by region for specific keywords.

**Request:**
```json
{
  "keywords": ["keyword1"],
  "location": "CO",
  "from_date": "",
  "to_date": "",
  "date_range": 1
}
```

## Database Schema

The application requires the following PostgreSQL tables:

- `SA_AUTOMATIC_SEARCH`: Stores sentiment analysis results
- `SA_SEARCH_LOG`: Logs of search operations

## Sentiment Classification

The sentiment analysis classifies content into three categories based on predicted score:

- **NEGATIVO**: Score ≤ 0.1 (Negative)
- **NEUTRAL**: Score > 0.1 and ≤ 0.6 (Neutral)
- **POSITIVO**: Score > 0.6 (Positive)

## Configuration

### Config Classes

- **Development**: For development environment with debug enabled
- **Production**: For production environment with debug disabled

Configuration is managed through environment variables loaded from `.env` file using `python-dotenv`.

## Error Handling

- Instagram API failures are caught and logged without stopping the entire operation
- API failures are returned with appropriate HTTP status codes
- Database errors are logged for debugging

## Security Considerations

- **Never commit `.env` file** - Only commit `.env.example`
- Store sensitive credentials in environment variables
- Use strong `SECRET_KEY` for production
- Rotate API keys regularly
- Use HTTPS in production

## Dependencies

- **Flask**: Web framework
- **SQLAlchemy**: Database ORM
- **requests**: HTTP library
- **pandas**: Data manipulation
- **pytrends**: Google Trends API
- **beautifulsoup4**: HTML parsing
- **classifier**: Sentiment analysis
- **spanish_sentiment_analysis**: Spanish language support
- **python-dotenv**: Environment variable management

See `requirements.txt` for complete list and versions.

## Development

### Code Style

- Use type hints for function parameters and return types
- Follow PEP 8 naming conventions
- Include docstrings for functions and modules
- Remove commented-out code before committing

### Testing

Run tests with:
```bash
pytest
```

## Troubleshooting

### Database Connection Issues

Check that PostgreSQL is running and connection string is correct:
```bash
psql -h localhost -U username -d database_name
```

### API Key Issues

Verify that all required environment variables are set:
```bash
echo $TWITTER_BEARER_TOKEN
echo $YOUTUBE_API_KEY
```

### Instagram Analysis Failures

Instagram API errors don't stop the operation. Check logs for detailed error messages.

## Future Improvements

- [ ] Implement prepared statements to prevent SQL injection
- [ ] Migrate to SQLAlchemy ORM for better database handling
- [ ] Add comprehensive error handling and logging
- [ ] Implement rate limiting for API endpoints
- [ ] Add support for additional social media platforms
- [ ] Create unit and integration tests
- [ ] Implement caching for trending data
- [ ] Add authentication/authorization

## License

MIT License - Copyright (c) 2024 Daniel Salas

Permission is granted to use this software for personal and commercial purposes.
See [LICENSE](./LICENSE) file for full details.
