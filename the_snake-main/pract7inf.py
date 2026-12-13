def _letters(text):
    """Индексы букв в тексте (пробелы и знаки препинания остаются на месте)."""
    return [i for i, ch in enumerate(text) if ch.isalpha()]

def _check_key(key):
    if sorted(key) != list(range(1, len(key) + 1)):
        raise ValueError("Ключ должен быть перестановкой чисел 1..n, например [3, 1, 5, 2, 4]")

def encode(plaintext, key):
    """Принимает исходный текст и ключ, возвращает криптограмму."""
    _check_key(key)
    n = len(key)
    idx = _letters(plaintext)
    letters = [plaintext[i] for i in idx]
    result = []
    for s in range(0, len(letters), n):
        block = letters[s:s + n]
        k = [p for p in key if p <= len(block)]      
        result += [block[p - 1] for p in k]
    out = list(plaintext)
    for i, ch in zip(idx, result):
        out[i] = ch
    return "".join(out)

def decode(ciphertext, key):
    """Принимает криптограмму и ключ, возвращает исходный текст."""
    _check_key(key)
    n = len(key)
    idx = _letters(ciphertext)
    letters = [ciphertext[i] for i in idx]
    result = []
    for s in range(0, len(letters), n):
        block = letters[s:s + n]
        k = [p for p in key if p <= len(block)]
        plain = [None] * len(block)
        for j, p in enumerate(k):                    
            plain[p - 1] = block[j]
        result += plain
    out = list(ciphertext)
    for i, ch in zip(idx, result):
        out[i] = ch
    return "".join(out)

if __name__ == "__main__":
    text = input("Введите текст: ")
    key = list(map(int, input("Введите ключ (числа через пробел): ").split()))
    enc = encode(text, key)
    print("Криптограмма:", enc)
    print("Расшифровка: ", decode(enc, key))
