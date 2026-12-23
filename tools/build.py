"""Builds the Rare Geometry website: every page shares one header and footer from this file.

    python tools/build.py                                         # rebuild the hand-written pages
    python tools/build.py --docs prefab-builder=<product folder>  # also rebuild that kit's documentation

<product folder> is the kit's folder inside its Unity project, e.g.
C:\\AllInOneWorldBuilderKit\\Assets\\AllInOnePrefabBuilderKit. The docs are made from what ships in it:
  Documentation/*.md         the pages (Documentation/docs.json, if there, sets their order and sidebar groups)
  Documentation/Images/      pictures the pages use (copied to the site)
  CHANGELOG.md               the Changelog page
  Editor/**/*.cs             [Shortcut] attributes and a MouseControls list, for the Keyboard shortcuts page

A new kit: add it to PRODUCTS below, then build with --docs <slug>=<its folder>.
The docs need the `markdown` package once:  pip install markdown
The output is plain HTML next to this folder, committed as it is: GitHub Pages serves it with no build step.
Links are relative and point at index.html files, so every page also opens by double-clicking it on your computer.
"""

import argparse
import functools
import hashlib
import html
import json
import pathlib
import posixpath
import re
import shutil
import urllib.parse

SITE = pathlib.Path(__file__).resolve().parent.parent
PAGES = pathlib.Path(__file__).resolve().parent / "pages"


@functools.lru_cache(maxsize=None)
def stamped(rel):
    """The address of one of the site's own files, with a stamp of what is in it. Browsers and link previews keep files for a
    while under their address: with the stamp, a new page never meets an old style sheet, script or share picture."""
    data = (SITE / rel).read_bytes()
    if not rel.endswith((".jpg", ".png", ".webp")):
        data = data.replace(b"\r\n", b"\n")  # the same stamp whatever line endings Git gave this copy
    return f"{rel}?v={hashlib.sha256(data).hexdigest()[:8]}"


# ---- Facts used on several pages: change them here ----

SITE_URL = "https://raregeometry.github.io"
STORE_URL = "https://assetstore.unity.com/packages/tools/level-design/snapbuild-prefab-world-builder-411146"
SHIPREADY_STORE_URL = "https://assetstore.unity.com/packages/templates/systems/shipready-menus-settings-saves-and-playtest-tools-428550"
RFX_STORE_URL = "https://assetstore.unity.com/packages/templates/systems/responsive-fx-game-feel-for-every-hit-step-and-impact-428956"
PUBLISHER_URL = "https://assetstore.unity.com/publishers/160196"
EMAIL = "raregeometrysupport@gmail.com"
# Empty until they exist: the pages then show "soon" instead of a link.
DISCORD_URL = "https://discord.gg/AmpBDxRAKu"
ISSUES_URL = "https://github.com/raregeometry/Support/issues"
GITHUB_URL = "https://github.com/raregeometry"
PREFAB_VERSION = "1.0.0"
SAVE_VERSION = "1.0.0"
INTERACTION_VERSION = "1.0.0"
RUNTIME_BUILDING_VERSION = "1.0.0"
SETTINGS_VERSION = "1.0.0"
BUG_REPORT_VERSION = "1.0.1"
FOOTSTEP_VERSION = "0.1.0"
HIT_FEEDBACK_VERSION = "1.0.0"
TUTORIAL_VERSION = "1.0.0"
WAYPOINT_VERSION = "1.0.0"
BEARING_VERSION = "1.0.0"
YEAR = "2026"

ICON_EXTERNAL = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                 'stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/></svg>')

# ---- The kits. Each one with docs gets <slug>/docs/ ----

PRODUCTS = [
    {
        "slug": "prefab-builder",
        # Snapbuild is this kit's 2.0: the page forwards there, the 1.0 manual stays for 1.0 owners.
        "retired_to": "snapbuild",
        "keep_docs": True,
        "name": "All In One Prefab Builder Kit",
        "short": "Prefab Builder",
        "accent": "c-prefab",
        "status": "live",
        "version": PREFAB_VERSION,
        "store": STORE_URL,
        "summary": "Turn any pack of prefabs into a world-building kit: snap, draw roads, scatter, fence, dress streets, "
                   "settle with physics and check your scene, all from one window.",
        "requirements": ["Unity 6000.0 LTS+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > All In One Prefab Builder",
        # Where the kit's "copy support info" button is, for the generated Support page (if the kit has no Support.md)
        "support_info": "In the Prefab Builder window, click **\u22ee > Copy support info**",
        "quick_start": [
            "Import the package from the Asset Store. Everything lands in <code>Assets/AllInOnePrefabBuilderKit/</code>.",
            "Open <strong>Tools &gt; All In One Prefab Builder &gt; Prefab Builder</strong> (<kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>W</kbd>) "
            "and click <strong>Try the sample kits</strong>, or add your own pack with <strong>Tools &gt; All In One Prefab Builder &gt; Add Pack...</strong>",
            "On the review screen, check the categories, fronts and grid cell. Pieces marked <strong>!</strong> or <strong>?</strong> "
            "deserve a look. Click <strong>Create Kit</strong>.",
            "Pick a piece in the palette and click in the Scene view. <kbd>R</kbd> turns it, <kbd>T</kbd> tilts it, green means it fits.",
        ],
        # Used when the kit has no Documentation/docs.json: (sidebar group, source .md, output .html, sidebar title)
        "pages": [
            ("Start here", "GettingStarted.md", "getting-started.html", "Getting started"),
            ("Start here", "WorldBuilderWindow.md", "window.html", "The Prefab Builder window"),
            ("Start here", "AddingPacks.md", "adding-packs.html", "Adding packs"),
            ("The tabs", "MoveTab.md", "move-tab.html", "Move"),
            ("The tabs", "PlaceTab.md", "place-tab.html", "Place"),
            ("The tabs", "PhysicsTab.md", "physics-tab.html", "Physics"),
            ("The tabs", "DressTab.md", "dress-tab.html", "Dress"),
            ("The tabs", "FixTab.md", "fix-tab.html", "Fix"),
            ("The tabs", "CheckTab.md", "check-tab.html", "Check"),
            ("The tabs", "SettingsTab.md", "settings-tab.html", "Settings"),
            ("Reference", "RulesAndData.md", "rules-and-data.html", "Rules, profiles, palettes, styles"),
            ("Reference", "Presets.md", "presets.html", "Presets"),
            ("Reference", "Extending.md", "extending.html", "Extending (C#)"),
            ("Reference", "Troubleshooting.md", "troubleshooting.html", "Troubleshooting"),
        ],
        # Friendlier names for the shortcut groups (the first part of each shortcut's id)
        "shortcut_groups": {
            "Line": "Row, Spline, Fill, Fence, Closures, Signs",
            "Place": "Any placing tool",
            "Re-roll": "Re-roll (after a Fill, Brush stroke, Row or Spline)",
            "Physics": "Physics > Place (stamp)",
        },
        # Pictures the site adds under a page's opening paragraph: output .html -> (assets/img file, caption)
        "page_images": {
            "getting-started.html": ("prefab-builder/12-included.jpg", "Everything that comes with the kit: sample kits, demo scenes, docs and support."),
            "adding-packs.html": ("prefab-builder/02-three-steps.jpg", "Add a pack, check one review screen, build: your first street in minutes."),
            "place-tab.html": ("prefab-builder/06-stamp.jpg", "Stamp: click to place, and the piece snaps flush against its neighbour."),
            "dress-tab.html": ("prefab-builder/04-street.jpg", "Dress > Street: street lights and bins along a road, doorways kept clear."),
            "physics-tab.html": ("prefab-builder/07-physics.jpg", "Physics: pieces inside each other, untangled and settled."),
            "check-tab.html": ("prefab-builder/11-check.jpg", "Check > Performance: what the scene costs to draw, and its heaviest meshes."),
        },
    },
    {
        # Coming soon: its page is up, its docs build with --docs save-kit=<folder> but are published (and listed
        # on the docs hub) only once "status" is "live" and "store" is set, on launch day.
        "slug": "save-kit",
        "retired_to": "shipready",
        "name": "All In One Save Kit",
        "short": "Save Kit",
        "accent": "c-save",
        "status": "coming soon",
        "version": SAVE_VERSION,
        "store": "",
        "summary": "Save and restore player progress, world objects and settings, with slots, autosaves, a finished save "
                   "menu, backups and automatic recovery from damaged saves.",
        "requirements": ["Unity 2022.3+", "Built-in, URP & HDRP", "No code needed", "Full C# source"],
        "menu": "Tools > All In One Save Kit",
        "quick_start": [
            "Import the package from the Asset Store. Everything lands in <code>Assets/AllInOneSaveKit/</code>, and the Start window opens.",
            "In the Start window, click <strong>Fix</strong> on any item of the setup check that isn't ticked.",
            "Click <strong>Make objects remember</strong>, pick the objects that should keep their state, and tick what each one keeps.",
            "Press Play, then <kbd>F5</kbd> to save and <kbd>F9</kbd> to load. A note in the Game view says what was saved and what came back.",
        ],
        "pages": [
            ("Start here", "QuickStart.md", "getting-started.html", "Quick start"),
            ("Start here", "Walkthroughs.md", "walkthroughs.html", "Walkthroughs"),
            ("Walkthroughs", "Walkthroughs/FirstSave.md", "walkthrough-first-save.html", "Your first save"),
            ("Walkthroughs", "Walkthroughs/WorldObjects.md", "walkthrough-world-objects.html", "World objects"),
            ("Walkthroughs", "Walkthroughs/SaveMenu.md", "walkthrough-save-menu.html", "The save menu"),
            ("Walkthroughs", "Walkthroughs/OwnMenu.md", "walkthrough-own-menu.html", "Your own save menu (uGUI)"),
            ("Walkthroughs", "Walkthroughs/OwnMenuUIToolkit.md", "walkthrough-own-menu-ui-toolkit.html", "Your own save menu (UI Toolkit)"),
            ("Walkthroughs", "Walkthroughs/BackupsAndRecovery.md", "walkthrough-backups.html", "Backups and recovery"),
            ("Walkthroughs", "Walkthroughs/GameUpdates.md", "walkthrough-game-updates.html", "Game updates"),
            ("Learn", "Guide.md", "guide.html", "Guide"),
            ("Learn", "GameUpdates.md", "game-updates.html", "Game updates and migrations"),
            ("Learn", "Coop.md", "coop.html", "Co-op"),
            ("Learn", "SteamCloud.md", "steam-cloud.html", "Steam Cloud"),
            ("Reference", "Reference.md", "reference.html", "Reference"),
            ("Reference", "ApiReference.md", "api.html", "API reference"),
            ("Reference", "LimitsAndFAQ.md", "limits-and-faq.html", "Limits and FAQ"),
            ("Reference", "Troubleshooting.md", "troubleshooting.html", "Troubleshooting"),
            ("Reference", "KnownIssues.md", "known-issues.html", "Known issues"),
            ("Reference", "Support.md", "support.html", "Support"),
        ],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Coming soon: page and docs are online before the store listing (Unity's reviewer opens them). On launch day:
        # "status": "live", "store": its Asset Store link, and the product page's pill and buttons (tools/pages/interaction-kit.html).
        "slug": "interaction-kit",
        "retired_to": "interactra",
        "name": "All In One Interaction Kit",
        "short": "Interaction Kit",
        "accent": "c-interact",
        "status": "coming soon",
        "version": INTERACTION_VERSION,
        "store": "",
        "summary": "Turn your own prefabs into doors, drawers, switches, pickups, keypads and puzzles, with prompts for "
                   "every controller, a \"why can't I interact?\" debugger and optional multiplayer.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > All In One Interaction Kit",
        "support_info": "**Tools > All In One Interaction Kit > Help and Support > Copy Support Info**",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/AllInOneInteractionKit/</code>. Open "
            "<strong>Tools &gt; All In One Interaction Kit &gt; Open Demo &gt; The Locked Workshop (start here)</strong> and press Play.",
            "Open <strong>Tools &gt; All In One Interaction Kit &gt; Setup Wizard</strong> and drag your prefab into "
            "<strong>Prefab</strong>. Check the doors and drawers it found, then click <strong>Create Interactive Prefab</strong>.",
            "On your player, add an <strong>Interactor</strong> (Origin: your camera), a <strong>Look Ray Discovery</strong> "
            "and a <strong>Key Interaction Input</strong>. Add an <strong>Interaction Prompt (No Packages)</strong> to the scene.",
            "Press Play, look at your new prefab and press <kbd>E</kbd> (or <kbd>X</kbd> / <kbd>Square</kbd> on a controller).",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {
            "getting-started.html": ("interaction-kit/04-three-steps.jpg", "Drag in your prefab, check what the wizard found, press Play."),
            "customizing.html": ("interaction-kit/02-make-it-yours.jpg", "The same prompt in the six ready-made themes."),
            "prompts.html": ("interaction-kit/05-every-controller.jpg", "The prompt shows the button of the controller in use."),
            "power-and-puzzles.html": ("interaction-kit/08-wire-it-up.jpg", "Switches, plates and logic wired to doors and lights, no code."),
            "containers-and-loot.html": ("interaction-kit/10-clues-codes-loot.jpg", "Notes, keypads and chests from The Locked Workshop."),
            "troubleshooting.html": ("interaction-kit/07-tells-you-why.jpg", "The F3 debugger: what the player is looking at and why it can't be used."),
            "multiplayer.html": ("interaction-kit/11-2d-and-multiplayer.jpg", "A host and a client in the multiplayer demo, and the 2D demo."),
        },
    },
    {
        # Coming soon, like the Save Kit: page up, docs built locally, published on launch day.
        # Its Documentation/docs.json sets the sidebar groups, order and titles; this list only keeps the addresses.
        "slug": "runtime-building-kit",
        "retired_to": "snapbuild",
        "name": "All In One Runtime Building Kit",
        "short": "Runtime Building Kit",
        "accent": "c-runtime",
        "status": "coming soon",
        "version": RUNTIME_BUILDING_VERSION,
        "store": "",
        "summary": "Let players build bases and place furniture at runtime: turn your own models into build pieces in about "
                   "ten minutes without code, snap them together through sockets, drag out rows and areas or stamp whole "
                   "buildings, and see a plain reason whenever a spot is refused. Four ready-made themes, and every part "
                   "of the HUD, preview, words and sounds can be changed or switched off.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > All In One Runtime Building Kit",
        "support_info": "In the kit window, open the **Help** tab and click **Copy support info**",
        # Its Quick Start takes about ten minutes, not the five the docs home says by default
        "quick_start_time": "about ten minutes",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/AllInOneRuntimeBuildingKit/</code>; your own pieces "
            "go to <code>Assets/AllInOneRuntimeBuildingKitData/</code>.",
            "Open <strong>Tools &gt; All In One Runtime Building Kit &gt; Open</strong>, click <strong>Open Sample Scene</strong> "
            "and press Play: <kbd>1</kbd>/<kbd>2</kbd> pick a piece, left click places, <kbd>R</kbd> turns it.",
            "Open <strong>Make Buildable</strong>, drop in your own model, check the measured size, pick a preset and "
            "click <strong>Create Piece</strong>.",
            "Click <strong>Test in Play Mode</strong>: a test scene opens with your piece ready to place. Then check "
            "<strong>Pieces</strong> and fix anything listed with one click.",
        ],
        "pages": [
            ("Start here", "QuickStart.md", "getting-started.html", "Quick start"),
            ("Start here", "Samples.md", "samples.html", "Samples"),
            ("Start here", "Walkthroughs.md", "walkthroughs.html", "Walkthroughs"),
            ("Start here", "Upgrading.md", "upgrading.html", "Upgrading"),
            ("Using the kit", "KitWindow.md", "kit-window.html", "The kit window"),
            ("Using the kit", "MakeItYours.md", "make-it-yours.html", "Make it yours"),
            ("Using the kit", "MakeBuildable.md", "make-buildable.html", "Make Buildable"),
            ("Using the kit", "PlacementAndSockets.md", "placement-and-sockets.html", "Placement and sockets"),
            ("Using the kit", "Gameplay.md", "gameplay.html", "Costs, tools, undo, saving"),
            ("Using the kit", "Multiplayer.md", "multiplayer.html", "Multiplayer"),
            ("Reference", "Extending.md", "extending.html", "Extending (API)"),
            ("Reference", "TroubleshootingFAQ.md", "troubleshooting.html", "Troubleshooting and FAQ"),
            ("Reference", "KnownIssues.md", "known-issues.html", "Known issues"),
            ("Reference", "Support.md", "support.html", "Support"),
        ],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Coming soon, like the Save Kit: page up, docs built locally, published on launch day.
        "slug": "settings-menu-kit",
        "retired_to": "shipready",
        "name": "All In One Game Settings & Menu Kit",
        "short": "Settings & Menu Kit",
        "accent": "c-settings",
        "status": "coming soon",
        "version": SETTINGS_VERSION,
        "store": "",
        "summary": "A finished game front end: title screen, main menu, settings, pause, loading screen and dialogs, "
                   "with key rebinding, accessibility, subtitles and three themes, ready for keyboard, mouse and gamepad.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No code needed", "Full C# source"],
        "menu": "Tools > All In One Game Settings & Menu Kit",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/RomanoAssets/SettingsMenuKit/</code>.",
            "Open <strong>Tools &gt; All In One Game Settings &amp; Menu Kit</strong>. The <strong>Home</strong> tab lists the Quick Start steps.",
            "Click each step's button in order: copy the settings profile, create the audio mixer, add the front end, "
            "mark your menu scene. Each one gets a check mark.",
            "Press Play. The title screen opens; settings save, apply and come back every time.",
        ],
        "pages": [
            ("Start here", "QuickStart.md", "getting-started.html", "Quick start"),
            ("Start here", "Samples.md", "samples.html", "Samples"),
            ("Features", "Screens.md", "screens.html", "Screens"),
            ("Features", "SettingsCatalog.md", "settings-catalog.html", "Settings catalog"),
            ("Features", "DisplaySafety.md", "display-safety.html", "Display safety"),
            ("Features", "Audio.md", "audio.html", "Audio"),
            ("Features", "Graphics.md", "graphics.html", "Graphics"),
            ("Features", "ControlsAndRebinding.md", "controls-and-rebinding.html", "Controls and rebinding"),
            ("Features", "Themes.md", "themes.html", "Themes"),
            ("Features", "Accessibility.md", "accessibility.html", "Accessibility"),
            ("Features", "Localization.md", "languages.html", "Languages"),
            ("Features", "PauseAndMultiplayer.md", "pause-and-multiplayer.html", "Pause and multiplayer"),
            ("For programmers", "ExtendingAPI.md", "extending.html", "Extending and API"),
            ("For programmers", "Upgrading.md", "upgrading.html", "Upgrading"),
            ("Reference", "SettingsReference.md", "settings-reference.html", "Settings reference"),
            ("Reference", "Troubleshooting.md", "troubleshooting.html", "Troubleshooting and FAQ"),
            ("Reference", "KnownIssues.md", "known-issues.html", "Known issues"),
            ("Reference", "Support.md", "support.html", "Support"),
        ],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Coming soon, like the Save Kit: page up, docs built locally, published on launch day.
        "slug": "bug-report-kit",
        "retired_to": "shipready",
        "free": True,
        "name": "All In One Bug Report Kit",
        "short": "Bug Report Kit",
        "accent": "c-bugreport",
        "status": "coming soon",
        "version": BUG_REPORT_VERSION,
        "store": "",
        "summary": "Testers press one key and you get one file: their words, a marked-up screenshot, a replay of the last "
                   "seconds, the log with stack traces, system info and your game's state. Plus an in-game console, "
                   "stats and debug options, and a Report Inbox in the Editor that clicks straight to the broken line.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > All In One Bug Report Kit",
        "support_info": "**Tools > All In One Bug Report Kit > Help and Support > Copy Support Info**",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/AllInOneBugReportKit/</code>; your settings go to "
            "<code>Assets/AllInOneBugReportKitData/</code>.",
            "Open <strong>Tools &gt; All In One Bug Report Kit &gt; Open Demo &gt; Bug Hunt</strong> and press Play.",
            "Click <strong>Deliver the crate</strong>, press <kbd>F8</kbd>, write a line, circle the problem and click "
            "<strong>Save report</strong>.",
            "Stop playing and open <strong>Tools &gt; All In One Bug Report Kit &gt; Report Inbox</strong>. Click the "
            "stack line to open the broken script.",
        ],
        "pages": [
            ("Start here", "QuickStart.md", "getting-started.html", "Quick start"),
            ("Start here", "Samples.md", "samples.html", "Samples"),
            ("Start here", "AddingToYourGame.md", "adding-to-your-game.html", "Adding it to your own game"),
            ("Using the kit", "ReportForm.md", "report-form.html", "The report form"),
            ("Using the kit", "DebugOverlay.md", "debug-overlay.html", "Debug overlay"),
            ("Using the kit", "ReportInbox.md", "report-inbox.html", "Report Inbox"),
            ("Using the kit", "MakeItYours.md", "make-it-yours.html", "Make it yours"),
            ("Using the kit", "BuildsAndPrivacy.md", "builds-and-privacy.html", "Builds and privacy"),
            ("Reference", "Settings.md", "settings.html", "Settings"),
            ("Reference", "Extending.md", "extending.html", "Extending (API)"),
            ("Reference", "Upgrading.md", "upgrading.html", "Upgrading"),
            ("Reference", "Troubleshooting.md", "troubleshooting.html", "Troubleshooting"),
            ("Reference", "Support.md", "support.html", "Support"),
        ],
        "shortcut_groups": {},
        # The kit's own Documentation/Images are in its pages already
        "page_images": {},
    },
    {
        # Coming soon: page up, docs built with --docs footstep-kit=<folder>, published (and listed on the docs hub)
        # on launch day with "status": "live" and "store" set. Its Documentation/docs.json sets the sidebar.
        "slug": "footstep-kit",
        "retired_to": "responsive-fx",
        "name": "All In One Surface Footstep Kit",
        "short": "Footstep Kit",
        "accent": "c-footstep",
        "status": "coming soon",
        "version": FOOTSTEP_VERSION,
        "store": "",
        "summary": "Footsteps that sound like what your characters walk on, for any controller in 3D and 2D, with effects, "
                   "footprints, AI hearing and a debugger that says why a step was silent.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > All In One Surface Footstep Kit",
        "support_info": "**Tools > All In One Surface Footstep Kit > Help and Support > Copy Support Info**",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/AllInOneFootstepKit/</code>. Try "
            "<strong>Tools &gt; All In One Surface Footstep Kit &gt; Open Demo &gt; Showcase</strong> and press Play.",
            "Open <strong>Tools &gt; All In One Surface Footstep Kit &gt; Setup Wizard</strong> and pick your character.",
            "Check the surfaces it found in your scene, click <strong>Apply</strong>, then <strong>Add Footsteps</strong>.",
            "Press Play and walk. No sound? <strong>Why No Footstep?</strong> tells you why, with a fix button.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Coming soon: page up, docs built with --docs hit-feedback-kit=<folder>, published (and listed on the docs hub)
        # on launch day with "status": "live" and "store" set. Its Documentation/docs.json sets the sidebar.
        "slug": "hit-feedback-kit",
        "retired_to": "responsive-fx",
        "name": "All In One Hit Feedback Kit",
        "short": "Hit Feedback Kit",
        "accent": "c-hitfeedback",
        "status": "coming soon",
        "version": HIT_FEEDBACK_VERSION,
        "store": "",
        "summary": "Make every hit land: damage numbers, hit flash, hitstop, screen shake, knockback, health bars and sound "
                   "from one component, with genre presets and a Why No Feedback? debugger.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > All In One Hit Feedback Kit",
        "support_info": "**Tools > All In One Hit Feedback Kit > Help and Support > Copy Support Info**",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/HitFeedbackKit/</code>. Try "
            "<strong>Tools &gt; All In One Hit Feedback Kit &gt; Open Demo &gt; Showcase</strong> and press Play.",
            "Select your enemies and open <strong>Tools &gt; All In One Hit Feedback Kit &gt; Setup Wizard</strong>.",
            "Pick a preset and click <strong>Add Hit Feedback</strong>.",
            "Hit them with <code>HitFeedback.Hit(enemy, 25)</code>, the Health component or a UnityEvent. Nothing? "
            "<strong>Why No Feedback?</strong> tells you why, with a fix button.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Coming soon: submitted to the Asset Store (free), page and docs up so the store links work.
        # Its Documentation/docs.json sets the sidebar groups, order and titles.
        "slug": "tutorial-kit",
        "retired_to": "shipready",
        "name": "All In One Tutorial Kit",
        "short": "Tutorial Kit",
        "accent": "c-tutorial",
        "status": "coming soon",
        "free": True,
        "version": TUTORIAL_VERSION,
        "store": "",
        "summary": "In-game tutorials and onboarding without code: spotlight any button or object, show a tip, and finish "
                   "each step when the player really does it. uGUI, UI Toolkit, 2D and 3D.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No code needed", "Full C# source"],
        "menu": "Tools > All In One Tutorial Kit",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/AllInOneTutorialKit/</code>.",
            "Open <strong>Tools &gt; All In One Tutorial Kit &gt; Open Demo &gt; Menu Tour (uGUI)</strong> and press Play to see it work.",
            "In your own scene, select the buttons or objects to point at and choose <strong>Add Selected As Steps</strong>.",
            "Write each step's words and press Play. Live Preview shows a step without pressing Play.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Coming soon, like the Save Kit: page up, docs built locally, published on launch day.
        "slug": "waypoint-minimap-kit",
        "retired_to": "bearing",
        "name": "All In One Waypoint & Minimap Kit",
        "short": "Waypoint & Minimap Kit",
        "accent": "c-waypoint",
        "status": "coming soon",
        "version": WAYPOINT_VERSION,
        "store": "",
        "summary": "Show players where to go: objective markers, edge arrows with distance, a compass bar, a minimap and "
                   "a full-screen map, with a one-click map maker, fog of war and region discovery.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No code needed", "Full C# source"],
        "menu": "Tools > All In One Waypoint & Minimap Kit",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/AllInOneWaypointKit/</code>.",
            "Open <strong>Tools &gt; All In One Waypoint &amp; Minimap Kit &gt; Setup Wizard</strong>. It adds the HUD, "
            "finds your player and camera, and picks a look.",
            "Add a <strong>Waypoint</strong> component to any object and pick an icon.",
            "Press Play. The waypoint shows on screen, at the screen edge, on the compass and on the minimap; M opens the map.",
        ],
        "pages": [
            ("Start here", "QuickStart.md", "getting-started.html", "Quick start"),
            ("Start here", "Samples.md", "samples.html", "Demo scenes"),
            ("Start here", "FitYourGame.md", "fit-your-game.html", "Fit it into your game"),
            ("Features", "Waypoint.md", "waypoint.html", "The Waypoint component"),
            ("Features", "Hud.md", "hud.html", "The HUD: markers, edge arrows, compass, radar"),
            ("Features", "MakeItYours.md", "make-it-yours.html", "Make it yours"),
            ("Features", "Map.md", "map.html", "Minimap and full-screen map"),
            ("Features", "Discovery.md", "discovery.html", "Fog of war and region discovery"),
            ("Features", "Trails.md", "trails.html", "Objective trails, events and saving"),
            ("Features", "TwoD.md", "2d.html", "2D and top-down games"),
            ("Features", "Debugger.md", "debugger.html", "Why Can't I See It?"),
            ("For programmers", "Extending.md", "extending.html", "Code and your own UI"),
            ("For programmers", "Upgrading.md", "upgrading.html", "Upgrading"),
            ("Reference", "Troubleshooting.md", "troubleshooting.html", "Troubleshooting"),
            ("Reference", "Support.md", "support.html", "Support"),
        ],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Live on the Asset Store since 8 Dec 2026. Docs are five manuals in one (--docs shipready=<stage made by
        # Shipready's DevTools>); the web demo is shipready/demo/.
        "slug": "shipready",
        "lineup": True,
        "name": "Shipready",
        "short": "Shipready",
        "the": "",
        "accent": "c-shipready",
        "status": "live",
        "version": "1.0.0",
        "store": SHIPREADY_STORE_URL,
        "troubleshooting": [("settings-troubleshooting.html", "Menus and settings"), ("save-troubleshooting.html", "Saves"),
                            ("tutorials-troubleshooting.html", "Tutorials"), ("playtest-troubleshooting.html", "Playtest reports")],
        "summary": "Menus, settings, saves, tutorials and playtest tools in one connected package: the title screen, the "
                   "settings players expect, saves that survive crashes, first-time tours and bug reports with steps.",
        "requirements": ["Unity 6000.0.85f1+", "Built-in, URP & HDRP", "Unity UI + TextMesh Pro", "Full C# source"],
        "menu": "Tools > Shipready",
        "support_info": "Click the **?** in any Shipready window, then **Copy system info**",
        "quick_start": [
            "Import the package. Everything lands in <code>Assets/RareGeometry/Shipready/</code>. Try "
            "<code>Samples/LighthouseBay/Showcase_LighthouseBay.unity</code> and press Play.",
            "Open <strong>Tools &gt; Shipready &gt; Launch Desk</strong> and pick your game's starting point.",
            "Click <strong>Connect My Game</strong>. Every step is shown before anything changes.",
            "Press Play: the title screen opens, settings apply and the game saves and continues.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # "ready": finished, with no claim about the store, so the pages are true before and after approval (Mark,
        # 21 Dec 2026). Once it is listed, "status": "live" and "store": its address are optional extras.
        # Coming soon: page, manual and playable web demo up (Mark, 12 Nov: "push all five product pages, docs and web
        # demos"); on launch day set "status": "live" and "store".
        "slug": "bearing",
        "lineup": True,
        "name": "Bearing",
        "short": "Bearing",
        "the": "",
        "accent": "c-bearing",
        "status": "ready",
        "version": BEARING_VERSION,
        "store": "",
        "summary": "Compass, minimap, world markers and a full-screen map built from your level, with routes that follow "
                   "your roads, fast travel, fog of war and floors for buildings.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "Both input systems", "Full C# source"],
        "menu": "Tools > Bearing",
        "support_info": "In **Tools > Bearing > Help and Support**, click **Copy system info**",
        "quick_start": [
            "Import the package. Bearing lands in <code>Assets/RareGeometry/Bearing/</code>.",
            "Open <strong>Tools &gt; Bearing &gt; Setup Wizard</strong>. It checks your scene and adds the HUD, your player and camera.",
            "Add a <strong>Waypoint</strong> to a landmark and pick an icon, or add places from the <strong>Chart Table</strong>.",
            "Bake the map from the Waypoint Map component, press Play and press <kbd>M</kbd> for the full map.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Snapbuild is the Prefab Builder Kit's 2.0: the same Asset Store listing, renamed. Page and docs
        # (--docs snapbuild=<its product folder>) are up. No web demo (Mark, 23 Nov 2026: removed).
        "slug": "snapbuild",
        "lineup": True,
        "name": "Snapbuild",
        "short": "Snapbuild",
        "the": "",
        "accent": "c-prefab",
        "status": "live",
        "version": "2.0.0",
        "store": STORE_URL,
        "summary": "Build whole worlds from the prefabs you already own: stamp and paint them on a grid that snaps, draw roads "
                   "that join themselves, dress streets in one click and drag out whole buildings.",
        "requirements": ["Unity 6000.0.85f1+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > Snapbuild",
        "support_info": "In the Level Builder, click **\u22ee > Copy support info**",
        "quick_start": [
            "Import the package from the Asset Store. Everything lands in <code>Assets/RareGeometry/</code>.",
            "Open <strong>Tools &gt; Snapbuild &gt; Level Builder</strong> and click <strong>Try the sample city</strong> on Home, "
            "or add your own pack with <strong>Turn my pack into a kit</strong>.",
            "Open <strong>Build &gt; Rooms</strong> and drag a rectangle in the Scene view: a see-through ghost shows the building; let go to build it.",
            "Open <strong>Build &gt; Roads</strong> and drag along the grid, then <strong>Dress &gt; Street</strong> to line it with lights and bins.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # "ready": finished, with no claim about the store, so the pages are true before and after approval (Mark,
        # 21 Dec 2026). Once it is listed, "status": "live" and "store": its address are optional extras.
        # Coming soon: page up, no web demo (Mark, 23 Nov 2026: removed); on launch day set "status": "live" and "store".
        "slug": "interactra",
        "lineup": True,
        "name": "Interactra",
        "short": "Interactra",
        "the": "",
        "accent": "c-interactra",
        "status": "ready",
        "version": "1.0.0",
        "store": "",
        "summary": "Make anything interactive, then let players build: doors, switches, keys and elevators from your "
                   "own prefabs, runtime building with ghosts, blueprints and wiring, and one save for all of it.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "Both input systems", "Full C# source"],
        "menu": "Tools > Interactra",
        "support_info": "In **Tools > Interactra > Workbench**, open **Help**, then **Copy system info**",
        "quick_start": [
            "Import the package. Interactra lands in <code>Assets/RareGeometry/Interactra/</code>.",
            "Open <strong>Tools &gt; Interactra &gt; Open Demo</strong> and play the Buildable Puzzle House.",
            "Open <strong>Tools &gt; Interactra &gt; Setup Wizard</strong>, pick your prefab and what it does.",
            "Open <strong>Tools &gt; Interactra &gt; Workbench</strong> to set up building pieces, wiring and rules.",
        ],
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # Live on the Asset Store since 23 Dec 2026. No web demo (Mark, 23 Nov 2026: removed). Replaces the Hit Feedback
        # and Footstep kits.
        "slug": "responsive-fx",
        "lineup": True,
        "name": "Responsive FX",
        "short": "Responsive FX",
        "the": "",
        "accent": "c-rfx",
        "status": "live",
        "version": "1.0.0",
        "store": RFX_STORE_URL,
        "summary": "Game feel for every hit, step and impact: sound, effects, marks, screen feedback and noise your AI "
                   "hears, tuned in one window and adjustable by your players. The Feedback Player gives every other "
                   "moment (a pickup, a jump, a button) its own list of feedbacks.",
        "requirements": ["Unity 6000.0+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > Responsive FX",
        "support_info": "In **Tools > Responsive FX > Help and Support**, click **Copy system info**",
        "quick_start": [
            "Import the package. Responsive FX lands in <code>Assets/RareGeometry/ResponsiveFX/</code>.",
            "Open <strong>Tools &gt; Responsive FX &gt; Demos &gt; Response Playground</strong> and press Play. Walk, "
            "strike (click), shoot (<kbd>F</kbd>) and open the player options (<kbd>O</kbd>).",
            "Run the <strong>Setup Wizards</strong> (hits and steps) on your own character. Your prefab gets a variant; "
            "the original stays as it is.",
            "Open <strong>Tools &gt; Responsive FX &gt; Impact Lab</strong>, click a square, press Listen and tune it.",
        ],
        "pages": [
            ("Start here", "QuickStart.md", "getting-started.html", "Quick start"),
            ("Start here", "ImpactLab.md", "impact-lab.html", "Impact Lab"),
            ("Start here", "Feedbacks.md", "feedback-player.html", "Feedback Player"),
            ("The system", "Surfaces.md", "surfaces.html", "Surfaces and responses"),
            ("The system", "Contacts.md", "contacts.html", "Contacts"),
            ("The system", "NoiseAndHearing.md", "noise-and-hearing.html", "Noise and hearing"),
            ("The system", "PlayerOptions.md", "player-options.html", "Player options and screens"),
            ("The system", "ResponseGraph.md", "response-graph.html", "Response Graph"),
            ("The system", "Integrations.md", "integrations.html", "Integrations"),
            ("Hit feedback", "Hits/Index.md", "hits.html", "Overview"),
            ("Hit feedback", "Hits/QuickStart.md", "hits-quick-start.html", "Quick start"),
            ("Hit feedback", "Hits/SetupWizard.md", "hits-setup-wizard.html", "Setup Wizard"),
            ("Hit feedback", "Hits/HitFeedback.md", "hit-feedback.html", "Hit Feedback"),
            ("Hit feedback", "Hits/Profiles.md", "hits-profiles.html", "Profiles, presets and Juice"),
            ("Hit feedback", "Hits/HitRecipeStudio.md", "hit-recipe-studio.html", "Hit Recipe Studio"),
            ("Hit feedback", "Hits/DamageNumbers.md", "damage-numbers.html", "Damage numbers"),
            ("Hit feedback", "Hits/Flash.md", "hit-flash.html", "Hit flash"),
            ("Hit feedback", "Hits/Motion.md", "hits-motion.html", "Hitstop, shake, knockback, squash"),
            ("Hit feedback", "Hits/HealthBars.md", "health-bars.html", "Health and health bars"),
            ("Hit feedback", "Hits/PlayerFeedback.md", "player-feedback.html", "Player feedback"),
            ("Hit feedback", "Hits/SoundParticlesKill.md", "sound-particles-kill.html", "Sound, particles, kill moment"),
            ("Hit feedback", "Hits/Accessibility.md", "accessibility.html", "Accessibility"),
            ("Hit feedback", "Hits/TwoD.md", "hits-2d.html", "2D games"),
            ("Hit feedback", "Hits/MakeItYours.md", "hits-make-it-yours.html", "Make it yours"),
            ("Hit feedback", "Hits/Integration.md", "hits-integration.html", "Hook it into your game"),
            ("Hit feedback", "Hits/Extending.md", "hits-extending.html", "Code, events and your own UI"),
            ("Hit feedback", "Hits/Debugger.md", "why-no-feedback.html", "Why No Feedback?"),
            ("Hit feedback", "Hits/Samples.md", "hits-samples.html", "Demo scenes"),
            ("Hit feedback", "Hits/Troubleshooting.md", "troubleshooting.html", "Troubleshooting and FAQ"),
            ("Footsteps", "Steps/Index.md", "steps.html", "Overview"),
            ("Footsteps", "Steps/QuickStart.md", "steps-quick-start.html", "Quick start"),
            ("Footsteps", "Steps/SetupWizard.md", "steps-setup-wizard.html", "Setup Wizard"),
            ("Footsteps", "Steps/Characters.md", "steps-characters.html", "Surface Footsteps"),
            ("Footsteps", "Steps/Triggers.md", "steps-triggers.html", "When steps happen"),
            ("Footsteps", "Steps/Surfaces.md", "steps-surfaces.html", "The Surface Library"),
            ("Footsteps", "Steps/Zones.md", "surface-zones.html", "Surface Zones"),
            ("Footsteps", "Steps/EffectsAndFootprints.md", "effects-and-footprints.html", "Effects and footprints"),
            ("Footsteps", "Steps/AIHearing.md", "ai-hearing.html", "AI hearing (stealth)"),
            ("Footsteps", "Steps/TwoD.md", "steps-2d.html", "2D games"),
            ("Footsteps", "Steps/MakeItYours.md", "steps-make-it-yours.html", "Make it yours"),
            ("Footsteps", "Steps/YourGame.md", "your-game.html", "Your controller and game"),
            ("Footsteps", "Steps/Extending.md", "steps-extending.html", "Extending with code"),
            ("Footsteps", "Steps/Debugger.md", "why-no-footstep.html", "Why No Footstep?"),
            ("Footsteps", "Steps/Samples.md", "steps-samples.html", "Demo scenes"),
            ("Footsteps", "Steps/Troubleshooting.md", "steps-troubleshooting.html", "Troubleshooting"),
            ("Reference", "Hits/Upgrading.md", "upgrading.html", "Upgrading"),
            ("Reference", "Steps/Support.md", "help-in-unity.html", "Help inside Unity"),
        ],
        "shortcut_groups": {},
        "page_images": {},
    },
    {
        # "ready": finished, with no claim about the store, so the pages are true before and after approval (Mark,
        # 21 Dec 2026). Once it is listed, "status": "live" and "store": its address are optional extras.
        # Coming soon: page and manual up so the store description's links work; no web demo (Mark, 23 Nov 2026).
        # Launch day: "status": "live", "store".
        "slug": "photoworthy",
        "lineup": True,
        "name": "Photoworthy",
        "short": "Photoworthy",
        "the": "",
        "accent": "c-photoworthy",
        "status": "ready",
        "version": "1.0.0",
        "store": "",
        "summary": "A photo mode and photography gameplay in one kit: the camera knows what is in every photo, scores it "
                   "with reasons players can read, and photos complete quests, fill a journal and an album.",
        "requirements": ["Unity 6000.0.85f1+", "Built-in, URP & HDRP", "No dependencies", "Full C# source"],
        "menu": "Tools > Photoworthy",
        "support_info": "In **Tools > Photoworthy > Help and Support**, click **Copy system info**",
        "quick_start": [
            "Import the package. Photoworthy lands in <code>Assets/RareGeometry/Photoworthy/</code>.",
            "Open <strong>Tools &gt; Photoworthy &gt; Photo Studio</strong>, press <strong>Add Photo Camera</strong> and "
            "pick a starting point.",
            "Select any objects and press <strong>Make Selected Photographable</strong>.",
            "Press Play: <kbd>C</kbd> raises the camera, <kbd>V</kbd> switches the camera body, <kbd>Space</kbd> takes the photo, "
            "<kbd>Tab</kbd> opens the album.",
        ],
        # Its Documentation/docs.json sets the sidebar groups, order and titles.
        "pages": [],
        "shortcut_groups": {},
        "page_images": {},
    },
]

# ---- The lineup (Nov 2026): five products replace the ten kits. A product in the lineup has "lineup": True. An old
# kit has "retired_to": the slug of the product it became; once that product's page is on the site, the old kit's
# pages are written as redirects to it (the files stay, so links out in the world keep working). ----

def retired(p):
    """True when an old kit's replacement is on the site, so the kit is hidden and its pages redirect."""
    return bool(p.get("retired_to")) and (SITE / p["retired_to"] / "index.html").exists()


def current_products():
    return [p for p in PRODUCTS if not retired(p)]


def redirect_stub(root, target, label):
    url = f"{root}{target}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Moved | Rare Geometry</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{SITE_URL}/{target.replace('index.html', '')}">
<meta http-equiv="refresh" content="0; url={url}">
<link rel="stylesheet" href="{root}{stamped('styles.css')}">
</head>
<body>
<main id="main"><section class="section"><div class="wrap">
<h1>This page has moved</h1>
<p>It is now part of {html.escape(label)}. <a href="{url}">Continue to {html.escape(label)}</a>.</p>
</div></section></main>
<script>location.replace({json.dumps(url)});</script>
</body>
</html>
"""


def write_redirects():
    """Every page of a retired kit becomes a redirect: its product page to the new product, its docs to the new docs."""
    names = {p["slug"]: p["name"] for p in PRODUCTS}
    for p in PRODUCTS:
        if not retired(p):
            continue
        new = p["retired_to"]
        label = names.get(new, new.replace("-", " ").title())
        has_docs = (SITE / new / "docs" / "index.html").exists()
        folder = SITE / p["slug"]
        pages = [folder / "index.html"] + (sorted(folder.rglob("*.html")) if folder.exists() and not p.get("keep_docs") else [])
        for path in dict.fromkeys(pages):
            rel = path.relative_to(SITE)
            root = "../" * (len(rel.parts) - 1)
            in_docs = len(rel.parts) > 2 and rel.parts[1] == "docs"
            target = f"{new}/docs/index.html" if in_docs and has_docs else f"{new}/index.html"
            write(rel.as_posix(), redirect_stub(root, target, label))


# ---- The look of each product on the site (home page cards and "closer look" rows, the icon beside a product
# page's title, "More from Rare Geometry"). Words only: a product's facts stay in PRODUCTS. Pictures are in
# assets/img/<slug>/icon.png (its store icon) and assets/img/home/ (cut by tools/site_images.py). ----

LINEUP_ART = {
    "shipready": {
        "line": "Menus, settings, saves and playtest tools",
        "tagline": "From first launch to final save.",
        "ticks": ["Title screen, main menu, pause, settings and credits, already connected",
                  "92 ready-made settings with rebinding and accessibility presets",
                  "Saves that survive crashes, with slots, autosaves and backups"],
        "main_alt": "A Load Game menu made with Shipready: three save slots, each with a picture, place and play time",
        "inset_alt": "Shipready's settings menu on the Audio tab",
    },
    "bearing": {
        "line": "Minimap, compass, waypoints and world map",
        "tagline": "Lead players to what matters.",
        "ticks": ["A full map built from your level, with floors for buildings",
                  "Compass, minimap and world markers that stay calm by default",
                  "Routes that follow your roads, fast travel and fog of war"],
        "main_alt": "Bearing's full-screen map of an island with places, a tracked objective and region progress",
        "inset_alt": "The Chart Table window listing every place in the level",
    },
    "snapbuild": {
        "line": "World building from your own prefabs",
        "tagline": "Build worlds from the prefabs you own.",
        "ticks": ["Stamp and paint your prefabs on a grid that snaps",
                  "Roads that join themselves and streets dressed in one click",
                  "A ghost shows everything first, and your pack's files are never changed"],
        "main_alt": "A house shown as a see-through ghost about to be stamped into a street of a town built with Snapbuild",
        "inset_alt": "Snapbuild's Level Builder window on the Stamp tool with a palette of buildings",
    },
    "interactra": {
        "line": "Interaction and runtime building",
        "tagline": "Build worlds you can use.",
        "ticks": ["Doors, drawers, switches, keys, keypads and elevators from your own prefabs",
                  "Runtime building with ghosts, blueprints and wiring",
                  "One save for everything players build and change"],
        "main_alt": "A wall's ghost snapping into place beside a house, with the build bar along the bottom",
        "inset_alt": "A lever wired to a powered door",
    },
    "responsive-fx": {
        "line": "Hit feedback, footsteps and surface impacts",
        "tagline": "Feel every hit. Hear every step.",
        "ticks": ["Damage numbers, hitstop, shake and health bars for every hit",
                  "Footsteps, footprints and bullet marks that match the surface",
                  "Noise your AI can hear, all tuned in one window"],
        "main_alt": "A knight striking a pane of glass, which cracks and sprays shards",
        "inset_alt": "Impact Lab: a grid of surfaces against contacts",
    },
    "photoworthy": {
        "poster": "Photo mode, photo quests and scoring",
        "line": "Photo mode, photography gameplay and photo quests",
        "tagline": "Every photo means something.",
        "ticks": ["The camera knows what is in every photo, and what is hidden",
                  "Scores with reasons players can read, photo quests and a journal",
                  "A photo mode with the same lens effects in every render pipeline"],
        "main_alt": "The journal made with Photoworthy: a best photo for each animal found and the behaviours seen",
        "inset_alt": "The Score Inspector listing why a view of a horse scores what it does",
    },
}


# The order on every page. It is fixed, so an approval changes words and links but never moves a chapter: the paper strip,
# the sides and the colours of the home page are laid out in this order.
LINEUP = ["shipready", "snapbuild", "bearing", "interactra", "responsive-fx", "photoworthy"]


def lineup_order():
    """The products in the order every page shows them: the lineup first, then any other."""
    return sorted(current_products(), key=lambda q: LINEUP.index(q["slug"]) if q["slug"] in LINEUP else len(LINEUP))


def jpeg_size(path):
    """Width and height of a JPEG, read from its header (so the build needs no image library)."""
    data = path.read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return 16, 10


# Products whose web demo was withdrawn (Mark, 23 Nov 2026): never link a demo for these, even if a demo folder exists.
NO_WEB_DEMO = {"snapbuild", "interactra", "photoworthy", "responsive-fx"}

# The colour and the deep sheet of each product (the same values as in styles.css, for the paper and the header)
SHEETS = {
    "shipready": ("#69BAEE", "#17466A"), "snapbuild": ("#FFD34F", "#1A3C86"), "bearing": ("#42D6C5", "#10514C"),
    "interactra": ("#FF9B54", "#9A5226"), "responsive-fx": ("#FF6673", "#8E2745"), "photoworthy": ("#B7A0FF", "#2B2148"),
}

GO = '<i class="go" aria-hidden="true"></i>'


def svg_size(path):
    box = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', path.read_text(encoding="utf-8"))
    return round(float(box[1])), round(float(box[2]))


def wordmark(root, slug, alt="", cls="wordmark"):
    """The product's own wordmark, drawn for dark sheets."""
    width, height = svg_size(SITE / "assets" / "brand" / f"{slug}.svg")
    return f'<img class="{cls}" src="{root}assets/brand/{slug}.svg" width="{width}" height="{height}" alt="{html.escape(alt)}">'


def posters(root, skip=""):
    """One folded paper poster per product. The whole poster is the link. skip: the product whose page this is."""
    items = []
    for p in lineup_order():
        slug = p["slug"]
        if slug not in SHEETS or slug == skip:
            continue
        items.append(f"""<li class="p-{slug}"><a href="{root}{slug}/index.html" aria-label="{html.escape(p['name'])}: {html.escape(LINEUP_ART[slug]['line'])}">
        <img class="art" src="{root}assets/art/{slug}-1024.webp" srcset="{root}assets/art/{slug}-640.webp 640w, {root}assets/art/{slug}-1024.webp 1024w" sizes="(max-width: 720px) 72vw, (max-width: 1180px) 33vw, 30vw" width="1024" height="1536" alt="" loading="lazy" decoding="async">
        <span class="face">{wordmark(root, slug, cls="")}<span class="line">{html.escape(LINEUP_ART[slug].get('poster', LINEUP_ART[slug]['line']))}</span><span class="more">Explore{GO}</span></span>
      </a></li>""")
    return "\n      ".join(items)


CLIP_SIZE = {"bearing": (1600, 800)}  # every other recording is 1600 x 900


def clip(root, name, first=False, hero=False):
    """One silent recording. first: it has a still picture, which shows until it plays. assets/site.js fetches the still,
    and then the recording, as the visitor gets near; hero: the still is on the first screen and is fetched at once."""
    still, (width, height) = f'{root}assets/clip/{name}.webp', CLIP_SIZE.get(name, (1600, 900))
    look = (f'poster="{still}"' if hero else f'data-poster="{still}"') if first else 'style="visibility:hidden"'
    without = f'<noscript><img src="{still}" width="{width}" height="{height}" alt=""></noscript>' if first and not hero else ""
    return (f'<video data-clip="{name}" data-src="{root}assets/clip/{name}.mp4" {look} '
            f'width="{width}" height="{height}" muted playsinline preload="none"></video>{without}')


def picks(label, choices, pressed=""):
    buttons = "".join(f'<button type="button" value="{v}" aria-pressed="{"true" if v == pressed else "false"}">{t}</button>'
                      for v, t in choices)
    return f'<div class="picks" role="group" aria-label="{label}">{buttons}</div>'


def stage(root, slug, hero=False):
    """The live part of a chapter: a real recording of the product that answers to the visitor (assets/site.js)."""
    c = lambda *a, **k: clip(root, *a, hero=hero, **k)
    when = 'fetchpriority="high"' if hero else 'loading="lazy"'
    spot = lambda x, y, w, h, label: (f'<button class="spot" type="button" aria-label="{label}" style="left:{(x - w / 2) / 16:g}%;'
                                      f'top:{(y - h / 2) / 9:g}%;width:{w / 16:g}%;height:{h / 9:g}%"><i></i></button>')
    ui = f"{root}assets/ui/shipready/"
    parts = {
        "shipready": ("menu", f'<div class="view" role="group" aria-label="A game menu made with Shipready" data-pages="{ui}">'
                      f'<img src="{ui}menu-1.webp" srcset="{ui}menu-1-800.webp 800w, {ui}menu-1.webp 1600w" sizes="(max-width: 900px) 100vw, 64vw" width="1600" height="900" alt="The main menu of Lighthouse Bay, the demo game: Continue, New Game, Load Game, Settings and Credits over a lighthouse island" {when} decoding="async"></div>',
                      '<p data-say aria-live="polite">The main menu. Pick anything.</p>'),
        "snapbuild": ("street", f'<div class="view">{c("snap-rise", first=True)}{c("snap-drop")}{c("snap-pop")}</div>',
                      picks("How the street arrives", [("rise", "Rise"), ("drop", "Drop"), ("pop", "Pop")], "rise") + "<p>One street, three ways to put it up.</p>"),
        "bearing": ("turn", '<div class="view can-drag" tabindex="0" role="group" aria-label="A view through Bearing. Drag, or press the left and right arrow keys, to turn around.">'
                    + c("bearing", first=True) + "</div>", "<p>Drag to turn. The compass, the markers and the minimap follow.</p>"),
        "interactra": ("lever", f'<div class="view">{c("int-on", first=True)}{c("int-off")}{spot(808, 475, 130, 150, "Pull the lever")}</div>',
                       '<p data-say aria-live="polite">Pull the lever. It is wired to the lamp and the door.</p>'),
        "responsive-fx": ("strike", '<div class="view cuts">' + "".join(
                              f'<button type="button" class="cut{" is-on" if i == 0 else ""}" value="{name}" aria-label="Hit the {label}" style="--cx:{at}">{c("rfx-" + name, first=True)}<b>{title}</b></button>'
                              for i, (name, title, label, at) in enumerate([("wood", "Wood", "wooden dummy", 43.5), ("armour", "Armour", "armoured dummy", 45.5), ("glass", "Glass", "glass pane", 37)])) + "</div>",
                          "<p>One swing, three surfaces. Hit any of them again.</p>"),
        "photoworthy": ("shutter", f'<div class="view camera"><div class="lens">{c("pho-a", first=True)}{c("pho-b")}{spot(400, 450, 120, 120, "Take the photo")}</div></div>',
                        '<p data-say aria-live="polite">Press the shutter.</p>'),
    }
    kind, view, bar = parts[slug]
    return f'<figure class="stage over" data-demo="{kind}">{view}<figcaption class="stage-bar">{bar}</figcaption></figure>'


# ---- Real captures on the product pages: assets/shot/<product>/<name>.webp, and <name>-960.webp when it is a whole
# screen. In a page: {{shot:name|what it shows|caption}}, {{window:name|what it shows}}, {{compare:...}}, {{scrub:...}}. ----

def webp_size(path):
    """Width and height of a WebP picture, read from its header."""
    d = path.read_bytes()[:40]
    if d[12:16] == b"VP8X":
        return int.from_bytes(d[24:27], "little") + 1, int.from_bytes(d[27:30], "little") + 1
    if d[12:16] == b"VP8L":
        bits = int.from_bytes(d[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return int.from_bytes(d[26:28], "little") & 0x3FFF, int.from_bytes(d[28:30], "little") & 0x3FFF


def capture(root, slug, name, alt, sizes="(max-width: 760px) 100vw, 46vw", cls="", lazy=True, late=False):
    """One capture as an <img>. late: assets/site.js fetches it when the visitor gets near."""
    folder = SITE / "assets" / "shot" / slug
    width, height = webp_size(folder / f"{name}.webp")
    full = f"{root}assets/shot/{slug}/{name}.webp"
    small = f"{root}assets/shot/{slug}/{name}-960.webp"
    source = f'src="{full}"'
    if (folder / f"{name}-960.webp").exists():
        source = f'src="{small}" srcset="{small} 960w, {full} {width}w" sizes="{sizes}"'
    if late:
        source = re.sub(r"\b(src|srcset)=", r"data-\1=", source)
    return (f'<img{f' class="{cls}"' if cls else ""} {source} width="{width}" height="{height}" alt="{html.escape(alt)}"'
            f'{' loading="lazy" decoding="async"' if lazy and not late else ""}>')


TILE = {"": "(max-width: 760px) 100vw, 32vw", "half": "(max-width: 760px) 100vw, 46vw", "big": "(max-width: 760px) 100vw, 62vw", "full": "100vw"}


def shot(root, slug, name, alt, caption="", size=""):
    """A capture that opens full size (assets/site.js turns the link into a viewer). size: half, big or full in a gallery."""
    return (f'<figure class="shot{" " + size if size else ""}"><a href="{root}assets/shot/{slug}/{name}.webp" data-view="{html.escape(caption or alt)}">'
            f'{capture(root, slug, name, alt, TILE[size])}</a>{f"<figcaption>{caption}</figcaption>" if caption else ""}</figure>')


def detail(root, slug, name, alt, caption, across="0", down="0"):
    """Part of an editor window, close enough to read, for a small place in a gallery. The whole window opens from it.
    across, down: which part, from 0 (its left side, its top) to 100 (its right side, its bottom)."""
    width, height = webp_size(SITE / "assets" / "shot" / slug / f"{name}.webp")
    return (f'<figure class="shot detail" style="--across:{across};--down:{down};--tall:{height / width * 16 / 9:.3f}"><a href="{root}assets/shot/{slug}/{name}.webp" data-view="{html.escape(caption)}">'
            f'{capture(root, slug, name, alt)}</a><figcaption>{caption}</figcaption></figure>')


def window(root, slug, *parts):
    """Editor windows standing in front of a sheet of the product's colour: name|what it shows for each, then perhaps a
    caption and a size. One wide window, or two tall ones side by side, at the same scale."""
    parts = list(parts)
    size = parts.pop() if parts[-1] in TILE else ""
    caption = parts.pop() if len(parts) % 2 else ""
    pairs = list(zip(parts[::2], parts[1::2]))
    inner = "".join(f'<a href="{root}assets/shot/{slug}/{name}.webp" data-view="{html.escape(caption or alt)}">{capture(root, slug, name, alt)}</a>'
                    for name, alt in pairs)
    cols = " ".join(f'{webp_size(SITE / "assets" / "shot" / slug / f"{name}.webp")[0]}fr' for name, _ in pairs)
    return (f'<figure class="shot{" " + size if size else ""}"><div class="desk" style="--cols:{cols}">{inner}</div>'
            f'{f"<figcaption>{caption}</figcaption>" if caption else ""}</figure>')


def compare(root, slug, before, after, before_label, after_label, alt, start="50"):
    """Two captures of the same view, one over the other. Drag the fold to see more of either."""
    return (f'<figure class="compare" data-demo="compare" style="--at:{start}"><div class="view">'
            f'{capture(root, slug, after, alt)}{capture(root, slug, before, "", cls="before")}<i class="crease" aria-hidden="true"></i>'
            f'<i class="grip" aria-hidden="true"></i><span class="tag tag-a" aria-hidden="true">{before_label}</span><span class="tag tag-b" aria-hidden="true">{after_label}</span>'
            f'<input type="range" min="0" max="100" value="{start}" aria-label="{html.escape(before_label)} or {html.escape(after_label)}: drag to compare">'
            f'</div></figure>')


def scrub(root, slug, names, alt, label):
    """Several captures of one moment in order. Drag along to go through them."""
    names = names.split()
    pictures = "".join(capture(root, slug, n, alt if i == 0 else "", cls="is-on" if i == 0 else "") for i, n in enumerate(names))
    return (f'<figure class="scrub" data-demo="scrub"><div class="view">{pictures}</div>'
            f'<label class="scrub-bar"><span>{label}</span><input type="range" min="0" max="{len(names) - 1}" step="1" value="0"></label></figure>')


def spread(root, slug, left, right, alt):
    """Two square pictures side by side, like an open map."""
    return f'<div class="spread">{capture(root, slug, left, alt)}{capture(root, slug, right, "")}</div>'


PICTURES = {"shot": shot, "detail": detail, "window": window, "compare": compare, "scrub": scrub, "spread": spread}

# The second thing to play with on a product's page: one picture, several versions of it.
# slug: (what the row of buttons is called, [(capture, button, what it shows, line under it, editor window)])
SWAPS = {
    "shipready": ("Save menu style", [
        ("style-dark", "Dark", "The Load Game menu in the Dark style: three saves, each with a picture, a place and the play time", "Dark, the one to start from."),
        ("style-light", "Light", "The same Load Game menu in the Light style", "Light."),
        ("style-fantasy", "Fantasy", "The same Load Game menu in the Fantasy style, on parchment", "Fantasy, on parchment."),
        ("style-sci-fi", "Sci-fi", "The same Load Game menu in the Sci-fi style, dark with cyan lines", "Sci-fi."),
        ("style-cozy", "Cozy", "The same Load Game menu in the Cozy style, in soft pastels", "Cozy, in soft pastels."),
        ("style-minimal", "Minimal", "The same Load Game menu in the Minimal style, black with thin lines", "Minimal."),
    ]),
    "snapbuild": ("Tool", [
        ("stamp", "Stamp", "A house shown as a see-through ghost about to be stamped into a street", "Pick a prefab, click, and it snaps to the grid and its neighbours.", "w-stamp"),
        ("rooms", "Rooms", "A whole building shown as a ghost while its outline is dragged", "Drag a rectangle and a whole building goes down.", "w-rooms"),
        ("road-ghost", "Roads", "A road being drawn along the grid, joining the street", "Drag along the grid: straights, corners and junctions join themselves.", "w-roads"),
        ("brush", "Brush", "Trees painted with the brush, its circle on the last dab", "Paint woods, bushes or rocks.", "w-brush"),
        ("fill", "Fill", "A solar farm laid edge to edge", "Tile an area in one drag.", "w-fill"),
        ("spline", "Spline", "A stone path laid along a curve inside a fenced park", "Paths and fences follow your lines.", "w-spline"),
        ("street", "Street", "Street lights and bins along both sides of a road", "Lights, bins and benches down both sides of a road.", "w-street"),
        ("signs", "Signs", "Shop signs on walls and arrows painted on the road", "Signs with your own text, and road markings.", "w-signs"),
        ("cables", "Cables", "Cables sagging between telegraph poles along a road", "Power lines and bunting that sag.", "w-cables"),
        ("gravity", "Physics", "Traffic cones dropped and settled against each other", "Drop pieces and let them settle.", "w-gravity"),
        ("radial", "Repeat", "Parasols copied in a ring round a planter", "Mirror, row or ring.", "w-radial"),
        ("clipping", "Clipping", "Pieces clipping into a wall, outlined and listed", "Find pieces that clip, and jump to each one.", "w-clipping"),
    ]),
    "bearing": ("Look", [
        ("explorer", "Explorer", "The compass, minimap, objective tracker and marker in the Explorer look", "Explorer."),
        ("tactical", "Tactical", "The same view in the Tactical look, with a square minimap", "Tactical, with a square minimap."),
        ("minimal", "Minimal", "The same view in the Minimal look, with thin lines", "Minimal, for games that show very little."),
        ("holo", "Holo", "The same view in the Holo look, with glowing outlines", "Holo."),
    ]),
    "interactra": ("Moment", [
        ("saved", "Before saving", "A house with a powered door, a lever, a lamp and furniture, before saving", "Built by a player: walls, a powered door, its lever and a lamp."),
        ("cleared", "Cleared", "The same place with everything that was built gone", "The same place, with everything that was built taken away."),
        ("loaded", "After loading", "The same house again after loading", "One load, and it is all back."),
    ]),
    "responsive-fx": ("Look", [
        ("arcade", "Arcade Punch", "A sword hit on armour with a big red 33 and a burst of lines", "Arcade Punch: big numbers with a burst."),
        ("classic", "Classic", "The same hit with a plain golden number", "Classic: a golden number, nothing else in the way."),
        ("fantasy", "Fantasy Relic", "The same hit with the number in a golden ring", "Fantasy Relic: the number in a golden ring."),
        ("tactical", "Tactical Clean", "The same hit with a small blue number in a frame", "Tactical Clean: small, blue and quiet."),
    ]),
    "photoworthy": ("Camera", [
        ("body-slr", "SLR", "A horse seen through an SLR viewfinder with focus points", "An SLR viewfinder, with focus points and exposure."),
        ("body-back", "Camera back", "The same horse on the screen of a digital camera, with its dials", "The screen and dials of a digital camera."),
        ("body-phone", "Phone", "The same horse on a phone's camera screen", "A phone, held sideways."),
        ("body-camcorder", "Camcorder", "The same horse in a camcorder's screen with REC and a clock", "A camcorder, recording."),
        ("body-instant", "Instant", "The same horse in the square window of an instant camera", "An instant camera. Its prints develop in the player's hand."),
        ("body-rangefinder", "Rangefinder", "The same horse through a rangefinder with bright frame lines", "A rangefinder, with bright frame lines."),
        ("body-disposable", "Disposable", "The same horse through the small window of a yellow disposable camera", "A disposable, with a scratched little window."),
        ("body-booth", "Photo booth", "The same horse in a photo booth between red curtains", "A photo booth that prints a strip of four."),
    ]),
}


def swap(root, slug):
    """The picture with its row of choices. The first choice shows without any script."""
    label, choices = SWAPS[slug]
    leaves = []
    for i, (name, title, alt, line, *side) in enumerate(choices):
        late = i > 0
        panel = capture(root, slug, side[0], "", cls="side", late=late) if side else ""
        leaves.append(f'<div class="leaf{"" if late else " is-on"}" data-leaf="{name}" data-line="{html.escape(line)}">'
                      f'{capture(root, slug, name, alt, "(max-width: 900px) 100vw, 84vw", late=late)}{panel}</div>')
    kind = " swap-side" if len(choices[0]) > 4 else ""
    return (f'<figure class="swap{kind}" data-demo="swap">{picks(label, [(c[0], c[1]) for c in choices], choices[0][0])}'
            f'<div class="view">{"".join(leaves)}<i class="crease" aria-hidden="true"></i></div>'
            f'<figcaption data-say aria-live="polite">{html.escape(choices[0][3])}</figcaption></figure>')


# ---- Trailers. The recording plays on the page itself: assets/clip/<product>-trailer.mp4, with assets/shot/<product>/trailer.webp
# and trailer-960.webp as its picture. Without JavaScript the picture is a link to the same trailer on YouTube. In a page:
# {{trailer}}, inside a section with id="trailer"; any link to #trailer plays it too (assets/site.js). ----
TRAILERS = {  # slug: (its YouTube address, how many seconds, the line under it)
    "snapbuild": ("https://www.youtube.com/watch?v=Qd1N7R2KRWo", 45, "The trailer: 45 seconds, with music and no talking."),
}


def trailer(root, slug):
    """The trailer in the frame of a real capture, waiting for a press on its picture."""
    if slug not in TRAILERS:
        return ""
    address, seconds, line = TRAILERS[slug]
    name = f"{next(p['name'] for p in PRODUCTS if p['slug'] == slug)} trailer"
    picture = capture(root, slug, "trailer", "", "(max-width: 900px) 100vw, (max-width: 1830px) 91vw, 1664px")
    return (f'<figure class="film"><div class="view"><a class="film-open" href="{address}" rel="noopener" data-film="{root}assets/clip/{slug}-trailer.mp4" '
            f'data-name="{name}" aria-label="Play the {name}, {seconds} seconds">{picture}<span class="film-play"><i></i></span></a></div>'
            f'<figcaption class="stage-bar"><p>{line}</p><a href="{address}" rel="noopener">Watch on YouTube</a></figcaption></figure>')


MODEL = {"shipready": "sail", "snapbuild": "house", "bearing": "compass", "interactra": "lever", "responsive-fx": "impact", "photoworthy": "frame"}


def paper(slug, side="left", start="", to=".stage", play=False, room=""):
    """The place where the strip folds into this product's paper model (assets/fold.js draws it). start: what the strip
    comes out from under, or "edge" when it comes in from the edge of the page. play: the model itself can be pressed
    too; it does what the demo's own controls do, so it is left out for keyboards and screen readers. room: the words
    it may grow towards when the page is wide (Snapbuild's street)."""
    accent, deep = SHEETS[slug]
    return (f'<div class="fold-slot" data-fold="{MODEL[slug]}" data-side="{side}" data-accent="{accent}" data-page="{deep}"'
            f'{f' data-from="{start}"' if start else ""}{f' data-room="{room}"' if room else ""} data-to="{to}">'
            f'{'<button class="nudge" type="button" tabindex="-1" aria-hidden="true"></button>' if play else ""}</div>')


# How each chapter of the home page is laid out, and on which side its words stand (styles.css: "Home: a chapter ...")
LAYOUT = {"shipready": ("split", "left"), "snapbuild": ("wide", "right"), "bearing": ("tape", "left"),
          "interactra": ("split", "right"), "responsive-fx": ("cuts", "left"), "photoworthy": ("panel", "right")}


def chapters(root):
    """The home page's six chapters: the paper model, the words, and the product itself to try. In the order a phone shows them."""
    rows, before, high = [], ".fan", " lay-r"  # high: the side on which this sheet arrives first, away from the last words of the one above
    for p in (q for q in lineup_order() if q["slug"] in SHEETS):
        slug, art, (layout, side) = p["slug"], LINEUP_ART[p["slug"]], LAYOUT[p["slug"]]
        accent, deep = SHEETS[slug]
        buttons = [f'<a class="btn" href="{root}{slug}/index.html">Explore {html.escape(p["short"])}</a>']
        if slug not in NO_WEB_DEMO and (SITE / slug / "demo" / "index.html").exists():
            buttons.append(f'<a class="btn btn-ghost" href="{root}{slug}/demo/index.html">Play the demo</a>')
        links = []
        if p["status"] == "live" and p.get("store"):
            links.append(f'<a class="pill pill-live" href="{p["store"]}" rel="noopener">On the Asset Store</a>')
        if (SITE / slug / "docs" / "index.html").exists():
            links.append(f'<a href="{root}{slug}/docs/index.html">Docs</a>')
        ticks = "".join(f"<li>{html.escape(tick)}</li>" for tick in art["ticks"])
        tape = '\n    <div class="tape over" aria-hidden="true"></div>' if layout == "tape" else ""
        rows.append(f"""<section class="chapter chapter-{layout} chapter-{side} sheet-product p-{slug} lay{high}" id="{slug}" data-sheet data-name="{html.escape(p['short'])}" data-accent="{accent}" aria-labelledby="{slug}-title">
  <div class="chapter-row">
    {paper(slug, side, "edge" if layout == "tape" else before, play=True, room=".chapter-head h3" if layout == "wide" else "")}{tape}
    <div class="chapter-head over" data-in>
      <h2 id="{slug}-title">{wordmark(root, slug, p['name'])}</h2>
      <h3>{html.escape(art['tagline'])}</h3>
    </div>
    {stage(root, slug)}
    <ul class="ticks over" data-in>{ticks}</ul>
    <div class="chapter-more over" data-in>
      <div class="btn-row">{''.join(buttons)}</div>
      <div class="chapter-links">{''.join(links)}</div>
    </div>
  </div>
</section>""")
        before, high = f"#{slug} .view", " lay-r" if side == "left" else ""
    return "\n\n".join(rows)


def footer_products(root):
    return "\n          ".join(f'<li><a href="{root}{p["slug"]}/index.html">{html.escape(p["short"])}</a></li>'
                              for p in lineup_order())

NAV = [
    ("products", "Products", "index.html#products"),
    ("docs", "Docs", "docs/index.html"),
    ("support", "Support", "support/index.html"),
]


def header(root, active):
    items = []
    for key, label, href in NAV:
        current = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{root}{href}"{current}>{label}</a></li>')
    items.append(f'<li class="nav-store"><a href="{PUBLISHER_URL}" rel="noopener">Asset Store</a></li>')
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="{root}index.html" aria-label="Rare Geometry home"><i></i></a>
    <nav aria-label="Main">
      <ul class="nav">
        {"".join(items)}
      </ul>
    </nav>
  </div>
</header>"""


def soon_or_link(url, label):
    return f'<a href="{url}" rel="noopener">{label}</a>' if url else f'<span>{label} (soon)</span>'


def footer(root):
    return f"""<footer class="site-footer" data-sheet>
  <div class="wrap over">
    <div class="footer-grid">
      <div class="footer-brand">
        <p>Core systems, carefully built.</p>
      </div>
      <div>
        <h2>Products</h2>
        <ul>
          {footer_products(root)}
        </ul>
      </div>
      <div>
        <h2>Learn</h2>
        <ul>
          <li><a href="{root}docs/index.html">Documentation</a></li>
          <li><a href="{root}support/index.html">Troubleshooting and help</a></li>
          <li><a href="{PUBLISHER_URL}" rel="noopener">Asset Store page</a></li>
        </ul>
      </div>
      <div>
        <h2>Help</h2>
        <ul>
          <li><a href="{root}support/index.html">Support</a></li>
          <li><a href="mailto:{EMAIL}">Email</a></li>
          <li>{soon_or_link(DISCORD_URL, "Discord")}</li>
          <li>{soon_or_link(ISSUES_URL, "Bug tracker")}</li>
          <li><a href="{GITHUB_URL}" rel="noopener">GitHub</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-word" aria-hidden="true"></div>
    <div class="footer-base">
      <p>&copy; {YEAR} Rare Geometry. Unity is a trademark of Unity Technologies.</p>
      <p>No trackers, no cookies, no analytics.</p>
    </div>
  </div>
</footer>"""


def og_image(path):
    """The link-preview picture: a kit's own social art on its pages, the Rare Geometry card everywhere else."""
    if path.startswith("prefab-builder/"):
        return "prefab-builder/social.jpg"
    if path.startswith("shipready/"):
        return "shipready/social.jpg"
    if path.startswith("snapbuild/"):
        return "snapbuild/social.jpg"
    if path.startswith("bearing/"):
        return "bearing/social.jpg"
    if path.startswith("interactra/"):
        return "interactra/social.jpg"
    if path.startswith("responsive-fx/"):
        return "responsive-fx/social.jpg"
    if path.startswith("photoworthy/"):
        return "photoworthy/social.jpg"
    return "og-image.jpg"


def body_class(path):
    """A product's pages carry its class (p-<slug>), which sets its accent colour in styles.css."""
    slug = path.split("/")[0].replace("prefab-builder", "snapbuild")  # what it is called now
    return f' class="p-{slug}"' if "/" in path and slug in LINEUP_ART else ""


# A page is shown as soon as it can be, often before any other script runs. The browser asks right then whether pictures may
# travel here from the page before, and only knows the answer once styles have been worked out: so this is said, and read, first.
HEAD_START = """<style>@media (prefers-reduced-motion: no-preference) { @view-transition { navigation: auto; } }</style>
<script>document.documentElement.className = "js"; getComputedStyle(document.documentElement).color</script>"""


def sheet_colour(path):
    """The colour of the page's first sheet. Phones paint their own bar with it, and assets/site.js keeps it in step."""
    slug = path.split("/")[0].replace("prefab-builder", "snapbuild")
    return SHEETS[slug][1] if "/" in path and slug in SHEETS else "#14181F"


def site_scripts(root, body):
    """The site's own scripts. The paper (fold.js) only goes on pages that have a place for it."""
    fold = f'<script src="{root}{stamped("assets/fold.js")}" defer></script>\n' if "data-fold=" in body else ""
    return f'{fold}<script src="{root}{stamped("assets/site.js")}" defer></script>\n'


def page(root, active, title, description, body, path, scripts=""):
    full_title = "Rare Geometry" if title == "Rare Geometry" else f"{title} | Rare Geometry"
    canonical = f"{SITE_URL}/{path}".replace("/index.html", "/")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="{sheet_colour(path)}">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:site_name" content="Rare Geometry">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}/{stamped('assets/img/' + og_image(path))}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/favicon-32.png" type="image/png" sizes="32x32">
<link rel="icon" href="{root}assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}assets/favicon-180.png">
{HEAD_START}
<link rel="preload" href="{root}assets/font/rg-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/font/rg-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}{stamped('styles.css')}">
</head>
<body{body_class(path)}>
{header(root, active)}
<div{' data-fold-stage' if 'data-fold=' in body else ''}>
<main id="main">
{body}
</main>
{footer(root)}
</div>
{site_scripts(root, body)}{scripts}
</body>
</html>
"""


def product_parts(root, slug):
    """What a product's own page gets from here: its paper model, wordmark, tagline and the live part of the hero."""
    if slug not in SHEETS:
        return {}  # the retired kits keep only their manuals
    name = next(p["name"] for p in PRODUCTS if p["slug"] == slug)
    return {
        "paper": paper(slug, play=True), "wordmark": wordmark(root, slug, name), "tagline": html.escape(LINEUP_ART[slug]["tagline"]),
        "stage": stage(root, slug, hero=True), "swap": swap(root, slug), "trailer": trailer(root, slug),
        "poster": f'<img class="cta-art" src="{root}assets/art/{slug}-1024.webp" srcset="{root}assets/art/{slug}-640.webp 640w, {root}assets/art/{slug}-1024.webp 1024w" '
                  f'sizes="(max-width: 860px) 100vw, 40vw" width="1024" height="1536" alt="" loading="lazy" decoding="async">',
        "rule": f'<div class="fold-slot fold-rule" data-fold="rule" data-side="right" data-accent="{SHEETS[slug][0]}" data-page="#F3F0E8" data-from=".product-hero .view"></div>',
    }


def fill(text, root, slug=""):
    """Replaces {{name}} placeholders in a page fragment. slug: the kit the page is about, left out of {{more_from}}."""
    values = {
        "more_from": more_from(root, slug),
        "root": root, "store": STORE_URL, "store_shipready": SHIPREADY_STORE_URL, "store_rfx": RFX_STORE_URL, "publisher": PUBLISHER_URL, "email": EMAIL,
        "version": PREFAB_VERSION, "external": ICON_EXTERNAL,
        "discord_button": discord_button(), "support": support_section(root, slug), "help_doors": help_doors(root),
        "help_products": help_products(root), "rule": '<div class="fold-slot fold-rule" data-fold="rule" data-page="#F3F0E8"></div>',
        "posters": posters(root), "chapters": chapters(root), "go": GO,
        **product_parts(root, slug),
        "monogram": (SITE / "assets" / "brand" / "monogram.svg").read_text(encoding="utf-8").strip(),
        "discord": DISCORD_URL, "issues": ISSUES_URL,
    }
    text = re.sub(r"\{\{(shot|detail|window|compare|scrub|spread):([^}]+)\}\}",
                  lambda m: PICTURES[m.group(1)](root, slug, *[part.strip() for part in m.group(2).split("|")]), text)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], text)


def more_from(root, slug):
    """The other products, as folded posters linking to their pages (Shipping Standard: cross-link every product)."""
    return f"""<section class="section index sheet-ivory" data-sheet aria-labelledby="more-title">
  <div class="wrap over">
    <div class="section-head">
      <h2 id="more-title">More from Rare Geometry</h2>
      <p>Every product works on its own. Use several and they share saves, accessibility choices, a look and one support channel.</p>
    </div>
    <ol class="fan" aria-label="More products">
      {posters(root, slug)}
    </ol>
  </div>
</section>"""


def door(href, title, line, more=""):
    """One way to get help: a whole row is the link."""
    return f'<li><a href="{href}"{more}><strong>{title}</strong><span>{line}</span>{GO}</a></li>'


def help_doors(root, slug="", subject="Rare%20Geometry"):
    """Every way to get help, best first. slug: a product whose manual has its own help page."""
    if slug and (SITE / slug / "docs" / "support.html").exists():
        first = door(f"{root}{slug}/docs/support.html", "Help and troubleshooting", "Common problems and their fixes, and what to include when you ask.")
    elif slug:
        first = door(f"{root}support/index.html", "Support page", "Every way to get help with Rare Geometry tools, in one place.")
    else:
        first = door(f"{root}docs/index.html", "Documentation", "A quick start and a page for every feature, for every product.")
    rows = [first]
    if DISCORD_URL:
        rows.append(door(DISCORD_URL, "Discord", "Ask questions, share what you build, hear about updates first.", ' rel="noopener"'))
    if ISSUES_URL:
        rows.append(door(ISSUES_URL, "Report a bug", "Open an issue on GitHub and follow it until it is fixed.", ' rel="noopener"'))
    rows.append(door(f"mailto:{EMAIL}?subject={subject}%20support", "Email", EMAIL))
    return f'<ul class="doors">{"".join(rows)}</ul>'


# Where each product's "Copy system info" is, as its own manual says it
SYSTEM_INFO = {
    "shipready": "The <strong>?</strong> in any Shipready window, then <strong>Copy system info</strong>",
    "snapbuild": "In the Level Builder: <strong>&#8942; &gt; Copy support info</strong>",
    "bearing": "<strong>Tools &gt; Bearing &gt; Help and Support</strong>",
    "interactra": "<strong>Tools &gt; Interactra &gt; Help and Support</strong>",
    "responsive-fx": "<strong>Tools &gt; Responsive FX &gt; Help and Support</strong>",
    "photoworthy": "<strong>Tools &gt; Photoworthy &gt; Help and Support</strong>",
}


def help_products(root):
    """The support page: one row per product, with where its system info is and links to its own answers."""
    rows = []
    for p in lineup_order():
        slug = p["slug"]
        if slug not in SYSTEM_INFO:
            continue
        parts = p.get("troubleshooting") or [("troubleshooting.html", "")]
        fixes = "".join(f'<a href="{root}{slug}/docs/{out}">{"Troubleshooting" if not part else part}</a>'
                        for out, part in parts if (SITE / slug / "docs" / out).exists())
        if len(parts) > 1:
            fixes = f'<span>Troubleshooting:</span>{fixes}'
        rows.append(f'<li class="p-{slug}"><h3>{wordmark(root, slug, p["name"])}</h3><p>{SYSTEM_INFO[slug]}</p>'
                    f'<div class="row-links"><a href="{root}{slug}/docs/index.html">Manual</a>{fixes}</div></li>')
    return f'<ul class="lineup">{"".join(rows)}</ul>'


def support_section(root, slug):
    """A Support block for a product's own page: its docs help page, Discord, the bug tracker and email."""
    product = next((p for p in PRODUCTS if p["slug"] == slug), None)
    if not product:
        return ""
    subject = product["name"].replace("All In One ", "").replace(" ", "%20")
    return f"""<section class="section help sheet-product" id="support" data-sheet aria-labelledby="support-title">
  <div class="wrap help-row over">
    <div class="section-head">
      <h2 id="support-title">Help with {product.get("the", "the ")}{html.escape(product["short"])}</h2>
      <p>Stuck, found a bug or have an idea? Pick whichever is easiest. Every message gets an answer.</p>
    </div>
    {help_doors(root, slug, subject)}
  </div>
</section>"""


def discord_button():
    if DISCORD_URL:
        return f'<a class="btn" href="{DISCORD_URL}" rel="noopener">Join the Discord {ICON_EXTERNAL}</a>'
    return f'<a class="btn" href="mailto:{EMAIL}">Email us</a>'


# ---- Pictures in the manuals. The site adds these to a product's docs pages; the words still come from the
# Documentation folder that ships in the package. slug -> page.html -> [(picture under assets/img/, caption, where)].
# "where" is the id of the section heading the picture goes under; leave it out for under the page's opening
# paragraph. shot/<product>/<name> is one of the clean captures the product pages use (assets/shot); several with + between
# them stand side by side. Every picture is a real capture. A product's own
# "page_images" in PRODUCTS (one picture per page) still works and is added to these. ----

DOC_IMAGES = {
    "bearing": {
        "getting-started.html": [
            ("bearing/docs/14-setup-wizard.jpg", "The Setup Wizard: add the HUD, mark your objects, pick the objective.", "1-add-the-hud"),
            ("bearing/docs/01-hero.jpg", "After the wizard: the compass, the objective tracker and the minimap, with the objective marked in the world.", "4-press-play"),
        ],
        "samples.html": [("bearing/docs/01-demo-in-editor.jpg", "The demo island, open in the editor.")],
        "chart-table.html": [("shot/bearing/chart", "The Chart Table lists every place in the level.")],
        "hud.html": [
            ("bearing/docs/01-hero.jpg", "The HUD: compass along the top, objective tracker top right, minimap bottom left and a marker over the objective."),
            ("bearing/docs/18-skins-fantasy.jpg", "The same HUD with the Fantasy frames.", "look"),
        ],
        "make-it-yours.html": [("bearing/docs/02-four-looks.jpg", "The four ready-made looks on the same scene.")],
        "visibility.html": [("bearing/docs/20-calm.jpg", "Calm by default: only the objective and what is close by show on screen.")],
        "map.html": [
            ("bearing/docs/15-map-from-world.jpg", "A level seen from above, and the Clean map made from it.", "making-a-clean-map"),
            ("bearing/docs/03-full-map.jpg", "The full-screen map: places, the tracked objective, the map key and the controls along the bottom.", "the-full-screen-map"),
            ("bearing/docs/07-floors.jpg", "A building's ground floor on the map.", "floors"),
        ],
        "discovery.html": [
            ("bearing/docs/06-lookout-reveal.jpg", "Fog of war: a lookout reveals the land around it.", "fog-of-war"),
            ("bearing/docs/05-discovery.jpg", "Discovering a place: the banner, and its icon turning from a question mark.", "regions"),
        ],
        "routes.html": [("bearing/docs/08-route.jpg", "A route to the objective that follows the road and the bridge.", "routes")],
        "player-map.html": [
            ("bearing/docs/map-pin-editor-explorer.jpg", "A player placing a pin: name, icon and colour.", "pins-and-stamps"),
            ("bearing/docs/10-after-fast-travel.jpg", "Arriving at a camp after fast travel.", "fast-travel"),
        ],
        "scan-and-entities.html": [
            ("bearing/docs/09-world-scan.jpg", "A world scan: the ring sweeps out and marks what it passes.", "world-scan"),
            ("bearing/docs/10-entities.jpg", "Moving entities: two boats tracked in the world and on the minimap.", "moving-entities"),
        ],
        "sharing.html": [("bearing/docs/11-sharing.jpg", "A marker shared by another player, in the world and on the compass.")],
        "fit-your-game.html": [("bearing/docs/12-player-options.jpg", "The player options screen: players choose what the map and HUD show, within your limits.")],
        "2d.html": [("bearing/docs/17-top-down.jpg", "Bearing in a top-down game.")],
        "trails.html": [("bearing/docs/04-chain-wired.jpg", "A chain of objectives set up in the Chart Table.")],
    },
    "interactra": {
        "getting-started.html": [("shot/interactra/wires-tidy", "The demo house: one lever, wired to the lamp and to the door.", "1-try-the-demo-1-minute")],
        "setup-wizard.html": [
            ("shot/interactra/w-wizard", "The Setup Wizard has found a door and a drawer in this cabinet by their names.", "models-with-moving-parts"),
            ("shot/interactra/scene", "The preview in the Scene view shows how far the door swings before you create anything.", "the-preview"),
        ],
        "ways-to-interact.html": [("shot/interactra/door", "One door, two actions: tap to open, hold to lock, each with its own prompt line.")],
        "components.html": [("shot/interactra/locked+shot/interactra/drawers+shot/interactra/keypad+shot/interactra/dial", "A door that needs its key, drawers and cupboards, a keypad and a combination dial.", "on-the-objects")],
        "hands-on-objects.html": [("shot/interactra/inspect+shot/interactra/note", "Pick a key up and turn it around, or read a note.")],
        "more-objects.html": [
            ("shot/interactra/valve", "A valve: turn it step by step, or drag it.", "things-to-turn-and-dial"),
            ("shot/interactra/ladder", "A ladder, with its prompt.", "things-to-climb-and-sit-on"),
            ("shot/interactra/crate", "A crate, just after it broke.", "things-that-break"),
            ("shot/interactra/elevator", "An elevator with its doors open.", "elevators-and-moving-platforms"),
        ],
        "power-and-puzzles.html": [("shot/interactra/wire", "Wiring a lever to a door: aim at one, then at the other.")],
        "build-feel-and-wiring.html": [
            ("shot/interactra/blueprint", "A blueprint wall. The player holds a button to finish it.", "blueprints"),
            ("shot/interactra/debris", "A wall coming apart after it was removed.", "debris-when-a-piece-is-removed"),
            ("shot/interactra/wires-tidy+shot/interactra/wires-loose+shot/interactra/wires-straight+shot/interactra/wires-hidden", "The four wire looks: tidy, loose, straight and hidden.", "wire-looks"),
            ("shot/interactra/throw", "The arc shows where a thrown crate will land.", "thrown-objects"),
        ],
        "prompts.html": [("shot/interactra/locked", "Two actions on one door, each with the button for the device in the player's hands.")],
        "customizing.html": [("shot/interactra/clean+shot/interactra/industrial+shot/interactra/fantasy+shot/interactra/scifi", "The four ready-made looks: Clean, Industrial, Fantasy and Sci-Fi.")],
        "accessibility.html": [("shot/interactra/options", "The player options screen: prompt size, press instead of hold, captions and reduced motion.")],
        "saving-and-integrations.html": [("shot/interactra/saved+shot/interactra/cleared+shot/interactra/loaded", "The house as it was saved, the empty meadow, and the house after loading.")],
        "tools.html": [("shot/interactra/w-start+shot/interactra/w-test", "The Workbench: where to begin, and the Test page, which says what a player may do with an object and why.", "workbench")],
        "samples.html": [("shot/interactra/menu", "The demo's build menu, with its categories and costs.")],
        "troubleshooting.html": [("shot/interactra/refused", "A refused spot says why. Here a foundation would block the path.")],
    },
    "responsive-fx": {
        "getting-started.html": [("shot/responsive-fx/three", "One volley, three answers: wood splinters, armour sparks, glass shatters.")],
        "impact-lab.html": [("shot/responsive-fx/lab", "Impact Lab: every surface against every kind of contact. Pick a square, press Listen, adjust it.")],
        "surfaces.html": [("shot/responsive-fx/wood+shot/responsive-fx/crit", "The same blade on wood and on armour: the surface decides the response.")],
        "contacts.html": [("shot/responsive-fx/physics", "Tumbling crates get the sound and the effect of the ground they land on.")],
        "noise-and-hearing.html": [
            ("shot/responsive-fx/heard", "A guard hears the player's steps; the meter shows how loud they are.", "let-ai-hear"),
            ("shot/responsive-fx/ring", "Marks around the player point to where each sound came from, even off screen.", "show-the-player"),
        ],
        "player-options.html": [("shot/responsive-fx/options", "The feedback options screen your players get.")],
        "hits.html": [("shot/responsive-fx/glass-1+shot/responsive-fx/glass-2+shot/responsive-fx/glass-3+shot/responsive-fx/glass-4", "Hit by hit, the glass cracks, clouds over and shatters.")],
        "hits-samples.html": [("shot/responsive-fx/duel", "The Response Playground demo.")],
        "hits-profiles.html": [("shot/responsive-fx/classic+shot/responsive-fx/arcade+shot/responsive-fx/fantasy+shot/responsive-fx/tactical", "One hit in four ready-made looks: Classic, Arcade, Fantasy and Tactical.")],
        "hit-recipe-studio.html": [("shot/responsive-fx/studio", "Hit Recipe Studio: drag each part to the moment it should start.")],
        "health-bars.html": [("shot/responsive-fx/boss+shot/responsive-fx/kill", "A boss bar across the top, with small bars over everyone else.")],
        "player-feedback.html": [("shot/responsive-fx/hurt+shot/responsive-fx/low", "A hit from the left, with a mark on that side and red screen edges, and the low-health warning.")],
        "accessibility.html": [("shot/responsive-fx/caption", "Sound captions make important sounds visible.")],
        "hits-2d.html": [("shot/responsive-fx/hits-2d", "The 2D demo, with the panel that changes how a hit feels.")],
        "steps.html": [("shot/responsive-fx/snow", "Footprints follow the character across the snow.")],
        "response-graph.html": [("shot/responsive-fx/w-graph", "The Response Graph with its sample: when something happens, check the rule, then fire the response.")],
        "why-no-feedback.html": [("shot/responsive-fx/w-why+shot/responsive-fx/w-why-step", "The two windows before Play is pressed: one checks a character that gets hit, the other a character that walks.")],
        "integrations.html": [],
        "hits-setup-wizard.html": [("shot/responsive-fx/w-hit-setup", "Hit Setup: what gets hit, how it feels and where its health comes from.")],
        "feedback-player.html": [("shot/responsive-fx/player", "A Feedback Player on a barrel, with one row for each thing that happens.")],
        "steps-characters.html": [("shot/responsive-fx/types", "Two legs, four legs, many legs, wheels, hopping, hovering and slithering, each with its own trail.")],
        "effects-and-footprints.html": [("shot/responsive-fx/types", "Two legs, four legs, many legs, wheels, hopping, hovering and slithering: every kind of walker leaves its own trail.")],
        "ai-hearing.html": [("shot/responsive-fx/heard", "A guard turns towards a sound; the meter shows how loud the player is.")],
        "surface-zones.html": [("shot/responsive-fx/dry+shot/responsive-fx/rain", "The same patch of dirt, dry and in the rain.")],
        "steps-2d.html": [("shot/responsive-fx/panel", "A 2D walker, with the panel that says which surface was found and which response played.")],
        "steps-samples.html": [("shot/responsive-fx/campfire", "One corner of the demo: a campfire that hurts to stand in.")],
    },
    "snapbuild": {
        "getting-started.html": [("shot/snapbuild/world", "A whole town made with Snapbuild from one modular pack.")],
        "world-builder-window.html": [("shot/snapbuild/w-home+shot/snapbuild/w-stamp", "The Level Builder: its home page, and Build > Stamp with a kit's pieces in the palette.")],
        "adding-packs.html": [("shot/snapbuild/w-review", "The review screen: what each piece was recognised as.", "3-the-review-screen")],
        "place-tab.html": [
            ("shot/snapbuild/stamp", "Stamp: a see-through ghost shows the piece before it goes down.", "stamp"),
            ("shot/snapbuild/brush", "Brush: paint pieces across the ground.", "brush"),
            ("shot/snapbuild/fill", "Fill: cover an area in one go.", "fill"),
            ("shot/snapbuild/road-ghost+shot/snapbuild/road", "Roads: drag along the grid, and the straights, corners and junctions join themselves.", "roads"),
        ],
        "build-catalog.html": [("shot/snapbuild/w-catalog", "Kit > Catalog.")],
        "rooms.html": [("shot/snapbuild/rooms+shot/snapbuild/built", "Drag a box and get a building: walls, corners, windows, roof and door.")],
        "dress-tab.html": [("shot/snapbuild/street", "A street with its lights and bins placed along the road.")],
        "move-tab.html": [("shot/snapbuild/arrange-before+shot/snapbuild/arrange-after", "Containers before and after they were lined up and spaced evenly.")],
        "physics-tab.html": [("shot/snapbuild/gravity", "Drop: pieces fall, tumble and settle.")],
        "check-tab.html": [("shot/snapbuild/clipping", "Check > Clipping has found a rock and a bin inside a wall.")],
        "make-playable.html": [("shot/snapbuild/playable", "Places for a map, doors and windows, all marked in the Scene view.")],
        "rules-and-data.html": [("shot/snapbuild/vary-before+shot/snapbuild/vary-after", "One row of houses, repeated and then varied.")],
    },
    "photoworthy": {
        "getting-started.html": [
            ("shot/photoworthy/w-start", "Photo Studio's Start page: the camera, how it plays, what to photograph.", "2-pick-how-it-plays"),
            ("shot/photoworthy/result", "The photo's card: its medal, its points and what earned them.", "4-press-play"),
        ],
        "cameras.html": [
            ("shot/photoworthy/body-instant+shot/photoworthy/body-rangefinder+shot/photoworthy/body-disposable+shot/photoworthy/body-camcorder", "Four of the camera bodies: instant, rangefinder, disposable and camcorder.", "camera-bodies"),
            ("shot/photoworthy/selfie", "A selfie, with a llama behind.", "selfies"),
            ("shot/photoworthy/no-flash+shot/photoworthy/flash", "The same cow at night, without and with the flash.", "the-flash"),
            ("shot/photoworthy/strip", "Four pictures in a row make a photo strip.", "photo-strips"),
            ("shot/photoworthy/match", "The older photo lies over the view, so the player can line it up.", "match-a-shot"),
            ("shot/photoworthy/photo-mode", "The photo mode, on its Lens page.", "the-photo-mode"),
        ],
        "subjects.html": [("shot/photoworthy/hidden+shot/photoworthy/clear", "Half hidden behind a wall, then in clear view: the photo knows the difference.", "how-the-camera-recognises-a-subject")],
        "scoring.html": [
            ("shot/photoworthy/jump", "A horse caught mid-jump: all 100 points and a diamond medal.", "the-six-criteria"),
            ("shot/photoworthy/w-score", "The Score Inspector judges a view without taking a photo, and gives a reason for every line.", "the-score-inspector"),
        ],
        "requests.html": [
            ("shot/photoworthy/w-requests", "The requests in the demo's catalog, each with its rules.", "make-one"),
            ("shot/photoworthy/requests", "The requests page of the journal.", "what-players-see"),
        ],
        "album-and-journal.html": [
            ("shot/photoworthy/album", "The album.", "the-album"),
            ("shot/photoworthy/journal", "The journal, with one animal still to find.", "the-journal"),
        ],
        "screens.html": [
            ("shot/photoworthy/print+shot/photoworthy/contact", "Two ways to show a photo: a print, and a contact sheet.", "after-the-shot-how-a-photo-is-shown"),
            ("shot/photoworthy/options", "The players' options.", "players-options"),
        ],
        "samples.html": [
            ("shot/photoworthy/viewpoint", "The pond in Meadow Trail, from a fixed viewpoint.", "meadow-trail"),
            ("shot/photoworthy/clear", "A station in the Creator Lab.", "creator-lab"),
        ],
    },
    "shipready": {
        "quick-start.html": [
            ("shot/shipready/title", "The title screen of the demo game, Lighthouse Bay.", "2-press-play"),
            ("shot/shipready/readiness", "The Readiness page lists what still needs attention, worst first.", "5-check-before-you-ship"),
        ],
        "launch-desk.html": [("shot/shipready/desk", "The Launch Desk on its Start page.", "start"), ("shot/shipready/look", "The Look page.", "look")],
        "readiness.html": [("shot/shipready/readiness", "One blocker, two warnings and a check to do by hand, each with what to do about it.")],
        "game-look.html": [("shot/shipready/midnight+shot/shipready/parchment", "The same settings screen in two looks, Midnight and Parchment.")],
        "player-options.html": [("shot/shipready/options", "Every setting and what players may do with it.", "settings-players-get")],
        "settings-screens.html": [("shot/shipready/title+shot/shipready/pause+shot/shipready/loading+shot/shipready/credits", "The title screen, the pause menu, the loading screen and the credits of the demo game.")],
        "settings-quick-start.html": [("shot/shipready/settings", "The settings screen while the game runs.", "3-press-play")],
        "settings-themes.html": [("shot/shipready/midnight+shot/shipready/parchment", "One settings screen, two themes.")],
        "settings-accessibility.html": [("shot/shipready/access", "The Accessibility tab."), ("shot/shipready/captions", "A subtitle with the speaker's name in their own colour.", "subtitles")],
        "settings-audio.html": [("shot/shipready/settings", "The Audio tab.", "volumes")],
        "settings-controls-and-rebinding.html": [("shot/shipready/controls", "The Controls tab.")],
        "save-guide.html": [("shot/shipready/save-style", "The Save Menu Style window: pick a style, change it, and see the menu beside it.", "the-save-and-load-menu")],
        "save-quick-start.html": [("shot/shipready/restarted+shot/shipready/restored", "The village after a restart, and after loading: the lamps the player lit are lit again.", "4-try-it")],
        "save-walkthroughs-save-menu.html": [
            ("shot/shipready/style-dark", "The finished menu in the demo game: a picture, the date, the playtime and the chapter on every slot.", "2-try-it"),
            ("shot/shipready/style-light+shot/shipready/style-fantasy+shot/shipready/style-sci-fi+shot/shipready/style-cozy", "Four more of its styles: Light, Fantasy, Sci-Fi and Cozy.", "5-make-it-yours"),
        ],
        "save-walkthroughs-world-objects.html": [("shot/shipready/restarted+shot/shipready/restored", "The same street after a restart and after loading. Each lamp remembers whether it was lit.")],
        "tutorials-quick-start.html": [("shot/shipready/tour", "The demo's first tour points at the New Game button.", "see-it-working-1-minute")],
        "tutorials-coach-marks-and-hints.html": [("shot/shipready/tour", "A coach mark: the screen dims, the target stays bright, and the bubble says what to do.", "coach-marks")],
        "playtest-report-form.html": [("shot/shipready/report", "The form, with the tester's last steps already filled in.")],
        "playtest-debug-overlay.html": [("shot/shipready/debug", "The overlay, open over the demo game.")],
    },
}



def doc_images_for(product, out):
    """The pictures for one docs page: the product's own page_images entry first, then DOC_IMAGES."""
    own = product.get("page_images", {}).get(out)
    return ([tuple(own)] if own else []) + DOC_IMAGES.get(product["slug"], {}).get(out, [])


def doc_file(img):
    """The file behind a picture name in DOC_IMAGES."""
    return SITE / "assets" / (img + ".webp" if img.startswith("shot/") else "img/" + img)


def doc_figure(names, caption, lazy=True):
    """A picture in a manual page, or a few side by side: each opens full size when clicked. Marked so the build can
    replace it later. The one at the top of a page is on screen at once, so it is not loaded lazily."""
    cap, pics, wide = html.escape(caption), [], True
    for img in names.split("+"):
        path = doc_file(img)
        width, height = webp_size(path) if path.suffix == ".webp" else jpeg_size(path)
        url, small = f"../../assets/{path.relative_to(SITE / 'assets').as_posix()}", path.with_name(path.stem + "-960.webp")
        wide = wide and width > height * 1.4
        smaller = f' srcset="{url[:-5]}-960.webp 960w, {url} {width}w" sizes="(max-width: 900px) 92vw, {"30rem" if "+" in names else "46rem"}"' if small.exists() else ""
        pics.append(f'<a href="{url}"><img src="{url}"{smaller} alt="{cap if not pics else ""}" width="{width}" height="{height}"{' loading="lazy" decoding="async"' if lazy else ""}></a>')
    kind = "" if len(pics) == 1 else " is-pair" if wide else " is-windows"
    return f'<figure class="doc-figure{kind}" data-site-figure>{"".join(pics)}<figcaption>{cap}</figcaption></figure>'


SITE_FIGURE = re.compile(r'\n?<figure class="doc-figure[^"]*" data-site-figure>.*?</figure>', re.S)


def add_doc_figures(body_html, images):
    """Puts each picture under its section heading, or under the page's opening paragraph when it names none (or
    when the page no longer has that section). Safe to run again: it takes its own earlier pictures out first."""
    body_html = SITE_FIGURE.sub("", body_html)
    top = []
    for image in images:
        img, caption, where = (tuple(image) + (None,))[:3]
        if not all(doc_file(name).exists() for name in img.split("+")):
            print(f"WARNING: docs picture {img} is not on the site; left out.")
            continue
        heading = re.search(rf'<h2 id="{re.escape(where)}"[^>]*>.*?</h2>', body_html, re.S) if where else None
        if heading:
            body_html = body_html[:heading.end()] + "\n" + doc_figure(img, caption) + body_html[heading.end():]
        else:
            top.append(doc_figure(img, caption, lazy=False))
    if top:
        figs = "".join(top)
        if re.search(r"</h1>\s*<p>.*?</p>", body_html, re.S):
            body_html = re.sub(r"(</h1>\s*<p>.*?</p>)", lambda m_: m_.group(1) + figs, body_html, count=1, flags=re.S)
        else:
            body_html = re.sub(r"(</h1>)", lambda m_: m_.group(1) + figs, body_html, count=1)
    return body_html


def apply_doc_images():
    """Adds the pictures to docs pages already on the site, so a product's manual need not be rebuilt for them."""
    for p in current_products():
        for out in sorted(set(DOC_IMAGES.get(p["slug"], {}))):
            path = SITE / p["slug"] / "docs" / out
            if not path.exists():
                print(f"WARNING: {p['slug']}/docs/{out} has pictures listed but is not on the site.")
                continue
            text = path.read_text(encoding="utf-8")
            start = text.find('<article class="prose" id="doc">')
            end = text.find('<div class="doc-pager">', start)
            if start < 0 or end < 0:
                continue
            new = text[:start] + add_doc_figures(text[start:end], doc_images_for(p, out)) + text[end:]
            if new != text:
                path.write_text(new, encoding="utf-8")
                print("pictures", f"{p['slug']}/docs/{out}")


# ---- Hand-written pages (tools/pages/*.html) ----

HAND_PAGES = [
    # fragment, output, root, active nav, title, description
    ("home.html", "index.html", "", "",
     "Rare Geometry",
     "Unity tools by Rare Geometry: core systems for finished games, each one complete on its own and built to work "
     "together. Documentation, web demos and support."),
    ("prefab-builder.html", "prefab-builder/index.html", "../", "prefab",
     "All In One Prefab Builder Kit",
     "Turn any pack of prefabs into a world-building kit: snap, draw roads, scatter, fence, dress streets, settle with "
     "physics and check your scene, all from one Unity window."),
    ("save-kit.html", "save-kit/index.html", "../", "save",
     "All In One Save Kit",
     "Save and restore player progress, world objects and settings in Unity: no code needed, slots, autosaves, a "
     "finished save menu, backups and automatic recovery from damaged saves. Coming soon to the Asset Store."),
    ("interaction-kit.html", "interaction-kit/index.html", "../", "interact",
     "All In One Interaction Kit",
     "Turn your own Unity prefabs into doors, drawers, switches, pickups, keypads and puzzles: a Setup Wizard, prompts "
     "for every controller, a debugger that says why something can't be used, and optional multiplayer. Coming soon to "
     "the Unity Asset Store."),
    ("runtime-building-kit.html", "runtime-building-kit/index.html", "../", "runtime",
     "All In One Runtime Building Kit",
     "Let players build bases and place furniture at runtime in Unity: your own models become build pieces in about ten "
     "minutes without code, snap through sockets, and every refused spot says why. Coming soon to the Asset Store."),
    ("settings-menu-kit.html", "settings-menu-kit/index.html", "../", "settings",
     "All In One Game Settings & Menu Kit",
     "A finished game front end for Unity: title screen, main menu, settings, pause and loading screens, key rebinding, "
     "accessibility, subtitles and three themes, without code. Coming soon to the Asset Store."),
    ("bug-report-kit.html", "bug-report-kit/index.html", "../", "bugreport",
     "All In One Bug Report Kit",
     "In-game bug reports for Unity: testers press one key and you get one file with their words, a marked-up "
     "screenshot, a replay, logs with stack traces and system info, plus a debug console and a Report Inbox that "
     "clicks to the broken line. Coming soon to the Asset Store."),
    ("footstep-kit.html", "footstep-kit/index.html", "../", "footstep",
     "All In One Surface Footstep Kit",
     "Footsteps for Unity that sound like what your characters walk on: any controller, 3D and 2D, terrain layers, "
     "zones, effects, footprints, AI hearing and a Why No Footstep? debugger. Coming soon to the Asset Store."),
    ("hit-feedback-kit.html", "hit-feedback-kit/index.html", "../", "hitfeedback",
     "All In One Hit Feedback Kit",
     "Make every hit land in Unity: damage numbers, hit flash, hitstop, screen shake, knockback, health bars and sound "
     "from one component, with genre presets and a Why No Feedback? debugger. Coming soon to the Asset Store."),
    ("tutorial-kit.html", "tutorial-kit/index.html", "../", "tutorial",
     "All In One Tutorial Kit",
     "In-game tutorials and onboarding for Unity without code: spotlight any button or object, show a tip, and finish "
     "each step when the player really does it. uGUI, UI Toolkit, 2D and 3D. Free. Coming soon to the Asset Store."),
    ("waypoint-minimap-kit.html", "waypoint-minimap-kit/index.html", "../", "waypoint",
     "All In One Waypoint & Minimap Kit",
     "Show players where to go in Unity: objective markers, edge arrows with distance, a compass bar, a minimap and a "
     "full-screen map, with a one-click map maker, fog of war and region discovery, without code. Coming soon to the Asset Store."),
    ("shipready.html", "shipready/index.html", "../", "",
     "Shipready",
     "Menus, settings, saves, tutorials and playtest tools for Unity in one connected package: title screen, 92 player "
     "settings, crash-safe saves, first-time tours and bug reports with steps. Try the web demo."),
    ("bearing.html", "bearing/index.html", "../", "bearing",
     "Bearing",
     "Compass, minimap, world markers and a full-screen map built from your level for Unity, with routes that follow "
     "your roads, fast travel, fog of war and floors. Play the demo in your browser."),
    ("snapbuild.html", "snapbuild/index.html", "../", "",
     "Snapbuild: Prefab World Builder",
     "Build whole worlds in Unity from the prefabs you already own: stamp and paint them on a grid that snaps, draw roads "
     "that join themselves, dress streets in one click."),
    ("interactra.html", "interactra/index.html", "../", "",
     "Interactra",
     "Make anything interactive, then let players build, for Unity: doors, switches, keys and elevators from your own "
     "prefabs, runtime building with ghosts, blueprints and wiring."),
    ("responsive-fx.html", "responsive-fx/index.html", "../", "rfx",
     "Responsive FX",
     "Game feel for every hit, step and impact in Unity: damage numbers, hitstop and shake, footsteps and footprints, "
     "bullet marks, physics impacts and AI hearing, tuned in one window."),
    ("photoworthy.html", "photoworthy/index.html", "../", "",
     "Photoworthy",
     "A photo mode and photography gameplay for Unity: the camera knows what is in every photo, scores it with "
     "reasons players can read, and photos complete quests, fill a journal and an album. Built-in, URP and HDRP."),
    ("support.html", "support/index.html", "../", "support",
     "Support",
     "Get help with Rare Geometry tools: documentation, bug reports, Discord and email."),
    ("404.html", "404.html", "/", "",
     "Page not found",
     "This page doesn't exist."),
]


def build_pages():
    by_slug = {p["slug"]: p for p in PRODUCTS}
    for fragment, out, root, active, title, description in HAND_PAGES:
        kit = by_slug.get(out.split("/")[0]) if "/" in out else None
        if kit and retired(kit):
            continue
        body = fill((PAGES / fragment).read_text(encoding="utf-8"), root, out.split("/")[0] if "/" in out else "")
        write(out, page(root, active, title, description, body, out))
    write_redirects()
    apply_doc_images()
    build_docs_hub()
    refresh_manuals()


def refresh_manuals():
    """Puts every manual page already on the site into today's frame (header, band, sidebar, footer). Its words, its
    list of pages and its place in the search stay exactly as they are: those only change with --docs."""
    by_slug = {p["slug"]: p for p in PRODUCTS}
    count = 0
    for path in sorted(SITE.glob("*/docs/*.html")):
        text = path.read_text(encoding="utf-8")
        if "docs-shell" not in text:
            continue  # a redirect
        slug, out = path.parent.parent.name, path.name
        find = lambda pattern: re.search(pattern, text, re.S)
        title = html.unescape(find(r'<meta property="og:title" content="(.*?)">')[1])
        description = html.unescape(find(r'<meta name="description" content="(.*?)">')[1])
        links = find(r'<nav class="docs-nav"[^>]*><div class="docs-links">(.*?)</div>\s*<details>')[1]
        article = find(r'<article class="prose" id="doc">\n(.*?)\n?</article>')[1]
        toc = find(r'<nav class="docs-toc".*?</nav>')[0]
        version = find(r'<span class="pill[^"]*">v([\d.]+)</span>')[1]
        product = dict(by_slug[slug], version=version)
        new = manual_page(product, out, title, description, links, article, toc)
        if new != text:
            path.write_text(new, encoding="utf-8")
            count += 1
    print("manual pages refreshed:", count)


def write(out, text):
    if "\u2014" in text or "&mdash;" in text:
        print(f"WARNING: {out} has an em dash; Mark's rule is none on the site. Reword it (a colon or a comma).")
    target = SITE / out
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print("wrote", out)


def start_page(product):
    """The first page of a manual (not every manual calls it getting-started.html)."""
    docs = SITE / product["slug"] / "docs"
    return "getting-started.html" if (docs / "getting-started.html").exists() else "quick-start.html"


def troubleshooting_cards(product):
    """One Troubleshooting card, or one per part for a manual that has several (Shipready)."""
    parts = product.get("troubleshooting")
    if not parts:
        return ('<a class="doc-card" href="troubleshooting.html"><strong>Troubleshooting</strong>'
                '<span>Answers to the most common problems.</span></a>')
    return "\n  ".join(f'<a class="doc-card" href="{out}"><strong>Troubleshooting: {part.lower()}</strong>'
                       f'<span>Answers to the most common problems.</span></a>' for out, part in parts)


# What each manual opens with on docs/index.html: its quick start, then the three pages people look for first
HUB_LINKS = {
    "shipready": [("", "Quick start", "Menus, settings and saves in about five minutes"),
                  ("launch-desk.html", "Launch Desk", "Connect your game, its look and its readiness"),
                  ("make-it-yours.html", "Make it yours", "Everything players see and where you change it"),
                  ("readiness.html", "Ship Readiness Checker", "What it checks, and writing your own checks")],
    "snapbuild": [("", "Getting started", "Installing, render pipelines and the menu"),
                  ("place-tab.html", "Place tools", "Stamp, brush, rows, roads and fill"),
                  ("dress-tab.html", "Dress a street", "Furniture, signs, decals, cables and fences"),
                  ("shortcuts.html", "Keyboard shortcuts", "Every key and mouse control")],
    "bearing": [("", "Quick start", "Waypoints in your own scene in about five minutes"),
                ("map.html", "Maps", "The minimap and the full-screen map"),
                ("chart-table.html", "Chart Table", "Places, states, chains and fast travel"),
                ("fit-your-game.html", "Fit it into your game", "With your own controller, cameras, UI and saves")],
    "interactra": [("", "Quick start", "Your first working door in five minutes"),
                   ("ways-to-interact.html", "Ways to interact", "Press, hold, mash, grab, gaze and touch"),
                   ("build-feel-and-wiring.html", "Build feel and wires", "Build animations, blueprints and wire looks"),
                   ("saving-and-integrations.html", "Saving and integrations", "Every object, with any save system")],
    "responsive-fx": [("", "Quick start", "Four short paths: do the one you need first"),
                      ("surfaces.html", "Surfaces and responses", "Wood, stone and metal, each with its own answer"),
                      ("hit-recipe-studio.html", "Hit Recipe Studio", "One hit reaction as a timeline"),
                      ("feedback-player.html", "Feedback Player", "For every other moment: a pickup, a jump, a button")],
    "photoworthy": [("", "Quick start", "A first photo in about five minutes, no code"),
                    ("cameras.html", "Cameras and photo mode", "Two ways to take photos, with film and lens"),
                    ("scoring.html", "Scoring", "Every point has a reason a player can read"),
                    ("requests.html", "Photo requests", "A quest for a photo")],
}


def build_docs_hub():
    """docs/index.html: every product's manual in one place, with one search over all of them."""
    rows, slugs = [], []
    for p in lineup_order():
        slug = p["slug"]
        if slug not in SHEETS or not (SITE / slug / "docs" / "index.html").exists():
            continue
        slugs.append(slug)
        d = f"../{slug}/docs/"
        links = [(start_page(p), *l[1:]) if n == 0 else l for n, l in enumerate(HUB_LINKS[slug])]
        items = "".join(f'<li><a href="{d}{href}"><strong>{t}</strong><span>{line}</span></a></li>' for href, t, line in links)
        rows.append(f"""<section class="manual sheet-product p-{slug}" data-sheet aria-labelledby="{slug}-manual">
  <img class="band-art" src="../assets/art/{slug}-1024.webp" srcset="../assets/art/{slug}-640.webp 640w, ../assets/art/{slug}-1024.webp 1024w" sizes="(max-width: 760px) 100vw, 34vw" width="1024" height="1536" alt="" loading="lazy" decoding="async">
  <div class="manual-main">
    <h2 id="{slug}-manual">{wordmark('../', slug, p['name'])}</h2>
    <p>{p['summary']}</p>
    <div class="btn-row"><a class="btn" href="{d}index.html">Open the manual</a><span class="pill{' pill-live' if p['status'] == 'live' else ''}">v{p['version']}</span></div>
  </div>
  <ul class="manual-links">{items}</ul>
</section>""")
    body = f"""<section class="section hub-top" data-sheet>
  <div class="wrap over">
    <h1>Six manuals, one search</h1>
    <p class="lead">Step-by-step guides, a page for every feature, and the full shortcut list, kept in step with what ships in each package.</p>
    {docs_search("Search all six manuals", " ".join(slugs))}
  </div>
</section>
{"".join(rows)}"""
    write("docs/index.html", page("../", "docs", "Documentation",
                                  "Documentation for every Rare Geometry Unity tool.", body, "docs/index.html",
                                  f'<script src="../{stamped("assets/docs.js")}" defer></script>'))


# ---- Docs: a kit's offline Documentation/*.md as a documentation site ----

def slugify(value, separator="-"):
    """GitHub's heading anchors, so links written for GitHub (#floors--terrain) keep working."""
    value = value.strip().lower()
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value)
    value = re.sub(r"[^\w\- ]", "", value)
    return value.replace(" ", "-")


def plain(fragment):
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def load_pages(product, docs_dir):
    """[(group, source, output, title)] from Documentation/docs.json, or the product's own list."""
    manifest = docs_dir / "docs.json"
    if manifest.exists():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        # Keep the addresses pages already have (links to them are out in the world)
        known = {src: out for _, src, out, _ in product["pages"]}
        pages = []
        for group in data["groups"]:
            for entry in group["pages"]:
                src = entry["file"]
                if src == "Index.md":
                    out = "index.html"
                else:
                    out = (entry.get("output") or known.get(src)
                           or re.sub(r"(?<!^)(?=[A-Z])", "-", pathlib.Path(src).stem).lower() + ".html")
                pages.append((group["title"], src, out, entry.get("title") or pathlib.Path(src).stem))
        return pages
    return list(product["pages"])


def index_descriptions(index_md):
    """What each page covers, from Documentation/Index.md, by linked file: a table row "| [Page](Page.md) | text |",
    or a list item "- [Page](Page.md): text" (its wrapped lines included)."""
    found = {m.group(1): m.group(2).strip()
             for m in re.finditer(r"^\|\s*\[[^\]]+\]\(([^)#]+\.md)\)\s*\|\s*(.+?)\s*\|\s*$", index_md, re.M)}
    for m in re.finditer(r"^[-*]\s+\[[^\]]+\]\(([^)#]+\.md)\):\s*(.+(?:\n[ \t]+\S.*)*)", index_md, re.M):
        text = re.sub(r"\s+", " ", m.group(2)).strip()
        found.setdefault(m.group(1), text[:1].upper() + text[1:])
    return found


CALLOUT = re.compile(r'<blockquote>\s*<p>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*', re.I)


# Mark's writing rule (2026-10-26): no em dashes anywhere on the site. Docs written before the rule still have them,
# so they're rewritten here: a term and its explanation get a colon, an aside or a joined clause gets a comma.
TERM = re.compile(r"^(\s*(?:[-*+]|\d+\.|>)?\s*(?:\*\*[^*]+\*\*|`[^`]+`)(?:\s*\([^)]*\))?\s*)\u2014\s*")


def undash(md_text):
    md_text = md_text.replace('shows "\u2014" where', "shows a dash where")  # Unity's mixed-value mark, not prose
    out, fenced = [], False
    for line in md_text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if fenced or "\u2014" not in line:
            out.append(line)
            continue
        if line.startswith("#"):
            line = re.sub(r"\s*\u2014\s*", ": ", line, count=1)
        line = TERM.sub(lambda m: m.group(1).rstrip() + ": ", line, count=1)
        line = re.sub(r"^(\s*(?:[-*+]|\d+\.)?\s*)\u2014\s*", r"\1", line)   # a dash opening a line
        line = re.sub(r"([,;:.!?])?\s*\u2014\s*", lambda m: (m.group(1) or ",") + " ", line)
        out.append(line.rstrip() if line.rstrip().endswith(",") else line)
    return "\n".join(out)


def convert(md_text, doc_out, folder=""):
    """Markdown to HTML; returns (html, [(level, id, title)]). folder: the page's subfolder of Documentation, if any."""
    import markdown  # only needed for the docs
    from markdown.extensions.toc import TocExtension

    def relink(match):
        target, anchor = match.group(1), match.group(2) or ""
        key = posixpath.normpath(posixpath.join(folder, target)) if folder else target
        return f"]({doc_out.get(key, target)}{anchor})"

    md_text = undash(md_text)
    # Links between the .md files become links between the .html pages; Images/ moves to img/
    md_text = re.sub(r"\]\((?!https?:)((?:\.\./|[A-Za-z]+/)?[A-Za-z]+\.md)(#[^)]*)?\)", relink, md_text)
    md_text = re.sub(r"\]\((?:\./)?Images/", "](img/" + (folder + "/" if folder else ""), md_text)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists",
                                       TocExtension(slugify=slugify, toc_depth="2-3")])
    out = md.convert(md_text)
    toc = []

    def walk(tokens):
        for t in tokens:
            toc.append((t["level"], t["id"], plain(t["name"])))
            walk(t["children"])
    walk(md.toc_tokens)

    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # GitHub-style callouts: > [!NOTE] ...
    out = CALLOUT.sub(lambda m: f'<blockquote class="note note-{m.group(1).lower()}"><p><strong class="note-title">'
                                f'{m.group(1).title()}</strong> ', out)
    # Images get a frame; their alt text becomes the caption
    out = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)"\s*/?></p>',
                 r'<figure class="doc-figure"><img src="\2" alt="\1" loading="lazy"><figcaption>\1</figcaption></figure>', out)
    # A link icon on every section heading, to share a link to it
    out = re.sub(r'<(h[23]) id="([^"]+)">(.*?)</\1>',
                 r'<\1 id="\2">\3 <a class="anchor" href="#\2" aria-label="Link to this section">#</a></\1>', out)
    return out, toc


def sections(body_html, title, url):
    """Search entries: one per section of a page."""
    entries = []
    parts = re.split(r'(<h[123][^>]*>.*?</h[123]>)', body_html)
    heading, anchor = title, ""
    for part in parts:
        m = re.match(r'<h([123])(?: id="([^"]+)")?[^>]*>(.*?)</h\1>', part)
        if m:
            heading = plain(re.sub(r'<a class="anchor".*?</a>', "", m.group(3)))
            anchor = m.group(2) or ""
            continue
        text = plain(part)
        if text or anchor:
            entries.append({"p": title, "h": heading, "u": url + (f"#{anchor}" if anchor else ""), "x": text[:600]})
    return entries


# ---- The Keyboard shortcuts page, read from the kit's [Shortcut] attributes ----

KEY_NAMES = {"LeftBracket": "[", "RightBracket": "]", "Backspace": "Backspace", "Return": "Enter", "Space": "Space",
             "Escape": "Esc", "Delete": "Delete", "Tab": "Tab", "Minus": "-", "Equals": "=", "Comma": ",",
             "Period": ".", "Slash": "/", "Backslash": "\\", "Semicolon": ";", "Quote": "'", "BackQuote": "`"}


def key_label(code):
    if code.startswith("Alpha"):
        return code[5:]
    if code.startswith("Keypad"):
        return "Num " + code[6:]
    return KEY_NAMES.get(code, code)


def kbd(combo):
    return "+".join(f"<kbd>{html.escape(k)}</kbd>" for k in combo)


def read_shortcuts(editor_dir):
    """[(group, action, [keys], hold)] and [(action, keys)] mouse controls, from the C# source."""
    sources = [p.read_text(encoding="utf-8", errors="ignore") for p in sorted(editor_dir.rglob("*.cs"))]
    text = "\n".join(sources)
    consts = dict(re.findall(r'const string (\w+)\s*=\s*"([^"]*)"\s*;', text))
    for name, rest in re.findall(r'const string (\w+)\s*=\s*(\w+\s*\+\s*"[^"]*")\s*;', text):
        base, lit = re.match(r'(\w+)\s*\+\s*"([^"]*)"', rest).groups()
        consts[name] = consts.get(base, "") + lit
    mods = {"AltShift": ["Alt", "Shift"]}
    shortcuts = []
    for kind, args in re.findall(r'\[(Shortcut|ClutchShortcut)\((.*?)\)\]', text):
        parts = [a.strip() for a in re.split(r',(?![^(]*\))', args)]
        m = re.match(r'(?:(\w+)\s*\+\s*)?"([^"]*)"$', parts[0])
        sid = (consts.get(m.group(1), "") if m.group(1) else "") + m.group(2) if m else consts.get(parts[0], "")
        key = next((p.split(".")[1] for p in parts if p.startswith("KeyCode.")), None)
        if not sid or not key:
            continue  # no default key: the user sets one if they want it
        combo = []
        for p in parts:
            if p in mods:
                combo += mods[p]
            for mod in re.findall(r'ShortcutModifiers\.(\w+)', p):
                combo.append({"Action": "Ctrl/Cmd"}.get(mod, mod))
        combo.append(key_label(key))
        path = sid.split("/")[1:] if "/" in sid else [sid]
        if len(path) == 1:
            group, action = "General (anywhere in the editor)", path[0]
        elif path[0] == "Tools":
            group, action = "Pick a tool", " > ".join(path[1:])
            if re.fullmatch(r"Tool \d", action):
                action += " of the open tab"
        elif path[0] == "Tabs":
            group, action = "Switch tabs", path[-1].replace("Tab ", "Tab ") + " (in the order the tabs are shown)"
        else:
            group, action = path[0], " ".join(path[1:])
        shortcuts.append((group, action, combo, kind == "ClutchShortcut"))
    mouse = []
    block = re.search(r'MouseControls\s*=\s*\{(.*?)\};', text, re.S)
    if block:
        mouse = re.findall(r'\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)', block.group(1))
    return shortcuts, mouse


def shortcuts_markdown(product, shortcuts, mouse):
    lines = [f"# Keyboard shortcuts", "",
             f"Every {product['short']} shortcut with its default keys. They are Unity shortcuts, so you can change any of "
             "them in **Edit > Shortcuts** (or the kit's own Settings > Hotkeys), and the tools follow your keys. "
             "Tool keys work while the mouse is over the Scene view or the kit's window.", ""]
    groups = {}
    names = product.get("shortcut_groups", {})
    for group, action, combo, hold in shortcuts:
        groups.setdefault(names.get(group, group), []).append((action, combo, hold))
    order = sorted(groups, key=lambda g: (g != "General (anywhere in the editor)", g in ("Pick a tool", "Switch tabs"), g))
    for g in order:
        lines += [f"## {g}", "", "| Action | Keys |", "|---|---|"]
        for action, combo, hold in groups[g]:
            note = " (press: one step; hold and move the mouse: freely)" if hold else ""
            lines.append(f"| {action}{note} | {kbd(combo)} |")
        lines.append("")
    if mouse:
        lines += ["## Mouse", "", "| Action | How |", "|---|---|"]
        for action, how in mouse:
            lines.append(f"| {action} | {how} |")
        lines.append("")
    return "\n".join(lines)


# ---- Docs pages ----

def docs_nav(groups, current):
    out = []
    for name, items in groups:
        links = "".join(f'<a href="{o}"{" aria-current=\"page\"" if o == current else ""}>{html.escape(t)}</a>'
                        for o, t in items)
        out.append(f'<div class="docs-group">{f"<p class=label>{name}</p>" if name else ""}{links}</div>')
    links = "".join(out)
    return links


def docs_search(label="Search this manual", manuals=""):
    """The search box (assets/docs.js); it is not shown without scripts. manuals: the products to search, for the page of all manuals."""
    return f"""<div class="docs-search"{f' data-manuals="{manuals}"' if manuals else ""}>
    <label class="sr-only" for="docs-q">{label}</label>
    <input id="docs-q" type="search" placeholder="{label}" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="docs-results">
    <kbd class="docs-search-key" aria-hidden="true">/</kbd>
    <div class="docs-results" id="docs-results" role="listbox" aria-label="Results" hidden></div>
  </div>"""


def docs_band(product):
    """The strip of the product's colour over its manual: its name, the version and the way back to the product."""
    slug = product["slug"]
    if slug in SHEETS:
        name = wordmark("../../", slug, product["name"])
        art = f'<img class="band-art" src="../../assets/art/{slug}-640.webp" width="640" height="960" alt="" decoding="async">'
        way = f'<a href="../index.html">About {html.escape(product["short"])}</a>'
    else:  # the retired Prefab Builder Kit 1.0 keeps its manual
        name, art = html.escape(product["name"]), ""
        way = '<a href="../../snapbuild/index.html">Now called Snapbuild</a>'
    return f"""<section class="docs-band sheet-product" data-sheet>
  {art}
  <div class="wrap">
    <p class="docs-name"><a href="index.html">{name}</a><span>Manual</span></p>
    <div class="docs-way"><span class="pill{' pill-live' if product['status'] == 'live' else ''}">v{product['version']}</span>{way}</div>
  </div>
</section>"""


def docs_side(links):
    return f"""<aside class="docs-side" aria-label="Documentation">
  {docs_search()}
  <nav class="docs-nav"><div class="docs-links">{links}</div>
    <details><summary>All pages</summary><div class="docs-links">{links}</div></details>
  </nav>
</aside>"""


def manual_page(product, out, title, description, links, article, toc):
    """One page of a manual: the product's band, the list of pages, the words, and what is on the page."""
    body = f"""{docs_band(product)}
<section class="docs-page sheet-ivory" data-sheet>
<div class="wrap docs-shell">
{docs_side(links)}
<article class="prose" id="doc">
{article}
</article>
{toc}
</div>
</section>"""
    scripts = f'<script src="../../{stamped("assets/docs.js")}" defer></script>'
    path = f"{product['slug']}/docs/{out}"
    return page("../../", "docs", title, description, body, path, scripts)


def toc_html(toc):
    items = [(lvl, i, t) for lvl, i, t in toc if lvl in (2, 3)]
    if len(items) < 2:
        return '<nav class="docs-toc" aria-label="On this page"></nav>'
    lis = "".join(f'<li class="toc-{lvl}"><a href="#{i}">{html.escape(t)}</a></li>' for lvl, i, t in items)
    return f'<nav class="docs-toc" aria-label="On this page"><p class="label">On this page</p><ul>{lis}</ul></nav>'


def report_link(title):
    if not ISSUES_URL:
        return f'<a href="mailto:{EMAIL}?subject=Docs:%20{html.escape(title)}">Something unclear? Tell us</a>'
    # Encoded, so an "&" in a title ("Settings & Menu Kit") stays part of it
    q = urllib.parse.quote_plus(f"Docs: {title}", safe=":")
    return f'<a href="{ISSUES_URL}/new?title={html.escape(q)}" rel="noopener">Something unclear or wrong? Tell us</a>'


def build_docs(product, kit_root):
    import markdown  # noqa: F401  (fail early with a clear message if it isn't installed)
    kit_root = pathlib.Path(kit_root)
    docs_dir = kit_root / "Documentation"
    slug = product["slug"]
    out_dir = SITE / slug / "docs"
    out_dir.mkdir(parents=True, exist_ok=True)

    pages = load_pages(product, docs_dir)
    index_md = (docs_dir / "Index.md").read_text(encoding="utf-8") if (docs_dir / "Index.md").exists() else ""
    descriptions = index_descriptions(index_md)
    m = re.search(r"^Version (\d+\.\d+\.\d+)", index_md, re.M)
    product = dict(product, version=m.group(1) if m else product["version"])
    doc_out = {src: out for _, src, out, _ in pages}
    doc_out["Index.md"] = "index.html"

    # Extra generated pages: shortcuts and changelog, in the last group
    extras = []
    shortcuts, mouse = read_shortcuts(kit_root / "Editor") if (kit_root / "Editor").exists() else ([], [])
    if shortcuts:
        extras.append(("shortcuts.html", "Keyboard shortcuts", shortcuts_markdown(product, shortcuts, mouse),
                       "Every key and mouse control, and how to change them"))
    if (kit_root / "CHANGELOG.md").exists():
        cl = (kit_root / "CHANGELOG.md").read_text(encoding="utf-8")
        cl = re.sub(r"^# .*\n", "# Changelog\n", cl, count=1)
        extras.append(("changelog.html", "Changelog", cl, "What changed in each version"))
        doc_out.setdefault("Changelog.md", "changelog.html")  # a kit's own copy of the changelog
    if "support.html" not in doc_out.values():
        extras.append(("support.html", "Support", support_markdown(product), "Where to get help and how to report a bug"))
    last_group = pages[-1][0] if pages else "Reference"

    groups = []
    for g, _, out, title in pages:
        if not groups or groups[-1][0] != g:
            groups.append((g, []))
        groups[-1][1].append((out, title))
    for out, title, _, _ in extras:
        if groups and groups[-1][0] == last_group:
            groups[-1][1].append((out, title))
        else:
            groups.append((last_group, [(out, title)]))
    if not any(out == "index.html" for _, _, out, _ in pages):
        # The overview (made here, not from a page) opens the sidebar on its own
        groups.insert(0, ("", [("index.html", "Overview")]))
    pages = [p for p in pages if p[2] != "index.html"]

    order = [(o, t, g) for g, items in groups for o, t in items]

    # Pictures from the kit's Documentation/Images
    if (docs_dir / "Images").exists():
        shutil.copytree(docs_dir / "Images", out_dir / "img", dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.meta"))
    for folder in sorted({posixpath.dirname(src) for _, src, _, _ in pages} - {""}):
        if (docs_dir / folder / "Images").exists():
            shutil.copytree(docs_dir / folder / "Images", out_dir / "img" / folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.meta"))

    search = []
    rendered = {}
    folders = {}
    for _, src, out, title in pages:
        text = (docs_dir / src).read_text(encoding="utf-8")
        if product["status"] == "ready":  # not listed yet: nowhere to leave a review
            text = re.sub(r"(?m)^Enjoying [^\n]*review on the Asset Store[^\n]*\n?", "", text)
        rendered[out] = (title, text, descriptions.get(src, ""))
        folders[out] = posixpath.dirname(src)
    for out, title, text, desc in extras:
        rendered[out] = (title, text, desc)

    for i, (out, nav_title, group) in enumerate(order):
        if out == "index.html":
            body_html, toc = docs_home(product, groups, rendered)
            h1 = f"{product['short']} documentation"
        else:
            title, text, _ = rendered[out]
            body_html, toc = convert(text, doc_out, folders.get(out, ""))
            m = re.search(r"<h1[^>]*>(.*?)</h1>", body_html)
            h1 = plain(m.group(1)) if m else title
            images = doc_images_for(product, out)
            if images:
                body_html = add_doc_figures(body_html, images)
            search += sections(body_html, h1, out)
        crumbs = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../../docs/index.html">Docs</a><span>/</span>'
                  f'<a href="index.html">{html.escape(product["short"])}</a>'
                  + (f'<span>/</span><span>{html.escape(group)}</span>' if group else "") + "</nav>")
        prev_card = (f'<a class="pager prev" href="{order[i - 1][0]}"><span class="label">Previous</span>{html.escape(order[i - 1][1])}</a>'
                     if i > 0 else "<span></span>")
        next_card = (f'<a class="pager next" href="{order[i + 1][0]}"><span class="label">Next</span>{html.escape(order[i + 1][1])}</a>'
                     if i + 1 < len(order) else "<span></span>")
        article = f"""{crumbs}
{body_html}
<div class="doc-pager">{prev_card}{next_card}</div>
<p class="doc-report">{report_link(h1)} &middot; <a href="../../support/index.html">Get help</a></p>"""
        description = (f"{h1}: documentation for the {product['name']} for Unity." if out != "index.html"
                       else f"Documentation for the {product['name']} for Unity: quick start, every tool, shortcuts and changelog.")
        write(f"{slug}/docs/{out}", manual_page(product, out, h1 if out != "index.html" else f"{product['name']} documentation",
                                                description, docs_nav(groups, out), article, toc_html(toc)))

    index_js = "window.DOCS_INDEX=" + json.dumps(search, ensure_ascii=False, separators=(",", ":")) + ";\n"
    write(f"{slug}/docs/search-index.js", index_js)


def support_markdown(product):
    """A docs Support page for a kit that doesn't ship one: every channel as plain text, and what to send."""
    lines = ["# Support", "",
             f"Stuck, or found a bug in the {product['name']}? Every message is read by the developer who wrote it.", "",
             "## Where to ask", ""]
    if DISCORD_URL:
        lines.append(f"- **Discord** (questions, ideas, show and tell): <{DISCORD_URL}>")
    if ISSUES_URL:
        lines.append(f"- **Bug tracker** (report a bug and follow it until it's fixed): <{ISSUES_URL.removesuffix('/issues')}>")
    lines += [f"- **Email**: <{EMAIL}>", f"- **Website and documentation**: <{SITE_URL}>", "",
              "## Reporting a bug", "", "Send these and it can be fixed fast:", ""]
    if product.get("support_info"):
        lines.append(f"1. **The support info.** {product['support_info']}: it puts the kit's version, Unity's version "
                     "and your render pipeline on the clipboard. Nothing is sent anywhere.")
    else:
        lines.append("1. **The versions:** the kit's version, Unity's version and your render pipeline.")
    lines += ["2. **What you did**, step by step, and what you expected to happen.",
              "3. **What happened instead**, with a screenshot if it shows.",
              "4. **Any red errors** from the Console (click one, then copy its full text).", ""]
    if product.get("store"):
        lines += ["## Reviews", "",
                  f"If {product.get('the', 'the ')}{product['short']} saves you time, a short review on the [Asset Store]({product['store']}) "
                  "helps a lot. Thank you!", ""]
    return "\n".join(lines)


def docs_home(product, groups, rendered):
    steps = "".join(f"<li>{s}</li>" for s in product["quick_start"])
    reqs = "".join(f"<li>{html.escape(r)}</li>" for r in product["requirements"])
    sections_html = []
    for name, items in groups:
        items = [(o, t) for o, t in items if o != "index.html"]
        if not items:
            continue
        cards = []
        for out, title in items:
            desc = rendered[out][2]
            if not desc:
                # The first paragraph, with its wrapped lines
                m = re.search(r"^(?!#|\||-|\s|```)(.+(?:\n(?!#|\||-|\s|```).+)*)", rendered[out][1], re.M)
                desc = re.sub(r"\s+", " ", m.group(1)) if m else ""
                desc = re.sub(r"[*`]", "", desc)
                desc = desc[:150].rsplit(" ", 1)[0] + "..." if len(desc) > 150 else desc
            desc = html.escape(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", desc))
            cards.append(f'<a class="doc-card" href="{out}"><strong>{html.escape(title)}</strong><span>{desc}</span></a>')
        sections_html.append(f'<h2 id="{slugify(name)}">{html.escape(name)}</h2><div class="doc-cards">{"".join(cards)}</div>')
    toc = [(2, "quick-start", "Quick start")] + [(2, slugify(n), n) for n, items in groups
                                                  if any(o != "index.html" for o, _ in items)] + [(2, "help", "Need help?")]
    return f"""<h1>{html.escape(product['name'])} documentation</h1>
<p class="lead">{product['summary']}</p>
<ul class="specs">{reqs}<li>Version {product['version']}</li></ul>
{'' if product['status'] in ('live', 'ready') else '<p class="dim">Free, coming soon to the Asset Store.</p>' if product.get('free') else '<p class="dim">Coming soon to the Asset Store.</p>'}
<div class="btn-row">
  <a class="btn" href="{"getting-started.html" if "getting-started.html" in rendered else "quick-start.html"}">Get started</a>
  {f'<a class="btn btn-ghost" href="{product["store"]}" rel="noopener">Asset Store {ICON_EXTERNAL}</a>' if product["store"] else ""}
</div>
<div class="callout" id="quick-start">
  <p class="label label-accent">Quick start: {product.get("quick_start_time", "five minutes")}</p>
  <ol>{steps}</ol>
</div>
{"".join(sections_html)}
<h2 id="help">Need help?</h2>
<div class="doc-cards">
  {troubleshooting_cards(product)}
  {f'<a class="doc-card" href="{DISCORD_URL}" rel="noopener"><strong>Discord</strong><span>Ask other users and the developer.</span></a>' if DISCORD_URL else ''}
  <a class="doc-card" href="support.html"><strong>Support</strong><span>Report a bug or email the developer.</span></a>
</div>
{f'<p class="muted">If {product.get("the", "the ")}{html.escape(product["short"])} saves you time, a short review on the <a href="{product["store"]}" rel="noopener">Asset Store</a> helps a lot. Thank you!</p>' if product["store"] else ""}""", toc


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--docs", action="append", default=[], metavar="SLUG=FOLDER",
                        help="rebuild a kit's docs from its product folder (repeatable)")
    args = parser.parse_args()
    build_pages()
    products = {p["slug"]: p for p in PRODUCTS}
    for spec in args.docs:
        slug, _, folder = spec.partition("=")
        if slug not in products:
            raise SystemExit(f"Unknown kit '{slug}'. Add it to PRODUCTS in tools/build.py first.")
        build_docs(products[slug], folder)
