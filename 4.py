import math

def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    r = pow(a, (p - 1) // 2, p)
    return r if r <= 1 else -1

def tonelli_shanks(n, p):
    #Метод Тонелли–Шенкса: sqrt(n) mod p
    n %= p
    if n == 0:
        return 0
    if legendre(n, p) != 1:
        return None
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while legendre(z, p) != -1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(n, q, p), pow(n, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = (t2 * t2) % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, (b * b) % p, (t * b * b) % p, (r * b) % p
    return r

def cipolla(n, p):
    #Метод Чиполлы: sqrt(n) mod p
    n %= p
    if n == 0:
        return 0
    if legendre(n, p) != 1:
        return None
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    a = 0
    while legendre((a * a - n) % p, p) != -1:
        a += 1
    d = (a * a - n) % p
    def mul(x, y):
        return ((x[0] * y[0] + x[1] * y[1] * d) % p,
                (x[0] * y[1] + x[1] * y[0]) % p)
    def ppow(x, k):
        res = (1, 0)
        while k:
            if k & 1:
                res = mul(res, x)
            x = mul(x, x)
            k >>= 1
        return res
    r = ppow((a, 1), (p + 1) // 2)
    return r[0] if r[1] == 0 else None

def solve_quadratic(a, b, c, p, method='tonelli'):
    #Все корни ax^2 + bx + c = 0 в GF(p)
    a %= p; b %= p; c %= p
    if a == 0:
        raise ValueError("a != 0 требуется")
    D = (b * b - 4 * a * c) % p
    if D == 0:
        return [(-b * pow(2 * a, p - 2, p)) % p]
    sqrt_fn = tonelli_shanks if method == 'tonelli' else cipolla
    sd = sqrt_fn(D, p)
    if sd is None:
        return []
    inv2a = pow(2 * a, p - 2, p)
    x1 = ((-b + sd) * inv2a) % p
    x2 = ((-b - sd) * inv2a) % p
    return [x1] if x1 == x2 else [x1, x2]

# Примеры

if __name__ == "__main__":
    # Ввод: a=1, b=3, c=2, p=11 -> корни 9 и 10
    # Уравнение x^2 + 3x + 2 = 0 mod 11: D = 9-8 = 1, корни (-3+-1)/2 = -1, -2 = 10, 9
    print("x^2+3x+2=0 mod 11 (Тонелли):", solve_quadratic(1, 3, 2, 11, 'tonelli'))
    print("x^2+3x+2=0 mod 11 (Чиполла):", solve_quadratic(1, 3, 2, 11, 'cipolla'))

    # Ввод: a=1, b=0, c=10, p=11 -> x^2 ≡ 1 mod 11 -> x = 1, 10
    print("x^2-1=0 mod 11:", solve_quadratic(1, 0, 10, 11))

    # Нет корней: x^2 + 1 = 0 mod 3 -> D = -4 ≡ 2, не квадрат
    print("x^2+1=0 mod 3:", solve_quadratic(1, 0, 1, 3))

    # Нулевой дискриминант: x^2 - 2x + 1 = 0 mod 11 -> x = 1 (двойной)
    print("x^2-2x+1=0 mod 11:", solve_quadratic(1, -2, 1, 11))

    # Большое простое p
    p = 1000003
    # x^2 + x + 1 mod p 
    print("x^2+x+1=0 mod 1000003 (Тонелли):", solve_quadratic(1, 1, 1, p, 'tonelli'))
    print("x^2+x+1=0 mod 1000003 (Чиполла):", solve_quadratic(1, 1, 1, p, 'cipolla'))