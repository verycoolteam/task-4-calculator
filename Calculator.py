import math

class Calculator:
    def __init__(self):
        self.previous_result = 0.0

    def evaluate(self, expression):
        expression = expression.replace('_', str(self.previous_result))
        tokens = self.tokenize(expression)
        self.tokens = tokens
        self.pos = 0

        result = self.parse_expr()
        if self.pos != len(self.tokens):
            raise ValueError("Лишние символы в выражении")

        self.previous_result = result
        return result

    def tokenize(self, s):
        s = s.replace(" ", "")
        tokens = []
        i = 0
        while i < len(s):
            c = s[i]

            if c in "+-*/^()":
                tokens.append(c)
                i += 1
            elif c.isdigit() or c == '.':
                j = i
                while j < len(s) and (s[j].isdigit() or s[j] in ".eE+-"):
                    if j > i and s[j] in "+-" and s[j-1] not in "eE":
                        break
                    j += 1
                tokens.append(s[i:j])
                i = j
            else:
                if s.startswith("inf", i):
                    tokens.append("inf")
                    i += 3
                elif s.startswith("+inf", i):
                    tokens.append("inf")
                    i += 4
                elif s.startswith("-inf", i):
                    tokens.append("-inf")
                    i += 4
                elif s.startswith("nan", i):
                    tokens.append("nan")
                    i += 3
                else:
                    raise ValueError(f"Неизвестный символ: {s[i]}")
        return tokens

    def eat(self, x):
        if self.pos < len(self.tokens) and self.tokens[self.pos] == x:
            self.pos += 1
            return True
        return False

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def parse_expr(self):
        result = self.parse_term()
        while True:
            tok = self.peek()
            if tok == '+':
                self.pos += 1
                result = self.apply_add(result, self.parse_term())
            elif tok == '-':
                self.pos += 1
                result = self.apply_sub(result, self.parse_term())
            else:
                return result

    def parse_term(self):
        result = self.parse_power()
        while True:
            tok = self.peek()
            if tok == '*':
                self.pos += 1
                result = self.apply_mul(result, self.parse_power())
            elif tok == '/':
                self.pos += 1
                result = self.apply_div(result, self.parse_power())
            else:
                return result

    def parse_power(self):
        base = self.parse_unary()
        tok = self.peek()
        if tok == '^':
            self.pos += 1
            exp = self.parse_power()  # справа налево
            return self.apply_pow(base, exp)
        return base

    def parse_unary(self):
        if self.eat('-'):
            return self.apply_neg(self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("Неожиданный конец выражения")

        if tok == '(':
            self.pos += 1
            val = self.parse_expr()
            if not self.eat(')'):
                raise ValueError("Пропущена закрывающая скобка")
            return val

        self.pos += 1
        return self.parse_number(tok)

    def parse_number(self, tok):
        if tok == "inf":
            return float("inf")
        if tok == "-inf":
            return float("-inf")
        if tok == "nan":
            return float("nan")
        try:
            return float(tok)
        except:
            raise ValueError(f"Не число: {tok}")

    def apply_neg(self, x):
        if math.isnan(x):
            return float('nan')
        return -x

    def apply_add(self, a, b):
        if math.isnan(a) or math.isnan(b):
            return float('nan')
        if (math.isinf(a) and math.isinf(b) and
                ((a > 0 and b < 0) or (a < 0 and b > 0))):
            return float('nan')
        return a + b

    def apply_sub(self, a, b):
        if math.isnan(a) or math.isnan(b):
            return float('nan')
        if math.isinf(a) and math.isinf(b) and ((a > 0 and b > 0) or (a < 0 and b < 0)):
            return float('nan')
        return a - b

    def apply_mul(self, a, b):
        if math.isnan(a) or math.isnan(b):
            return float('nan')
        if (math.isinf(a) and b == 0) or (math.isinf(b) and a == 0):
            return float('nan')
        return a * b

    def apply_div(self, a, b):
        if math.isnan(a) or math.isnan(b):
            return float('nan')

        if b == 0:
            return float('nan')

        if math.isinf(a) and math.isinf(b):
            return float('nan')

        return a / b

    def apply_pow(self, base, exp):
        if math.isnan(base) or math.isnan(exp):
            return float('nan')
        if base == 0 and exp == 0:
            return float('nan')
        if base == 1 and math.isinf(exp):
            return float('nan')

        try:
            return math.pow(base, exp)
        except:
            return float('nan')


def main():
    calc = Calculator()
    print("Интерактивный калькулятор")
    print("Операции: +, -, *, /, ^, скобки (), унарный минус, _ (предыдущий результат)")
    print("Спец. значения: inf, +inf, -inf, nan")
    print("Для выхода: quit / exit")
    print("-" * 50)

    while True:
        try:
            text = input("Введите выражение: ").strip()
            if text.lower() in ("quit", "exit", "выйти"):
                print("До свидания!")
                break
            if not text:
                continue

            result = calc.evaluate(text)

            if math.isnan(result):
                print("Результат: nan")
            elif math.isinf(result):
                print("Результат: +inf" if result > 0 else "-inf")
            else:
                # вывод без лишних .0, с 10 знаками при необходимости
                if abs(result - round(result)) < 1e-12:
                    print("Результат:", int(round(result)))
                else:
                    print(f"Результат: {result:.10g}")

        except Exception as e:
            print("Ошибка.", e)


if __name__ == "__main__":
    main()
