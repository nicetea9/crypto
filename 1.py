import math

def egcd(a, b):
    #Расширенный алгоритм Евклида: (g, x, y), ax + by = g
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

def gcd(a, b):
    #НОД двух целых (алгоритм Евклида)
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a

def mod_pow(a, k, m):
    #Быстрое возведение в степень: a^k mod m (k >= 0, m > 1)
    if m <= 1:
        raise ValueError("m должно быть > 1")
    if k < 0:
        raise ValueError("k должно быть >= 0")
    result = 1 % m
    a %= m
    while k:
        if k & 1:
            result = (result * a) % m
        a = (a * a) % m
        k >>= 1
    return result

def mod_inv(a, m):
    #Обратный элемент a^(-1) mod m (расширенный Евклид)
    g, x, _ = egcd(a, m)
    if g != 1:
        raise ValueError(f"Обратного элемента не существует: gcd({a}, {m}) = {g}")
    return x % m

def crt(a_list, m_list):
    #Китайская теорема об остатках: x ≡ a_i (mod m_i)
    M = 1
    for m in m_list:
        M *= m
    x = 0
    for a, m in zip(a_list, m_list):
        Mi = M // m
        x += a * Mi * mod_inv(Mi, m)
    return x % M

# Примеры

if __name__ == "__main__":
    # gcd 
    # Ввод: 48, 18  -> 6
    # Ввод: 1071, 462 -> 21
    print("gcd(48, 18) =", gcd(48, 18))           # 6
    print("gcd(1071, 462) =", gcd(1071, 462))     # 21

    # mod_pow 
    # Ввод: a=2, k=10, m=1000  -> 24 (2^10 = 1024 mod 1000 = 24)
    # Ввод: a=7, k=256, m=13   -> 9
    print("2^10 mod 1000 =", mod_pow(2, 10, 1000))   # 24
    print("7^256 mod 13 =", mod_pow(7, 256, 13))     # 9

    # mod_inv
    # Ввод: a=3, m=11  -> 4 (3*4=12 ≡ 1)
    # Ввод: a=17, m=3120 -> 2753
    print("3^{-1} mod 11 =", mod_inv(3, 11))         # 4
    print("17^{-1} mod 3120 =", mod_inv(17, 3120))   # 2753

    # Ошибка: gcd(6, 9) = 3 ≠ 1
    try:
        mod_inv(6, 9)
    except ValueError as e:
        print("Ошибка:", e)

    # CRT 
    # Ввод: x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7) -> 23
    # Ввод: x ≡ 1 (mod 5), x ≡ 4 (mod 7)               -> 11
    print("CRT [2,3,2] mod [3,5,7] =", crt([2, 3, 2], [3, 5, 7]))   # 23
    print("CRT [1,4] mod [5,7] =", crt([1, 4], [5, 7]))             # 11