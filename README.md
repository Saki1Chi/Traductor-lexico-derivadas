# Traductor Léxico de Derivadas

**Traducción bidireccional: f(x) ↔ f′(x)**

> Proyecto para la materia de Traductores de Lenguaje  
> Sergio Heriberto Masao Herrera Hueda  
> Ingeniería en Sistemas Computacionales — Universidad Adventista de Montemorelos  
> 2026

---

## Descripción

Sistema de traducción bidireccional para expresiones de cálculo diferencial, construido con las fases clásicas de un traductor de lenguaje implementadas desde cero en Python.

- **Dirección A:** ingresa `f(x)` → obtiene `f′(x)` y una gráfica comparativa
- **Dirección B:** ingresa `f′(x)` → obtiene `F(x) + C` (antiderivada) y su gráfica

---

## Archivos del proyecto

| Archivo | Rol |
|---|---|
| `lexer.py` | Análisis léxico — tokeniza la expresión matemática |
| `ast_nodes.py` | Nodos del Árbol Sintáctico Abstracto (AST) |
| `parser.py` | Análisis sintáctico — descenso recursivo, construye el AST |
| `transformer.py` | Transformación simbólica (derivar / integrar) usando sympy |
| `plotter.py` | Generación de gráficas con matplotlib |
| `main.py` | Menú interactivo, orquesta las 4 fases |

---

## Requisitos

```
Python 3.9+
sympy
matplotlib
numpy
```

Instalar dependencias:

```bash
pip install sympy matplotlib numpy
```

---

## Cómo usar

```bash
python main.py
```

Al iniciar, el programa pide una expresión matemática. Se puede escribir directamente o elegir un ejemplo numerado.

### Expresiones válidas

```
x^3 - 2*x^2 + 5*x - 1
sin(x) + cos(x)
e^x * sin(x)
x^2 * ln(x) - sqrt(x^3 + 1)
2x^3 + 3x          ← multiplicación implícita
(x+1)(x-1)         ← paréntesis implícitos
```

### Operadores soportados

| Símbolo | Operación |
|---|---|
| `+` `-` `*` `/` | Aritméticos estándar |
| `^` o `**` | Potencia |
| Sin `*` | Multiplicación implícita (`2x`, `sin(x)cos(x)`) |

### Funciones soportadas

`sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `ln`, `log`, `exp`, `sqrt`, `abs`, `cot`, `sec`, `csc`

### Constantes

| Símbolo | Valor |
|---|---|
| `e` | Número de Euler (2.718…) |
| `pi` | π (3.1415…) |

---

## Opciones del menú

```
1.  Derivar expresión     f(x) -> f'(x)
2.  Integrar expresión    f'(x) -> F(x) + C
3.  Ver tokens léxicos
4.  Ver árbol sintáctico (AST)
5.  Mostrar gráfica
6.  Nueva expresión
7.  Salir
```

### Sombreado de área (opción 5)

Al elegir la opción 5, el programa pregunta si se desea sombrear el área bajo la curva en un intervalo:

```
¿Sombrear el area bajo la curva en un intervalo? [s/N]: s
Limite inferior  a = -2
Limite superior  b =  2
```

- Si se responde `s` y el intervalo es válido (`a < b`), ambas gráficas muestran el área sombreada con líneas verticales punteadas en `a` y `b`.
- Si se omite (`N` o Enter), las gráficas se generan normalmente sin sombreado.
- El rango visible del eje X se expande automáticamente si el intervalo indicado queda fuera de `(-5, 5)`.

---

## Ejemplos de salida

**Derivar** `x^2 * ln(x) - sqrt(x^3 + 1)`:
```
f'(x) = x*(2*ln(x) + 1) - 3*x**2/(2*sqrt(x**3 + 1))
```

**Tokens** de `sin(x) + x^2`:
```
No.   Categoria      Tipo        Lexema
  1   Función        ID          sin
  2   Delimitador    LPAREN      (
  3   Variable       ID          x
  4   Delimitador    RPAREN      )
  5   Operador       PLUS        +
  6   Variable       ID          x
  7   Operador       POW         ^
  8   Constante      NUMBER      2
```

**AST** de `x^2 + 1`:
```
BINOP: '+'
|-- BINOP: '^'
|   |-- VAR: x
|   `-- NUM: 2
`-- NUM: 1
```

---

## Arquitectura del pipeline

```
Texto de entrada
      ↓
  [Lexer]      → tokens
      ↓
  [Parser]     → AST
      ↓
  [Transformer]→ expresión sympy → resultado
      ↓
  [Plotter]    → gráfica PNG
```

---

## Notas técnicas

- La precedencia del operador unario está ubicada **encima** de la potencia en la gramática, garantizando que `-x^2 = -(x²)` y no `(-x)²`.
- El lexer acepta tanto `^` como `**` para la potencia, permitiendo reutilizar las salidas de sympy como nueva entrada.
- Las integrales sin forma cerrada elemental se detectan verificando si sympy devuelve un objeto `Integral` no evaluado, mostrando un mensaje de error descriptivo.
