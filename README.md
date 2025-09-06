# GenAI Stack - No-Code/Low-Code Workflow Builder (MySQL Version)

A full-stack web application that enables users to visually create and interact with intelligent workflows using drag-and-drop components.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- OpenAI API Key
- SerpAPI Key (optional)

### 1. Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys and database credentials
python -m uvicorn main:app --reload
```

### 2. Frontend Setup  
```bash
cd frontend
npm install
npm run dev
```

### 3. Database Setup
```bash
# Create MySQL database
mysql -u root -p
CREATE DATABASE genai_stack_db;
CREATE USER 'genai_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON genai_stack_db.* TO 'genai_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Flow    │────│    FastAPI      │────│     MySQL       │
│   Frontend      │    │    Backend      │    │   Database      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │              ┌─────────────────┐
         │                       └──────────────│    ChromaDB     │
         │                                      │  Vector Store   │
         │                                      └─────────────────┘
         │              
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   OpenAI API    │────│   SerpAPI       │────│    PyMuPDF      │
│   Embeddings    │    │  Web Search     │    │ PDF Extraction  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🎯 Features

### Visual Workflow Builder
- Drag & drop interface using React Flow
- 5 component types: User Query, Knowledge Base, LLM Engine, Web Search, Output
- Real-time workflow validation
- Component configuration panels

### AI Integration
- OpenAI GPT and Google Gemini support
- Document processing with embeddings
- Vector search with ChromaDB
- Web search via SerpAPI

### Chat Interface
- Real-time messaging
- Source attribution
- Session persistence
- Thinking indicators

## 📁 Project Structure

```
GenAI-Stack-MySQL/
├── backend/                 # FastAPI Backend
│   ├── main.py             # Application entry point
│   ├── database.py         # MySQL database configuration
│   ├── models.py           # SQLAlchemy models
│   ├── schemas.py          # Pydantic schemas
│   ├── workflow_engine.py  # Core workflow engine
│   ├── components/         # Workflow components
│   └── api/               # API endpoints
├── frontend/              # React Frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── styles/       # CSS styles
│   │   └── utils/        # Utilities
│   ├── package.json
│   └── vite.config.js
├── setup.py              # Automated setup script
└── README.md             # This file
```

## 🔧 Environment Variables (MySQL)

Create `.env` file in backend directory:

```bash
# MySQL Database
DATABASE_URL=mysql+pymysql://genai_user:your_password@localhost:3306/genai_stack_db

# AI Services
OPENAI_API_KEY=sk-your-openai-api-key
GEMINI_API_KEY=your-gemini-api-key
SERPAPI_API_KEY=your-serpapi-key

# Storage
CHROMA_DB_PATH=./chroma_db

# Security
SECRET_KEY=your-super-secret-key-here
```

## 🎮 Usage

1. **Create Stack**: Click "New Stack" on landing page
2. **Build Workflow**: Drag components to canvas and connect them
3. **Configure Components**: Click components to set properties
4. **Upload Documents**: Use Knowledge Base component to upload PDFs
5. **Chat with Stack**: Test your workflow through chat interface

## 🛠️ Development

### Running Tests
```bash
# Backend tests
cd backend && pytest

# Frontend tests  
cd frontend && npm test
```

### Building for Production
```bash
# Frontend build
cd frontend && npm run build

# Backend deployment
cd backend && uvicorn main:app --host 0.0.0.0 --port 8000
```

## 📊 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔍 Troubleshooting

### Common Issues

1. **MySQL Connection Error**
   - Ensure MySQL is running
   - Check DATABASE_URL in .env file
   - Verify user permissions

2. **OpenAI API Error**  
   - Verify API key is valid
   - Check account has sufficient credits

3. **Frontend Build Error**
   - Delete node_modules and reinstall
   - Check Node.js version compatibility

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- React Flow for the visual workflow builder
- FastAPI for the high-performance backend
- OpenAI for AI capabilities
- ChromaDB for vector storage
- MySQL for reliable data persistence
- All other open source contributors
