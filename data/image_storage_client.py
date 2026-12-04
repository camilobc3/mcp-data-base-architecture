from __future__ import annotations

import ipaddress
import re
import socket
import warnings
from dataclasses import dataclass
from io import BytesIO
from urllib.parse import parse_qs, urljoin, urlsplit, urlunsplit

import httpx
from PIL import Image as PILImage


_MAX_IMAGE_BYTES = 10 * 1024 * 1024
_MAX_IMAGE_PIXELS = 40_000_000
_MAX_REDIRECTS = 5
_SUPPORTED_FORMATS = {
    "jpeg": {"image/jpeg", "image/jpg"},
    "png": {"image/png", "image/x-png"},
    "webp": {"image/webp"},
    "gif": {"image/gif"},
}


@dataclass(frozen=True)
class DownloadedImage:
    data: bytes
    format: str


def validate_public_image_url(url: str) -> None:
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError as error:
        raise ValueError("La URL de imagen no es válida") from error
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("La URL de imagen debe usar HTTP(S) y contener un host")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("La URL de imagen no puede incluir credenciales")
    expected_port = 443 if parsed.scheme == "https" else 80
    if port not in (None, expected_port):
        raise ValueError("La URL de imagen solo puede usar los puertos HTTP/HTTPS predeterminados")
    try:
        addresses = socket.getaddrinfo(
            parsed.hostname,
            port or expected_port,
            type=socket.SOCK_STREAM,
        )
    except OSError as error:
        raise ValueError("No se pudo resolver el host de la URL de imagen") from error
    if not addresses or any(
        not ipaddress.ip_address(item[4][0]).is_global for item in addresses
    ):
        raise ValueError("La URL de imagen debe resolver a una dirección pública")


class ImageStorageClient:
    _MAX_IMAGE_BYTES = _MAX_IMAGE_BYTES
    _MAX_IMAGE_PIXELS = _MAX_IMAGE_PIXELS
    _MAX_REDIRECTS = _MAX_REDIRECTS

    def __init__(
        self,
        *,
        transport: httpx.BaseTransport | None = None,
        timeout_seconds: float = 20,
    ) -> None:
        self._transport = transport
        self._timeout_seconds = timeout_seconds

    def download(self, url: str) -> DownloadedImage:
        current_url = self._normalize_storage_url(url)
        try:
            with httpx.Client(
                transport=self._transport,
                timeout=self._timeout_seconds,
                follow_redirects=False,
                headers={"User-Agent": "TransMasivo-MCP"},
            ) as client:
                for redirect_count in range(self._MAX_REDIRECTS + 1):
                    self._validate_storage_url(current_url)
                    with client.stream("GET", current_url) as response:
                        if response.is_redirect:
                            if redirect_count == self._MAX_REDIRECTS:
                                raise ValueError("La URL de imagen excedió el máximo de redirecciones")
                            location = response.headers.get("location")
                            if not location:
                                raise ValueError("La redirección de imagen no contiene destino")
                            current_url = urljoin(current_url, location)
                            continue
                        if response.status_code != 200:
                            raise ValueError(
                                f"La descarga de la imagen respondió con HTTP {response.status_code}"
                            )
                        return self._read_image_response(response)
        except httpx.TimeoutException:
            raise ValueError("La descarga de la imagen excedió el tiempo máximo") from None
        except httpx.RequestError:
            raise ValueError("No se pudo descargar la imagen desde su almacenamiento") from None

        raise ValueError("No se pudo completar la descarga de la imagen")

    @staticmethod
    def _normalize_storage_url(url: str) -> str:
        if not isinstance(url, str) or not url.strip():
            raise ValueError("La imagen no contiene una URL de almacenamiento válida")
        parsed = urlsplit(url.strip())
        host = (parsed.hostname or "").lower()
        match = re.fullmatch(r"/file/d/([A-Za-z0-9_-]+)(?:/.*)?", parsed.path)
        file_id = match.group(1) if match else None
        if host == "drive.google.com":
            file_id = file_id or parse_qs(parsed.query).get("id", [None])[0]
            if file_id:
                return urlunsplit((
                    "https",
                    "drive.google.com",
                    "/uc",
                    f"export=download&id={file_id}",
                    "",
                ))
        return url.strip()

    @staticmethod
    def _validate_storage_url(url: str) -> None:
        if urlsplit(url).scheme != "https":
            raise ValueError("La URL de almacenamiento debe usar HTTPS")
        validate_public_image_url(url)

    def _read_image_response(self, response: httpx.Response) -> DownloadedImage:
        content_type = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if not content_type.startswith("image/") and content_type != "application/octet-stream":
            raise ValueError("La URL de almacenamiento no devolvió un contenido de imagen")

        content_length = response.headers.get("content-length")
        if content_length is not None:
            try:
                declared_size = int(content_length)
            except ValueError:
                raise ValueError("La respuesta de imagen tiene un Content-Length inválido") from None
            if declared_size > self._MAX_IMAGE_BYTES:
                raise ValueError("La imagen supera el tamaño máximo de 10 MiB")

        data = bytearray()
        for chunk in response.iter_bytes():
            if len(data) + len(chunk) > self._MAX_IMAGE_BYTES:
                raise ValueError("La imagen supera el tamaño máximo de 10 MiB")
            data.extend(chunk)
        if not data:
            raise ValueError("La respuesta de almacenamiento está vacía")

        image_format = self._validate_image_bytes(bytes(data))
        accepted_mime_types = _SUPPORTED_FORMATS[image_format]
        if content_type.startswith("image/") and content_type not in accepted_mime_types:
            raise ValueError("El MIME type declarado no coincide con el formato de la imagen")
        return DownloadedImage(data=bytes(data), format=image_format)

    def _validate_image_bytes(self, data: bytes) -> str:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", PILImage.DecompressionBombWarning)
                with PILImage.open(BytesIO(data)) as image:
                    image_format = (image.format or "").lower()
                    if image.width * image.height > self._MAX_IMAGE_PIXELS:
                        raise ValueError("La imagen supera el máximo de 40 megapíxeles")
                    image.verify()
        except (
            PILImage.DecompressionBombError,
            PILImage.DecompressionBombWarning,
            PILImage.UnidentifiedImageError,
            OSError,
        ) as error:
            raise ValueError("El contenido descargado no es una imagen válida") from error
        if image_format not in _SUPPORTED_FORMATS:
            raise ValueError("El formato de imagen no está soportado por el cliente MCP")
        return image_format
