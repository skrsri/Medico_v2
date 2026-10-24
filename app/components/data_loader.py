import os

from app.components.pdf_loader import load_pdf_files, create_text_chunks
from app.components.vector_store import save_vector_store
from app.config.config import DB_FAISS_PATH

from app.common.logger import get_logger
from app.common.custom_exception import CustomException


logger = get_logger(__name__)


def process_and_store_pdfs():
    try:
        logger.info("Making the vectorstore....")

        # Step 1: Load PDF files
        documents = load_pdf_files()

        # Step 2: Split documents into chunks
        text_chunks = create_text_chunks(documents)

        # Step 3: Create and save FAISS vector store
        save_vector_store(text_chunks)

        logger.info("Vectorstore created successfully....")

    except Exception as e:
        print("ERROR:", e)
        raise


if __name__ == "__main__":
    process_and_store_pdfs()