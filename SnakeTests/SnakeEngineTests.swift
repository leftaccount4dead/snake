import XCTest
@testable import Snake

final class SnakeEngineTests: XCTestCase {

    // The default 20x20 board puts the head at (10, 10) moving right.
    private let head = Coordinate(x: 10, y: 10)

    func testInitialStateIsReadyWithThreeSegments() {
        let engine = SnakeEngine(columns: 20, rows: 20)
        XCTAssertEqual(engine.state, .ready)
        XCTAssertEqual(engine.snake.count, 3)
        XCTAssertEqual(engine.score, 0)
        XCTAssertFalse(engine.snake.contains(engine.food), "food must not spawn inside the snake")
        XCTAssertTrue((0..<engine.columns).contains(engine.food.x))
        XCTAssertTrue((0..<engine.rows).contains(engine.food.y))
    }

    func testDoesNotMoveBeforeStart() {
        var engine = SnakeEngine(columns: 20, rows: 20)
        let before = engine.snake
        engine.step()
        XCTAssertEqual(engine.snake, before)
        XCTAssertEqual(engine.state, .ready)
    }

    func testReverseTurnIsRejected() {
        var engine = SnakeEngine(columns: 20, rows: 20)
        engine.start()
        engine.turn(.left) // moving right: this would reverse into the neck
        engine.step()
        XCTAssertEqual(engine.direction, .right)
        XCTAssertEqual(engine.head, Coordinate(x: head.x + 1, y: head.y))
    }

    func testTwoQueuedTurnsApplyOnConsecutiveTicks() {
        var engine = SnakeEngine(columns: 20, rows: 20)
        engine.start()
        engine.turn(.up)
        engine.turn(.left)
        engine.step()
        XCTAssertEqual(engine.direction, .up)
        XCTAssertEqual(engine.head, Coordinate(x: head.x, y: head.y - 1))
        engine.step()
        XCTAssertEqual(engine.direction, .left)
    }

    func testHittingTheWallEndsTheGame() {
        var engine = SnakeEngine(columns: 10, rows: 10)
        engine.start()
        for _ in 0..<10 { engine.step() }
        XCTAssertEqual(engine.state, .gameOver)
    }

    func testEatingGrowsTheSnakeAndScores() {
        // Plant food directly ahead of the starting head.
        var engine = SnakeEngine(columns: 20, rows: 20,
                                 startingFood: Coordinate(x: head.x + 1, y: head.y))
        engine.start()
        let startLength = engine.snake.count

        engine.step()

        XCTAssertEqual(engine.score, 1)
        XCTAssertEqual(engine.snake.count, startLength + 1)
        XCTAssertEqual(engine.snake.first, Coordinate(x: head.x + 1, y: head.y))
        XCTAssertFalse(engine.snake.contains(engine.food), "new food must be free")
        XCTAssertEqual(Set(engine.snake).count, engine.snake.count)
    }

    func testEatingAfterATurnWorks() {
        var engine = SnakeEngine(columns: 20, rows: 20,
                                 startingFood: Coordinate(x: head.x, y: head.y - 1))
        engine.start()
        engine.turn(.up)
        engine.step()
        XCTAssertEqual(engine.score, 1)
    }

    func testSelfCollisionEndsTheGame() {
        // A loop that is being closed: the final "down" lands on its own tail region.
        var engine = SnakeEngine(
            columns: 10, rows: 10,
            snake: [Coordinate(x: 4, y: 4),
                    Coordinate(x: 3, y: 4),
                    Coordinate(x: 2, y: 4),
                    Coordinate(x: 1, y: 4),
                    Coordinate(x: 1, y: 3),
                    Coordinate(x: 1, y: 2),
                    Coordinate(x: 2, y: 2),
                    Coordinate(x: 3, y: 2)],
            direction: .up,
            startingFood: Coordinate(x: 0, y: 9)
        )
        engine.start()

        engine.step()          // head (4,3)
        engine.turn(.left)
        engine.step()          // head (3,3)
        engine.turn(.down)
        engine.step()          // (3,4) is still body -> collision

        XCTAssertEqual(engine.state, .gameOver)
    }

    func testMovingIntoVacatedTailCellIsLegal() {
        // Head (3,3) turns up into (3,2) — the tail is leaving that cell this tick.
        var engine = SnakeEngine(
            columns: 10, rows: 10,
            snake: [Coordinate(x: 3, y: 3),
                    Coordinate(x: 2, y: 3),
                    Coordinate(x: 2, y: 2),
                    Coordinate(x: 3, y: 2)],
            direction: .up,
            startingFood: Coordinate(x: 0, y: 9)
        )
        engine.start()
        engine.step()

        XCTAssertEqual(engine.state, .playing)
        XCTAssertEqual(engine.head, Coordinate(x: 3, y: 2))
        XCTAssertEqual(engine.snake.count, 4)
    }

    func testMovingIntoBodyEndsTheGame() {
        // A head that is not at the front of its own body; (3,4) is body.
        var engine = SnakeEngine(
            columns: 10, rows: 10,
            snake: [Coordinate(x: 3, y: 3),
                    Coordinate(x: 3, y: 4),
                    Coordinate(x: 4, y: 4),
                    Coordinate(x: 4, y: 3)],
            direction: .down,
            startingFood: Coordinate(x: 0, y: 9)
        )
        engine.start()
        engine.step()
        XCTAssertEqual(engine.state, .gameOver)
    }

    func testInitializerClampsTinyBoards() {
        let engine = SnakeEngine(columns: 2, rows: 3)
        XCTAssertEqual(engine.columns, 8)
        XCTAssertEqual(engine.rows, 8)
    }

    func testSnakeNeverOverlapsDuringLongPlay() {
        var engine = SnakeEngine(columns: 18, rows: 18)
        engine.start()

        let turns: [Direction] = [.up, .down, .left, .right]
        for step in 0..<400 {
            if engine.state != .playing { break }
            engine.turn(turns[step % turns.count])
            engine.step()

            XCTAssertEqual(Set(engine.snake).count, engine.snake.count,
                           "snake overlaps itself at step \(step)")
            for segment in engine.snake {
                XCTAssertTrue((0..<engine.columns).contains(segment.x))
                XCTAssertTrue((0..<engine.rows).contains(segment.y))
            }
        }
    }

    func testPauseFreezesTheSnake() {
        var engine = SnakeEngine(columns: 20, rows: 20)
        engine.start()
        engine.togglePause()
        let before = engine.snake
        engine.step()
        XCTAssertEqual(engine.state, .paused)
        XCTAssertEqual(engine.snake, before)
    }

    func testSpeedIncreasesWithScore() {
        var engine = SnakeEngine(columns: 20, rows: 20,
                                 startingFood: Coordinate(x: head.x + 1, y: head.y))
        let initial = engine.tickInterval
        engine.start()
        engine.step()
        XCTAssertEqual(engine.score, 1)
        XCTAssertLessThan(engine.tickInterval, initial)
    }

    func testDifficultyChangesStartingInterval() {
        let easy = SnakeEngine(columns: 14, rows: 14, speedMultiplier: 1.35)
        let expert = SnakeEngine(columns: 24, rows: 24, speedMultiplier: 0.78)
        XCTAssertGreaterThan(easy.tickInterval, expert.tickInterval)
    }

    func testFoodIsNeverPlacedOnTheSnake() {
        for _ in 0..<50 {
            let engine = SnakeEngine(columns: 12, rows: 12)
            XCTAssertFalse(engine.snake.contains(engine.food))
        }
    }
}
