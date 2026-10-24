from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

from app.common.logger import get_logger
from app.common.custom_exception import CustomException

logger = get_logger(__name__)


def load_llm(
    huggingface_repo_id: str = "meta-llama/Llama-3.1-8B-Instruct",
    hf_token: str = None
):
    try:
        logger.info("Loading LLM from HuggingFace")

        llm = HuggingFaceEndpoint(
            repo_id=huggingface_repo_id,
            huggingfacehub_api_token=hf_token,
            temperature=0.3,
            max_new_tokens=256,
            provider="novita",
        )

        chat_model = ChatHuggingFace(llm=llm)

        logger.info("LLM loaded successfully...")

        return chat_model

    except Exception as e:
        error_message = CustomException(
            "Failed to load a llm", e
        )
        logger.error(str(error_message))
        raise error_message