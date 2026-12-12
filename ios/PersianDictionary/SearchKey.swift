import Foundation

/// Search key. Must match `fold` in scripts/build_ios_db.py; a unit test compares them.
func fold(_ text: String) -> String {
    var scalars = String.UnicodeScalarView()
    for scalar in text.decomposedStringWithCompatibilityMapping.unicodeScalars
    where scalar.properties.generalCategory != .nonspacingMark {
        for lower in scalar.properties.lowercaseMapping.unicodeScalars {
            switch lower {
            case "ي", "ى": scalars.append("ی")
            case "ك": scalars.append("ک")
            default: scalars.append(isWordCharacter(lower) ? lower : " ")
            }
        }
    }
    return String(scalars).split(separator: " ").joined(separator: " ")
}

private func isWordCharacter(_ scalar: Unicode.Scalar) -> Bool {
    switch scalar.properties.generalCategory {
    case .uppercaseLetter, .lowercaseLetter, .titlecaseLetter, .modifierLetter, .otherLetter,
         .decimalNumber, .letterNumber, .otherNumber: true
    default: false
    }
}
