# Product Scraper Web Application

A comprehensive full-stack web application that scrapes product information from major e-commerce platforms using multiple methodologies. Built with FastAPI backend and Next.js frontend.

## 🚀 Features

- **Multi-Platform Scraping**: Supports Amazon, Best Buy, Walmart, and Newegg
- **Three Scraping Methods**:
  - **Basic**: HTML parsing with BeautifulSoup
  - **LLM**: AI-powered extraction using Google's Gemini LLM
  - **Firecrawl**: Structured data extraction via Firecrawl API
- **Modern Web Interface**: React/Next.js frontend with TypeScript
- **REST API**: FastAPI backend with automatic documentation
- **Real-time Results**: Live product data aggregation and comparison

## 🏗️ Architecture

```
├── backend/                 # FastAPI backend
│   ├── main.py             # Main FastAPI application
│   ├── basic_website_scrapers/  # BeautifulSoup-based scrapers
│   ├── llm_website_scrapers/    # AI-powered scrapers
│   ├── firecrawl_scrapers/      # Firecrawl API scrapers
│   ├── site_configs/            # Site-specific configurations
│   └── utils/                   # Shared utilities
└── frontend/               # Next.js frontend
    ├── src/
    │   └── app/
    │       └── page.tsx    # Main application page
    └── package.json
```

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js 18.18.0+**
- **npm, yarn, or pnpm**

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/NimiBoazi/E-commerce_web_scraper
cd AS3_EX1
```

### 2. Backend Setup

#### Install Python Dependencies

```bash
# Navigate to project root
cd AS3_EX1

# Install required packages
pip install fastapi uvicorn requests beautifulsoup4 lxml python-dotenv google-generativeai pydantic
```

#### Environment Configuration

Create a `.env` file in the project root:

```bash
# Required for LLM scraping
GOOGLE_API_KEY=your_google_api_key_here

# Required for Firecrawl scraping
FIRECRAWL_API_KEY=your_firecrawl_api_key_here

# Optional: Specify Gemini model (defaults to gemini-2.0-flash)
GEMINI_MODEL_NAME=gemini-2.0-flash
```

**Getting API Keys:**
- **Google API Key**: Visit [Google AI Studio](https://makersuite.google.com/app/apikey) to get your Gemini API key
- **Firecrawl API Key**: Sign up at [Firecrawl](https://firecrawl.dev/) to get your API key

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
# or
yarn install
# or
pnpm install
```

## 🚀 Running the Application

### Start the Backend Server

```bash
# From project root (AS3_EX1)
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

### Start the Frontend Server

```bash
# From frontend directory
cd frontend
npm run dev
# or
yarn dev
# or
pnpm dev
```

The web application will be available at: http://localhost:3000

## 📖 Usage

1. **Open the Web Interface**: Navigate to http://localhost:3000
2. **Enter Product Name**: Type the product you want to search for (e.g., "iPhone 15 Pro")
3. **Select Scraping Method**:
   - **Basic**: Fast, uses HTML parsing
   - **LLM**: More accurate, uses AI (requires Google API key)
   - **Firecrawl**: Structured extraction (requires Firecrawl API key)
4. **Click "Scrape"**: View results from multiple e-commerce platforms

## 🔧 API Endpoints

### Health Check
```http
GET /api/health
```

### Scrape Products
```http
POST /api/scrape
Content-Type: application/json

{
  "product_name": "iPhone 15 Pro",
  "method": "basic"
}
```

**Response:**
```json
[
  {
    "title": "iPhone 15 Pro",
    "price": "$999.00",
    "url": "https://amazon.com/...",
    "source": "Amazon",
    "image_url": "https://...",
    "average_rating": "4.5",
    "error": null
  }
]
```

## 🧪 Testing

### Test Backend API

```bash
# Test health endpoint
curl http://localhost:8000/api/health

# Test scraping endpoint
curl -X POST "http://localhost:8000/api/scrape" \
     -H "Content-Type: application/json" \
     -d '{"product_name": "laptop", "method": "basic"}'
```

### Run Individual Scrapers

```bash
# From project root
cd backend

# Test basic scraper
python -c "from AS3_EX1.backend.basic_website_scrapers.main_basic_scrape import run_all_basic_scrapers; print(run_all_basic_scrapers('laptop'))"

# Test LLM scraper (requires GOOGLE_API_KEY)
python -c "from AS3_EX1.backend.llm_website_scrapers.llm_scraper import run_all_llm_scrapers; print(run_all_llm_scrapers('laptop'))"
```

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure you're running commands from the correct directory and that `AS3_EX1` is in your Python path
2. **API Key Issues**: Verify your `.env` file is in the project root with correct API keys
3. **CORS Errors**: Make sure both frontend (port 3000) and backend (port 8000) are running
4. **Scraping Failures**: Some sites have anti-bot measures; try different scraping methods

### Debug Mode

Enable verbose output by setting environment variables:
```bash
export VERBOSE_LLM_OUTPUT=true
export VERBOSE_OUTPUT=true
```

## 🔗 Dependencies

### Backend
- FastAPI - Web framework
- BeautifulSoup4 - HTML parsing
- Requests - HTTP client
- Google GenerativeAI - LLM integration
- Python-dotenv - Environment management
- Uvicorn - ASGI server

### Frontend
- Next.js 15.3.2 - React framework
- React 19.0.0 - UI library
- TypeScript - Type safety
