import base64


def decode_base64(data: str) -> str:
    """
    Декодирует строку base64 в обычный текст (UTF-8).
    """
    try:
        # переводим строку в bytes
        decoded_bytes = base64.b64decode(data)
        # превращаем bytes обратно в строку
        return decoded_bytes.decode("utf-8")
    except Exception as e:
        return None