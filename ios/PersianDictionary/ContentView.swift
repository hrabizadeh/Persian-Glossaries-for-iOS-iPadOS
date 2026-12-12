import SwiftUI

struct ContentView: View {
    @State private var query = ""
    @State private var results: [Word] = []
    @State private var searchedQuery = ""
    @State private var selection: Word?
    @State private var path: [Word] = []
    @State private var showsAbout = false

    var body: some View {
        NavigationSplitView {
            List(results, selection: $selection) { word in
                NavigationLink(value: word) { Text(word.title) }
            }
            .overlay { placeholder }
            .navigationTitle("Persian Dictionary")
            .searchable(text: $query, placement: .navigationBarDrawer(displayMode: .always),
                        prompt: "English or فارسی")
            .autocorrectionDisabled()
            .textInputAutocapitalization(.never)
            .toolbar {
                Button("About", systemImage: "info.circle") { showsAbout = true }
            }
        } detail: {
            NavigationStack(path: $path) {
                Group {
                    if let selection {
                        EntryView(word: selection)
                    } else {
                        ContentUnavailableView("No Word Selected", systemImage: "character.book.closed")
                    }
                }
                .navigationDestination(for: Word.self) { EntryView(word: $0) }
            }
        }
        .task(id: query) {
            let found = await DictionaryStore.shared.search(query)
            guard !Task.isCancelled else { return }
            results = found
            searchedQuery = query
        }
        .onChange(of: selection) { path = [] }
        .sheet(isPresented: $showsAbout) { AboutView() }
    }

    @ViewBuilder private var placeholder: some View {
        if query.isEmpty {
            ContentUnavailableView("Search the Dictionary", systemImage: "magnifyingglass",
                                   description: Text("Type an English word or a Persian meaning."))
        } else if results.isEmpty, searchedQuery == query {
            ContentUnavailableView.search(text: query)
        }
    }
}
