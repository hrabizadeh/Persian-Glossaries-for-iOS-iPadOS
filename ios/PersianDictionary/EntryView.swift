import SwiftUI

struct EntryView: View {
    let word: Word
    @State private var entry: Entry?

    var body: some View {
        List {
            if let entry {
                Section {
                    ForEach(entry.senses) { SenseRow(sense: $0) }
                    if entry.senses.isEmpty {
                        Text("The source has no meaning for this word.").foregroundStyle(.secondary)
                    }
                }
                if !entry.related.isEmpty {
                    Section("Related Words") {
                        ForEach(entry.related) { related in
                            NavigationLink(related.title, value: related)
                        }
                    }
                }
            }
        }
        .navigationTitle(word.title)
        .task(id: word) { entry = await DictionaryStore.shared.entry(word.id) }
    }
}

private struct SenseRow: View {
    let sense: Sense

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            if let field = sense.field {
                Text(field).font(.caption.weight(.semibold)).foregroundStyle(.secondary)
            }
            Text(sense.text).font(.title3).lineSpacing(6).textSelection(.enabled)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .environment(\.layoutDirection, .rightToLeft)
        .environment(\.locale, Locale(identifier: "fa"))
    }
}
