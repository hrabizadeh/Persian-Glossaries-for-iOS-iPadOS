import XCTest

final class SearchUITests: XCTestCase {
    @MainActor
    func testSearchOpenEntryAndFollowRelatedWord() {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launch()

        let search = app.searchFields.firstMatch
        XCTAssertTrue(search.waitForExistence(timeout: 30))
        capture("1-start")

        search.tap()
        search.typeText("life")
        let result = app.staticTexts["life"].firstMatch
        XCTAssertTrue(result.waitForExistence(timeout: 10))
        capture("2-results")

        result.tap()
        XCTAssertTrue(app.navigationBars["life"].waitForExistence(timeout: 10))
        let meaning = app.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "حیات")).firstMatch
        XCTAssertTrue(meaning.waitForExistence(timeout: 10))
        capture("3-entry")

        app.staticTexts["a life of misery"].firstMatch.tap()
        XCTAssertTrue(app.navigationBars["a life of misery"].waitForExistence(timeout: 10))
        capture("4-related")
    }

    @MainActor
    private func capture(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
