# Memory Agent

A FastAPI-based service for storing and retrieving problem-solving memories with MongoDB integration.

## 🚀 Features

- Store and retrieve problem solutions
- Search memories by content or metadata
- RESTful API endpoints
- MongoDB persistence
- Structured data validation

## 📦 Prerequisites

- Python 3.9+
- MongoDB (local or MongoDB Atlas)
- pip

## 🛠️ Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/memory-agent.git
   cd memory-agent
   ```

2. Set up environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```env
   MONGODB_URI=mongodb://localhost:27017
   MONGODB_DB=memory_agent
   ```

## 🚀 Quick Start

1. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

2. Access API docs:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## 📚 API Endpoints

### Write Memory
- **POST** `/memory/write` - Store a new memory
  ```json
  {
    "input": {"text": "Sample problem"},
    "parsed_problem": {"problem_text": "2+2", "topic": "math"},
    "solution": {"answer": "4"},
    "verification": {"status": "verified", "confidence": 0.95}
  }
  ```

### Read Memory
- **GET** `/memory/read/{memory_id}` - Get a specific memory

### Search Memories
- **GET** `/memory/search` - Search with filters
  - Parameters: `query`, `topic`, `min_confidence`, `limit`, `skip`

## 🧪 Running Tests

```bash
pytest
```

## 🚀 Deployment

### Render
1. Push to GitHub
2. Create Web Service on Render
3. Set environment variables
4. Deploy!

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

## 📄 License

[MIT](LICENSE)
```

### Key Sections:
1. Clear project overview
2. Installation and setup instructions
3. API documentation with examples
4. Testing and deployment guides
5. Contribution guidelines
