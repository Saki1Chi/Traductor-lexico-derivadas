# =============================================================================
# main.py - Traductor Léxico de Derivadas (bidireccional)
#   Fases: léxico → sintáctico → transformación → gráfica
#   Dirección A: f(x)  → f'(x)    (derivar)
#   Dirección B: f'(x) → F(x)+C   (integrar / antiderivada)
# =============================================================================
import sys, io, os, subprocess

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from lexer        import Lexer, LexerError, TT, FUNCTIONS
from parser       import Parser, ParseError
from transformer  import differentiate, integrate_expr, TransformError
from plotter      import plot_both

SEP  = "=" * 66
SEP2 = "-" * 66

# ── helpers de visualización ──────────────────────────────────────────────────
def _hdr(title):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)

def _ok(fase, detail=""):
    tag = f"  ({detail})" if detail else ""
    print(f"  Fase {fase[0]} · {fase[1]:<32} OK{tag}")

def _err(fase, msg):
    print(f"  Fase {fase[0]} · {fase[1]:<32} ERROR")
    print(f"         {msg}")


# ── categorización de tokens ──────────────────────────────────────────────────
_OPS   = {TT.PLUS, TT.MINUS, TT.MUL, TT.DIV, TT.POW}
_DELIM = {TT.LPAREN, TT.RPAREN}

def _categorize(tok):
    if tok.type == TT.NUMBER: return "Constante"
    if tok.type == TT.ID:
        return "Función" if tok.value in FUNCTIONS else "Variable"
    if tok.type in _OPS:    return "Operador"
    if tok.type in _DELIM:  return "Delimitador"
    return tok.type.name


# ── pipeline de análisis ──────────────────────────────────────────────────────
def _analyze(expr_str):
    """
    Ejecuta las 3 fases sobre `expr_str`.
    Devuelve (tokens, tree, error_msg).
    """
    tokens = tree = None

    # Fase 1 – léxico
    print(f"\n  Fase 1 · {'Análisis léxico':<32} ", end='', flush=True)
    try:
        tokens = Lexer(expr_str).tokenize()
        n = sum(1 for t in tokens if t.type != TT.EOF)
        print(f"OK  ({n} tokens)")
    except LexerError as e:
        print(f"ERROR\n         {e}")
        return tokens, tree, str(e)

    # Fase 2 – sintáctico
    print(f"  Fase 2 · {'Análisis sintáctico':<32} ", end='', flush=True)
    try:
        tree = Parser(tokens).parse()
        print("OK")
    except ParseError as e:
        print(f"ERROR\n         {e}")
        return tokens, tree, str(e)

    return tokens, tree, None


# ── menú ──────────────────────────────────────────────────────────────────────
def _print_menu(has_expr, last_mode):
    mode_str = ""
    if last_mode == 'D': mode_str = "  [último: derivada]"
    elif last_mode == 'I': mode_str = "  [último: integral]"

    print(f"\n{SEP}")
    print(f"  MENU PRINCIPAL{mode_str}")
    print(SEP)
    if has_expr:
        print(f"  1.  Derivar expresion    (f(x)  -> f'(x))")
        print(f"  2.  Integrar expresion   (f'(x) -> F(x) + C)")
        print(f"  3.  Ver tokens lexicos")
        print(f"  4.  Ver arbol sintactico (AST)")
        print(f"  5.  Mostrar grafica")
    else:
        print(f"  (Ingrese una expresion primero con la opcion 6)")
    print(f"  6.  Nueva expresion")
    print(f"  7.  Salir")
    print(SEP)


# ── abrir imagen con el visor del sistema ─────────────────────────────────────
def _open_image(path):
    try:
        if sys.platform.startswith('win'):
            os.startfile(path)
        elif sys.platform == 'darwin':
            subprocess.call(['open', path])
        else:
            subprocess.call(['xdg-open', path])
        print(f"\n  Grafica guardada y abierta: {path}")
    except Exception as e:
        print(f"\n  Grafica guardada en: {path}")
        print(f"  (No se pudo abrir automaticamente: {e})")


# ── bucle de menú ─────────────────────────────────────────────────────────────
def _menu_loop(expr_str, tokens, tree):
    last_mode   = None
    last_plot   = None
    last_orig   = None
    last_result = None

    while True:
        _print_menu(tree is not None, last_mode)
        try:
            opt = input("  Seleccione una opcion [1-7]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Saliendo...\n"); break

        # ── 1. Derivar ────────────────────────────────────────────────────────
        if opt == '1':
            if tree is None: print("  Primero ingrese una expresion (opcion 6)."); continue
            print(f"\n  Fase 3 · {'Derivacion':<32} ", end='', flush=True)
            try:
                orig, deriv, deriv_str = differentiate(tree)
                print("OK")
                _hdr("RESULTADO — DERIVADA")
                print(f"  f(x)  =  {expr_str}")
                print(f"  f'(x) =  {deriv_str}")
                last_mode = 'D'
                last_orig   = (orig,  f"f(x) = {expr_str}")
                last_result = (deriv, f"f'(x) = {deriv_str}")
            except TransformError as e:
                print(f"ERROR\n         {e}")

        # ── 2. Integrar ───────────────────────────────────────────────────────
        elif opt == '2':
            if tree is None: print("  Primero ingrese una expresion (opcion 6)."); continue
            print(f"\n  Fase 3 · {'Integracion (antiderivada)':<32} ", end='', flush=True)
            try:
                orig, integral, int_str = integrate_expr(tree)
                print("OK")
                _hdr("RESULTADO — ANTIDERIVADA")
                print(f"  f'(x) =  {expr_str}")
                print(f"  F(x)  =  {int_str}")
                last_mode = 'I'
                last_orig   = (orig,     f"f'(x) = {expr_str}")
                last_result = (integral, f"F(x) = {int_str}")
            except TransformError as e:
                print(f"ERROR\n         {e}")

        # ── 3. Tokens ─────────────────────────────────────────────────────────
        elif opt == '3':
            if tokens is None: print("  No hay tokens disponibles."); continue
            visible = [t for t in tokens if t.type != TT.EOF]
            _hdr("COMPONENTES LEXICOS")
            print(f"  {'No.':>4}  {'Categoria':<14}  {'Tipo':<10}  Lexema")
            print(f"  {'-'*4}  {'-'*14}  {'-'*10}  ------")
            for i, t in enumerate(visible, 1):
                cat = _categorize(t)
                print(f"  {i:>4}  {cat:<14}  {t.type.name:<10}  {t.value}")
            print(f"\n  Total: {len(visible)} componentes lexicos\n")

        # ── 4. AST ────────────────────────────────────────────────────────────
        elif opt == '4':
            if tree is None: print("  No hay arbol disponible."); continue
            _hdr("ARBOL SINTACTICO (AST)")
            print(f"  Expresion: {expr_str}\n")
            for line in tree.tree_str().splitlines():
                print(f"  {line}")
            print()

        # ── 5. Grafica ────────────────────────────────────────────────────────
        elif opt == '5':
            if last_orig is None or last_result is None:
                print("  Primero deriva (1) o integra (2) la expresion."); continue

            # Preguntar si se desea sombrear un área
            fill_interval = None
            try:
                shade = input("\n  ¿Sombrear el area bajo la curva en un intervalo? [s/N]: ").strip().lower()
                if shade == 's':
                    a_str = input("  Limite inferior  a = ").strip()
                    b_str = input("  Limite superior  b = ").strip()
                    a_val, b_val = float(a_str), float(b_str)
                    if a_val >= b_val:
                        print("  El limite inferior debe ser menor que el superior. Se omite el sombreado.")
                    else:
                        fill_interval = (a_val, b_val)
            except (ValueError, EOFError, KeyboardInterrupt):
                print("  Valores no validos. Se omite el sombreado.")

            print(f"\n  Fase 4 · {'Generacion de grafica':<32} ", end='', flush=True)
            try:
                orig_expr,   orig_label   = last_orig
                result_expr, result_label = last_result
                if last_mode == 'D':
                    title = "Funcion y su Derivada"
                    fname = "grafica_derivada.png"
                else:
                    title = "Derivada y su Antiderivada"
                    fname = "grafica_integral.png"
                path = plot_both(orig_expr, result_expr,
                                 orig_label, result_label,
                                 title, filename=fname,
                                 fill_interval=fill_interval)
                print("OK")
                last_plot = path
                _open_image(path)
            except Exception as e:
                print(f"ERROR\n         {e}")

        # ── 6. Nueva expresion ────────────────────────────────────────────────
        elif opt == '6':
            return 'new'

        # ── 7. Salir ──────────────────────────────────────────────────────────
        elif opt == '7':
            print("  Saliendo...\n"); return 'exit'

        else:
            print(f"  Opcion no valida: '{opt}'. Elija entre 1 y 7.")


# ── entrada de expresion ──────────────────────────────────────────────────────
_EXAMPLES = [
    "x^3 - 2*x^2 + 5",
    "sin(x) + cos(x)",
    "x^2 * exp(x)",
    "ln(x) + sqrt(x)",
    "3*x^4 - x^3 + 7*x - 2",
]

def _prompt_expr():
    _hdr("TRADUCTOR LEXICO DE DERIVADAS")
    print("  Ingrese una expresion matematica en terminos de x.")
    print(f"  Use: +  -  *  /  ^ (potencia)  ( )")
    print(f"  Funciones: sin, cos, tan, ln, exp, sqrt, ...")
    print()
    print("  Ejemplos:")
    for i, ex in enumerate(_EXAMPLES, 1):
        print(f"    {i}. {ex}")
    print()
    try:
        raw = input("  > ").strip()
    except (EOFError, KeyboardInterrupt):
        return None

    # Si el usuario escribe 1-5 usa el ejemplo
    if raw.isdigit() and 1 <= int(raw) <= len(_EXAMPLES):
        raw = _EXAMPLES[int(raw) - 1]
        print(f"  Usando ejemplo: {raw}")
    return raw if raw else None


# ── main ──────────────────────────────────────────────────────────────────────
def main():
    print(f"\n{SEP}")
    print(f"  TRADUCTOR LEXICO DE DERIVADAS  —  bidireccional")
    print(f"  Derivar: f(x) -> f'(x)   |   Integrar: f'(x) -> F(x)+C")
    print(SEP)

    while True:
        expr_str = _prompt_expr()
        if expr_str is None:
            print("  Saliendo...\n"); break

        print()
        tokens, tree, err = _analyze(expr_str)
        if err:
            print(f"\n  No se pudo analizar la expresion. Intente de nuevo.")
            continue

        action = _menu_loop(expr_str, tokens, tree)
        if action == 'exit':
            break
        # 'new' → vuelve a pedir expresion


if __name__ == '__main__':
    main()
