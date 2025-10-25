# Multi-Website AI Shopping Agent

A modern AI-powered shopping assistant that searches across multiple e-commerce websites to find the best deals. Built with FastAPI backend and React frontend.

## Features

- **Multi-Website Support**: Search across Amazon, Flipkart, and other major e-commerce sites
- **Natural Language Understanding**: Parse user commands to extract intent, websites, and product categories
- **Intelligent Web Scraping**: Extract product data using Selenium and BeautifulSoup
- **Real-time Communication**: WebSocket-based communication between frontend and backend
- **Modern UI**: Clean, responsive React frontend with real-time updates
- **AI Integration**: OpenAI API integration for intelligent responses (optional)
- **Smart Price Filtering**: Intelligent price defaults based on product categories

## Tech Stack

- **Backend**: FastAPI, Python, Selenium, BeautifulSoup
- **Frontend**: React, Vite, WebSocket
- **AI**: OpenAI API (optional)
- **Web Scraping**: Selenium WebDriver, requests, BeautifulSoup

## Project Structure

```
.
├── backend/
│   ├── main.py                    # FastAPI application with WebSocket endpoint
│   ├── agent.py                   # Agent logic with multi-website support
│   ├── nlu.py                     # Natural Language Understanding parser
│   ├── multi_website_scraper.py   # Multi-website scraping engine
│   ├── selenium_automation.py     # Selenium browser automation
│   └── requirements.txt           # Python dependencies
└── frontend/
    ├── package.json               # Node.js dependencies
    ├── vite.config.ts             # Vite configuration with WebSocket proxy
    └── src/
        ├── App.jsx                # Main React application
        ├── ChatWindow.jsx         # Chat message display component
        ├── ChatInput.jsx          # Chat input component
        └── ws.js                  # WebSocket client utilities
```

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (optional):
```bash
# Create .env file with your OpenAI API key
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

4. Run the backend server:
```bash
python -c "import uvicorn; uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)"
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Run the frontend development server:
```bash
npm run dev
```

4. Open your browser and navigate to `http://localhost:5174` (or the port shown in terminal)

## Usage

### Example Commands

Try these natural language commands:

- **Multi-website search**: "Search laptops on Amazon and Flipkart under ₹50000"
- **Single website**: "Find phones on Flipkart"
- **Category-specific**: "Show me electronics on Amazon"
- **Price range**: "Search laptops under ₹30000 on Flipkart"

### Supported Websites

- **Amazon**: Full scraping support
- **Flipkart**: Full scraping support with Selenium
- **Other sites**: Sample data (extensible)

## How It Works

1. **User Input**: User types a natural language command
2. **NLU Processing**: The system parses the command to extract:
   - Intent (search, find, etc.)
   - Target websites (Amazon, Flipkart, etc.)
   - Product category (laptops, phones, etc.)
   - Price range (if specified)
3. **Web Scraping**: The system scrapes the specified websites
4. **Results Display**: Products are displayed in real-time with website indicators

## Backend Flow

1. **WebSocket Connection**: Frontend connects to backend via WebSocket
2. **Command Parsing**: NLU module parses user commands
3. **Multi-Website Scraping**: Scraper searches across specified websites
4. **Real-time Updates**: Progress updates sent via WebSocket
5. **Results**: Final results sent to frontend

## Development

### Adding New Websites

To add support for a new website:

1. Add the website to the `site_keywords` in `nlu.py`
2. Implement a scraping method in `multi_website_scraper.py`
3. Add the website to the supported sites list

### Customizing Categories

Edit the `category_keywords` dictionary in `nlu.py` to add new product categories.

## License

This project is for educational purposes. Please respect website terms of service when scraping.