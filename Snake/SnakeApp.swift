import SwiftUI

@main
struct SnakeApp: App {
    var body: some Scene {
        WindowGroup {
            MenuView()
                .preferredColorScheme(.dark)
                .statusBarHidden(false)
        }
    }
}
