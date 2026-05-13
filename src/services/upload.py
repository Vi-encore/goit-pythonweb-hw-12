import cloudinary
import cloudinary.uploader

from src.config.config import config

cloudinary.config(
    cloud_name=config.CLOUDINARY_NAME,
    api_key=config.CLOUDINARY_API_KEY,
    api_secret=config.CLOUDINARY_API_SECRET,
    secure=True,
)


def upload_avatar(file, public_id: str) -> str:
    """Upload an avatar to Cloudinary and return a transformed URL."""

    result = cloudinary.uploader.upload(
        file,
        public_id=public_id,
        overwrite=True,
        folder="avatars",
    )
    # Повертаємо URL з трансформацією (250x250, заповнення)
    url = cloudinary.CloudinaryImage(f"avatars/{public_id}").build_url(
        width=250, height=250, crop="fill", version=result.get("version")
    )
    return url
