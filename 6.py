import math

def berlekamp_massey(s):
    #Построение ЛФСР минимальной длины по последовательности s (GF(2))
    #Возвращает (C, L): C - коэффициенты (C[0]=1, длина L+1), L - длина регистра
    #Рекуррентность: s[n] = sum_{i=1..L} C[i] * s[n-i] (mod 2)
    s = [int(x) & 1 for x in s]
    n = len(s)
    C = [1]
    B = [1]
    L, m, b = 0, 1, 1
    for i in range(n):
        d = s[i]
        for j in range(1, L + 1):
            if j < len(C):
                d ^= C[j] & s[i - j]
        if d == 0:
            m += 1
            continue
        T = C[:]
        shift = [0] * m + B
        if len(shift) > len(C):
            C = C + [0] * (len(shift) - len(C))
        for j in range(len(shift)):
            C[j] ^= shift[j] & d
        if 2 * L <= i:
            L = i + 1 - L
            B = T
            b = d
            m = 1
        else:
            m += 1
    return C[:L + 1], L

# Примеры

if __name__ == "__main__":
    # Пример 1: последовательность от ЛФСР x^3 + x + 1 (период 7)
    s1 = [1, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0]
    C1, L1 = berlekamp_massey(s1)
    print("Пример 1:")
    print("  Последовательность:", s1)
    print("  C =", C1, " L =", L1)
    # C = [1, 0, 1, 1], L = 3 -> x^3 + x + 1

    # Пример 2: последовательность от x^2 + x + 1 (период 3)
    s2 = [1, 1, 0, 1, 1, 0, 1, 1, 0]
    C2, L2 = berlekamp_massey(s2)
    print("\nПример 2:")
    print("  C =", C2, " L =", L2)
    # C = [1, 1, 1], L = 2 -> s[n] = s[n-1] + s[n-2]

    # Пример 3: простая последовательность
    s3 = [1, 1, 1, 1]
    C3, L3 = berlekamp_massey(s3)
    print("\nПример 3:")
    print("  C =", C3, " L =", L3)
    # C = [1, 1], L = 1 -> s[n] = s[n-1]