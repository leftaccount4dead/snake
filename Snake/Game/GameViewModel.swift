import SwiftUI
import Combine

/// Connects `SnakeEngine` to SwiftUI: owns the clock, the high score, and pauses.
@MainActor
final class GameViewModel: ObservableObject {

    // MARK: - Published state (views read these)

    @Published private(set) var engine: SnakeEngine
    @Published private(set) var highScore: Int

    var difficultyName: String { difficulty.title }

    // MARK: - Private

    private var timer: Timer?
    private let highScoreKey = "snake.highScore"
    private let defaults: UserDefaults
    private let difficulty: Difficulty

    // MARK: - Setup

    init(difficulty: Difficulty = .classic, defaults: UserDefaults = .standard) {
        self.difficulty = difficulty
        self.defaults = defaults
        self.engine = SnakeEngine(columns: difficulty.boardSize,
                                  rows: difficulty.boardSize,
                                  speedMultiplier: difficulty.speedMultiplier)
        self.highScore = defaults.integer(forKey: highScoreKey)
    }

    // MARK: - Lifecycle

    func onAppear() {
        if engine.state == .gameOver { restart() }
    }

    func onDisappear() {
        stopTimer()
    }

    func onScenePhase(_ phase: ScenePhase) {
        switch phase {
        case .active:
            startTimerIfNeeded()
        case .inactive, .background:
            pauseIfPlaying()
            stopTimer()
        @unknown default:
            break
        }
    }

    // MARK: - Player actions

    func restart() {
        engine = makeFreshEngine()
        stopTimer()
    }

    /// Start, pause, or resume. One button covers all three states.
    func playPause() {
        switch engine.state {
        case .gameOver:
            restart()
        case .playing:
            engine.togglePause()
            stopTimer()
        case .paused:
            engine.togglePause()
            startTimerIfNeeded()
        case .ready:
            engine.start()
            startTimerIfNeeded()
        }
    }

    func turn(_ direction: Direction) {
        let wasReady = engine.state == .ready
        engine.turn(direction)

        // Moving from the start screen begins play immediately.
        if wasReady && engine.isPlaying {
            startTimerIfNeeded()
        }
    }

    // MARK: - Clock

    private func startTimerIfNeeded() {
        guard engine.isPlaying, timer == nil else { return }
        scheduleNextTick()
    }

    /// One-shot timers re-armed after every step, so the snake picks up the
    /// faster interval immediately after eating.
    private func scheduleNextTick() {
        let interval = engine.tickInterval
        let timer = Timer(timeInterval: interval, repeats: false) { [weak self] _ in
            Task { @MainActor in self?.tick() }
        }
        timer.tolerance = interval * 0.05
        RunLoop.main.add(timer, forMode: .common)
        self.timer = timer
    }

    private func stopTimer() {
        timer?.invalidate()
        timer = nil
    }

    private func tick() {
        timer = nil
        guard engine.isPlaying else { return }

        engine.step()

        if engine.state == .gameOver {
            saveHighScoreIfNeeded()
        } else {
            scheduleNextTick()
        }
    }

    // MARK: - Helpers

    private func pauseIfPlaying() {
        if engine.isPlaying { engine.togglePause() }
    }

    private func saveHighScoreIfNeeded() {
        guard engine.score > highScore else { return }
        highScore = engine.score
        defaults.set(highScore, forKey: highScoreKey)
    }

    private func makeFreshEngine() -> SnakeEngine {
        SnakeEngine(columns: difficulty.boardSize,
                    rows: difficulty.boardSize,
                    speedMultiplier: difficulty.speedMultiplier)
    }
}
