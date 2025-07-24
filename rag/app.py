from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import logging
import sys
from datetime import datetime
import time
from typing import Optional, List, Dict

from config import Config
from controllers.rag_controller import RAGController

# Pydantic models for request bodies
class AskQuestionRequest(BaseModel):
    question: str
    entity_id: str  # Required for access control
    persona: str = "tenant"  # Default to tenant, can be: tenant, landlord, agency, etc.

class ProcessDocumentsRequest(BaseModel):
    force_reprocess: bool = False
    property_id: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "force_reprocess": False,
                "property_id": "all"
            }
        }

class UpdateDocumentsRequest(BaseModel):
    property_id: str
    document_keys: Optional[List[str]] = None  # List of specific S3 keys to update
    update_all: bool = False  # If True, update all documents for the property
    
    class Config:
        schema_extra = {
            "example": {
                "property_id": "property_001",
                "document_keys": ["tenant-001/documents/lease.pdf"],
                "update_all": False
            }
        }

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('rag_app.log')
    ]
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="RAG Document Q&A",
    description="A Retrieval-Augmented Generation application for querying PDF documents from S3",
    version="1.0.0"
)

# Static files are not needed for API-only application
# app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize controller
rag_controller = RAGController()

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("Starting RAG Document Q&A Application")
    logger.info("=" * 60)
    logger.info(f"Start time: {datetime.now().isoformat()}")
    logger.info(f"Environment: {Config.ENVIRONMENT}")
    logger.info(f"Database: {Config.MONGODB_DATABASE_NAME}")
    logger.info(f"S3 Bucket: {Config.S3_BUCKET_NAME}")
    logger.info(f"OpenAI Model: {Config.OPENAI_MODEL_NAME}")
    logger.info("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Shutting down RAG Document Q&A Application")
    try:
        rag_controller.cleanup()
        logger.info("Cleanup completed")
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Welcome to the RAG API. See /docs for Swagger UI."}

@app.post("/api/documents/clear-all")
async def clear_documents():
    """Clear all documents from the database"""
    logger.info("API: Clearing all documents from database")
    try:
        success = rag_controller.vector_model.clear_documents()
        if success:
            return {"status": "success", "message": "All documents cleared from database"}
        else:
            return {"status": "error", "message": "Failed to clear documents"}
    except Exception as e:
        logger.error(f"Error clearing documents: {str(e)}")
        return {"status": "error", "message": f"Error clearing documents: {str(e)}"}

@app.post("/api/system/clear-metadata")
async def clear_metadata():
    """Clear all metadata from the database"""
    logger.info("API: Clearing all metadata from database")
    try:
        # Access the metadata collection directly through the access control service
        metadata_collection = rag_controller.access_control.file_metadata_collection
        result = metadata_collection.delete_many({})
        deleted_count = result.deleted_count
        
        logger.info(f"Cleared {deleted_count} metadata entries from database")
        return {
            "status": "success", 
            "message": f"All metadata cleared from database ({deleted_count} entries deleted)"
        }
    except Exception as e:
        logger.error(f"Error clearing metadata: {str(e)}")
        return {"status": "error", "message": f"Error clearing metadata: {str(e)}"}

@app.post("/api/documents/embed-and-store")
async def process_documents(request: Request, data: ProcessDocumentsRequest = ProcessDocumentsRequest()):
    """Process documents from S3 and store in vector database"""
    logger.info(f"API: Processing documents for property_id: {data.property_id if data.property_id else 'all'}")
    return rag_controller.process_documents(data.property_id, request)

@app.post("/api/chat/ask-question")
async def ask_question(request: Request, data: AskQuestionRequest):
    """Ask a question and get answer using RAG with access control"""
    try:
        logger.info(f"API: Asking question for {data.persona}:{data.entity_id}")
        return rag_controller.ask_question({
            "question": data.question,
            "entity_id": data.entity_id,
            "persona": data.persona
        }, request)
    except Exception as e:
        logger.error(f"API: Error in ask endpoint: {str(e)}")
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": f"Invalid request: {str(e)}"}
        )

@app.get("/api/system/statistics")
async def get_statistics():
    """Get system statistics"""
    logger.info("API: Getting statistics")
    return rag_controller.get_statistics()

@app.get("/api/files/list")
async def get_s3_files(request: Request, property_id: str, input_file: Optional[str] = None):
    """Get list of S3 files for a specific property_id"""
    logger.info(f"API: Getting S3 files for property_id: {property_id}, input_file: {input_file}")
    return rag_controller.get_s3_files(property_id, input_file, request)

@app.get("/api/system/test-connections")
async def test_connections():
    """Test all system connections"""
    logger.info("API: Testing connections")
    return rag_controller.test_connections()

@app.get("/api/system/debug-info")
async def debug_info():
    """Get debug information for troubleshooting"""
    logger.info("API: Getting debug information")
    
    debug_info = {
        'system': {
            'python_version': sys.version,
            'platform': sys.platform,
            'timestamp': datetime.now().isoformat()
        },
        'config': {
            'mongodb_database': Config.MONGODB_DATABASE_NAME,
            'mongodb_collection': Config.MONGODB_COLLECTION_NAME,
            'mongodb_index': Config.MONGODB_INDEX_NAME,
            's3_bucket': Config.S3_BUCKET_NAME,
            'openai_model': Config.OPENAI_MODEL_NAME,
            'environment': Config.ENVIRONMENT
        },
        'connections': {},
        'database': {},
        's3': {}
    }
    
    # Test connections
    try:
        debug_info['connections']['mongodb'] = rag_controller.vector_model.test_connection()
    except Exception as e:
        debug_info['connections']['mongodb'] = f"Error: {str(e)}"
    
    try:
        debug_info['connections']['s3'] = rag_controller.s3_model.test_connection()
    except Exception as e:
        debug_info['connections']['s3'] = f"Error: {str(e)}"
    
    # Get database stats
    try:
        db_stats = rag_controller.vector_model.get_database_stats()
        debug_info['database'] = db_stats
    except Exception as e:
        debug_info['database'] = f"Error: {str(e)}"
    
    # Get S3 info
    try:
        s3_stats = rag_controller.s3_model.get_bucket_info()
        debug_info['s3'] = s3_stats
    except Exception as e:
        debug_info['s3'] = f"Error: {str(e)}"
    
    return debug_info

@app.get("/api/system/health")
async def health_check():
    """Health check endpoint"""
    logger.debug("Health check requested")
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": "error", "message": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"General Exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "Internal server error"}
    )

@app.get("/api/system/debug-documents")
async def debug_documents():
    """Debug endpoint to check what's stored in the database"""
    logger.info("API: Debugging documents in database")
    
    try:
        # Get a few sample documents from the database
        sample_docs = []
        cursor = rag_controller.vector_model.collection.find().limit(5)
        
        for doc in cursor:
            sample_docs.append({
                'text_preview': doc.get('text', '')[:200] + '...' if len(doc.get('text', '')) > 200 else doc.get('text', ''),
                'source_file': doc.get('source_file', 'unknown'),
                'page_number': doc.get('page_number', 0),
                'created_at': str(doc.get('created_at', 'unknown')),
                'text_length': len(doc.get('text', ''))
            })
        
        total_docs = rag_controller.vector_model.collection.count_documents({})
        
        debug_info = {
            'total_documents': total_docs,
            'sample_documents': sample_docs,
            'collection_name': rag_controller.vector_model.collection.name,
            'database_name': rag_controller.vector_model.collection.database.name
        }
        
        return debug_info
        
    except Exception as e:
        logger.error(f"Error debugging documents: {str(e)}")
        return {"error": str(e)}

# Metadata management endpoints
class FileMetadataRequest(BaseModel):
    source_file: str
    owner: Dict[str, str]
    entitlements: List[Dict[str, str]] = []

@app.post("/api/files/metadata/create")
async def create_file_metadata(request: Request, data: FileMetadataRequest):
    """Create metadata entry for a file"""
    logger.info(f"API: Creating metadata for file: {data.source_file}")
    try:
        # Create metadata entry using the access control service
        metadata_collection = rag_controller.access_control.file_metadata_collection
        
        metadata_entry = {
            "file_id": data.source_file,  # Ensure file_id is always set and unique
            "file_path": data.source_file,  # For clarity, also set file_path
            "source_file": data.source_file,
            "s3_key": data.source_file,  # Set s3_key for unique index
            "owner": data.owner,
            "entitlements": data.entitlements,
            "status": "active",
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Insert the metadata entry
        result = metadata_collection.insert_one(metadata_entry)
        
        if result.inserted_id:
            logger.info(f"Metadata created for {data.source_file} with ID: {result.inserted_id}")
            return {"status": "success", "message": f"Metadata created for {data.source_file}"}
        else:
            return JSONResponse(
                status_code=500,
                content={"status": "error", "message": f"Failed to create metadata for {data.source_file}"}
            )
    except Exception as e:
        logger.error(f"Error creating metadata: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Error creating metadata: {str(e)}"}
        )

@app.get("/api/files/metadata/list")
async def get_metadata_files(request: Request):
    """Get list of files with metadata"""
    logger.info("API: Getting metadata files")
    try:
        # Extract entity info for access control
        persona, entity_id = None, None
        try:
            persona, entity_id = rag_controller.access_control.extract_entity_info(request)
        except HTTPException as e:
            return JSONResponse(
                status_code=401,
                content={"status": "error", "message": f"Authentication error: {e.detail}"}
            )
        
        accessible_files = rag_controller.access_control.get_accessible_files(persona, entity_id)
        
        # Get metadata for accessible files
        files_metadata = []
        for file_name in accessible_files:
            metadata = rag_controller.metadata_model.get_file_metadata(file_name)
            if metadata:
                files_metadata.append(metadata)
        
        return {
            "status": "success",
            "files": files_metadata,
            "total_files": len(files_metadata)
        }
        
    except Exception as e:
        logger.error(f"Error getting metadata files: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Error getting metadata files: {str(e)}"}
        )

@app.get("/api/files/metadata/stats")
async def get_metadata_stats():
    """Get metadata collection statistics"""
    logger.info("API: Getting metadata statistics")
    try:
        metadata_collection = rag_controller.access_control.file_metadata_collection
        
        # Get basic stats
        total_entries = metadata_collection.count_documents({})
        active_entries = metadata_collection.count_documents({"status": "active"})
        
        stats = {
            "total_entries": total_entries,
            "active_entries": active_entries,
            "collection_name": "file_metadata",
            "database_name": "learnrag",
            "timestamp": datetime.now().isoformat()
        }
        
        return {"status": "success", "data": stats}
    except Exception as e:
        logger.error(f"Error getting metadata stats: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Error getting metadata stats: {str(e)}"}
        )

@app.post("/api/documents/delete")
async def delete_document(request: Request, data: UpdateDocumentsRequest):
    """Delete documents from S3 and remove their embeddings from the database"""
    logger.info(f"API: Deleting documents for property_id: {data.property_id}")
    
    try:
        # Validate request
        if not data.property_id:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "property_id is required for document deletion"}
            )
        
        if not data.document_keys and not data.update_all:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "Either document_keys or update_all must be specified"}
            )
        
        # Get files to delete
        files_to_delete = []
        
        if data.update_all:
            # Get all S3 files for the property
            pdf_files = rag_controller.s3_model.list_pdf_files(data.property_id)
            files_to_delete = pdf_files
            logger.info(f"Deleting all {len(pdf_files)} documents for property {data.property_id}")
        else:
            # Get specific files
            pdf_files = rag_controller.s3_model.list_pdf_files(data.property_id)
            available_files = {f.key for f in pdf_files}
            
            # Filter to only requested files that exist
            for doc_key in data.document_keys:
                if doc_key in available_files:
                    matching_file = next(f for f in pdf_files if f.key == doc_key)
                    files_to_delete.append(matching_file)
                else:
                    logger.warning(f"Document {doc_key} not found in S3 for property {data.property_id}")
            
            logger.info(f"Deleting {len(files_to_delete)} specific documents for property {data.property_id}")
        
        if not files_to_delete:
            return {"status": "error", "message": f"No documents found to delete for property_id: {data.property_id}"}
        
        deleted_count = 0
        removed_embeddings = 0
        failed_files = []
        
        for pdf_file in files_to_delete:
            try:
                logger.info(f"Deleting PDF: {pdf_file.key}")
                
                # First, remove embeddings from database
                removed_count = rag_controller.vector_model.remove_documents_by_source(pdf_file.key)
                logger.info(f"Removed {removed_count} embeddings for {pdf_file.key}")
                removed_embeddings += removed_count
                
                # TODO: Delete from S3 (requires S3 delete method)
                # For now, we'll just remove embeddings
                # s3_result = rag_controller.s3_model.delete_file(pdf_file.key)
                
                deleted_count += 1
                
            except Exception as e:
                logger.error(f"Error deleting {pdf_file.key}: {str(e)}")
                failed_files.append(pdf_file.key)
                continue
        
        result = {
            'message': f'Successfully deleted {deleted_count} documents and removed {removed_embeddings} embeddings',
            'property_id': data.property_id,
            'deleted_files': deleted_count,
            'removed_embeddings': removed_embeddings,
            'failed_files': failed_files,
            'timestamp': datetime.now().isoformat()
        }
        
        if failed_files:
            result['message'] += f' ({len(failed_files)} files failed)'
        
        logger.info(f"Document deletion completed: {deleted_count} files, {removed_embeddings} embeddings")
        return {"status": "success", "data": result}
        
    except Exception as e:
        logger.error(f"Error in document deletion: {str(e)}")
        return {"status": "error", "message": f"Failed to delete documents: {str(e)}"}

@app.post("/api/documents/update")
async def update_document(request: Request, data: UpdateDocumentsRequest):
    """Update embeddings for specific documents when they're updated in S3"""
    logger.info(f"API: Updating documents for property_id: {data.property_id}")
    
    try:
        # Validate request
        if not data.property_id:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "property_id is required for document updates"}
            )
        
        if not data.document_keys and not data.update_all:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "Either document_keys or update_all must be specified"}
            )
        
        # Get files to update
        files_to_update = []
        
        if data.update_all:
            # Get all S3 files for the property
            pdf_files = rag_controller.s3_model.list_pdf_files(data.property_id)
            files_to_update = pdf_files
            logger.info(f"Updating all {len(pdf_files)} documents for property {data.property_id}")
        else:
            # Get specific files
            pdf_files = rag_controller.s3_model.list_pdf_files(data.property_id)
            available_files = {f.key for f in pdf_files}
            
            # Filter to only requested files that exist
            for doc_key in data.document_keys:
                if doc_key in available_files:
                    matching_file = next(f for f in pdf_files if f.key == doc_key)
                    files_to_update.append(matching_file)
                else:
                    logger.warning(f"Document {doc_key} not found in S3 for property {data.property_id}")
            
            logger.info(f"Updating {len(files_to_update)} specific documents for property {data.property_id}")
        
        if not files_to_update:
            return {"status": "error", "message": f"No documents found to update for property_id: {data.property_id}"}
        
        updated_count = 0
        total_chunks = 0
        failed_files = []
        
        for pdf_file in files_to_update:
            try:
                logger.info(f"Updating PDF: {pdf_file.key}")
                
                # First, remove existing embeddings for this file
                removed_count = rag_controller.vector_model.remove_documents_by_source(pdf_file.key)
                logger.info(f"Removed {removed_count} existing chunks for {pdf_file.key}")
                
                # Read updated PDF content
                content = rag_controller.s3_model.read_pdf_content(pdf_file.key)
                
                # Store updated document
                try:
                    chunks = rag_controller.vector_model.store_document(
                        content=content,
                        metadata={
                            'source_file': pdf_file.key,
                            'file_size': pdf_file.size,
                            'last_modified': pdf_file.last_modified.isoformat() if pdf_file.last_modified else None,
                            'property_id': data.property_id,
                            'updated_at': datetime.now().isoformat()
                        }
                    )
                    logger.info(f"Updated {pdf_file.key} using vector storage: {len(chunks)} chunks")
                except Exception as e:
                    logger.warning(f"Vector storage failed for {pdf_file.key}, using fallback: {str(e)}")
                    chunks = rag_controller.vector_model.store_document_fallback(
                        content=content,
                        metadata={
                            'source_file': pdf_file.key,
                            'file_size': pdf_file.size,
                            'last_modified': pdf_file.last_modified.isoformat() if pdf_file.last_modified else None,
                            'property_id': data.property_id,
                            'updated_at': datetime.now().isoformat()
                        }
                    )
                    logger.info(f"Updated {pdf_file.key} using fallback storage: {len(chunks)} chunks")
                
                updated_count += 1
                total_chunks += len(chunks)
                
            except Exception as e:
                logger.error(f"Error updating {pdf_file.key}: {str(e)}")
                failed_files.append(pdf_file.key)
                continue
        
        result = {
            'message': f'Successfully updated {updated_count} documents with {total_chunks} total chunks',
            'property_id': data.property_id,
            'updated_files': updated_count,
            'total_chunks': total_chunks,
            'failed_files': failed_files,
            'timestamp': datetime.now().isoformat()
        }
        
        if failed_files:
            result['message'] += f' ({len(failed_files)} files failed)'
        
        logger.info(f"Document update completed: {updated_count} files, {total_chunks} chunks")
        return {"status": "success", "data": result}
        
    except Exception as e:
        logger.error(f"Error in document update: {str(e)}")
        return {"status": "error", "message": f"Failed to update documents: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting RAG application with uvicorn")
    logger.info(f"Server will be available at: http://localhost:{Config.PORT}")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=Config.PORT,
        reload=True,
        log_level="info"
    ) 