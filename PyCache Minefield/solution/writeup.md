# Write-up: PyCache Minefield

- **Categoría:** Reverse Engineering
- **Dificultad:** Medio

---

# Estructura del reto

```text
challenge.zip/
└── __pycache__/
    └── minesweeper.cpython-311.pyc
```

# Información del reto

## Descripción

> Estaba desarrollando un nuevo generador pseudoaleatorio para mi propia versión de Buscaminas cuando eliminé accidentalmente el código fuente. Lo único que sobrevivió fue una misteriosa carpeta llamada \_\_pycache\_\_. Tal vez aún quede suficiente información para reconstruir el programa...

## Objetivos

- Reconstruir el código fuente original a partir del archivo `.pyc`
- Entender la lógica del generador pseudoaleatorio y el juego de Buscaminas

# Análisis inicial

La carpeta `__pycache__` contiene un archivo `.pyc`. El nombre `minesweeper.cpython-311.pyc` revela que fue generado con el intérprete de Python 3.11. Este tipo de archivos contiene **bytecode**, una representación intermedia de bajo nivel que Python utiliza para acelerar la ejecución de scripts.

## Problema principal

Es posible decompilar el **bytecode** de Python, pero el proceso rara vez es perfecto. Algunas secciones del código se perderán o quedarán mal reconstruidas.

## Estrategia de solución

### 1. Descompilación del bytecode

Para obtener una representación del **bytecode** en código Python, la herramienta más adecuada es `pycdc`.
Para inspeccionar manualmente las secciones que `pycdc` no pudo decompilar correctamente, se usará `pycdas`. `pycdas` muestra el **bytecode** crudo en formato legible.

#### Requerimientos previos

| Herramienta | Propósito | Instalación |
|-------------|-----------|-------------|
| **Python 3.11** | Ejecutar el código reconstruido | `sudo apt install python3.11` |
| **pycdc** | Descompilar el archivo `.pyc` | Compilar desde [GitHub](https://github.com/zrax/pycdc) |
| **pycdas** | Ver bytecode crudo (formato legible) | Se compila junto con `pycdc` |
| **g++ / build-essential** | Compilar `pycdc` (si se usa fuente) | `sudo apt install build-essential` |
| **cmake** | Generar archivos de compilación para `pycdc` | `sudo apt install cmake` |

#### Instalación de `pycdc` y `pycdas`

Ambas herramientas se generan en el mismo proceso de compilación.

```bash
git clone https://github.com/zrax/pycdc.git
cd pycdc
cmake .
make
```

#### Comando de `pycdc`

Convierte bytecode a código Python legible.

```bash
./pycdc -v 3.11 -o ../minesweeper_pycdc.txt ../minesweeper.cpython-311.pyc
```

#### Comando de `pycdas`

Muestra el bytecode crudo en formato legible para analizar instrucciones no descompiladas.

```bash
./pycdas -v 3.11 -o ../minesweeper_pycdas.txt ../minesweeper.cpython-311.pyc
```

---

# Código reconstruido por `pycdc`

### Clase `XorLCG`

Implementación completa de un generador lineal congruencial (LCG).

- `__init__(self, seed, a, c, m, mask)`: Constructor de la clase
    - Los valores por defecto asignados a  `m = (0xB83237EC9ED7A, 0x86F93655538B5, 0xA46DEB6B4F26A3, 0x8EF15469CABD3BDB4AF73512AF9, 0x1219DABD09F7EF)` les deberían corresponder a `seed`, `a`, `c`, `m` y `mask` respectivamente.

- `next(self)`: Calcula el siguiente valor pseudoaleatorio
    - No efectúa la operación XOR.

- `randint(self, min_val, max_val)`: Genera un entero aleatorio en un rango

- `random(self)`: Genera un flotante aleatorio entre 0 y 1

### Clase `Minesweeper`

Lógica del juego buscaminas con múltiples secciones incompletas y mal reconstruidas.

- `__init__(self, rows, cols, mines)`: Constructor del tablero de buscaminas
    - Los valores por defecto asignados a `mines = (8, 8, 10)` les deberían corresponder a `rows`, `cols` y `mines` respectivamente.
    - No inicializa `self.board` ni demás atributos.

- `_place_mines(self)`: Coloca las minas en el tablero
    - Solo declara `placed = 0`.

- `_count_adjacent_mines(self, y, x)`: Cuenta minas adyacentes a una celda
    - Condiciones rotas: `if  <= 0, i or 0, i < self.rows`
    - La lógica de conteo está truncada.

- `_calculate_numbers(self)`: Asigna numeros a las celdas adyacentes a minas
    - `return None` impide que se recorra todo el tablero.

- `reveal_all(self)`: Imprime el tablero completo
    - `return None` impide que se recorra todo el tablero.

- `count_numbers(self, num)`: Cuenta cuántas veces aparece un número en el tablero
    - *Este método no se utiliza en ningún otro.*

- `get_flag(self)`: Construye y retorna la bandera
    - `positions` se trata como función, pero es una lista.
    - `message` no se inicializa correctamente.


### Instanciación

Se crea un tablero de 10×10 con 25 minas y se imprime (`reveal_all`). Debido a los errores, la salida será incorrecta.

# Reconstrucción manual del código

## 1. Corrección de firmas de constructores

Los valores por defecto que `pycdc` agrupó incorrectamente en las tuplas deben reasignarse a sus respectivos parámetros.

### Clase `XorLCG`

```python
def __init__(self, seed=0xB83237EC9ED7A, a=0x86F93655538B5, c=0xA46DEB6B4F26A3,
             m=0x8EF15469CABD3BDB4AF73512AF9, mask=0x1219DABD09F7EF):
```

### Clase `Minesweeper`

```python
def __init__(self, rows=8, cols=8, mines=10):
```

## 2. Inicialización del tablero

Según los fragmentos de código recuperados en los métodos `_count_adjacent_mines(self, y, x)` y `_calculate_numbers(self)`, la clase `Minesweeper` utiliza una matriz (almacenada en `self.board`) para representar el estado del juego. Las minas se denotan con el caracter '*'.

El constructor debe:

1. Crear una matriz vacía del tamaño especificado
2. Invocar `_place_mines(self)` para colocar las minas
3. Invocar `_calculate_numbers(self)` para calcular los números adyacentes

## 3. Reconstrucción de `_count_adjacent_mines(self, y, x)`

A partir del código parcial y la lógica esperada, se reconstruye el método que cuenta las minas alrededor de una celda. Asimismo, se puede validar el código reconstruido analizando la sección del bytecode correspondiente a este método.

### Análisis con `pycdas`

```text
118     LOAD_CONST                      3: 0
120     LOAD_FAST                       6: i
122     SWAP                            2
124     COPY                            2
126     COMPARE_OP                      1 (<=)
132     POP_JUMP_FORWARD_IF_FALSE       11 (to 156)
134     LOAD_FAST                       0: self
136     LOAD_ATTR                       1: rows
146     COMPARE_OP                      0 (<)
152     POP_JUMP_FORWARD_IF_FALSE       23 (to 200)
154     JUMP_FORWARD                    2 (to 160)
156     POP_TOP                         
158     JUMP_FORWARD                    20 (to 200)
160     LOAD_CONST                      3: 0
162     LOAD_FAST                       7: j
164     SWAP                            2
166     COPY                            2
168     COMPARE_OP                      1 (<=)
174     POP_JUMP_FORWARD_IF_FALSE       11 (to 198)
176     LOAD_FAST                       0: self
178     LOAD_ATTR                       2: cols
188     COMPARE_OP                      0 (<)
194     POP_JUMP_FORWARD_IF_TRUE        3 (to 202)
196     JUMP_FORWARD                    1 (to 200)
198     POP_TOP                         
200     JUMP_BACKWARD                   67 (to 68)
202     LOAD_FAST                       0: self
204     LOAD_ATTR                       0: board
214     LOAD_FAST                       6: i
216     BINARY_SUBSCR                   
226     LOAD_FAST                       7: j
228     BINARY_SUBSCR                   
238     LOAD_CONST                      1: '*'
240     COMPARE_OP                      2 (==)
246     POP_JUMP_FORWARD_IF_FALSE       5 (to 258)
248     LOAD_FAST                       3: count
250     LOAD_CONST                      5: 1
252     BINARY_OP                       13 (+=)
256     STORE_FAST                      3: count
258     JUMP_BACKWARD                   96 (to 68)
260     JUMP_BACKWARD                   101 (to 60)
262     LOAD_FAST                       3: count
264     RETURN_VALUE
```

### Reconstrucción de `_count_adjacent_mines(self, y, x)`

```python
def _count_adjacent_mines(self, y, x):
    if self.board[y][x] == '*':
      return -1
    
    count = 0
    for y_offset in [-1, 0, 1]:
      for x_offset in [-1, 0, 1]:
        if y_offset == 0 and x_offset == 0:
          continue

        j = x + x_offset
        i = y + y_offset

        if not (0 <= i < self.rows and 0 <= j < self.cols):
          continue

        if self.board[i][j] == '*':
          count += 1
    return count
```

## 4. Corrección de indentaciones

En todos los métodos descompilados, la instrucción final de retorno está mal indentada. Por ejemplo, el método `_calculate_numbers(self)` interrumpe su bucle interno por este detalle.

```python
def _calculate_numbers(self = None):
        for y in range(self.rows):
            for x in range(self.cols):
                mine_count = self._count_adjacent_mines(y, x)
                if mine_count > 0:
                    self.board[y][x] = str(mine_count)
                return None
```

## 5. Reconstrucción de `_place_mines(self)`

El método `_place_mines(self)` debe colocar en `self.mines` minas en posiciones aleatorias. El script debe utilizar el generador `XorLCG` para esta generación pseudoaleatoria.

### Atributo `self.generator`

Al inspeccionar el bytecode correspondiente al constructor de `Minesweeper`, se observa que se instancia `XorLCG` y se almacena el generador como atributo `self.generator`, usando valores específicos para `seed` y `mask`.

```text
4       LOAD_GLOBAL                     1: NULL + XorLCG
16      LOAD_CONST                      1: 0x1B91D8CEF1EFA1
18      LOAD_CONST                      2: 0x1D71D52DDB3FCA
20      KW_NAMES                        3: ('seed', 'mask')
22      PRECALL                         2
26      CALL                            2
36      LOAD_FAST                       0: self
38      STORE_ATTR                      1: generator
```

Estos valores son la semilla y la máscara pasadas al generador. El resto de parámetros `(a, c, m)` deben usar los valores por defecto de `XorLCG`.

### Colocación de minas

Es importante saber cuál de las coordenadas se genera primero. El siguiente extracto de bytecode demuestra que la coordenada `y` se carga antes que la coordenada `x`.

```text
28      LOAD_FAST                       0: self
30      LOAD_ATTR                       1: generator
40      LOAD_METHOD                     2: randint
62      LOAD_CONST                      1: 0
64      LOAD_FAST                       0: self
66      LOAD_ATTR                       3: rows
76      LOAD_CONST                      2: 1
78      BINARY_OP                       10 (-)
82      PRECALL                         2
86      CALL                            2
96      STORE_FAST                      2: y
98      LOAD_FAST                       0: self
100     LOAD_ATTR                       1: generator
110     LOAD_METHOD                     2: randint
132     LOAD_CONST                      1: 0
134     LOAD_FAST                       0: self
136     LOAD_ATTR                       4: cols
146     LOAD_CONST                      2: 1
148     BINARY_OP                       10 (-)
152     PRECALL                         2
156     CALL                            2
```

Con esta información se puede reconstruir el método completo:

```python
def _place_mines(self):
    placed = 0
    while placed < self.mines:
      y = self.generator.randint(0, self.rows - 1)
      x = self.generator.randint(0, self.cols - 1)
      if self.board[y][x] != '*':
        self.board[y][x] = '*'
        placed += 1
```

## 6. Reconstrucción de `get_flag(self)`

Una vez que el tablero se genera correctamente (con minas y números), el método `get_flag(self)` debe recopilar las coordenadas de las celdas que contienen el número '1'. El código original descompilado contenía errores como `xy_hex_codes = positions()`y una función lambda sin cuerpo.

El código original generado por `pycdc` contenía los siguientes errores:

- `xy_hex_codes = positions()`: `positions` es una lista, no una función.
- `message` guarda una función lambda sin cuerpo.

Sin embargo, el nombre de la variable `xy_hex_codes` revela la naturaleza de los valores que almacena: códigos hexadecimales construidos a partir de pares `(y, x)`. Adicionalmente, su inicialización se realiza mediante una comprensión de listas, como se observa en el bytecode:

```text
190     LOAD_CONST                      2: <CODE> <listcomp>
```

En cuanto a la variable `message`, el bytecode indica que se construye utilizando el método `join()` junto con un generador. Esta hipótesis se confirma al analizar el código reconstruido por pycdc, donde aparece un generador basado en `zip(yx_hex_codes, mask)`:

```text
222     LOAD_CONST                      4: ''
224     LOAD_METHOD                     5: join
246     LOAD_CONST                      5: <CODE> <genexpr>
248     MAKE_FUNCTION                   0
250     LOAD_GLOBAL                     13: NULL + zip
262     LOAD_FAST                       4: codes
264     LOAD_FAST                       5: mask
266     PRECALL                         2
270     CALL                            2
280     GET_ITER                        
282     PRECALL                         0
286     CALL                            0
296     PRECALL                         1
300     CALL                            1
310     STORE_FAST                      6: message
```

Con toda esta información, es posible reconstruir el método.

```python
def get_flag(self):
    """
    Necesita parámetros específicos para funcionar.
    """
    positions  = []
    for y in range(self.rows):
        for x in range(self.cols):
            if self.board[y][x] == '1':
                positions.append((y, x))

    yx_hex_codes = [int(f"{y}{x}", 16) for y, x in positions]
    mask = [
      0x52, 0x7E, 0x74, 0x13, 0x72, 0x50, 0x0A, 0x03, 0x72, 0x21,
      0x78, 0x22, 0x60, 0x06, 0x3B, 0x0F, 0x25, 0xE5, 0xB0, 0xFA
    ]
    message = ''.join(
      chr(a ^ b) for a, b
      in zip(yx_hex_codes, mask)
    )
    return f"HL4{{{message}}}"
```

# 7. Consideración de XOR en `XorLCG`

Por último, la descompilación hecha por `pycdc` no incluye la operación XOR como parte de la generación aleatoria; a pesar de que la clase lo considere en su nombre. Analizando el bytecode de cada uno de los métodos de esta clase, se puede notar que el único método que aplica XOR es `next(self)`.

```text
78      LOAD_ATTR                       1: state
88      LOAD_FAST                       0: self
90      LOAD_ATTR                       4: mask
100     BINARY_OP                       25 (^=)
104     SWAP                            2
106     STORE_ATTR                      1: state
116     LOAD_FAST                       0: self
118     LOAD_ATTR                       1: state
```

Entonces, es necesario añadir está instrucción adicional en el método.

```python
def next(self):
        '''
        Gets next random number.
        '''
        self.state = (self.a * self.state + self.c) % self.m
        self.state ^= self.mask
        return self.state
```

# Resultado final

Tras aplicar todas las correcciones descritas en las secciones anteriores, se obtiene un nuevo archivo `minesweeper_reconstruido.py` funcional que:

1. Inicializa el tablero de buscaminas de 10×10 con 25 minas.
2. Coloca las minas utilizando el generador `XorLCG` con la semilla y máscara correctas.
3. Calcula los números adyacentes a cada mina.
4. Imprime el tablero resultante.
5. Genera y muestra la bandera.

# Flag

```text
HL4{Pyc4Ch3A1g0r1ThmLe4k}
```