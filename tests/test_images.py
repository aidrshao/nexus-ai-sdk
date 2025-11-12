"""Tests for image generation resource."""

import pytest
from unittest.mock import patch
from nexusai import NexusAIClient
from nexusai.models import Image, Task


def test_images_generate_simple(mock_client, mock_image_response):
    """Test simple image generation."""
    with patch.object(mock_client._internal_client, 'request', return_value=mock_image_response):
        with patch.object(mock_client.images._poller, 'poll', return_value=mock_image_response):
            image = mock_client.images.generate(prompt="A sunset")

            assert isinstance(image, Image)
            assert image.image_url is not None
            assert image.width == 1024
            assert image.height == 1024


def test_images_generate_with_params(mock_client, mock_image_response):
    """Test image generation with parameters."""
    with patch.object(mock_client._internal_client, 'request', return_value=mock_image_response) as mock_request:
        with patch.object(mock_client.images._poller, 'poll', return_value=mock_image_response):
            image = mock_client.images.generate(
                prompt="Digital art",
                provider="dmxapi",
                model="gemini-2.5-flash-image",
                size="1920x1080",
                quality="hd"
            )

            assert isinstance(image, Image)
            # Verify request parameters
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            request_body = call_args[1]['json_data']
            assert request_body['provider'] == "dmxapi"
            assert request_body['model'] == "gemini-2.5-flash-image"


def test_images_generate_task_polling(mock_client):
    """Test that image generation uses task polling."""
    task_response = {
        "task_id": "img_task_123",
        "status": "pending",
    }
    completed_response = {
        "task_id": "img_task_123",
        "status": "completed",
        "output": {
            "image_url": "https://example.com/image.png",
            "width": 512,
            "height": 512
        }
    }

    with patch.object(mock_client._internal_client, 'request', return_value=task_response):
        with patch.object(mock_client.images._poller, 'poll', return_value=completed_response):
            image = mock_client.images.generate(prompt="Test")

            assert isinstance(image, Image)
            # Verify poller was called
            mock_client.images._poller.poll.assert_called_once()


def test_images_generate_with_file_id(mock_client, mock_image_response):
    """Test image-to-image generation with file_id."""
    with patch.object(mock_client._internal_client, 'request', return_value=mock_image_response) as mock_request:
        with patch.object(mock_client.images._poller, 'poll', return_value=mock_image_response):
            image = mock_client.images.generate(
                prompt="Add a hat",
                file_id="file_abc123",
                size="1024x1024",
                guidance_scale=5.5,
                watermark=False
            )

            assert isinstance(image, Image)

            # Verify request parameters
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            request_body = call_args[1]['json_data']

            # file_id should be in input, not config
            assert request_body['input']['prompt'] == "Add a hat"
            assert request_body['input']['file_id'] == "file_abc123"

            # guidance_scale and watermark should be in config
            assert request_body['config']['guidance_scale'] == 5.5
            assert request_body['config']['watermark'] is False


def test_images_generate_with_image_url(mock_client, mock_image_response):
    """Test image-to-image generation with image_url."""
    with patch.object(mock_client._internal_client, 'request', return_value=mock_image_response) as mock_request:
        with patch.object(mock_client.images._poller, 'poll', return_value=mock_image_response):
            image = mock_client.images.generate(
                prompt="Convert to oil painting",
                image_url="https://example.com/photo.jpg",
                size="1024x1024",
                guidance_scale=7.0
            )

            assert isinstance(image, Image)

            # Verify request parameters
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            request_body = call_args[1]['json_data']

            # image_url should be in input, not config
            assert request_body['input']['prompt'] == "Convert to oil painting"
            assert request_body['input']['image_url'] == "https://example.com/photo.jpg"

            # guidance_scale should be in config
            assert request_body['config']['guidance_scale'] == 7.0


def test_images_generate_img2img_params_not_in_config(mock_client, mock_image_response):
    """Test that file_id and image_url are NOT passed in config."""
    with patch.object(mock_client._internal_client, 'request', return_value=mock_image_response) as mock_request:
        with patch.object(mock_client.images._poller, 'poll', return_value=mock_image_response):
            image = mock_client.images.generate(
                prompt="Test",
                file_id="file_123",
                image_url="https://example.com/img.jpg",  # Both provided (image_url takes precedence in backend)
                size="1024x1024"
            )

            assert isinstance(image, Image)

            call_args = mock_request.call_args
            request_body = call_args[1]['json_data']

            # Both should be in input
            assert 'file_id' in request_body['input']
            assert 'image_url' in request_body['input']

            # Neither should be in config
            assert 'file_id' not in request_body['config']
            assert 'image_url' not in request_body['config']
