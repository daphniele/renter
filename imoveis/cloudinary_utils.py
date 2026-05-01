import cloudinary


def cloudinary_configurado():
    configuracao = cloudinary.config()
    return bool(
        getattr(configuracao, 'cloud_name', None)
        and getattr(configuracao, 'api_key', None)
        and getattr(configuracao, 'api_secret', None)
    )
