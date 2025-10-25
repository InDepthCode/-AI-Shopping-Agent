# Multi-Website AI Shopping Agent

A full-stack AI-powered shopping agent that can search for products across multiple e-commerce websites using natural language commands.

## Project Structure

```
.
├── backend/
│   ├── main.py                    # FastAPI application with WebSocket endpoint
│   ├── agent.py                   # Agent logic with multi-website support
│   ├── nlu.py                     # Natural Language Understanding (rule-based parser)
│   ├── multi_website_scraper.py   # Multi-website scraping engine
│   ├── selenium_automation.py     # Selenium browser automation
│   ├── requirements.txt           # Python dependencies
│   └── .env                       # Environment variables (contains OpenAI API key)
└── frontend/
    ├── package.json               # Node.js dependencies
    ├── vite.config.ts             # Vite configuration with WebSocket proxy
    └── src/
        ├── App.jsx                # Main React application
        ├── ChatWindow.jsx         # Chat message display component
        ├── ChatInput.jsx          # Chat input component
        └── ws.js                  # WebSocket client utilities
```

## Features

- **Multi-Website Support**: Search across Amazon, Flipkart, Myntra, Snapdeal, Paytm Mall, Nykaa, and more
- **Natural Language Understanding**: Parse user commands to extract intent, websites, and product categories
- **Intelligent Web Scraping**: Extract product data from multiple websites simultaneously
- **Real-time Communication**: WebSocket-based communication between frontend and backend
- **Modern UI**: Clean, responsive React frontend with real-time updates and website indicators
- **AI Integration**: OpenAI API integration for intelligent responses (optional)
- **Category Detection**: Automatically detect product categories (laptops, phones, clothes, etc.)
- **Modern Tech Stack**: FastAPI backend with React frontend

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. The `.env` file is already configured with an OpenAI API key.

### Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

## Running the Application

### Start the Backend

From the `backend/` directory:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will start on `http://localhost:8000`

### Start the Frontend

From the `frontend/` directory:
```bash
npm run dev
```

The frontend will start on `http://localhost:5173` (default Vite port)

## Usage

1. Open your browser and go to `http://localhost:5173`
2. Type a command like: `Search laptops on Amazon and Flipkart under ₹50000`
3. The application will:
   - Parse the command using NLU to extract websites and categories
   - Send progress updates via WebSocket
   - Call OpenAI to generate automation steps (optional)
   - Scrape products from multiple websites simultaneously
   - Return combined results sorted by price

## Example Commands

Try these natural language commands:

- **Multi-website search**: "Search laptops on Amazon and Flipkart under ₹50000"
- **Single website**: "Find phones on Myntra"
- **Category-specific**: "Show me fashion items on Amazon and Myntra"
- **Price range**: "Search electronics under ₹30000 on Flipkart and Snapdeal"
- **Beauty products**: "Find cosmetics on Nykaa"
- **Grocery**: "Search groceries on BigBasket"

## Supported Websites

- **Amazon** - Electronics, books, general products
- **Flipkart** - Electronics, fashion, home goods
- **Myntra** - Fashion, clothing, accessories
- **Snapdeal** - Electronics, fashion, home goods
- **Paytm Mall** - General products
- **Nykaa** - Beauty, cosmetics, skincare
- **BigBasket** - Groceries, food items
- **Swiggy** - Food delivery
- **Zomato** - Restaurant food

## How It Works

### Backend Flow:
1. **WebSocket Connection**: Clients connect to `/ws` endpoint
2. **Command Reception**: Receives text commands from clients
3. **NLU Parsing**: Uses simple rules to identify intent (currently supports Flipkart product searches)
4. **Agent Processing**: Simulates browser navigation and calls OpenAI for step generation
5. **Response Streaming**: Sends real-time updates back to client via WebSocket

### Frontend Flow:
1. **WebSocket Connection**: Connects to backend WebSocket endpoint
2. **Message Display**: Shows incoming status messages and results
3. **Command Input**: Allows users to send text commands
4. **Real-time Updates**: Displays streaming progress from backend

## API Structure

### WebSocket Messages

**Incoming (from client):**
```json
{
  "text": "Search laptops under ₹60000 on Flipkart"
}
```

**Outgoing (to client):**
```json
{
  "status": "received_command",
  "message": {...command object...}
}
```

Status types:
- `received_command`: Command received and parsed
- `navigating`: Simulating navigation to website
- `using_openai`: Calling OpenAI for automation steps
- `steps_from_model`: Steps generated by OpenAI
- `completed`: Task completed with results
- `unknown_intent`: Command not recognized

## Development Notes

- The OpenAI API key is stored in `backend/.env`
- Currently only supports "search" commands for "flipkart"
- Results are mocked (Product A, B, C with sample prices)
- No real browser automation implemented yet
- WebSocket proxy configured in Vite for development

## Future Enhancements

- Real browser automation integration (Selenium, Playwright)
- Extended NLU capabilities for more websites
- User authentication
- Conversation history persistence
- Error handling improvements
