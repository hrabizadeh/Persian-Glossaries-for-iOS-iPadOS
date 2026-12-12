import Foundation
import SQLite3

struct Word: Identifiable, Hashable, Sendable {
    let id: Int
    let title: String
}

struct Sense: Identifiable, Sendable {
    let id: Int
    let field: String?
    let text: String
}

struct Entry: Sendable {
    let senses: [Sense]
    let related: [Word]
}

/// Read-only access to the bundled dictionary.
actor DictionaryStore {
    static let shared = DictionaryStore()

    private let database: OpaquePointer

    init() {
        var handle: OpaquePointer?
        guard let path = Bundle.main.path(forResource: "dictionary", ofType: "sqlite"),
              sqlite3_open_v2(path, &handle, SQLITE_OPEN_READONLY, nil) == SQLITE_OK,
              let handle
        else { fatalError("dictionary.sqlite is missing from the app; run `make ios-db`") }
        database = handle
    }

    /// Words whose English title or one of whose Persian meanings starts with `query`.
    func search(_ query: String, limit: Int = 200) -> [Word] {
        let key = fold(query)
        guard !key.isEmpty else { return [] }
        let range: [Any] = [key, key + "\u{10FFFF}", limit]
        let titles = words("""
            SELECT id, title FROM entry WHERE key >= ? AND key < ?
            ORDER BY key, title LIMIT ?
            """, range)
        let meanings = words("""
            SELECT entry.id, entry.title FROM meaning JOIN entry ON entry.id = meaning.entry_id
            WHERE meaning.key >= ? AND meaning.key < ?
            ORDER BY meaning.key, length(entry.title), entry.id LIMIT ?
            """, range)
        var seen = Set<Int>()
        return (titles + meanings).filter { seen.insert($0.id).inserted }
    }

    func entry(_ id: Int) -> Entry {
        Entry(
            senses: rows("SELECT id, field, text FROM sense WHERE entry_id = ? ORDER BY id", [id]) {
                Sense(id: integer($0, 0), field: text($0, 1), text: text($0, 2) ?? "")
            },
            related: words("""
                SELECT entry.id, entry.title FROM related JOIN entry ON entry.id = related.target_id
                WHERE related.entry_id = ? ORDER BY related.position
                """, [id])
        )
    }

    /// Every title with its stored search key, for the test that compares both `fold`s.
    func titlesAndKeys() -> [(title: String, key: String)] {
        rows("SELECT title, key FROM entry", []) { (text($0, 0) ?? "", text($0, 1) ?? "") }
    }

    private func words(_ sql: String, _ values: [Any]) -> [Word] {
        rows(sql, values) { Word(id: integer($0, 0), title: text($0, 1) ?? "") }
    }

    private func rows<Row>(_ sql: String, _ values: [Any], _ read: (OpaquePointer) -> Row) -> [Row] {
        var prepared: OpaquePointer?
        guard sqlite3_prepare_v2(database, sql, -1, &prepared, nil) == SQLITE_OK, let statement = prepared
        else { fatalError(String(cString: sqlite3_errmsg(database))) }
        defer { sqlite3_finalize(statement) }

        let transient = unsafeBitCast(-1, to: sqlite3_destructor_type.self)
        for (index, value) in values.enumerated() {
            if let number = value as? Int {
                sqlite3_bind_int64(statement, Int32(index + 1), Int64(number))
            } else if let string = value as? String {
                sqlite3_bind_text(statement, Int32(index + 1), string, -1, transient)
            }
        }

        var result: [Row] = []
        while sqlite3_step(statement) == SQLITE_ROW { result.append(read(statement)) }
        return result
    }
}

private func integer(_ statement: OpaquePointer, _ column: Int32) -> Int {
    Int(sqlite3_column_int64(statement, column))
}

private func text(_ statement: OpaquePointer, _ column: Int32) -> String? {
    sqlite3_column_text(statement, column).map { String(cString: $0) }
}
