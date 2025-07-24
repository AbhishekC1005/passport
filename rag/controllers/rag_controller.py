import openai
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import time
from config import Config
from models.s3_model import S3Model
from models.vector_model import VectorModel
from models.document_model import Document, Question, Answer
from models.access_control import AccessControlService
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

class RAGController:
    """Controller for RAG operations"""
    
    def __init__(self, db_connection=None):
        # Initialize OpenAI client
        self.openai_client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        
        # Initialize models
        self.s3_model = S3Model()
        self.vector_model = VectorModel()
        self.access_control = AccessControlService()
        
        self.start_time = time.time()
        logger.info("RAG Controller initialized")
    
    def process_documents(self, property_id: Optional[str] = None, request: Request = None) -> Dict[str, Any]:
        """Process documents from S3 and store in vector database, optionally filtered by property_id"""
        try:
            logger.info(f"Starting document processing for property_id: {property_id if property_id else 'all'}")
            start_time = time.time()
            
            # Get PDF files from S3, optionally filtered by property_id
            pdf_files = self.s3_model.list_pdf_files(property_id)
            logger.info(f"Found {len(pdf_files)} PDF files in S3 for property_id: {property_id if property_id else 'all'}")
            
            if not pdf_files:
                logger.warning("No PDF files found in S3 bucket")
                return {"status": "error", "message": "No PDF files found in S3 bucket"}
            
            processed_count = 0
            total_chunks = 0
            
            for pdf_file in pdf_files:
                try:
                    logger.info(f"Processing PDF: {pdf_file.key}")

                    # Read PDF content
                    content, page_info = self.s3_model.read_pdf_content(pdf_file.key)

                    # Fetch metadata for this file
                    metadata_doc = self.access_control.file_metadata_collection.find_one({"source_file": pdf_file.key})
                    logger.info(f"Fetched metadata for {pdf_file.key}: {metadata_doc}")
                    if metadata_doc:
                        owner = metadata_doc.get("owner")
                        entitlements = metadata_doc.get("entitlements", [])
                        status = metadata_doc.get("status", "active")
                    else:
                        logger.warning(f"No metadata found for {pdf_file.key}. Chunks will not have access fields!")
                        owner = None
                        entitlements = []
                        status = "active"

                    logger.info(f"Metadata for {pdf_file.key}: owner={owner}, entitlements={entitlements}, status={status}")

                    # Try vector storage first, fallback to text storage
                    try:
                        chunks = self.vector_model.store_document(
                            content=content,
                            metadata={
                                'source_file': pdf_file.key,
                                'file_size': pdf_file.size,
                                'last_modified': pdf_file.last_modified.isoformat() if pdf_file.last_modified else None,
                                'property_id': property_id,
                                'owner': owner,
                                'entitlements': entitlements,
                                'status': status
                            },
                            page_info=page_info
                        )
                        logger.info(f"Processed {pdf_file.key} using vector storage: {len(chunks)} chunks")
                    except Exception as e:
                        logger.warning(f"Vector storage failed for {pdf_file.key}, using fallback: {str(e)}")
                        chunks = self.vector_model.store_document_fallback(
                            content=content,
                            metadata={
                                'source_file': pdf_file.key,
                                'file_size': pdf_file.size,
                                'last_modified': pdf_file.last_modified.isoformat() if pdf_file.last_modified else None,
                                'property_id': property_id,
                                'owner': owner,
                                'entitlements': entitlements,
                                'status': status
                            },
                            page_info=page_info
                        )
                        logger.info(f"Processed {pdf_file.key} using fallback storage: {len(chunks)} chunks")
                    
                    processed_count += 1
                    total_chunks += len(chunks)
                    
                except Exception as e:
                    logger.error(f"Error processing {pdf_file.key}: {str(e)}")
                    continue
            
            processing_time = time.time() - start_time
            
            result = {
                'message': f'Successfully processed {processed_count} documents with {total_chunks} total chunks',
                'property_id': property_id,
                'processed_files': processed_count,
                'total_chunks': total_chunks,
                'processing_time_seconds': round(processing_time, 2),
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Document processing completed: {processed_count} files, {total_chunks} chunks in {processing_time:.2f}s")
            return {"status": "success", "data": result}
            
        except Exception as e:
            logger.error(f"Error in document processing: {str(e)}")
            return {"status": "error", "message": f"Failed to process documents: {str(e)}"}
    
    def ask_question(self, question_data: Dict[str, Any], request: Request = None) -> Dict[str, Any]:
        """Ask a question and get answer using RAG with access control"""
        try:
            question = question_data.get('question', '').strip()
            entity_id = question_data.get('entity_id')
            persona = question_data.get('persona', 'tenant')  # Default to tenant
            
            if not question:
                logger.warning("Empty question received")
                return {"status": "error", "message": "Question cannot be empty"}
            
            if not entity_id:
                logger.warning("entity_id is required for access control")
                return {"status": "error", "message": "entity_id is required for access control"}
            
            logger.info(f"Processing question for {persona}:{entity_id}")
            
            start_time = time.time()
            
            # Check if we have any documents in the database
            doc_count = self.vector_model.get_document_count()
            if doc_count == 0:
                logger.warning("No documents found in database")
                return {"status": "error", "message": "No documents found in the database. Please process documents first."}
            
            # Get accessible files for the user
            accessible_files = self.access_control.get_accessible_files(entity_id, persona)
            if not accessible_files:
                logger.warning(f"No accessible files found for {persona}:{entity_id}")
                return {"status": "error", "message": "You don't have access to any documents. Please contact your administrator."}
            
            logger.info(f"User has access to {len(accessible_files)} files")
            
            # Search for relevant documents with access control filtering
            try:
                search_results = self.vector_model.search_documents(
                    question, 
                    top_k=5,
                    persona=persona,
                    entity_id=entity_id
                )
                
                if not search_results:
                    logger.warning("No relevant documents found in accessible files")
                    return {"status": "error", "message": "No relevant documents found for your question in your accessible files. Try rephrasing your question."}
                
                logger.info(f"Found {len(search_results)} relevant documents from accessible files")
                
                # Convert search results to Document objects
                relevant_docs = []
                for doc in search_results:
                    relevant_docs.append(doc)
                
                # Generate answer using OpenAI
                processing_time = time.time() - start_time
                answer = self._generate_answer_with_openai(question, relevant_docs, processing_time)
                
                # Prepare detailed source information with page and paragraph numbers
                detailed_sources = []
                for doc in relevant_docs:
                    source_info = {
                        'source_file': doc.metadata.get('source_file', 'unknown'),
                        'page_number': doc.metadata.get('page_number', 1),
                        'paragraph_number': doc.metadata.get('paragraph_number', 1),
                        'total_paragraphs_in_page': doc.metadata.get('total_paragraphs_in_page', 1),
                        'chunk_index': doc.metadata.get('chunk_index', 0),
                        'total_chunks': doc.metadata.get('total_chunks', 1)
                    }
                    detailed_sources.append(source_info)
                
                # Deduplicate sources to show unique files only
                unique_sources = list(set([doc.metadata.get('source_file', 'unknown') for doc in relevant_docs]))
                
                result = {
                    'question': question,
                    'answer': answer.answer,
                    'sources': unique_sources,
                    'detailed_sources': detailed_sources,
                    'processing_time_seconds': round(processing_time, 2),
                    'timestamp': datetime.now().isoformat(),
                    'entity_id': entity_id,
                    'persona': persona,
                    'accessible_files_count': len(accessible_files)
                }
                
                logger.info(f"Question answered successfully in {processing_time:.2f}s")
                return {"status": "success", "data": result}
                
            except Exception as e:
                logger.error(f"Error searching documents: {str(e)}")
                return {"status": "error", "message": f"Failed to search documents: {str(e)}"}
            
        except Exception as e:
            logger.error(f"Error in ask_question: {str(e)}")
            return {"status": "error", "message": f"Failed to answer question: {str(e)}"}
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            logger.info("Getting system statistics")
            
            # Get database stats
            db_stats = self.vector_model.get_database_stats()
            
            # Get S3 stats
            s3_stats = self.s3_model.get_bucket_info()
            
            # Calculate uptime
            uptime_seconds = time.time() - self.start_time
            uptime_hours = uptime_seconds / 3600
            
            stats = {
                'database': db_stats,
                's3': s3_stats,
                'system': {
                    'uptime_hours': round(uptime_hours, 2),
                    'start_time': datetime.fromtimestamp(self.start_time).isoformat(),
                    'current_time': datetime.now().isoformat()
                }
            }
            
            logger.info("Statistics retrieved successfully")
            return {"status": "success", "data": stats}
            
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return {"status": "error", "message": f"Failed to get statistics: {str(e)}"}
    
    def get_s3_files(self, property_id: str, input_file: Optional[str] = None, request: Request = None) -> Dict[str, Any]:
        """Get list of S3 files for a specific property_id"""
        try:
            logger.info(f"Getting S3 files for property_id: {property_id}")
            
            files = self.s3_model.list_pdf_files(property_id)
            
            file_list = []
            for file in files:
                file_info = {
                    'key': file.key,
                    'size': file.size,
                    'last_modified': file.last_modified.isoformat() if file.last_modified else None,
                    'property_id': property_id
                }
                file_list.append(file_info)
            
            result = {
                'property_id': property_id,
                'files': file_list,
                'total_files': len(file_list),
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Retrieved {len(file_list)} S3 files for property_id: {property_id}")
            return {"status": "success", "data": result}
            
        except Exception as e:
            logger.error(f"Error getting S3 files: {str(e)}")
            return {"status": "error", "message": f"Failed to get S3 files: {str(e)}"}
    
    def test_connections(self) -> Dict[str, Any]:
        """Test all system connections"""
        try:
            logger.info("Testing system connections")
            
            results = {
                'mongodb': {},
                's3': {},
                'openai': {},
                'timestamp': datetime.now().isoformat()
            }
            
            # Test MongoDB connection
            try:
                mongodb_result = self.vector_model.test_connection()
                results['mongodb'] = {"status": "success", "details": mongodb_result}
            except Exception as e:
                results['mongodb'] = {"status": "error", "details": str(e)}
            
            # Test S3 connection
            try:
                s3_result = self.s3_model.test_connection()
                results['s3'] = {"status": "success", "details": s3_result}
            except Exception as e:
                results['s3'] = {"status": "error", "details": str(e)}
            
            # Test OpenAI connection
            try:
                # Simple test - try to get model info
                models = self.openai_client.models.list()
                results['openai'] = {"status": "success", "details": f"Connected to OpenAI API"}
            except Exception as e:
                results['openai'] = {"status": "error", "details": str(e)}
            
            logger.info("Connection tests completed")
            return {"status": "success", "data": results}
            
        except Exception as e:
            logger.error(f"Error testing connections: {str(e)}")
            return {"status": "error", "message": f"Failed to test connections: {str(e)}"}
    
    def _generate_answer_with_openai(self, question: str, relevant_docs: List[Document], processing_time: float) -> Answer:
        """Generate answer using OpenAI with context from relevant documents"""
        try:
            # Prepare context from relevant documents
            context = self._prepare_context(relevant_docs)
            
            # Create prompt for OpenAI
            prompt = f"""You are a helpful assistant that answers questions based on the provided context from PDF documents.

                Context from documents:
                {context}
                
                Question: {question}
                
                Please provide a clear and accurate answer based only on the information in the context above. If the context doesn't contain enough information to answer the question, say so.
                
                Answer:"""
            
            # Generate response using OpenAI
            response = self.openai_client.chat.completions.create(
                model=Config.OPENAI_MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on document content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            answer_text = response.choices[0].message.content.strip()
            
            # Create Answer object
            answer = Answer(
                question=question,
                answer=answer_text,
                sources=[doc.metadata.get('source_file', 'unknown') for doc in relevant_docs],
                confidence=0.8,  # Default confidence
                timestamp=datetime.now(),
                processing_time=processing_time
            )
            
            logger.info(f"Generated answer using OpenAI")
            return answer
            
        except Exception as e:
            logger.error(f"Error generating answer with OpenAI: {str(e)}")
            raise e
    
    def _prepare_context(self, relevant_docs: List[Document]) -> str:
        """Prepare context string from relevant documents"""
        context_parts = []
        for i, doc in enumerate(relevant_docs, 1):
            # Try to get content from page_content first, then text
            content = getattr(doc, 'page_content', None) or getattr(doc, 'text', '')
            page_num = doc.metadata.get('page_number', 'unknown')
            paragraph_num = doc.metadata.get('paragraph_number', 'unknown')
            context_parts.append(f"Document {i} (Source: {doc.metadata.get('source_file', 'unknown')}, Page: {page_num}, Paragraph: {paragraph_num}):\n{content}\n")
        return "\n".join(context_parts)
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            logger.info("Cleaning up RAG controller resources")
            
            # Close vector model connection
            if hasattr(self, 'vector_model'):
                self.vector_model.close_connection()
            
            # Close S3 model connection
            if hasattr(self, 's3_model'):
                self.s3_model.close_connection()
            
            # Close access control service connection
            if hasattr(self, 'access_control'):
                self.access_control.close()
            
            logger.info("Cleanup completed")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}") 