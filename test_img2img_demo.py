"""
Test script to demonstrate image-to-image functionality.

This script will:
1. Generate a beautiful woman portrait (text-to-image)
2. Add a green hat to the woman (image-to-image)
3. Print both image URLs
"""

from nexusai import NexusAIClient
import sys


def main():
    """Run image-to-image test."""
    print("=" * 80)
    print("Image-to-Image Test - Adding Green Hat to Beautiful Woman Portrait")
    print("=" * 80)

    try:
        # Initialize client
        print("\n[Step 1] Initializing Nexus AI client...")
        client = NexusAIClient()
        print("✅ Client initialized successfully")

        # Step 1: Generate original image (text-to-image)
        print("\n[Step 2] Generating original portrait (text-to-image)...")
        print("Prompt: 'A beautiful young woman portrait, professional photography, white background, friendly smile'")

        original_image = client.images.generate(
            prompt="A beautiful young woman portrait, professional photography, white background, friendly smile, realistic, high quality",
            model="doubao-seedream-4-0-250828",
            size="1024x1024",
            seed=42  # Fixed seed for reproducibility
        )

        print(f"✅ Original image generated successfully!")
        print(f"   Image URL: {original_image.image_url}")
        print(f"   Dimensions: {original_image.width}x{original_image.height}")

        # Step 2: Upload the original image to get file_id
        # Note: We need to use the image_url directly for img2img
        original_url = original_image.image_url

        # Step 3: Generate modified image (image-to-image)
        print("\n[Step 3] Adding green hat to the portrait (image-to-image)...")
        print("Prompt: 'Add a stylish green hat on her head, keep everything else the same'")
        print(f"Base image: {original_url}")

        modified_image = client.images.generate(
            prompt="Add a stylish green hat on her head, keep the face and everything else exactly the same, only add the green hat",
            image_url=original_url,  # Use original image as base
            model="doubao-seedream-4-0-250828",
            size="1024x1024",
            guidance_scale=5.5,  # Balanced modification
            watermark=False,
            seed=42
        )

        print(f"✅ Modified image generated successfully!")
        print(f"   Image URL: {modified_image.image_url}")
        print(f"   Dimensions: {modified_image.width}x{modified_image.height}")

        # Print summary
        print("\n" + "=" * 80)
        print("TEST RESULTS")
        print("=" * 80)
        print(f"\n🖼️  ORIGINAL IMAGE (Beautiful Woman):")
        print(f"   {original_image.image_url}")
        print(f"\n🎩 MODIFIED IMAGE (With Green Hat):")
        print(f"   {modified_image.image_url}")
        print("\n" + "=" * 80)
        print("✅ Test completed successfully!")
        print("=" * 80)

        # Close client
        client.close()

        return 0

    except Exception as e:
        print(f"\n❌ Error occurred: {type(e).__name__}")
        print(f"   Message: {str(e)}")
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
