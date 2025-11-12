"""Unit tests for embedding functionality."""

import pytest
from unittest.mock import Mock, patch
from nexusai.client import NexusAIClient
from nexusai.resources.embeddings import EmbeddingsResource
from nexusai.models.embedding import (
    EmbeddingResponse,
    EmbeddingBatchResponse,
    EmbeddingModelListResponse,
    EmbeddingHealthResponse,
    EmbeddingObject,
    EmbeddingModel,
    TokenUsage,
    EmbeddingBatchInfo,
)
from nexusai.error import NexusAIError


class TestEmbeddingsResource:
    """Test cases for EmbeddingsResource."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock internal client."""
        client = Mock()
        return client

    @pytest.fixture
    def embeddings_resource(self, mock_client):
        """Create an EmbeddingsResource instance with mock client."""
        return EmbeddingsResource(mock_client)

    @pytest.fixture
    def sample_embedding_response(self):
        """Sample embedding API response."""
        return {
            "object": "list",
            "data": [
                {
                    "object": "embedding",
                    "embedding": [0.1, 0.2, 0.3, 0.4, 0.5] * 153 + [0.1, 0.2, 0.3],  # 768 dimensions
                    "index": 0
                }
            ],
            "model": "BAAI/bge-base-zh-v1.5",
            "usage": {
                "prompt_tokens": 1,
                "total_tokens": 1
            }
        }

    @pytest.fixture
    def sample_batch_response(self):
        """Sample batch embedding API response."""
        return {
            "object": "list",
            "data": [
                {
                    "object": "embedding",
                    "embedding": [0.1, 0.2, 0.3, 0.4, 0.5] * 153 + [0.1, 0.2, 0.3],
                    "index": 0
                },
                {
                    "object": "embedding",
                    "embedding": [0.2, 0.3, 0.4, 0.5, 0.6] * 153 + [0.2, 0.3, 0.4],
                    "index": 1
                },
                {
                    "object": "embedding",
                    "embedding": [0.3, 0.4, 0.5, 0.6, 0.7] * 153 + [0.3, 0.4, 0.5],
                    "index": 2
                }
            ],
            "model": "BAAI/bge-base-zh-v1.5",
            "usage": {
                "prompt_tokens": 3,
                "total_tokens": 3
            }
        }

    @pytest.fixture
    def sample_models_response(self):
        """Sample models list API response."""
        return {
            "object": "list",
            "data": [
                {
                    "id": "BAAI/bge-base-zh-v1.5",
                    "object": "model",
                    "created": 1699401600,
                    "owned_by": "nexus-ai",
                    "dimensions": 768,
                    "max_input": 512,
                    "description": "高质量中文embedding模型，支持中英文混合文本"
                },
                {
                    "id": "BAAI/bge-large-zh-v1.5",
                    "object": "model",
                    "created": 1699401600,
                    "owned_by": "nexus-ai",
                    "dimensions": 1024,
                    "max_input": 512,
                    "description": "大规模中文embedding模型，更高精度"
                }
            ]
        }

    @pytest.fixture
    def sample_health_response(self):
        """Sample health check API response."""
        return {
            "status": "healthy",
            "service": "embedding_api",
            "embedding_service": "connected",
            "model_dimension": 768,
            "timestamp": 1699401600.0
        }

    def test_create_single_text(self, embeddings_resource, mock_client, sample_embedding_response):
        """Test single text embedding creation."""
        mock_client.post.return_value = sample_embedding_response

        response = embeddings_resource.create(
            input="你好，这是一个测试文本",
            model="BAAI/bge-base-zh-v1.5"
        )

        # Verify API call
        mock_client.post.assert_called_once_with(
            "/api/v1/embeddings",
            json={
                "input": "你好，这是一个测试文本",
                "model": "BAAI/bge-base-zh-v1.5"
            }
        )

        # Verify response
        assert isinstance(response, EmbeddingResponse)
        assert len(response.data) == 1
        assert response.data[0].index == 0
        assert len(response.data[0].embedding) == 768
        assert response.model == "BAAI/bge-base-zh-v1.5"
        assert response.usage.prompt_tokens == 1
        assert response.usage.total_tokens == 1

    def test_create_batch_texts(self, embeddings_resource, mock_client, sample_batch_response):
        """Test batch text embedding creation."""
        mock_client.post.return_value = sample_batch_response

        texts = ["文本1", "文本2", "文本3"]
        response = embeddings_resource.create(
            input=texts,
            model="BAAI/bge-base-zh-v1.5"
        )

        # Verify API call
        mock_client.post.assert_called_once_with(
            "/api/v1/embeddings",
            json={
                "input": texts,
                "model": "BAAI/bge-base-zh-v1.5"
            }
        )

        # Verify response
        assert isinstance(response, EmbeddingBatchResponse)
        assert len(response.data) == 3
        assert response.data[0].index == 0
        assert response.data[1].index == 1
        assert response.data[2].index == 2
        assert response.model == "BAAI/bge-base-zh-v1.5"
        assert response.usage.prompt_tokens == 3
        assert response.usage.total_tokens == 3

    def test_create_batch_optimized(self, embeddings_resource, mock_client, sample_batch_response):
        """Test optimized batch processing."""
        mock_client.post.return_value = sample_batch_response

        texts = ["文本1", "文本2", "文本3"]
        response = embeddings_resource.create_batch(
            texts=texts,
            model="BAAI/bge-base-zh-v1.5",
            batch_size=32
        )

        # Verify API call
        mock_client.post.assert_called_once_with(
            "/api/v1/embeddings/batch",
            json={
                "texts": texts,
                "model": "BAAI/bge-base-zh-v1.5",
                "batch_size": 32
            }
        )

        # Verify response
        assert isinstance(response, EmbeddingBatchResponse)
        assert len(response.data) == 3
        assert response.batch_info.total_texts == 3
        assert response.batch_info.batch_size == 32

    def test_list_models(self, embeddings_resource, mock_client, sample_models_response):
        """Test model list retrieval."""
        mock_client.get.return_value = sample_models_response

        response = embeddings_resource.list_models()

        # Verify API call
        mock_client.get.assert_called_once_with("/api/v1/embeddings/models")

        # Verify response
        assert isinstance(response, EmbeddingModelListResponse)
        assert len(response.data) == 2
        assert response.data[0].id == "BAAI/bge-base-zh-v1.5"
        assert response.data[0].dimensions == 768
        assert response.data[1].id == "BAAI/bge-large-zh-v1.5"
        assert response.data[1].dimensions == 1024

    def test_health_check(self, embeddings_resource, mock_client, sample_health_response):
        """Test health check."""
        mock_client.get.return_value = sample_health_response

        response = embeddings_resource.health_check()

        # Verify API call
        mock_client.get.assert_called_once_with("/api/v1/embeddings/health")

        # Verify response
        assert isinstance(response, EmbeddingHealthResponse)
        assert response.status == "healthy"
        assert response.service == "embedding_api"
        assert response.model_dimension == 768

    def test_create_with_user_parameter(self, embeddings_resource, mock_client, sample_embedding_response):
        """Test embedding creation with user parameter."""
        mock_client.post.return_value = sample_embedding_response

        response = embeddings_resource.create(
            input="测试文本",
            model="BAAI/bge-base-zh-v1.5",
            user="test-user-123"
        )

        # Verify API call includes user parameter
        mock_client.post.assert_called_once_with(
            "/api/v1/embeddings",
            json={
                "input": "测试文本",
                "model": "BAAI/bge-base-zh-v1.5",
                "user": "test-user-123"
            }
        )

    def test_create_empty_input_error(self, embeddings_resource):
        """Test error handling for empty input."""
        with pytest.raises(NexusAIError, match="Input cannot be empty"):
            embeddings_resource.create(input="")

        with pytest.raises(NexusAIError, match="Input cannot be empty"):
            embeddings_resource.create(input=[])

    def test_create_invalid_encoding_format_error(self, embeddings_resource):
        """Test error handling for invalid encoding format."""
        with pytest.raises(NexusAIError, match="Only 'float' encoding format is currently supported"):
            embeddings_resource.create(
                input="测试文本",
                encoding_format="base64"
            )

    def test_create_batch_empty_texts_error(self, embeddings_resource):
        """Test error handling for empty texts list in batch processing."""
        with pytest.raises(NexusAIError, match="Texts list cannot be empty"):
            embeddings_resource.create_batch(texts=[])

    def test_create_batch_oversized_batch_error(self, embeddings_resource):
        """Test error handling for oversized batch."""
        with pytest.raises(NexusAIError, match="Batch size cannot exceed 100"):
            embeddings_resource.create_batch(
                texts=["text"] * 10,
                batch_size=101
            )

    def test_api_error_handling(self, embeddings_resource, mock_client):
        """Test API error handling."""
        mock_client.post.side_effect = Exception("API request failed")

        with pytest.raises(NexusAIError, match="Embedding request failed"):
            embeddings_resource.create(input="测试文本")


class TestEmbeddingClientIntegration:
    """Test embedding integration with main client."""

    def test_client_has_embeddings_property(self):
        """Test that NexusAIClient has embeddings property."""
        with patch('nexusai._internal._client.InternalClient'):
            client = NexusAIClient(api_key="test-key")

            # Embeddings should be lazy-loaded
            assert client._embeddings_resource is None

            # Accessing embeddings should create the resource
            embeddings = client.embeddings
            assert isinstance(embeddings, EmbeddingsResource)
            assert client._embeddings_resource is not None

    def test_client_embeddings_reuse(self):
        """Test that embeddings resource is reused."""
        with patch('nexusai._internal._client.InternalClient'):
            client = NexusAIClient(api_key="test-key")

            embeddings1 = client.embeddings
            embeddings2 = client.embeddings

            # Should be the same instance
            assert embeddings1 is embeddings2


if __name__ == "__main__":
    pytest.main([__file__])