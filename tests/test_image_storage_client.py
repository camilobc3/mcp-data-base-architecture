import unittest
from io import BytesIO
from unittest.mock import patch

import httpx
from PIL import Image as PILImage

from data.image_storage_client import ImageStorageClient


def image_bytes(width=2, height=2):
    buffer = BytesIO()
    PILImage.new("RGB", (width, height), color=(20, 40, 60)).save(buffer, format="PNG")
    return buffer.getvalue()


class ImageStorageClientTest(unittest.TestCase):
    def test_downloads_and_validates_image_bytes_in_memory(self):
        body = image_bytes()
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(
                200,
                headers={"content-type": "image/png"},
                content=body,
            )

        with patch("data.image_storage_client.validate_public_image_url") as validate_url:
            client = ImageStorageClient(transport=httpx.MockTransport(handler))
            result = client.download("https://images.example/photo.png")

        self.assertEqual(result.data, body)
        self.assertEqual(result.format, "png")
        self.assertEqual(len(requests), 1)
        validate_url.assert_called_once_with("https://images.example/photo.png")

    def test_converts_public_google_drive_preview_links_and_validates_redirects(self):
        body = image_bytes()
        requests = []

        def handler(request):
            requests.append(request)
            if request.url.host == "drive.google.com":
                return httpx.Response(
                    302,
                    headers={"location": "https://cdn.example/photo.png"},
                )
            return httpx.Response(
                200,
                headers={"content-type": "image/png"},
                content=body,
            )

        with patch("data.image_storage_client.validate_public_image_url") as validate_url:
            client = ImageStorageClient(transport=httpx.MockTransport(handler))
            result = client.download(
                "https://drive.google.com/file/d/shared-file-id/view"
            )

        self.assertEqual(result.data, body)
        self.assertEqual(requests[0].url.path, "/uc")
        self.assertEqual(requests[0].url.params["id"], "shared-file-id")
        self.assertEqual(requests[1].url.host, "cdn.example")
        self.assertEqual(
            [call.args[0] for call in validate_url.call_args_list],
            [
                "https://drive.google.com/uc?export=download&id=shared-file-id",
                "https://cdn.example/photo.png",
            ],
        )

    def test_rejects_non_image_responses_and_oversized_downloads(self):
        html_client = ImageStorageClient(
            transport=httpx.MockTransport(
                lambda request: httpx.Response(
                    200,
                    headers={"content-type": "text/html"},
                    content=b"<html>not an image</html>",
                )
            )
        )
        with patch("data.image_storage_client.validate_public_image_url"):
            with self.assertRaisesRegex(ValueError, "contenido de imagen"):
                html_client.download("https://images.example/preview")

        image_client = ImageStorageClient(
            transport=httpx.MockTransport(
                lambda request: httpx.Response(
                    200,
                    headers={"content-type": "image/png"},
                    content=image_bytes(),
                )
            )
        )
        with (
            patch("data.image_storage_client.validate_public_image_url"),
            patch.object(ImageStorageClient, "_MAX_IMAGE_BYTES", 8),
        ):
            with self.assertRaisesRegex(ValueError, "10 MiB"):
                image_client.download("https://images.example/large.png")

    def test_rejects_mime_type_that_does_not_match_the_image_content(self):
        client = ImageStorageClient(
            transport=httpx.MockTransport(
                lambda request: httpx.Response(
                    200,
                    headers={"content-type": "image/jpeg"},
                    content=image_bytes(),
                )
            )
        )
        with patch("data.image_storage_client.validate_public_image_url"):
            with self.assertRaisesRegex(ValueError, "no coincide"):
                client.download("https://images.example/mislabeled.jpg")

    def test_does_not_follow_redirects_to_non_public_addresses(self):
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(
                302,
                headers={"location": "https://localhost/private.png"},
            )

        def validate(url):
            if "localhost" in url:
                raise ValueError("La URL de imagen debe resolver a una dirección pública")

        with patch("data.image_storage_client.validate_public_image_url", side_effect=validate):
            client = ImageStorageClient(transport=httpx.MockTransport(handler))
            with self.assertRaisesRegex(ValueError, "dirección pública"):
                client.download("https://images.example/redirect")

        self.assertEqual(len(requests), 1)


if __name__ == "__main__":
    unittest.main()
