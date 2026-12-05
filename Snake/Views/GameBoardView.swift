import SwiftUI

/// The playfield. Draws grid, food, snake, and the "tap to start" hint.
struct GameBoardView: View {
    let engine: SnakeEngine

    var body: some View {
        // Square board. The GeometryReader takes the width offered by the parent
        // and we give back a square height via `aspectRatio` on the wrapper.
        GeometryReader { proxy in
            let size = min(proxy.size.width, proxy.size.height)
            let cell = size / CGFloat(engine.columns)

            ZStack(alignment: .topLeading) {
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .fill(Theme.board)

                grid(cell: cell)
                foodView(cell: cell)

                ForEach(Array(engine.snake.enumerated()), id: \.offset) { index, segment in
                    snakeCell(segment, index: index, cell: cell)
                }

                statusHint
            }
            .frame(width: size, height: size)
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .center)
            .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
            .overlay(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .stroke(Theme.boardBorder, lineWidth: 1)
            )
        }
        .aspectRatio(1, contentMode: .fit)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Snake board")
        .accessibilityValue("Score \(engine.score)")
    }

    private func grid(cell: CGFloat) -> some View {
        Canvas { context, _ in
            var path = Path()
            for i in 1..<engine.columns {
                let x = CGFloat(i) * cell
                path.move(to: CGPoint(x: x, y: 0))
                path.addLine(to: CGPoint(x: x, y: CGFloat(engine.rows) * cell))
            }
            for i in 1..<engine.rows {
                let y = CGFloat(i) * cell
                path.move(to: CGPoint(x: 0, y: y))
                path.addLine(to: CGPoint(x: CGFloat(engine.columns) * cell, y: y))
            }
            context.stroke(path, with: .color(Theme.grid), lineWidth: 0.5)
        }
        .allowsHitTesting(false)
    }

    private func foodView(cell: CGFloat) -> some View {
        Circle()
            .fill(Theme.food)
            .overlay(Circle().stroke(Theme.foodGlow, lineWidth: 2))
            .frame(width: cell * 0.66, height: cell * 0.66)
            .position(x: (CGFloat(engine.food.x) + 0.5) * cell,
                      y: (CGFloat(engine.food.y) + 0.5) * cell)
            .shadow(color: Theme.foodGlow.opacity(0.6), radius: cell * 0.5)
            .allowsHitTesting(false)
    }

    private func snakeCell(_ segment: Coordinate, index: Int, cell: CGFloat) -> some View {
        let isHead = index == 0
        let corner = isHead ? cell * 0.34 : cell * 0.22

        return RoundedRectangle(cornerRadius: corner, style: .continuous)
            .fill(isHead ? Theme.head : Theme.body)
            .overlay {
                if isHead {
                    headEyes(cell: cell)
                }
            }
            .frame(width: cell * 0.92, height: cell * 0.92)
            .position(x: (CGFloat(segment.x) + 0.5) * cell,
                      y: (CGFloat(segment.y) + 0.5) * cell)
            .zIndex(isHead ? 1 : 0)
            .allowsHitTesting(false)
    }

    /// Eyes on the leading half of the head, rotated with the travel direction.
    private func headEyes(cell: CGFloat) -> some View {
        let eye = cell * 0.15
        let spread = cell * 0.17

        // The pair is drawn above centre, then rotated about the head's centre,
        // which moves it to the cell edge the snake is heading toward.
        return HStack(spacing: spread) {
            Circle().fill(Theme.eye).frame(width: eye, height: eye)
            Circle().fill(Theme.eye).frame(width: eye, height: eye)
        }
        .offset(y: -cell * 0.17)
        .rotationEffect(.degrees(eyeRotation))
        .frame(width: cell * 0.92, height: cell * 0.92)
    }

    private var eyeRotation: Double {
        // Eyes are authored pointing up (offset by -cell).
        switch engine.direction {
        case .up: return 0
        case .right: return 90
        case .down: return 180
        case .left: return -90
        }
    }

    @ViewBuilder
    private var statusHint: some View {
        if engine.state == .ready {
            label("Swipe or use arrow keys to start",
                  size: 15,
                  weight: .semibold)
        }
    }

    private func label(_ text: String, size: CGFloat, weight: Font.Weight) -> some View {
        Text(text)
            .font(.system(size: size, weight: weight, design: .rounded))
            .foregroundStyle(Theme.hintText)
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background(Theme.hintBackground, in: Capsule())
            .frame(maxWidth: .infinity, maxHeight: .infinity)
    }
}

/// Colours in one place so the board and chrome stay consistent.
enum Theme {
    static let background = Color(red: 0.06, green: 0.08, blue: 0.11)
    static let board = Color(red: 0.10, green: 0.13, blue: 0.17)
    static let boardBorder = Color.white.opacity(0.08)
    static let grid = Color.white.opacity(0.055)
    static let body = Color(red: 0.35, green: 0.90, blue: 0.61)
    static let head = Color(red: 0.55, green: 0.98, blue: 0.76)
    static let eye = Color(red: 0.06, green: 0.10, blue: 0.12)
    static let food = Color(red: 1.00, green: 0.42, blue: 0.44)
    static let foodGlow = Color(red: 1.00, green: 0.60, blue: 0.50)
    static let scoreText = Color.white
    static let mutedText = Color.white.opacity(0.55)
    static let hintText = Color.white.opacity(0.85)
    static let hintBackground = Color.black.opacity(0.45)
    static let accent = Color(red: 0.35, green: 0.90, blue: 0.61)
}
