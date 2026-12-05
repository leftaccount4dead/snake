import SwiftUI

struct GameView: View {
    @StateObject private var viewModel: GameViewModel
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dismiss) private var dismiss
    @FocusState private var keyboardFocused: Bool

    init(difficulty: Difficulty = .classic) {
        _viewModel = StateObject(wrappedValue: GameViewModel(difficulty: difficulty))
    }

    var body: some View {
        ZStack {
            Theme.background.ignoresSafeArea()

            VStack(spacing: 18) {
                header
                scoreBar
                board
                controls
            }
            .padding(.horizontal, 20)
            .padding(.vertical, 12)
            .frame(maxWidth: 560)
            .safeAreaPadding(.bottom, 4)
        }
        .onAppear {
            viewModel.onAppear()
            keyboardFocused = true
        }
        .onDisappear { viewModel.onDisappear() }
        .onChange(of: scenePhase) { _, phase in
            viewModel.onScenePhase(phase)
        }
        .focusable()
        .focused($keyboardFocused)
        .onKeyPress { press in
            switch press.key {
            case .upArrow: viewModel.turn(.up)
            case .downArrow: viewModel.turn(.down)
            case .leftArrow: viewModel.turn(.left)
            case .rightArrow: viewModel.turn(.right)
            case .space: viewModel.playPause()
            default: return .ignored
            }
            return .handled
        }
    }

    // MARK: - Header

    private var header: some View {
        HStack(alignment: .firstTextBaseline) {
            Button {
                dismiss()
            } label: {
                Image(systemName: "chevron.left")
                    .font(.system(size: 15, weight: .bold))
                    .foregroundStyle(Theme.scoreText)
                    .frame(width: 34, height: 34)
                    .background(Theme.board, in: Circle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Back to menu")

            VStack(alignment: .leading, spacing: 2) {
                Text("SNAKE")
                    .font(.system(size: 22, weight: .heavy, design: .rounded))
                    .tracking(3)
                    .foregroundStyle(Theme.scoreText)
                Text(difficultyTitle)
                    .font(.system(size: 11, weight: .medium, design: .rounded))
                    .foregroundStyle(Theme.mutedText)
            }
            .padding(.leading, 4)
            Spacer()
            highScoreBadge
        }
    }

    private var difficultyTitle: String {
        viewModel.difficultyName
    }

    private var highScoreBadge: some View {
        VStack(spacing: 2) {
            Text("BEST")
                .font(.system(size: 10, weight: .bold, design: .rounded))
                .tracking(1.5)
                .foregroundStyle(Theme.mutedText)
            Text("\(viewModel.highScore)")
                .font(.system(size: 20, weight: .bold, design: .rounded))
                .monospacedDigit()
                .foregroundStyle(Theme.accent)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 8)
        .background(Theme.board, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
    }

    // MARK: - Score

    private var scoreBar: some View {
        HStack(spacing: 10) {
            statTile(title: "SCORE", value: "\(viewModel.engine.score)")
            statTile(title: "LENGTH", value: "\(viewModel.engine.snake.count)")
            statTile(title: "SPEED", value: speedLabel)
        }
    }

    private var speedLabel: String {
        let interval = viewModel.engine.tickInterval
        let movesPerSecond = 1 / interval
        return String(format: "%.1fx", movesPerSecond / 6)
    }

    private func statTile(title: String, value: String) -> some View {
        VStack(spacing: 2) {
            Text(title)
                .font(.system(size: 10, weight: .bold, design: .rounded))
                .tracking(1.2)
                .foregroundStyle(Theme.mutedText)
            Text(value)
                .font(.system(size: 18, weight: .bold, design: .rounded))
                .monospacedDigit()
                .foregroundStyle(Theme.scoreText)
                .contentTransition(.numericText())
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 8)
        .background(Theme.board, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
    }

    // MARK: - Board

    private var board: some View {
        GameBoardView(engine: viewModel.engine)
            .overlay { overlayState }
            .gesture(swipeGesture)
            .animation(.easeOut(duration: 0.12), value: viewModel.engine.head)
            .animation(.easeOut(duration: 0.12), value: viewModel.engine.food)
    }

    @ViewBuilder
    private var overlayState: some View {
        switch viewModel.engine.state {
        case .gameOver:
            gameOverCard
                .transition(.opacity.combined(with: .scale(scale: 0.94)))
        case .paused:
            infoCard(title: "Paused", message: "Tap Resume to keep going.")
        default:
            EmptyView()
        }
    }

    private var gameOverCard: some View {
        VStack(spacing: 12) {
            Text("Game Over")
                .font(.system(size: 26, weight: .heavy, design: .rounded))
                .foregroundStyle(Theme.scoreText)
            Text(scoreSummary)
                .font(.system(size: 14, weight: .medium, design: .rounded))
                .foregroundStyle(Theme.mutedText)
                .multilineTextAlignment(.center)
            primaryButton("Play Again", systemImage: "arrow.clockwise") {
                viewModel.restart()
            }
        }
        .padding(24)
        .frame(maxWidth: 300)
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 20, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 20, style: .continuous)
                .stroke(Color.white.opacity(0.12), lineWidth: 1)
        )
    }

    private var scoreSummary: String {
        let score = viewModel.engine.score
        if score == 0 { return "No apples this time. Swipe to try again." }
        if score >= viewModel.highScore { return "New best score: \(score) apples!" }
        return "You ate \(score) apples. Best is \(viewModel.highScore)."
    }

    private func infoCard(title: String, message: String) -> some View {
        VStack(spacing: 6) {
            Text(title)
                .font(.system(size: 22, weight: .heavy, design: .rounded))
                .foregroundStyle(Theme.scoreText)
            Text(message)
                .font(.system(size: 13, weight: .medium, design: .rounded))
                .foregroundStyle(Theme.mutedText)
        }
        .padding(22)
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
    }

    // MARK: - Controls

    private var controls: some View {
        HStack(spacing: 12) {
            primaryButton(playPauseTitle, systemImage: playPauseIcon) {
                viewModel.playPause()
            }
            button("Restart", systemImage: "arrow.counterclockwise") {
                viewModel.restart()
            }
        }
    }

    private var playPauseTitle: String {
        switch viewModel.engine.state {
        case .playing: return "Pause"
        case .paused: return "Resume"
        case .ready: return "Start"
        case .gameOver: return "Play Again"
        }
    }

    private var playPauseIcon: String {
        switch viewModel.engine.state {
        case .playing: return "pause.fill"
        case .paused, .ready: return "play.fill"
        case .gameOver: return "arrow.clockwise"
        }
    }

    private func primaryButton(_ title: String,
                               systemImage: String,
                               action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Label(title, systemImage: systemImage)
                .font(.system(size: 16, weight: .bold, design: .rounded))
                .frame(maxWidth: .infinity)
                .padding(.vertical, 13)
        }
        .buttonStyle(.plain)
        .foregroundStyle(Theme.background)
        .background(Theme.accent, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
    }

    private func button(_ title: String,
                        systemImage: String,
                        action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Label(title, systemImage: systemImage)
                .font(.system(size: 16, weight: .semibold, design: .rounded))
                .frame(maxWidth: .infinity)
                .padding(.vertical, 13)
        }
        .buttonStyle(.plain)
        .foregroundStyle(Theme.scoreText)
        .background(Theme.board, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .stroke(Color.white.opacity(0.10), lineWidth: 1)
        )
    }

    // MARK: - Swipe

    private var swipeGesture: some Gesture {
        DragGesture(minimumDistance: 18)
            .onEnded { value in
                let dx = value.translation.width
                let dy = value.translation.height

                if abs(dx) > abs(dy) {
                    viewModel.turn(dx > 0 ? .right : .left)
                } else {
                    viewModel.turn(dy > 0 ? .down : .up)
                }
            }
    }
}

#Preview {
    GameView()
}
