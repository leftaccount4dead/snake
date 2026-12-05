# Snake — my first iOS app

[![iOS](https://github.com/leftaccount4dead/snake/actions/workflows/ios.yml/badge.svg)](https://github.com/leftaccount4dead/snake/actions/workflows/ios.yml)

A small, complete Snake game written in **SwiftUI** for iOS 17+.
No third-party dependencies, no storyboards: just Swift, one test target, and a
shared Xcode scheme. CI builds the app and runs the 16 engine tests on an iOS
simulator with every push.

![App icon](Snake/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png)

## What's in the box

| Folder | Purpose |
| --- | --- |
| `Snake/Game/SnakeEngine.swift` | The rules: movement, growth, collisions, scoring, speed. Pure Swift value types, no UI. |
| `Snake/Game/GameViewModel.swift` | Glue layer: drives the game clock, remembers the high score, handles pausing. |
| `Snake/Views/` | SwiftUI screens: menu, game, board rendering. |
| `SnakeTests/` | Unit tests for the engine rules. |
| `tools/` | Scripts used to generate/validate the project and the app icon. |

## Run it

1. Open `Snake.xcodeproj` in **Xcode 15 or newer**.
2. Select the **Snake** scheme and an iPhone simulator.
3. Press **⌘R**.

On a real device, pick your Apple ID under
*Signing & Capabilities → Team*, and change the bundle identifier from
`com.example.snakegame` to something unique (e.g. `com.yourname.snake`).

## Play

- **Swipe** anywhere on the board to steer. Arrow keys work in the simulator.
- Eat red apples to grow. Each apple makes the snake a little faster.
- Hitting a wall or your own body ends the run.
- Best score is saved between launches.
- Pick a difficulty on the menu: Easy (14×14, slower), Classic (18×18),
  Expert (24×24, faster).

## Tests

```bash
xcodebuild test \
  -project Snake.xcodeproj \
  -scheme Snake \
  -destination 'platform=iOS Simulator,name=iPhone 15'
```

The same suite runs automatically on GitHub Actions (see
`.github/workflows/ios.yml`).

`tools/engine_reference.py` is a line-by-line Python port of the engine. It runs
the same scenarios as the Swift tests, which makes it possible to check the
rules on a machine without Xcode:

```bash
python3 tools/engine_reference.py
```

## Regenerating the Xcode project

`Snake.xcodeproj` is checked in and works as-is. If you add or rename Swift
files, add them to `tools/generate_project.py` and run:

```bash
python3 tools/generate_project.py   # rewrites project.pbxproj + shared scheme
python3 tools/check_project.py      # verifies IDs, refs, and files on disk
```

## Next steps

Ideas if you want to keep going:

- Sound effects with `AVFoundation` (a short "crunch" when eating).
- A pause button in the navigation bar and a proper Settings screen.
- SpriteKit rendering if you later want smooth per-frame animation.
- Game Center leaderboards for the high score.
