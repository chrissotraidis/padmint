import XCTest

/// Smoke test: the library opens, and a game's tile opens its page.
/// Set PADMINT_HOLD=seconds to keep the page open for a screenshot.
final class LibraryUITests: XCTestCase {
    func testOpenGamePage() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-boxArt", "off", "-layout", "grid"]
        app.launch()
        let tile = app.buttons["tile-bluewake"]
        XCTAssertTrue(tile.waitForExistence(timeout: 10))
        tile.tap()
        XCTAssertTrue(app.staticTexts["detail-title"].waitForExistence(timeout: 5))
        if let hold = ProcessInfo.processInfo.environment["PADMINT_HOLD"].flatMap(Double.init) {
            Thread.sleep(forTimeInterval: hold)
        }
    }

    /// Swiping the 3D carousel moves to the next game; tapping the front box opens it.
    func testCarouselSwipe() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-boxArt", "off", "-officialTitles", "1", "-layout", "carousel",
                                "-carouselStyle", "boxes", "-sort", "title", "-console", "", "-onlyInstalled", "0"]
        app.launch()
        let title = app.staticTexts["carousel-title"]
        XCTAssertTrue(title.waitForExistence(timeout: 10))
        let first = title.label
        let stage = app.coordinate(withNormalizedOffset: CGVector(dx: 0.75, dy: 0.42))
        stage.press(forDuration: 0.05, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.45, dy: 0.42)))
        let moved = NSPredicate(format: "label != %@", first)
        expectation(for: moved, evaluatedWith: title)
        waitForExpectations(timeout: 5)
        let second = title.label
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.42)).tap()
        let detail = app.staticTexts["detail-title"]
        XCTAssertTrue(detail.waitForExistence(timeout: 5))
        XCTAssertEqual(detail.label, second)
    }

    /// Larger text must leave room for the selected game and its action in landscape.
    func testLandscapeCarouselsWithLargerText() {
        let device = XCUIDevice.shared
        let original = device.orientation
        defer { device.orientation = original == .unknown ? .portrait : original }
        device.orientation = .landscapeLeft

        for style in ["boxes", "flat"] {
            let app = XCUIApplication()
            app.launchArguments += ["-boxArt", "off", "-layout", "carousel", "-carouselStyle", style,
                                    "-console", "", "-onlyInstalled", "1", "-demoInstalled", "bluewake",
                                    "-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryXXL"]
            app.launch()
            let title = app.staticTexts["carousel-title"]
            let play = app.buttons["Play"].firstMatch
            XCTAssertTrue(title.waitForExistence(timeout: 10), style)
            XCTAssertTrue(play.waitForExistence(timeout: 5), style)
            XCTAssertGreaterThan(app.frame.width, app.frame.height, style)
            XCTAssertTrue(app.frame.contains(title.frame), style)
            XCTAssertTrue(app.frame.contains(play.frame), style)
            XCTAssertTrue(play.isHittable, style)
            XCTAssertLessThanOrEqual(title.frame.maxY, play.frame.minY, style)
            title.tap()
            XCTAssertTrue(app.staticTexts["detail-title"].waitForExistence(timeout: 5), style)
            app.terminate()
        }
    }

    /// A game page's console badge goes back to the library, showing that console's games.
    func testConsoleBadgeShowsConsole() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-boxArt", "off", "-layout", "grid", "-onlyInstalled", "0", "-sort", "title"]
        app.launch()
        let all = app.buttons["All consoles"].firstMatch
        XCTAssertTrue(all.waitForExistence(timeout: 10))
        all.tap()
        let tile = app.buttons["tile-bluewake"]
        XCTAssertTrue(tile.waitForExistence(timeout: 10))
        tile.tap()
        let badge = app.buttons["console-badge"]
        XCTAssertTrue(badge.waitForExistence(timeout: 5))
        badge.tap()
        XCTAssertTrue(app.buttons["GameCube"].firstMatch.waitForExistence(timeout: 5))
        XCTAssertFalse(app.staticTexts["detail-title"].exists, "back on the library")
        XCTAssertTrue(app.buttons["GameCube"].firstMatch.isSelected)
        XCTAssertTrue(tile.waitForExistence(timeout: 5))
        all.tap()
    }

    /// With a game controller connected the library has no search field until Search is
    /// pressed, and cancelling removes it again. Skipped when no controller is connected.
    func testSearchFieldOnlyOnRequestWithController() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-boxArt", "off", "-layout", "grid"]
        app.launch()
        XCTAssertTrue(app.buttons["Settings"].firstMatch.waitForExistence(timeout: 10))
        let open = app.navigationBars.buttons["Search"]
        try XCTSkipUnless(open.waitForExistence(timeout: 3), "no game controller connected")
        XCTAssertFalse(app.searchFields.firstMatch.exists, "no text field while a controller is connected")
        open.tap()
        let field = app.searchFields.firstMatch
        XCTAssertTrue(field.waitForExistence(timeout: 5))
        // iPadOS 27 puts the field in the navigation bar without a Cancel button; tapping
        // elsewhere ends the search.
        app.staticTexts.matching(NSPredicate(format: "label CONTAINS 'installed'")).firstMatch.tap()
        XCTAssertTrue(open.waitForExistence(timeout: 5), "Search is back")
        XCTAssertFalse(app.searchFields.firstMatch.exists, "the field is gone again")
    }

    /// A game's page says installed once (the chip), keeps artwork credits in Settings and puts
    /// Choose Cover in its ⋯ menu.
    func testGamePageSaysInstalledOnce() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-boxArt", "off", "-layout", "grid", "-console", "", "-onlyInstalled", "0",
                                "-demoInstalled", "bluewake"]
        app.launch()
        let tile = app.buttons["tile-bluewake"]
        XCTAssertTrue(tile.waitForExistence(timeout: 10))
        tile.tap()
        XCTAssertTrue(app.staticTexts["detail-title"].waitForExistence(timeout: 5))
        XCTAssertEqual(app.staticTexts.matching(NSPredicate(format: "label == 'Installed'")).count, 1)
        XCTAssertFalse(app.staticTexts.matching(NSPredicate(format: "label CONTAINS 'Box art from'")).firstMatch.exists)
        XCTAssertFalse(app.buttons["Choose Cover…"].exists, "no big Choose Cover button")
        app.buttons["game-options"].firstMatch.tap()
        XCTAssertTrue(app.buttons["Choose Cover…"].waitForExistence(timeout: 3), "it's in the ⋯ menu")
    }

    /// The old "When PadMint opens: last game played" setting is ignored: PadMint opens on the library.
    func testOpensOnTheLibraryWhateverWasSaved() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-boxArt", "off", "-layout", "grid", "-startOn", "lastPlayed", "-demoLastPlayed", "vaultpad"]
        app.launch()
        XCTAssertTrue(app.buttons["tile-bluewake"].waitForExistence(timeout: 10))
        XCTAssertFalse(app.staticTexts["detail-title"].exists)
    }
}
