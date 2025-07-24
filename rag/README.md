# RAG Document Q&A Application (MVC Architecture)

A Retrieval-Augmented Generation (RAG) application built with MVC (Model-View-Controller) architecture that reads PDF documents from an S3 bucket, processes them using vector embeddings stored in MongoDB Atlas, and provides a web interface for asking questions about the documents using OpenAI's GPT model.

## Features

- **PDF Document Processing**: Automatically reads and processes PDF files from S3
- **Vector Search**: Uses MongoDB Atlas vector database for semantic search
- **AI-Powered Q&A**: Leverages OpenAI GPT for intelligent question answering
- **Web Interface**: Beautiful, responsive web UI for interacting with the system
- **Real-time Statistics**: Monitor document processing and system status
- **MVC Architecture**: Clean separation of concerns with Models, Views, and Controllers
- **Comprehensive Testing**: Full test suite with unit and integration tests

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   S3 Bucket     │    │  MongoDB Atlas  │    │   OpenAI API    │
│   (PDF Files)   │    │  (Vector DB)    │    │   (GPT Model)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    RAG Application (MVC)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │   Models    │  │ Controllers │  │    Views    │            │
│  │ • S3Model   │  │ • RAGCtrl   │  │ • WebView   │            │
│  │ • VectorM   │  │             │  │ • Templates │            │
│  │ • Document  │  │             │  │ • Static    │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   FastAPI Web   │
                    │   Interface     │
                    └─────────────────┘
```

## MVC Structure

### Models (Data Layer)
- **Document Model**: Represents documents and their metadata
- **S3 Model**: Handles S3 operations and PDF file management
- **Vector Model**: Manages MongoDB Atlas vector database operations

### Controllers (Business Logic Layer)
- **RAG Controller**: Orchestrates the entire RAG pipeline and business logic

### Views (Presentation Layer)
- **Web View**: Handles HTML rendering and user interface
- **Static Files**: CSS and JavaScript for the web interface

## Prerequisites

- Python 3.8+
- AWS S3 bucket with PDF files
- MongoDB Atlas cluster with vector search enabled
- OpenAI API key
- AWS credentials

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd rag
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   ```
   
   Edit `.env` file with your actual credentials:
   ```env
   # AWS S3 Configuration
   AWS_ACCESS_KEY_ID=your_aws_access_key_id
   AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
   AWS_REGION=us-east-1
   S3_BUCKET_NAME=your_s3_bucket_name

   # OpenAI Configuration
   OPENAI_API_KEY=your_openai_api_key

   # MongoDB Atlas Configuration
   MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/database_name
   MONGODB_DATABASE_NAME=rag_database
   MONGODB_COLLECTION_NAME=documents

   # Application Configuration
   APP_HOST=0.0.0.0
   APP_PORT=8000
   ```

## Usage

1. **Start the application**
   ```bash
   python app.py
   ```

2. **Access the web interface**
   Open your browser and navigate to `http://localhost:8000`

3. **Process documents**
   - Click "Process Documents" to read PDF files from S3 and add them to the vector store
   - This step extracts text from PDFs, creates embeddings, and stores them in MongoDB Atlas

4. **Ask questions**
   - Type your question in the chat interface
   - The system will search for relevant documents and generate an answer using OpenAI
   - Sources are displayed with confidence scores

## API Endpoints

### Web Interface
- `GET /` - Main chat interface

### API Endpoints
- `POST /ask` - Ask a question
  - Body: `question=your_question_here`
  - Returns: Answer with sources and confidence score

- `POST /process-documents` - Process PDF files from S3
  - Returns: Processing status and statistics

- `GET /statistics` - Get system statistics
  - Returns: Document counts and file information

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run MVC structure tests
pytest tests/test_mvc_structure.py

# Run specific test file
pytest tests/test_rag_controller.py

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test
pytest tests/test_mvc_structure.py::TestMVCStructure::test_document_model
```

### Test Structure

- `tests/test_config.py` - Configuration validation tests
- `tests/test_s3_model.py` - S3 model functionality tests
- `tests/test_vector_model.py` - Vector database model tests
- `tests/test_rag_controller.py` - RAG controller tests
- `tests/test_web_view.py` - Web view tests
- `tests/test_mvc_structure.py` - MVC architecture tests

## Configuration

### MongoDB Atlas Vector Search Setup

1. Create a MongoDB Atlas cluster
2. Enable vector search in your cluster
3. Create a vector search index on your collection:
   ```json
   {
     "mappings": {
       "dynamic": true,
       "fields": {
         "embedding": {
           "dimensions": 384,
           "similarity": "cosine",
           "type": "knnVector"
         }
       }
     }
   }
   ```

### S3 Bucket Setup

1. Create an S3 bucket
2. Upload PDF files to the bucket
3. Ensure your AWS credentials have read access to the bucket

## Project Structure

```
rag/
├── app.py                    # FastAPI application entry point (MVC)
├── config.py                # Configuration management
├── requirements.txt         # Python dependencies
├── env_example.txt          # Environment variables template
├── pytest.ini              # Pytest configuration
├── README.md               # Project documentation
├── setup.sh                # Setup script
├── models/                 # Data Models (MVC)
│   ├── __init__.py
│   ├── document_model.py   # Document, PDFFile, Question, Answer models
│   ├── s3_model.py         # S3 operations model
│   └── vector_model.py     # Vector database model
├── controllers/            # Business Logic (MVC)
│   ├── __init__.py
│   └── rag_controller.py   # Main RAG controller
├── views/                  # Presentation Layer (MVC)
│   ├── __init__.py
│   └── web_view.py         # Web interface view
├── static/                 # Static files
│   ├── css/
│   │   └── style.css       # CSS styles
│   └── js/
│       └── app.js          # JavaScript functionality
└── tests/                  # Test suite
    ├── __init__.py
    ├── test_config.py
    ├── test_s3_model.py
    ├── test_vector_model.py
    ├── test_rag_controller.py
    ├── test_web_view.py
    └── test_mvc_structure.py
```

## Key Components

### Models (Data Layer)
- **Document Model**: Represents documents with metadata and serialization
- **S3 Model**: Handles S3 file operations and PDF content extraction
- **Vector Model**: Manages MongoDB Atlas vector database operations

### Controllers (Business Logic)
- **RAG Controller**: Orchestrates the entire RAG pipeline
- Processes PDF files and creates document chunks
- Searches for relevant documents
- Generates answers using OpenAI GPT

### Views (Presentation Layer)
- **Web View**: Handles HTML rendering and user interface
- **Static Files**: CSS and JavaScript for responsive design
- **Error Handling**: Proper error pages and API responses

## MVC Benefits

- **Separation of Concerns**: Clear boundaries between data, business logic, and presentation
- **Maintainability**: Easy to modify individual components without affecting others
- **Testability**: Each layer can be tested independently
- **Scalability**: Easy to add new features or modify existing ones
- **Reusability**: Models and controllers can be reused across different views

## Error Handling

The application includes comprehensive error handling for:
- Missing or invalid environment variables
- S3 connection and file access issues
- MongoDB connection and query errors
- OpenAI API failures
- PDF processing errors
- MVC layer-specific errors

## Performance Considerations

- **Chunking**: Documents are split into overlapping chunks for better retrieval
- **Caching**: Vector embeddings are stored to avoid recomputation
- **Batch Processing**: Multiple documents can be processed efficiently
- **Async Operations**: Web interface uses asynchronous operations for better responsiveness
- **MVC Optimization**: Clean architecture allows for performance optimizations at each layer

## Security

- Environment variables for sensitive credentials
- Input validation and sanitization
- Error messages don't expose sensitive information
- Secure MongoDB Atlas connection
- MVC separation provides additional security layers

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes following MVC principles
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the documentation
2. Review existing issues
3. Create a new issue with detailed information

## Roadmap

- [ ] Support for additional file formats (DOCX, TXT)
- [ ] User authentication and session management
- [ ] Advanced filtering and search options
- [ ] Export functionality for conversations
- [ ] Multi-language support
- [ ] Real-time collaboration features
- [ ] Additional MVC views (API, mobile)
- [ ] Model validation and data integrity
- [ ] Controller middleware for cross-cutting concerns 