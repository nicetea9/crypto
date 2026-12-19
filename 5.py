import random

def miller_rabin(n, rounds=40):
    #Тест Миллера–Рабина, основания: случайные из [2, n-2]
    #Вероятность ошибки: <= 4^(-rounds)
    #Возвращает: True - вероятно простое, False - составное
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


# Примеры

if __name__ == "__main__":
    # Ввод: n, rounds
    # 17 - простое -> вероятно простое
    print("17:", miller_rabin(17, 10))        # True
    # 561 = 3*11*17 (число Кармайкла) -> составное
    print("561:", miller_rabin(561, 10))       # False
    # 2, 3, 5 - малые простые
    print("2:", miller_rabin(2, 10))          # True
    # четные
    print("4:", miller_rabin(4, 10))          # False
    print("100:", miller_rabin(100, 10))      # False
    # 1 - не простое
    print("1:", miller_rabin(1, 10))          # False

    # Большое простое (2^61 - 1, число Мерсенна)
    print("2^61-1:", miller_rabin(2**61 - 1, 40))   # True

    # 2^64 - 1 = 3*5*17*257*641*65537*6700417 - составное
    print("2^64-1:", miller_rabin(2**64 - 1, 40))   # False