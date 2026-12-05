import Foundation

/// A cell on the board.
struct Coordinate: Hashable {
    var x: Int
    var y: Int
}

/// The four ways the snake can travel.
enum Direction: CaseIterable {
    case up, down, left, right

    var offset: Coordinate {
        switch self {
        case .up: return Coordinate(x: 0, y: -1)
        case .down: return Coordinate(x: 0, y: 1)
        case .left: return Coordinate(x: -1, y: 0)
        case .right: return Coordinate(x: 1, y: 0)
        }
    }

    func isOpposite(of other: Direction) -> Bool {
        switch (self, other) {
        case (.up, .down), (.down, .up), (.left, .right), (.right, .left):
            return true
        default:
            return false
        }
    }
}

/// The rules of Snake, with no UI attached.
///
/// This is a plain value type, so the whole game can be reset by assigning
/// `engine = SnakeEngine()`.
struct SnakeEngine {

    enum State {
        case ready      // waiting for the first move
        case playing    // snake is advancing
        case paused     // temporarily stopped
        case gameOver   // ran into a wall or itself
    }

    // MARK: - Board

    let columns: Int
    let rows: Int

    /// Below 1.0 speeds the snake up, above 1.0 slows it down. Chosen at the menu.
    let speedMultiplier: Double

    // MARK: - Game state

    private(set) var snake: [Coordinate]
    private(set) var direction: Direction
    private(set) var food: Coordinate
    private(set) var score: Int
    private(set) var state: State

    /// Turns queued by the player, so two quick taps in one tick still work.
    private var directionQueue: [Direction]

    // MARK: - Setup

    init(columns: Int = 20, rows: Int = 20, speedMultiplier: Double = 1.0,
         startingFood: Coordinate? = nil) {
        let midX = columns / 2
        let midY = rows / 2
        self.init(columns: columns,
                  rows: rows,
                  snake: [
                    Coordinate(x: midX, y: midY),
                    Coordinate(x: midX - 1, y: midY),
                    Coordinate(x: midX - 2, y: midY)
                  ],
                  direction: .right,
                  speedMultiplier: speedMultiplier,
                  startingFood: startingFood)
    }

    /// Full control over the starting layout. Used by tests and previews.
    init(columns: Int, rows: Int, snake: [Coordinate], direction: Direction,
         speedMultiplier: Double = 1.0, startingFood: Coordinate? = nil) {
        self.columns = max(columns, 8)
        self.rows = max(rows, 8)
        self.speedMultiplier = max(speedMultiplier, 0.4)
        self.snake = snake.isEmpty ? [Coordinate(x: self.columns / 2, y: self.rows / 2)] : snake
        self.direction = direction
        self.score = 0
        self.state = .ready
        self.directionQueue = []
        self.food = startingFood ?? Self.randomFreeCell(columns: self.columns,
                                                        rows: self.rows,
                                                        avoiding: self.snake)
    }

    // MARK: - Derived values

    var head: Coordinate { snake[0] }

    /// Seconds between moves. The snake speeds up as the score grows.
    var tickInterval: TimeInterval {
        max(0.065, (0.17 - Double(score) * 0.0045) * speedMultiplier)
    }

    var isPlaying: Bool { state == .playing }

    var isFullBoard: Bool { snake.count == columns * rows }

    // MARK: - Controls

    mutating func start() {
        guard state == .ready || state == .gameOver else { return }
        state = .playing
    }

    mutating func togglePause() {
        switch state {
        case .playing: state = .paused
        case .paused: state = .playing
        case .ready, .gameOver: break
        }
    }

    /// Queue a turn. Reversing straight back into your own neck is ignored.
    mutating func turn(_ newDirection: Direction) {
        guard state == .playing || state == .ready else { return }

        let reference = directionQueue.last ?? direction
        guard !newDirection.isOpposite(of: reference),
              newDirection != reference else { return }

        if directionQueue.count < 2 {
            directionQueue.append(newDirection)
            if state == .ready { state = .playing }
        }
    }

    // MARK: - One step of the game

    mutating func step() {
        guard state == .playing else { return }

        if !directionQueue.isEmpty {
            let next = directionQueue.removeFirst()
            if !next.isOpposite(of: direction) {
                direction = next
            }
        }

        let newHead = Coordinate(x: head.x + direction.offset.x,
                                 y: head.y + direction.offset.y)

        // Walls end the run. (checked before indexing, since head may be outside
        // the board if a custom layout was supplied)
        guard (0..<columns).contains(newHead.x),
              (0..<rows).contains(newHead.y) else {
            state = .gameOver
            return
        }

        let eats = newHead == food

        // The tail moves out of the way this tick, unless the snake is growing.
        var body = snake
        if !eats, !body.isEmpty { body.removeLast() }

        guard !body.contains(newHead) else {
            state = .gameOver
            return
        }

        snake.insert(newHead, at: 0)
        if eats {
            score += 1
            placeFood()
        } else {
            snake.removeLast()
        }
    }

    // MARK: - Food

    private mutating func placeFood() {
        guard !isFullBoard else {
            state = .gameOver
            return
        }
        food = Self.randomFreeCell(columns: columns, rows: rows, avoiding: snake)
    }

    static func randomFreeCell(columns: Int,
                               rows: Int,
                               avoiding occupied: [Coordinate]) -> Coordinate {
        let taken = Set(occupied)
        var free: [Coordinate] = []
        free.reserveCapacity(columns * rows - taken.count)

        for y in 0..<rows {
            for x in 0..<columns {
                let cell = Coordinate(x: x, y: y)
                if !taken.contains(cell) { free.append(cell) }
            }
        }

        return free.randomElement() ?? Coordinate(x: 0, y: 0)
    }
}
