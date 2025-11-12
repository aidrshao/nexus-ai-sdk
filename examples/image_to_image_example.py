"""
Image-to-Image (图生图) example for Nexus AI SDK.

This example demonstrates how to use the img2img feature to edit and transform
existing images using AI.
"""

from nexusai import NexusAIClient


def main():
    """Run image-to-image examples."""
    print("Initializing Nexus AI client...")
    client = NexusAIClient()

    # ========================================================================
    # Example 1: Image-to-Image using file_id (Recommended)
    # ========================================================================
    print("\n=== Example 1: Image-to-Image with file_id ===")
    try:
        # Step 1: Upload the base image
        print("📤 Uploading base image...")
        file_meta = client.files.upload("path/to/your/photo.jpg")
        print(f"✅ File uploaded: {file_meta.file_id}")

        # Step 2: Generate modified image
        print("🎨 Generating modified image...")
        image = client.images.generate(
            prompt="Add a stylish hat to the person, keep everything else the same",
            file_id=file_meta.file_id,
            model="doubao-seedream-4-0-250828",  # Recommended for img2img
            size="1024x1024",
            guidance_scale=5.5,  # 1.0-20.0, higher = more prompt adherence
            watermark=False,
            seed=42,  # Fixed seed for reproducible results
        )
        print(f"✅ Image generated: {image.image_url}")
        print(f"   Dimensions: {image.width}x{image.height}")

    except Exception as e:
        print(f"❌ Error in Example 1: {e}")

    # ========================================================================
    # Example 2: Image-to-Image using image_url
    # ========================================================================
    print("\n=== Example 2: Image-to-Image with image_url ===")
    try:
        print("🎨 Generating modified image from URL...")
        image = client.images.generate(
            prompt="Convert this photo to oil painting style, vibrant colors",
            image_url="https://example.com/your-photo.jpg",
            model="doubao-seedream-4-0-250828",
            size="1024x1024",
            guidance_scale=7.0,  # Higher value = more stylistic change
        )
        print(f"✅ Image generated: {image.image_url}")

    except Exception as e:
        print(f"❌ Error in Example 2: {e}")

    # ========================================================================
    # Example 3: Different guidance_scale values comparison
    # ========================================================================
    print("\n=== Example 3: Guidance Scale Comparison ===")
    try:
        # Upload once, reuse for multiple generations
        file_meta = client.files.upload("path/to/photo.jpg")

        guidance_scales = [3.0, 5.5, 10.0, 15.0]
        for scale in guidance_scales:
            print(f"\n🎨 Generating with guidance_scale={scale}...")
            image = client.images.generate(
                prompt="Make the background blur, portrait mode effect",
                file_id=file_meta.file_id,
                size="1024x1024",
                guidance_scale=scale,
                seed=123,  # Same seed for fair comparison
            )
            print(f"   ✅ Result (scale {scale}): {image.image_url}")

    except Exception as e:
        print(f"❌ Error in Example 3: {e}")

    # ========================================================================
    # Example 4: Style transfer use case
    # ========================================================================
    print("\n=== Example 4: Style Transfer ===")
    try:
        file_meta = client.files.upload("landscape.jpg")

        styles = [
            "watercolor painting style",
            "anime style illustration",
            "cyberpunk neon aesthetic",
            "black and white film noir",
        ]

        for style in styles:
            print(f"\n🎨 Applying style: {style}...")
            image = client.images.generate(
                prompt=f"Transform this image to {style}, maintain composition",
                file_id=file_meta.file_id,
                size="1024x1024",
                guidance_scale=8.0,  # Higher for strong style transfer
            )
            print(f"   ✅ {style}: {image.image_url}")

    except Exception as e:
        print(f"❌ Error in Example 4: {e}")

    # ========================================================================
    # Example 5: Text-to-Image (for comparison)
    # ========================================================================
    print("\n=== Example 5: Text-to-Image (No Base Image) ===")
    try:
        # When no file_id or image_url is provided, it's text-to-image
        print("🎨 Generating image from text only...")
        image = client.images.generate(
            prompt="A professional headshot photo, white background, business attire",
            model="doubao-seedream-4-0-250828",
            size="1024x1024",
        )
        print(f"✅ Text-to-image result: {image.image_url}")

    except Exception as e:
        print(f"❌ Error in Example 5: {e}")

    # Close client
    client.close()
    print("\n=== Examples completed ===")


if __name__ == "__main__":
    main()
