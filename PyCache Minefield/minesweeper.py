class XorLCG:
  def __init__(self,
               seed: int = 3240413218073978,
               a: int = 2374478664644789,
               c: int = 46282754065639075,
               m: int = 181201392219994983460967699000057,
               mask: int = 5094976845903855) -> None:
    """
    Lineal Congruential Generator:
    X_(n + 1) = (a * X_n + c) (mod m)
    """
    self.state: int = seed
    self.mask: int = mask
    self.a: int = a
    self.c: int = c
    self.m: int = m
  
  def next(self) -> int:
    """
    Gets next random number.
    """
    self.state = (self.a * self.state + self.c) % self.m
    self.state ^= self.mask
    return self.state
  
  def randint(self,
              min_val: int,
              max_val: int) -> int:
    """
    Gets next random integer.
    """
    return min_val + self.next() % (max_val - min_val + 1)

  def random(self) -> float:
    """
    Gets next random float.
    """
    return self.next() / self.m


class Minesweeper:
  """
  Genera un tablero de Buscaminas mediante el
  generador de número pseudoaleatorios XorLCG.
  """

  def __init__(self,
               rows: int = 8,
               cols: int = 8,
               mines: int = 10):
    self.generator = XorLCG(seed=7760184742113185, mask=8287934735925194)

    self.rows: int = rows
    self.cols: int = cols
    self.mines: int = mines

    self.board: list[list[str]] = [
      [' ' for _ in range(cols)]
      for _ in range(rows)
    ]
    self._place_mines()
    self._calculate_numbers()
  
  def _place_mines(self):
    placed: int = 0
    while placed < self.mines:
      y: int = self.generator.randint(0, self.rows - 1)
      x: int = self.generator.randint(0, self.cols - 1)
      if self.board[y][x] != '*':
        self.board[y][x] = '*'
        placed += 1
  
  def _count_adjacent_mines(self,
                            y: int,
                            x: int) -> int:
    if self.board[y][x] == '*':
      return -1
    
    count: int = 0
    for y_offset in [-1, 0, 1]:
      for x_offset in [-1, 0, 1]:
        if y_offset == 0 and x_offset == 0:
          continue

        i, j = y + y_offset, x + x_offset
        if not (0 <= i < self.rows and 0 <= j < self.cols):
          continue

        if self.board[i][j] == '*':
          count += 1
    return count

  def _calculate_numbers(self) -> None:
    for y in range(self.rows):
      for x in range(self.cols):
        mine_count: int = self._count_adjacent_mines(y, x)
        if mine_count > 0:
          self.board[y][x] = str(mine_count)

  def reveal_all(self):
    for row in self.board:
      print(' '.join(row))
  
  def count_numbers(self, num: int) -> int:
    count: int = 0
    for row in self.board:
      for cell in row:
        if not cell.isdigit():
          continue
        if num == int(cell):
          count += 1
    return count
  
  def get_flag(self):
    """
    Necesita parámetros específicos para funcionar.
    """
    positions: list[tuple[int, int]] = []
    for y in range(self.rows):
        for x in range(self.cols):
            if self.board[y][x] == '1':
                positions.append((y, x))

    yx_hex_codes: list[int] = [int(f"{y}{x}", 16) for y, x in positions]
    mask: list[int] = [
      0x52, 0x7E, 0x74, 0x13, 0x72, 0x50, 0x0A, 0x03, 0x72, 0x21,
      0x78, 0x22, 0x60, 0x06, 0x3B, 0x0F, 0x25, 0xE5, 0xB0, 0xFA
    ]
    message: str = ''.join(
      chr(a ^ b) for a, b
      in zip(yx_hex_codes, mask)
    )
    return f"HL4{{{message}}}"

game = Minesweeper(rows=10, cols=10, mines=25)
game.reveal_all()