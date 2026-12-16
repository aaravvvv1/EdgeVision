"""Construct and validate v1 multipart bodies without opening a socket."""

from io import BytesIO

from PIL import Image
from python_multipart import parse_form
from requests import Request

from .contracts import MAX_JPEG_BYTES, CropUpload, FrameMetadata, FrameResponse

Upload = FrameMetadata | CropUpload
MAX_METADATA_BYTES = 16 * 1024


def validate_image(message: Upload, image: bytes | None) -> None:
    if isinstance(message, CropUpload) and message.status != "ok":
        if image is not None:
            raise ValueError("failure reports cannot contain pixels")
        return

    if not isinstance(image, bytes) or not 0 < len(image) <= MAX_JPEG_BYTES:
        raise ValueError("missing or oversized JPEG")
    size = message.preview_size if isinstance(message, FrameMetadata) else message.encoded_size
    try:
        with Image.open(BytesIO(image), formats=["JPEG"]) as decoded:
            if decoded.size != size:
                raise ValueError("JPEG dimensions differ from metadata")
            decoded.load()
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("invalid JPEG") from exc


def validate_crop_upload(frame: FrameMetadata, response: FrameResponse,
                         crop: CropUpload, image: bytes | None) -> None:
    request = crop.check_request(frame, response)
    if image is not None and len(image) > request.max_bytes:
        raise ValueError("crop exceeds granted byte cap")
    validate_image(crop, image)


def encode_body(message: Upload, image: bytes | None) -> tuple[str, bytes]:
    """Return the content type and exact body to send and count once."""
    validate_image(message, image)
    metadata = message.model_dump_json().encode("utf-8")
    files = {"metadata": (None, metadata, "application/json")}
    if image is not None:
        files["image"] = ("image.jpg", image, "image/jpeg")
    prepared = Request("POST", "http://127.0.0.1/", files=files).prepare()
    return prepared.headers["Content-Type"], prepared.body


def decode_body(content_type: str, body: bytes,
                schema: type[FrameMetadata] | type[CropUpload]) -> tuple[Upload, bytes | None]:
    """Offline contract reader for the same two multipart fields as FastAPI."""
    if not isinstance(body, bytes) or len(body) > MAX_JPEG_BYTES + MAX_METADATA_BYTES + 2048:
        raise ValueError("invalid multipart body")
    if not isinstance(content_type, str) or not content_type.startswith("multipart/form-data;"):
        raise ValueError("expected multipart/form-data")
    if len(content_type) > 256 or "\r" in content_type or "\n" in content_type:
        raise ValueError("invalid content type")
    boundary = content_type.partition("boundary=")[2].strip('"').encode("ascii")
    if not boundary or not body.removesuffix(b"\r\n").endswith(b"\r\n--" + boundary + b"--"):
        raise ValueError("missing final multipart boundary")
    parts: dict[str, bytes] = {}

    def on_field(field) -> None:
        if field.field_name != b"metadata" or "metadata" in parts or not field.value:
            raise ValueError("expected one metadata field")
        if len(field.value) > MAX_METADATA_BYTES:
            raise ValueError("metadata too large")
        parts["metadata"] = field.value

    def on_file(file) -> None:
        try:
            if file.field_name != b"image" or "image" in parts:
                raise ValueError("expected one image file")
            file.file_object.seek(0)
            parts["image"] = file.file_object.read()
        finally:
            file.close()

    headers = {"Content-Type": content_type.encode("ascii")}
    parse_form(headers, BytesIO(body), on_field, on_file)
    if "metadata" not in parts:
        raise ValueError("missing metadata")
    message = schema.model_validate_json(parts["metadata"])
    if "version" not in message.model_fields_set:
        raise ValueError("missing wire protocol version")
    image = parts.get("image")
    validate_image(message, image)
    return message, image
