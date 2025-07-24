from typing import Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict

@dataclass
class Document:
    """Model representing a document in the system"""
    text: str
    source_file: str
    page_number: int
    metadata: Dict[str, Any]
    created_at: datetime
    embedding: Optional[list] = None
    document_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert document to dictionary for storage"""
        doc_dict = asdict(self)
        if self.created_at:
            doc_dict['created_at'] = self.created_at.isoformat()
        return doc_dict
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Document':
        """Create document from dictionary"""
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)

@dataclass
class PDFFile:
    """Model representing a PDF file in S3"""
    key: str
    size: int
    last_modified: datetime
    content_type: str = "application/pdf"
    etag: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert PDF file to dictionary"""
        return {
            'key': self.key,
            'size': self.size,
            'last_modified': self.last_modified.isoformat(),
            'content_type': self.content_type,
            'etag': self.etag
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PDFFile':
        """Create PDF file from dictionary"""
        if 'last_modified' in data and isinstance(data['last_modified'], str):
            data['last_modified'] = datetime.fromisoformat(data['last_modified'])
        return cls(**data)

@dataclass
class Question:
    """Model representing a user question"""
    text: str
    timestamp: datetime
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert question to dictionary"""
        return {
            'text': self.text,
            'timestamp': self.timestamp.isoformat(),
            'user_id': self.user_id,
            'session_id': self.session_id
        }

@dataclass
class Answer:
    """Model representing an answer to a question"""
    question: str
    answer: str
    sources: list
    confidence: float
    timestamp: datetime
    processing_time: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert answer to dictionary"""
        return {
            'question': self.question,
            'answer': self.answer,
            'sources': self.sources,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat(),
            'processing_time': self.processing_time
        } 