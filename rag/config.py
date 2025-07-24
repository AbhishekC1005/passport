import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # AWS S3 Configuration
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")
    
    # MongoDB Atlas Configuration
    MONGODB_URI = os.getenv("MONGODB_URI")
    MONGODB_DATABASE_NAME = os.getenv("MONGODB_DATABASE_NAME", "rag_database")
    MONGODB_COLLECTION_NAME = os.getenv("MONGODB_COLLECTION_NAME", "pdfdata")
    MONGODB_INDEX_NAME = os.getenv("MONGODB_INDEX_NAME", "vector_index")
    
    # Application Configuration
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", "8000"))
    PORT = APP_PORT  # Alias for compatibility
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    
    @classmethod
    def validate(cls):
        """Validate that all required environment variables are set"""
        required_vars = [
            "AWS_ACCESS_KEY_ID",
            "AWS_SECRET_ACCESS_KEY", 
            "S3_BUCKET_NAME",
            "OPENAI_API_KEY",
            "MONGODB_URI"
        ]
        
        missing_vars = []
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True 