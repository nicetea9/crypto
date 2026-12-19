import math

class RC4:
    #Генератор псевдослучайных байт RC4
    def __init__(self, key: bytes):
        self.S = list(range(256))
        self.K = key
        j = 0
        for i in range(256):
            j = (j + self.S[i] + key[i % len(key)]) % 256
            self.S[i], self.S[j] = self.S[j], self.S[i]
        self.i = 0
        self.j = 0

    def next_byte(self) -> int:
        self.i = (self.i + 1) % 256
        self.j = (self.j + self.S[self.i]) % 256
        self.S[self.i], self.S[self.j] = self.S[self.j], self.S[self.i]
        return self.S[(self.S[self.i] + self.S[self.j]) % 256]

def rc4_random_byte(n: int, key: bytes) -> int:
    #Случайный байт из [0, n-1] (1 <= n <= 256) с помощью RC4
    if not (1 <= n <= 256):
        raise ValueError("1 <= n <= 256")
    rc4 = RC4(key)
    for a in range(256):        # отбрасываем корреляцию
        rc4.next_byte()
    limit = (256 // n) * n      # коррекция смещения
    while True:
        b = rc4.next_byte()
        if b < limit:
            return b % n

def rc4_random_permutation(n: int, key: bytes) -> list:
    #Случайная перестановка {0, ..., n-1} (1 <= n <= 256)
    if not (1 <= n <= 256):
        raise ValueError("1 <= n <= 256")
    perm = list(range(n))
    rc4 = RC4(key)
    for a in range(256):
        rc4.next_byte()
    for i in range(n - 1, 0, -1):
        limit = (256 // (i + 1)) * (i + 1)
        while True:
            b = rc4.next_byte()
            if b < limit:
                j = b % (i + 1)
                break
        perm[i], perm[j] = perm[j], perm[i]
    return perm

# Примеры

if __name__ == "__main__":
    # RC4 как потоковый шифр
    # Ввод: ключ и сообщение
    key = b"SecretKey"
    rc4 = RC4(key)
    plaintext = b"Hello, RC4!"
    ciphertext = bytes(b ^ rc4.next_byte() for b in plaintext)
    print("RC4 шифротекст (hex):", ciphertext.hex())

    # Расшифрование тем же ключом
    rc4_dec = RC4(key)
    decrypted = bytes(b ^ rc4_dec.next_byte() for b in ciphertext)
    print("RC4 расшифровано:", decrypted)
    print("Совпадает:", decrypted == plaintext)

    # Случайный байт из [0, n-1] 
    # Ввод: n=10, ключ
    print("\nСлучайные байты из [0, 9]:")
    print([rc4_random_byte(10, b"key1") for a in range(10)])

    # Ввод: n=256 (все байты)
    print("Случайные байты из [0, 255]:")
    print([rc4_random_byte(256, b"key2") for a in range(10)])

    # Ввод: n=6 (как кубик)
    print("Кубик (1..6):", [rc4_random_byte(6, b"dice") + 1 for a in range(10)])

    # Случайная перестановка 
    # Ввод: n=10
    print("\nПерестановка 0..9:", rc4_random_permutation(10, b"perm1"))

    # Ввод: n=5
    print("Перестановка 0..4:", rc4_random_permutation(5, b"perm2"))

    # Ввод: n=256 (полная перестановка байт)
    p256 = rc4_random_permutation(256, b"perm256")
    print("Перестановка 0..255 (первые 20):", p256[:20])
    print("Корректность (множество 0..255):", set(p256) == set(range(256)))