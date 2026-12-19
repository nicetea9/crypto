import math
import random

#  Встроенный тест Миллера–Рабина (из задачи 5) 
def miller_rabin(n, rounds=40):
    if n < 2:
        return False
    small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    if n in small_primes:
        return True
    if n % 2 == 0:
        return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True

# 9.1 Слепая подпись RSA

def blind_rsa_keygen(bits=512):
    e = 65537
    while True:
        p = random.getrandbits(bits) | 1
        if miller_rabin(p, 20):
            break
    while True:
        q = random.getrandbits(bits) | 1
        if q != p and miller_rabin(q, 20):
            break
    n = p * q
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    return (e, n), (d, n)

def blind_rsa_sign(m, priv, pub):
    #Слепая подпись: пользователь ослепляет m, получает подпись, снимает ослепление
    d, n = priv
    e, _ = pub
    while True:
        r = random.randrange(2, n)
        if math.gcd(r, n) == 1:
            break
    m_blind = (m * pow(r, e, n)) % n
    s_blind = pow(m_blind, d, n)
    s = (s_blind * pow(r, -1, n)) % n
    return s

def blind_rsa_verify(m, s, pub):
    e, n = pub
    return pow(s, e, n) == m % n


# 9.2 Подпись на основе дискретного логарифмирования (Эль-Гамаль)

def elgamal_keygen(bits=512):
    p = random.getrandbits(bits) | 1
    while not miller_rabin(p, 20):
        p = random.getrandbits(bits) | 1
    g = 2
    while pow(g, (p - 1) // 2, p) == 1:
        g += 1
    x = random.randrange(2, p - 1)
    y = pow(g, x, p)
    return (p, g, y), x

def elgamal_sign(m, priv, pub):
    p, g, y = pub
    x = priv
    while True:
        k = random.randrange(2, p - 1)
        if math.gcd(k, p - 1) == 1:
            break
    r = pow(g, k, p)
    s = (pow(k, -1, p - 1) * (m - x * r)) % (p - 1)
    if s == 0:
        return elgamal_sign(m, priv, pub)
    return (r, s)

def elgamal_verify(m, sig, pub):
    p, g, y = pub
    r, s = sig
    if not (0 < r < p and 0 < s < p - 1):
        return False
    return (pow(y, r, p) * pow(r, s, p)) % p == pow(g, m, p)



# 9.3 ГОСТ Р 34.10-2012 (упрощенно, на эллиптической кривой)

GOST_P  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFD97
GOST_A  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFD94
GOST_Q  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF6C611070995AD10045841B09B761B893
GOST_GX = 1
GOST_GY = 0x8D91E471E0989CDA27DF505A453F2B7635294F2DDF23E3B122ACC99C9E1F9A80

def ec_add(P, Q, p, a):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        lam = (3 * x1 * x1 + a) * pow(2 * y1, p - 2, p) % p
    else:
        lam = (y2 - y1) * pow(x2 - x1, p - 2, p) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)

def ec_mul(k, P, p, a):
    R = None
    Q = P
    while k:
        if k & 1:
            R = ec_add(R, Q, p, a)
        Q = ec_add(Q, Q, p, a)
        k >>= 1
    return R

def gost_keygen():
    d = random.randrange(1, GOST_Q)
    Q = ec_mul(d, (GOST_GX, GOST_GY), GOST_P, GOST_A)
    return d, Q

def gost_sign(m, d, Q):
    while True:
        k = random.randrange(1, GOST_Q)
        C = ec_mul(k, (GOST_GX, GOST_GY), GOST_P, GOST_A)
        r = C[0] % GOST_Q
        s = (r * d + k * (m % GOST_Q)) % GOST_Q
        if r != 0 and s != 0:
            return (r, s)

def gost_verify(m, sig, Q):
    r, s = sig
    if not (0 < r < GOST_Q and 0 < s < GOST_Q):
        return False
    e = m % GOST_Q
    v = pow(e, -1, GOST_Q)
    z1 = (s * v) % GOST_Q
    z2 = (-r * v) % GOST_Q
    C = ec_add(ec_mul(z1, (GOST_GX, GOST_GY), GOST_P, GOST_A),
               ec_mul(z2, Q, GOST_P, GOST_A), GOST_P, GOST_A)
    return C is not None and C[0] % GOST_Q == r


# Примеры

if __name__ == "__main__":
    #  Слепая RSA 
    print(" Слепая подпись RSA ")
    pub, priv = blind_rsa_keygen(512)
    m = 12345678901234567890
    s = blind_rsa_sign(m, priv, pub)
    print("Подпись:", s)
    print("Проверка:", blind_rsa_verify(m, s, pub))                    # True
    print("Проверка (измененное m):", blind_rsa_verify(m + 1, s, pub))  # False

    # Эль-Гамаль 
    print("\n=== ЭЦП Эль-Гамаля ===")
    pub_e, priv_e = elgamal_keygen(512)
    m_e = 987654321
    sig_e = elgamal_sign(m_e, priv_e, pub_e)
    print("Подпись (r, s):", sig_e)
    print("Проверка:", elgamal_verify(m_e, sig_e, pub_e))               # True
    print("Проверка (изменённое m):", elgamal_verify(m_e + 1, sig_e, pub_e))  # False

    # ГОСТ Р 34.10-2012 
    print("\n=== ЭЦП ГОСТ Р 34.10-2012 ===")
    d, Q = gost_keygen()
    m_g = 12345678901234567890
    sig_g = gost_sign(m_g, d, Q)
    print("Подпись (r, s):", sig_g)
    print("Проверка:", gost_verify(m_g, sig_g, Q))               # True
    print("Проверка (изменённое m):", gost_verify(m_g + 1, sig_g, Q))  # False