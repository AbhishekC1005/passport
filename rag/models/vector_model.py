from pymongo import MongoClient
from typing import List, Dict, Any, Optional
import logging
from config import Config
from sentence_transformers import SentenceTransformer
import numpy as np
from models.document_model import Document
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from datetime import datetime
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import MongoDBAtlasVectorSearch
from langchain.text_splitter import RecursiveCharacterTextSplitter
import openai
from langchain_core.documents import Document as LCDocument

logger = logging.getLogger(__name__)

class VectorModel:
    """Model for vector database operations"""
    
    def __init__(self):
        self.client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=5000)
        self.db = self.client[Config.MONGODB_DATABASE_NAME]
        self.collection = self.db[Config.MONGODB_COLLECTION_NAME]
        self.embeddings = OpenAIEmbeddings(openai_api_key=Config.OPENAI_API_KEY)
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        logger.info(f"🔗 Vector model initialized for database: {Config.MONGODB_DATABASE_NAME}")
        
        # Initialize sentence transformer for embeddings
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Ensure vector index exists
        self._ensure_vector_index()
    
    def _ensure_vector_index(self):
        """Ensure the vector search index exists, create if it doesn't"""
        try:
            logger.info("Checking if vector search index exists...")
            
            # Try to list search indexes - this may not be available in all MongoDB versions
            try:
                index_info = self.db.command("listSearchIndexes", Config.MONGODB_COLLECTION_NAME)
                existing_indexes = index_info.get('searchIndexes', [])
                
                # Check if our index exists
                index_exists = any(
                    index.get('name') == Config.MONGODB_INDEX_NAME 
                    for index in existing_indexes
                )
                
                if index_exists:
                    logger.info(f"Vector search index '{Config.MONGODB_INDEX_NAME}' already exists")
                    return
                else:
                    logger.info(f"Vector search index '{Config.MONGODB_INDEX_NAME}' not found, creating...")
                    
            except Exception as e:
                logger.warning(f"Could not list search indexes: {str(e)}")
                logger.info("💡 This is normal for some MongoDB configurations")
                logger.info("💡 Assuming vector index exists and proceeding...")
                return  # Assume index exists and proceed
            
            # Only create if we confirmed it doesn't exist
            logger.info("Creating new vector search index...")
            
            # Create the vector search index with correct MongoDB Atlas structure
            index_definition = {
                "fields": [
                    {
                        "type": "vector",
                        "path": "embedding",
                        "numDimensions": 1536,  # OpenAI embedding dimensions
                        "similarity": "cosine"
                        }
                ]
            }
            
            # Create the search index
            result = self.db.command(
                "createSearchIndex",
                Config.MONGODB_COLLECTION_NAME,
                definition=index_definition,
                name=Config.MONGODB_INDEX_NAME
            )
            
            if result.get('ok') == 1:
                logger.info(f"Successfully created vector search index '{Config.MONGODB_INDEX_NAME}'")
            else:
                logger.warning(f"Index creation result: {result}")
                
        except Exception as e:
            logger.error(f"Error creating vector search index: {str(e)}")
            logger.info("💡 You may need to create the vector index manually in MongoDB Atlas")
            logger.info("💡 Or check if your MongoDB Atlas cluster supports vector search")
            logger.info("💡 Using fallback text-based storage instead")
    
    def test_connection(self) -> bool:
        """Test MongoDB Atlas connection"""
        try:
            logger.info("Testing MongoDB Atlas connection...")
            
            # Test server connection
            self.client.admin.command('ping')
            logger.info("MongoDB Atlas connection successful!")
            
            # Test database access
            doc_count = self.collection.count_documents({})
            logger.info(f"Database accessible, {doc_count} documents found")
            
            return True
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"MongoDB Atlas connection failed: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"MongoDB Atlas error: {str(e)}")
            return False
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            logger.info("Getting database statistics")
            
            # Get document count
            total_documents = self.collection.count_documents({})
            
            # Check if vector search index exists
            index_status = "Unknown"
            try:
                index_info = self.db.command("listSearchIndexes", Config.MONGODB_COLLECTION_NAME)
                existing_indexes = index_info.get('searchIndexes', [])
                
                if existing_indexes:
                    index_names = [index.get('name') for index in existing_indexes]
                    if Config.MONGODB_INDEX_NAME in index_names:
                        index_status = "Vector index ready"
                    else:
                        index_status = f"Found {len(existing_indexes)} other indexes"
                else:
                    index_status = "No vector index"
            except Exception as e:
                logger.warning(f"Could not check index status: {str(e)}")
                index_status = "Index status unknown"
            
            stats = {
                'total_documents': total_documents,
                'collection_name': Config.MONGODB_COLLECTION_NAME,
                'database_name': Config.MONGODB_DATABASE_NAME,
                'index_status': index_status,
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Database stats: {total_documents} documents, index: {index_status}")
            return stats
            
        except Exception as e:
            logger.error(f"Error getting database stats: {str(e)}")
            raise
    
    def store_document(self, content: str, metadata: Dict[str, Any] = None, page_info: List[Dict] = None) -> List[LCDocument]:
        """Store document content in vector database"""
        try:
            logger.info(f"Storing document with {len(content)} characters")
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(content)
            logger.info(f"Split into {len(chunks)} chunks")
            
            # Create LangChain documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = metadata.copy() if metadata else {}
                doc_metadata.update({
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'timestamp': datetime.now().isoformat()
                })
                
                # Add page and paragraph information if available
                if page_info:
                    # Find which page this chunk belongs to
                    chunk_page_info = self._find_chunk_page_info(chunk, page_info)
                    if chunk_page_info:
                        doc_metadata.update(chunk_page_info)
                
                doc = LCDocument(
                    page_content=chunk,
                    metadata=doc_metadata
                )
                documents.append(doc)
            
            # Store in MongoDB Atlas with embeddings
            vector_store = MongoDBAtlasVectorSearch.from_documents(
                documents=documents,
                embedding=self.embeddings,
                collection=self.collection,
                index_name=Config.MONGODB_INDEX_NAME
            )
            
            logger.info(f"Successfully stored {len(documents)} document chunks")
            return documents
            
        except Exception as e:
            logger.error(f"Error storing document: {str(e)}")
            raise
    
    def _find_chunk_page_info(self, chunk: str, page_info: List[Dict]) -> Dict[str, Any]:
        """Find which page and paragraph a chunk belongs to"""
        try:
            chunk_text = chunk.strip().lower()
            
            for page in page_info:
                page_text = page['text'].lower()
                
                # Check if this chunk is from this page
                if chunk_text in page_text:
                    # Find which paragraph this chunk belongs to
                    paragraph_number = 1
                    for i, paragraph in enumerate(page['paragraphs']):
                        if chunk_text in paragraph.lower():
                            paragraph_number = i + 1
                            break
                    
                    return {
                        'page_number': page['page_number'],
                        'paragraph_number': paragraph_number,
                        'total_paragraphs_in_page': len(page['paragraphs'])
                    }
            
            # If not found, return default values
            return {
                'page_number': 1,
                'paragraph_number': 1,
                'total_paragraphs_in_page': 1
            }
            
        except Exception as e:
            logger.error(f"Error finding chunk page info: {str(e)}")
            return {
                'page_number': 1,
                'paragraph_number': 1,
                'total_paragraphs_in_page': 1
            }
    
    def search_documents(self, query: str, top_k: int = 5, persona: str = None, entity_id: str = None) -> List[Document]:
        """Search for relevant documents using vector search with access control filtering (pushed to DB). Falls back to text search if no results."""
        try:
            logger.info(f"Searching for: {query[:50]}... (vector search)")
            
            # Create vector store instance
            vector_store = MongoDBAtlasVectorSearch(
                collection=self.collection,
                embedding=self.embeddings,
                index_name=Config.MONGODB_INDEX_NAME
            )

            filter_query = None
            if persona and entity_id:
                filter_query = {
                    "$or": [
                        {"owner.persona": persona, "owner.entityId": entity_id},
                        {"entitlements.persona": persona, "entitlements.entityId": entity_id}
                    ],
                    "status": "active"
                }
                logger.info(f"Using DB-level filter for persona={persona}, entity_id={entity_id}")

            # Use pre_filter if provided
            if filter_query:
                results = vector_store.similarity_search_with_score(query, k=top_k, pre_filter=filter_query)
                filtered_docs = [doc for doc, score in results]
                logger.info(f"Found {len(filtered_docs)} relevant documents using DB-level filtered vector search")
                if filtered_docs:
                    return filtered_docs
                else:
                    logger.warning("Vector search returned no results, falling back to text search.")
            else:
                # Search without filtering
                results = vector_store.similarity_search(query, k=top_k)
                logger.info(f"Found {len(results)} relevant documents using vector search (no filter)")
                if results:
                    return results
                else:
                    logger.warning("Vector search (no filter) returned no results, falling back to text search.")

            # Fallback: text-based search with access control
            logger.info("Running fallback text search with access control filter.")
            # Build fallback filter for accessible files
            accessible_files = []
            # Find all files accessible to this persona/entity_id
            for doc in self.collection.find(filter_query, {"source_file": 1}):
                if "source_file" in doc:
                    accessible_files.append(doc["source_file"])
            return self.search_documents_fallback(query, top_k, accessible_files=accessible_files)
        except Exception as e:
            logger.error(f"Error in vector search: {str(e)}")
            logger.info("Falling back to text-based search...")
            # Fallback to text-based search
            return self.search_documents_fallback(query, top_k)
    
    def search_documents_with_filter(self, query: str, top_k: int = 5, entity_filter: str = None) -> List[Dict[str, Any]]:
        """Search for relevant documents using vector search with entity filtering"""
        try:
            logger.info(f"Searching for: {query[:50]}... with entity filter: {entity_filter}")
            
            # Create vector store instance
            vector_store = MongoDBAtlasVectorSearch(
                collection=self.collection,
                embedding=self.embeddings,
                index_name=Config.MONGODB_INDEX_NAME
            )
            
            if entity_filter:
                # Filter by entity_id using MongoDB query
                filter_query = {"metadata.property_id": entity_filter}
                logger.info(f"Filtering search to entity_id: {entity_filter}")
                
                # Use similarity_search_with_score to apply filter
                results = vector_store.similarity_search_with_score(
                    query, 
                    k=top_k * 2,  # Get more results to account for filtering
                    filter=filter_query
                )
                
                # Convert to dictionary format and limit to top_k
                documents = []
                for doc, score in results:
                    doc_dict = {
                        'text': doc.text,
                        'source_file': doc.metadata.get('source_file', 'unknown'),
                        'page_number': doc.metadata.get('page_number', 0),
                        'score': score,
                        'metadata': doc.metadata
                    }
                    documents.append(doc_dict)
                    if len(documents) >= top_k:
                        break
                
                logger.info(f"Found {len(documents)} relevant documents using entity-filtered vector search")
                return documents
            else:
                # Search without filtering
                results = vector_store.similarity_search_with_score(query, k=top_k)
                
                # Convert to dictionary format
                documents = []
                for doc, score in results:
                    doc_dict = {
                        'text': doc.text,
                        'source_file': doc.metadata.get('source_file', 'unknown'),
                        'page_number': doc.metadata.get('page_number', 0),
                        'score': score,
                        'metadata': doc.metadata
                    }
                    documents.append(doc_dict)
                
                logger.info(f"Found {len(documents)} relevant documents using vector search")
                return documents
            
        except Exception as e:
            logger.error(f"Error in vector search with filter: {str(e)}")
            logger.info("Falling back to text-based search...")
            # Fallback to text-based search
            return self.search_documents_fallback_with_filter(query, top_k, entity_filter)
    
    def search_documents_fallback_with_filter(self, query: str, top_k: int = 5, entity_filter: str = None) -> List[Dict[str, Any]]:
        """Fallback text-based search with entity filtering"""
        try:
            logger.info(f"Fallback searching for: {query[:50]}... with entity filter: {entity_filter}")
            
            # Use MongoDB text search or simple regex search
            query_terms = query.lower().split()
            # Filter out very short terms and common words
            meaningful_terms = [term for term in query_terms if len(term) > 2 and term not in ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']]
            
            # Build filter query
            filter_query = {}
            if entity_filter:
                filter_query["metadata.property_id"] = entity_filter
                logger.info(f"Filtering fallback search to entity_id: {entity_filter}")
            
            if not meaningful_terms:
                # If no meaningful terms, just get the most recent documents
                logger.info("No meaningful search terms, returning recent documents")
                cursor = self.collection.find(filter_query).sort('created_at', -1).limit(top_k)
            else:
                # Create regex patterns for meaningful terms
                from bson.regex import Regex
                search_conditions = []
                for term in meaningful_terms:
                    search_conditions.append({'text': Regex(term, 'i')})
                
                # Use $or to search for any of the terms
                query_filter = {'$or': search_conditions}
                if entity_filter:
                    query_filter['metadata.property_id'] = entity_filter
                
                cursor = self.collection.find(query_filter).limit(top_k)
            
            results = []
            for doc in cursor:
                # Convert MongoDB document to dictionary format
                doc_dict = {
                    'text': doc.get('text', ''),
                    'source_file': doc.get('source_file', 'unknown'),
                    'page_number': doc.get('page_number', 0),
                    'score': 0.5,  # Default score for fallback
                    'metadata': doc.get('metadata', {})
                }
                results.append(doc_dict)
            
            logger.info(f"Found {len(results)} relevant documents using fallback search")
            
            # If no results, return the most recent N chunks
            if not results:
                logger.info("No matches found, returning most recent document chunks as fallback")
                cursor = self.collection.find(filter_query).sort('created_at', -1).limit(top_k)
                for doc in cursor:
                    doc_dict = {
                        'text': doc.get('text', ''),
                        'source_file': doc.get('source_file', 'unknown'),
                        'page_number': doc.get('page_number', 0),
                        'score': 0.3,  # Lower score for fallback
                        'metadata': doc.get('metadata', {})
                    }
                    results.append(doc_dict)
                logger.info(f"Fallback returned {len(results)} recent documents")
            
            return results
            
        except Exception as e:
            logger.error(f"Error in fallback search with filter: {str(e)}")
            return []
    
    def generate_answer(self, question: str, context: str) -> str:
        """Generate answer using OpenAI"""
        try:
            logger.info(f"Generating answer for question: {question[:50]}...")
            
            # Create OpenAI client
            client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
            
            # Prepare prompt
            prompt = f"""Based on the following context, please answer the question. 
            If the answer cannot be found in the context, say "I cannot find the answer in the provided documents."

            Context:
            {context}

            Question: {question}

            Answer:"""
            
            # Generate response
            response = client.chat.completions.create(
                model=Config.OPENAI_MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided context. Be concise and accurate."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,
                temperature=0.3
            )
            
            answer = response.choices[0].message.content.strip()
            logger.info(f"Answer generated successfully")
            return answer
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return "I apologize, but I encountered an error while generating the answer. Please try again."
    
    def get_document_count(self) -> int:
        """Get total number of documents in vector store"""
        try:
            count = self.collection.count_documents({})
            logger.info(f"Document count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error getting document count: {str(e)}")
            return 0
    
    def clear_documents(self) -> bool:
        """Clear all documents from vector store"""
        try:
            logger.info("Clearing all documents from vector store")
            result = self.collection.delete_many({})
            deleted_count = result.deleted_count
            logger.info(f"Deleted {deleted_count} documents")
            return True
        except Exception as e:
            logger.error(f"Error clearing documents: {str(e)}")
            return False
    
    def close_connection(self):
        """Close MongoDB connection"""
        try:
            self.client.close()
            logger.info("MongoDB connection closed")
        except Exception as e:
            logger.error(f"Error closing MongoDB connection: {str(e)}")
    
    def add_documents(self, documents: List[Document]) -> List[str]:
        """Add documents to the vector store with embeddings"""
        try:
            logger.info(f"Adding {len(documents)} documents to vector store")
            
            # Store documents in MongoDB Atlas
            vector_store = MongoDBAtlasVectorSearch.from_documents(
                documents=documents,
                embedding=self.embeddings,
                collection=self.collection,
                index_name=Config.MONGODB_INDEX_NAME
            )
            
            logger.info("Documents added successfully")
            return [doc.text for doc in documents]
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise
    
    def get_documents_by_source(self, source_file: str) -> List[Document]:
        """Get all documents from a specific source file"""
        try:
            logger.info(f"Getting documents from source: {source_file}")
            
            # Query documents by source file
            cursor = self.collection.find({"metadata.source_file": source_file})
            documents = []
            
            for doc in cursor:
                documents.append(Document(
                    text=doc.get("text", ""),
                    source_file=doc.get("source_file", "unknown"),
                    page_number=doc.get("page_number", 0),
                    metadata=doc.get("metadata", {}),
                    created_at=doc.get("created_at", datetime.now())
                ))
            
            logger.info(f"Found {len(documents)} documents from {source_file}")
            return documents
            
        except Exception as e:
            logger.error(f"Error getting documents by source: {str(e)}")
            raise
    
    def remove_documents_by_source(self, source_file: str) -> int:
        """Remove all documents from a specific source file"""
        try:
            logger.info(f"Removing documents from source: {source_file}")
            
            # Delete documents by source file (check both metadata.source_file and root level source_file)
            result = self.collection.delete_many({
                "$or": [
                    {"metadata.source_file": source_file},
                    {"source_file": source_file}
                ]
            })
            
            deleted_count = result.deleted_count
            logger.info(f"Removed {deleted_count} documents from {source_file}")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Error removing documents by source: {str(e)}")
            raise
    
    def store_document_fallback(self, content: str, metadata: Dict[str, Any] = None, page_info: List[Dict] = None) -> List[Document]:
        """Store document content using fallback text-based approach"""
        try:
            logger.info(f"Storing document with fallback approach: {len(content)} characters")
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(content)
            logger.info(f"Split into {len(chunks)} chunks")
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = metadata.copy() if metadata else {}
                doc_metadata.update({
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'timestamp': datetime.now().isoformat(),
                    'content_type': 'text'
                })
                
                # Add page and paragraph information if available
                if page_info:
                    chunk_page_info = self._find_chunk_page_info(chunk, page_info)
                    if chunk_page_info:
                        doc_metadata.update(chunk_page_info)
                
                # Fallback values for required fields
                source_file = doc_metadata.get('source_file', 'unknown')
                page_number = doc_metadata.get('page_number', i)
                created_at = datetime.now()
                
                # Store directly in MongoDB without embeddings
                doc_data = {
                    'text': chunk,
                    'source_file': source_file,
                    'page_number': page_number,
                    'metadata': doc_metadata,
                    'created_at': created_at
                }
                
                self.collection.insert_one(doc_data)
                documents.append(Document(
                    text=chunk,
                    source_file=source_file,
                    page_number=page_number,
                    metadata=doc_metadata,
                    created_at=created_at
                ))
            
            logger.info(f"Successfully stored {len(documents)} document chunks using fallback method")
            return documents
            
        except Exception as e:
            logger.error(f"Error storing document with fallback: {str(e)}")
            raise
    
    def search_documents_fallback(self, query: str, top_k: int = 5, accessible_files: List[str] = None) -> List[Document]:
        """Search for relevant documents using text-based search with optional access filtering"""
        try:
            logger.info(f"Searching for: {query[:50]}... (fallback method)")
            
            # Use MongoDB text search or simple regex search
            query_terms = query.lower().split()
            # Filter out very short terms and common words
            meaningful_terms = [term for term in query_terms if len(term) > 2 and term not in ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']]
            
            logger.info(f"Query terms: {query_terms}")
            logger.info(f"Meaningful terms: {meaningful_terms}")
            
            # Build filter query
            filter_query = {}
            if accessible_files:
                # Check both metadata.source_file and root level source_file
                filter_query["$or"] = [
                    {"metadata.source_file": {"$in": accessible_files}},
                    {"source_file": {"$in": accessible_files}}
                ]
                logger.info(f"Filtering fallback search to {len(accessible_files)} accessible files")
            
            if not meaningful_terms:
                # If no meaningful terms, just get the most recent documents
                logger.info("No meaningful search terms, returning recent documents")
                cursor = self.collection.find(filter_query).sort('created_at', -1).limit(top_k)
                logger.info(f"Executing query: find().sort('created_at', -1).limit({top_k})")
            else:
                # Create regex patterns for meaningful terms
                from bson.regex import Regex
                search_conditions = []
                for term in meaningful_terms:
                    search_conditions.append({'text': Regex(term, 'i')})
                
                # Use $or to search for any of the terms
                query_filter = {'$or': search_conditions}
                logger.info(f"Executing query with filter: {query_filter}")
                cursor = self.collection.find(query_filter).limit(top_k)
                logger.info(f"Searching for terms: {meaningful_terms}")
            
            results = []
            for doc in cursor:
                # Convert MongoDB document to Document object
                results.append(Document(
                    text=doc.get('text', ''),
                    source_file=doc.get('source_file', 'unknown'),
                    page_number=doc.get('page_number', 0),
                    metadata=doc.get('metadata', {}),
                    created_at=doc.get('created_at', datetime.now())
                ))
            
            logger.info(f"Found {len(results)} relevant documents using fallback search")
            
            # If no results, return the most recent N chunks
            if not results:
                logger.info("No matches found, returning most recent document chunks as fallback")
                cursor = self.collection.find().sort('created_at', -1).limit(top_k)
                for doc in cursor:
                    results.append(Document(
                        text=doc.get('text', ''),
                        source_file=doc.get('source_file', 'unknown'),
                        page_number=doc.get('page_number', 0),
                        metadata=doc.get('metadata', {}),
                        created_at=doc.get('created_at', datetime.now())
                    ))
                logger.info(f"Fallback returned {len(results)} recent documents")
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching documents with fallback: {str(e)}")
            raise 