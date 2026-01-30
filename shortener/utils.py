import hashlib


BASE62_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def encode_base62(num):
    if num == 0:
        return BASE62_CHARS[0]
    
    result = []
    while num > 0:
        num, remainder = divmod(num, 62)
        result.append(BASE62_CHARS[remainder])
    
    return ''.join(reversed(result))


def generate_short_key(url, user_id):
    content = f"{url}{user_id}"
    hash_digest = hashlib.md5(content.encode()).hexdigest()
    hash_int = int(hash_digest[:8], 16)
    return encode_base62(hash_int)[:7]
