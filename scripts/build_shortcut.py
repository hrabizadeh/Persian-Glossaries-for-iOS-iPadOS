#!/usr/bin/env python3
"""Rebuild "web/Persian Dictionary.shortcut", the Share menu shortcut for iPhone and iPad.

Needs macOS signed in to iCloud, because Apple has to sign shortcut files. The
signed file is committed, so this is only needed when SITE or the actions change.
"""

from __future__ import annotations

import plistlib
import subprocess
import tempfile
import uuid
from pathlib import Path

from common import ROOT

SITE = "https://hrabizadeh.github.io/Persian-Glossaries-for-iOS-iPadOS/"
NOT_FOUND = "No exact match."  # text of web/404.html
OUTPUT = ROOT / "web" / "Persian Dictionary.shortcut"


def text(variable: dict, prefix: str = "", suffix: str = "") -> dict:
    """Text containing a variable."""
    return {
        "Value": {
            "string": f"{prefix}\ufffc{suffix}",
            "attachmentsByRange": {f"{{{len(prefix)}, 1}}": variable},
        },
        "WFSerializationType": "WFTextTokenString",
    }


def attachment(variable: dict) -> dict:
    return {"Value": variable, "WFSerializationType": "WFTextTokenAttachment"}


ACTIONS: list[dict] = []


def action(name: str, output: str = "", **parameters) -> dict:
    """Append an action and return a variable for its output."""
    identifier = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{SITE}{len(ACTIONS)}")).upper()
    if output:
        parameters["UUID"] = identifier
    ACTIONS.append(
        {
            "WFWorkflowActionIdentifier": f"is.workflow.actions.{name}",
            "WFWorkflowActionParameters": parameters,
        }
    )
    return {"Type": "ActionOutput", "OutputUUID": identifier, "OutputName": output}


def replace(variable: dict, pattern: str, replacement: str) -> dict:
    return action(
        "text.replace", "Updated Text", WFInput=text(variable), WFReplaceTextFind=pattern,
        WFReplaceTextReplace=replacement, WFReplaceTextRegularExpression=True,
    )


# Clean the selected text like lookup_key() in build_web.py.
words = replace({"Type": "ExtensionInput"}, r"[^\p{L}\p{N}]+", " ")
words = replace(words, r"^ | $", "")
words = action("text.changecase", "Updated Text", text=text(words), WFCaseType="lowercase")
words = action("urlencode", "URL Encoded Text", WFInput=text(words), WFEncodeMode="Encode")
meaning = action(
    "downloadurl", "Contents of URL", WFURL=text(words, f"{SITE}lookup/", ".txt"), WFHTTPMethod="GET"
)
meaning = action("gettext", "Text", WFTextActionText=text(meaning))

# Show the meaning over the current app, or open the web app, which also finds inexact matches.
group = str(uuid.uuid5(uuid.NAMESPACE_URL, SITE)).upper()
action(
    "conditional", GroupingIdentifier=group, WFControlFlowMode=0, WFCondition=99,  # contains
    WFInput={"Type": "Variable", "Variable": attachment(meaning)}, WFConditionalActionString=NOT_FOUND,
)
url = action("url", "URL", WFURLActionURL=text(words, f"{SITE}#"))
action("openurl", WFInput=attachment(url))
action("conditional", GroupingIdentifier=group, WFControlFlowMode=1)
action("showresult", Text=text(meaning))
action("conditional", GroupingIdentifier=group, WFControlFlowMode=2)

WORKFLOW = {
    "WFWorkflowActions": ACTIONS,
    "WFWorkflowTypes": ["ActionExtension"],  # show in the Share menu
    "WFWorkflowInputContentItemClasses": ["WFStringContentItem", "WFRichTextContentItem"],
    "WFWorkflowHasShortcutInputVariables": True,
    "WFWorkflowNoInputBehavior": {
        "Name": "WFWorkflowNoInputBehaviorAskForInput",
        "Parameters": {"ItemClass": "WFStringContentItem"},
    },
    "WFWorkflowIcon": {"WFWorkflowIconStartColor": 431817727, "WFWorkflowIconGlyphNumber": 59511},
    "WFWorkflowImportQuestions": [],
    "WFWorkflowOutputContentItemClasses": [],
    "WFWorkflowMinimumClientVersion": 900,
    "WFWorkflowMinimumClientVersionString": "900",
}


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        unsigned = Path(folder) / OUTPUT.name
        unsigned.write_bytes(plistlib.dumps(WORKFLOW, fmt=plistlib.FMT_BINARY))
        subprocess.run(
            ["shortcuts", "sign", "--mode", "anyone", "--input", unsigned, "--output", OUTPUT], check=True
        )
    print(f"signed -> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
