import SwiftUI

/// Difficulty is just a board-size / starting-speed choice. It is stored so the
/// app remembers it between launches.
enum Difficulty: String, CaseIterable, Identifiable {
    case easy, classic, expert

    var id: String { rawValue }

    var title: String {
        switch self {
        case .easy: return "Easy"
        case .classic: return "Classic"
        case .expert: return "Expert"
        }
    }

    var detail: String {
        switch self {
        case .easy: return "Small board, forgiving pace"
        case .classic: return "The original 18 × 18 grid"
        case .expert: return "Big board, faster snake"
        }
    }

    var boardSize: Int {
        switch self {
        case .easy: return 14
        case .classic: return 18
        case .expert: return 24
        }
    }

    var speedMultiplier: Double {
        switch self {
        case .easy: return 1.35
        case .classic: return 1.0
        case .expert: return 0.78
        }
    }

    var symbol: String {
        switch self {
        case .easy: return "leaf.fill"
        case .classic: return "square.grid.3x3.fill"
        case .expert: return "bolt.fill"
        }
    }
}

struct MenuView: View {
    @AppStorage("snake.difficulty") private var difficultyRaw = Difficulty.classic.rawValue
    @AppStorage("snake.highScore") private var highScore = 0

    @State private var showGame = false

    private var difficulty: Difficulty {
        Difficulty(rawValue: difficultyRaw) ?? .classic
    }

    var body: some View {
        NavigationStack {
            ZStack {
                Theme.background.ignoresSafeArea()

                ScrollView {
                    VStack(spacing: 26) {
                        mascot
                        titleBlock
                        bestScore
                        difficultyPicker
                        playButton
                        rules
                    }
                    .padding(.horizontal, 22)
                    .padding(.vertical, 28)
                    .frame(maxWidth: 560)
                    .frame(maxWidth: .infinity)
                }
            }
            .toolbar(.hidden, for: .navigationBar)
            .fullScreenCover(isPresented: $showGame) {
                GameView(difficulty: difficulty)
            }
        }
    }

    // MARK: - Sections

    private var mascot: some View {
        ZStack {
            Circle()
                .fill(Theme.board)
                .frame(width: 132, height: 132)
            Circle()
                .stroke(Theme.accent.opacity(0.35), lineWidth: 2)
                .frame(width: 132, height: 132)

            HStack(spacing: 12) {
                ForEach(0..<3, id: \.self) { index in
                    RoundedRectangle(cornerRadius: 9, style: .continuous)
                        .fill(index == 0 ? Theme.head : Theme.body)
                        .frame(width: 24, height: 24)
                }
            }
            .offset(y: 6)
            .overlay(alignment: .topTrailing) {
                Circle()
                    .fill(Theme.food)
                    .frame(width: 14, height: 14)
                    .offset(x: 8, y: -12)
            }
        }
        .padding(.top, 8)
    }

    private var titleBlock: some View {
        VStack(spacing: 6) {
            Text("SNAKE")
                .font(.system(size: 44, weight: .heavy, design: .rounded))
                .tracking(6)
                .foregroundStyle(Theme.scoreText)
            Text("A tiny SwiftUI game for your first iOS build")
                .font(.system(size: 14, weight: .medium, design: .rounded))
                .foregroundStyle(Theme.mutedText)
                .multilineTextAlignment(.center)
        }
    }

    private var bestScore: some View {
        HStack(spacing: 8) {
            Image(systemName: "trophy.fill")
                .foregroundStyle(Theme.foodGlow)
            Text("Best score")
                .foregroundStyle(Theme.mutedText)
            Text("\(highScore)")
                .fontWeight(.bold)
                .monospacedDigit()
                .foregroundStyle(Theme.scoreText)
        }
        .font(.system(size: 15, weight: .medium, design: .rounded))
        .padding(.horizontal, 16)
        .padding(.vertical, 10)
        .background(Theme.board, in: Capsule())
    }

    private var difficultyPicker: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("DIFFICULTY")
                .font(.system(size: 11, weight: .bold, design: .rounded))
                .tracking(1.6)
                .foregroundStyle(Theme.mutedText)

            ForEach(Difficulty.allCases) { option in
                Button {
                    difficultyRaw = option.rawValue
                } label: {
                    HStack(spacing: 14) {
                        Image(systemName: option.symbol)
                            .font(.system(size: 16, weight: .semibold))
                            .frame(width: 34, height: 34)
                            .background(Theme.background.opacity(0.6),
                                        in: RoundedRectangle(cornerRadius: 10, style: .continuous))

                        VStack(alignment: .leading, spacing: 2) {
                            Text(option.title)
                                .font(.system(size: 16, weight: .bold, design: .rounded))
                                .foregroundStyle(Theme.scoreText)
                            Text(option.detail)
                                .font(.system(size: 12, weight: .medium, design: .rounded))
                                .foregroundStyle(Theme.mutedText)
                        }

                        Spacer()

                        Image(systemName: option == difficulty ? "checkmark.circle.fill" : "circle")
                            .foregroundStyle(option == difficulty ? Theme.accent : Theme.mutedText)
                    }
                    .padding(12)
                    .background(Theme.board, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 16, style: .continuous)
                            .stroke(option == difficulty ? Theme.accent.opacity(0.7) : .clear,
                                    lineWidth: 1.5)
                    )
                }
                .buttonStyle(.plain)
                .accessibilityAddTraits(option == difficulty ? [.isSelected] : [])
            }
        }
    }

    private var playButton: some View {
        Button {
            showGame = true
        } label: {
            HStack(spacing: 10) {
                Image(systemName: "play.fill")
                Text("Play")
                    .font(.system(size: 19, weight: .heavy, design: .rounded))
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 16)
            .foregroundStyle(Theme.background)
            .background(Theme.accent, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        }
        .buttonStyle(.plain)
    }

    private var rules: some View {
        VStack(alignment: .leading, spacing: 8) {
            rule("swipe.left.fill", "Swipe on the board to steer.")
            rule("apple.logo", "Eat apples to grow and speed up.")
            rule("xmark.octagon.fill", "Walls and your own tail end the run.")
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Theme.board.opacity(0.6), in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    private func rule(_ symbol: String, _ text: String) -> some View {
        HStack(spacing: 10) {
            Image(systemName: symbol)
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(Theme.accent)
                .frame(width: 18)
            Text(text)
                .font(.system(size: 13, weight: .medium, design: .rounded))
                .foregroundStyle(Theme.mutedText)
        }
    }
}

#Preview {
    MenuView()
}
