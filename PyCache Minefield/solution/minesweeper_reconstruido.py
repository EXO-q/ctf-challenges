
class XorLCG:
    
    def __init__(self,
                 seed = 0xB83237EC9ED7A,
                 a = 0x86F93655538B5,
                 c = 0xA46DEB6B4F26A3,
                 m = 0x8EF15469CABD3BDB4AF73512AF9,
                 mask = 0x1219DABD09F7EF):
        '''
        Lineal Congruential Generator:
        X_(n + 1) = (a * X_n + c) (mod m)
        '''
        self.state = seed
        self.mask = mask
        self.a = a
        self.c = c
        self.m = m
    
    def next(self):
        '''
        Gets next random number.
        '''
        self.state = (self.a * self.state + self.c) % self.m
        self.state ^= self.mask
        return self.state

    def randint(self, min_val, max_val):
        '''
        Gets next random integer.
        '''
        return min_val + self.next() % ((max_val - min_val) + 1)
    
    def random(self):
        '''
        Gets next random float.
        '''
        return self.next() / self.m


class Minesweeper:
    '''
    Genera un tablero de Buscaminas mediante el
    generador de número pseudoaleatorios XorLCG.
    '''
    
    def __init__(self, rows = 8, cols = 8, mines = 10):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.board = [[' ' for _ in range(cols)] for _ in range(rows)]
        self.generator = XorLCG(seed = 0x1B91D8CEF1EFA1, mask = 0x1D71D52DDB3FCA)
        self._place_mines()
        self._calculate_numbers()
    
    def _place_mines(self):
        placed = 0
        while placed < self.mines:
            y = self.generator.randint(0, self.rows - 1)
            x = self.generator.randint(0, self.cols - 1)
            if self.board[y][x] != '*':
                self.board[y][x] = '*'
                placed += 1
    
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
    
    def _calculate_numbers(self):
        for y in range(self.rows):
            for x in range(self.cols):
                mine_count = self._count_adjacent_mines(y, x)
                if mine_count > 0:
                    self.board[y][x] = str(mine_count)
    
    def reveal_all(self):
        for row in self.board:
            print(' '.join(row))

    def count_numbers(self, num):
        count = 0
        for row in self.board:
            for cell in row:
                if not cell.isdigit():
                    continue
                if num == int(cell):
                    count += 1
        return count
    
    def get_flag(self):
        '''
    Necesita parámetros específicos para funcionar.
    '''
        positions = []
        for y in range(self.rows):
            for x in range(self.cols):
                if self.board[y][x] == '1':
                    positions.append((y, x))
        yx_hex_codes = [int(f"{y}{x}", 16) for y, x in positions]
        mask = [
            82,
            126,
            116,
            19,
            114,
            80,
            10,
            3,
            114,
            33,
            120,
            34,
            96,
            6,
            59,
            15,
            37,
            229,
            176,
            250]
        message = ''.join(
            chr(a ^ b) for a, b
            in zip(yx_hex_codes, mask)
        )
        return f"HL4{{{message}}}"


game = Minesweeper(rows = 10, cols = 10, mines = 25)
game.reveal_all()
print(game.get_flag())