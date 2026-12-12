import SwiftUI

struct AboutView: View {
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                Section("Content") {
                    Text("The dictionary content belongs to the original glossary authors.")
                }
                Section("Cleanup and Structure") {
                    Text("© 2026 Ali Ehsanfar")
                    Link("Original project",
                         destination: URL(string: "https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary")!)
                }
                Section("App") {
                    Link("Source code",
                         destination: URL(string: "https://github.com/hrabizadeh/Persian-Glossaries-for-iOS-iPadOS")!)
                }
            }
            .navigationTitle("About")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { Button("Done") { dismiss() } }
        }
    }
}
