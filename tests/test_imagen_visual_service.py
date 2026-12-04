import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from business.imagen_visual_service import ImagenVisualService
from data.image_storage_client import DownloadedImage


def search_result(image_id, url):
    return SimpleNamespace(
        imagen_id=image_id,
        codigo_imagen=f"IMG-{image_id}",
        titulo=f"Imagen {image_id}",
        descripcion=f"Descripción de la imagen {image_id}",
        url_storage=url,
        mime_type="image/png",
        etiquetas=[],
        metadata=SimpleNamespace(
            modalidad="bus",
            tipo_dano="corrosion",
            vehiculo_id=None,
            mantenimiento_id=None,
            estacion_id=None,
        ),
        score_similitud=0.8,
    )


class ImagenVisualServiceTest(unittest.TestCase):
    def setUp(self):
        self.storage_client = MagicMock()
        self.service = ImagenVisualService(image_storage_client=self.storage_client)

    def test_downloads_each_selected_result_without_persisting_bytes(self):
        first = search_result(1, "https://images.example/1.png")
        second = search_result(2, "https://images.example/2.png")
        self.storage_client.download.side_effect = [
            DownloadedImage(data=b"png-one", format="png"),
            DownloadedImage(data=b"png-two", format="png"),
        ]

        results = self.service.adjuntar_imagenes([first, second])

        self.assertEqual(
            [call.args[0] for call in self.storage_client.download.call_args_list],
            [first.url_storage, second.url_storage],
        )
        self.assertEqual(results, [
            (first, DownloadedImage(data=b"png-one", format="png")),
            (second, DownloadedImage(data=b"png-two", format="png")),
        ])

    def test_rejects_more_than_three_results_before_download(self):
        results = [
            search_result(index, f"https://images.example/{index}.png")
            for index in range(1, 5)
        ]
        with self.assertRaisesRegex(ValueError, "máximo de 3"):
            self.service.adjuntar_imagenes(results)
        self.storage_client.download.assert_not_called()

    def test_rejects_response_over_total_payload_budget(self):
        results = [
            search_result(1, "https://images.example/1.png"),
            search_result(2, "https://images.example/2.png"),
        ]
        self.storage_client.download.side_effect = [
            DownloadedImage(data=b"1234", format="png"),
            DownloadedImage(data=b"5678", format="png"),
        ]

        with patch.object(ImagenVisualService, "_MAX_TOTAL_BYTES", 7):
            with self.assertRaisesRegex(ValueError, "respuesta supera"):
                self.service.adjuntar_imagenes(results)

        self.assertEqual(self.storage_client.download.call_count, 2)

    def test_empty_results_do_not_fetch_any_image(self):
        self.assertEqual(self.service.adjuntar_imagenes([]), [])
        self.storage_client.download.assert_not_called()


if __name__ == "__main__":
    unittest.main()
