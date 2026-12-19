# GF(2^8): примитивный многочлен x^8 + x^4 + x^3 + x + 1 = 0x11B
GF8_POLY = 0x11B

def gf8_mul(a, b):
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= GF8_POLY
    return res & 0xFF

def gf8_pow(a, k):
    res = 1
    while k:
        if k & 1:
            res = gf8_mul(res, a)
        a = gf8_mul(a, a)
        k >>= 1
    return res

def gf8_inv(a):
    if a == 0:
        raise ZeroDivisionError
    return gf8_pow(a, 254)  # a^(2^8 - 2)

# GF(2^16) как квадратичное расширение: y^2 + y + 1 = 0
def gf16_mul(p, q):
    a, b = p; c, d = q
    ac, bd = gf8_mul(a, c), gf8_mul(b, d)
    ad, bc = gf8_mul(a, d), gf8_mul(b, c)
    return (ac ^ bd, ad ^ bc ^ bd)

def gf16_pow(p, k):
    res = (1, 0)
    while k:
        if k & 1:
            res = gf16_mul(res, p)
        p = gf16_mul(p, p)
        k >>= 1
    return res

def gf16_inv(p):
    a, b = p
    if a == 0 and b == 0:
        raise ZeroDivisionError
    norm = gf8_mul(a, a) ^ gf8_mul(a, b) ^ gf8_mul(b, b)
    inv_norm = gf8_inv(norm)
    return (gf8_mul(a ^ b, inv_norm), gf8_mul(b, inv_norm))

def gf16_generator():
    #Находим примитивный элемент порядка 65535
    for a in range(1, 256):
        for b in range(256):
            if a == 0 and b == 0:
                continue
            g = (a, b)
            if gf16_pow(g, 65535) == (1, 0):
                if all(gf16_pow(g, 65535 // p) != (1, 0)
                       for p in (3, 5, 17, 257)):
                    return g
    return None

def discrete_log_gf16(alpha, beta):
    #Решение alpha^x = beta в GF(2^16) (перебор)
    cur = (1, 0)
    for x in range(65535):
        if cur == beta:
            return x
        cur = gf16_mul(cur, alpha)
    return None

# Примеры

if __name__ == "__main__":
    # Арифметика GF(2^8)
    # Ввод: a=0x57, b=0x83 -> 0xC1 (классический пример AES)
    print("GF(2^8): 0x57 * 0x83 =", hex(gf8_mul(0x57, 0x83)))  # 0xc1
    print("GF(2^8): 0x57^(-1) =", hex(gf8_inv(0x57)))          # 0xbe

    # Примитивный элемент GF(2^16)
    gen = gf16_generator()
    print("Примитивный элемент GF(2^16):", gen)

    # Дискретное логарифмирование
    # Ввод: alpha = примитивный элемент, beta = alpha^12345
    # Вывод: x = 12345
    alpha = gen
    x_true = 12345
    beta = gf16_pow(alpha, x_true)
    x = discrete_log_gf16(alpha, beta)
    print(f"alpha^x = beta, beta = alpha^{x_true}")
    print(f"Найдено x = {x}")
    print("Проверка:", gf16_pow(alpha, x) == beta)