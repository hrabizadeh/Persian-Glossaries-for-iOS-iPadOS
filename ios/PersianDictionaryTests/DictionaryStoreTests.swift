import Testing
@testable import PersianDictionary

struct DictionaryStoreTests {
    private let store = DictionaryStore.shared

    @Test func searchKeysMatchTheDatabase() async {
        let titles = await store.titlesAndKeys()
        #expect(titles.count > 150_000)
        #expect(titles.filter { fold($0.title) != $0.key }.isEmpty)
    }

    @Test func findsEnglishWordsIgnoringCaseAndPunctuation() async {
        #expect(await store.search("LIFE ").first?.title == "life")
        #expect(await store.search("life boat").contains { $0.title == "life-boat" })
    }

    @Test func findsPersianMeaningsInEitherSpelling() async {
        #expect(await store.search("آماده").contains { $0.title == "ready" })
        #expect(await store.search("كتاب") == store.search("کتاب"))
    }

    @Test func returnsNothingForEmptyOrUnknownQueries() async {
        #expect(await store.search("  ").isEmpty)
        #expect(await store.search("zzzzzz").isEmpty)
    }

    @Test func loadsMeaningsAndRelatedWords() async throws {
        let life = try #require(await store.search("life").first)
        let entry = await store.entry(life.id)
        #expect(entry.senses.first?.text.contains("حیات") == true)
        #expect(entry.related.contains { $0.title == "average life" })
    }
}
