#!/usr/bin/env python3
"""Generates Snake.xcodeproj/project.pbxproj with valid, unique object IDs.

Run after adding/removing Swift files:  python3 tools/generate_project.py
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ = ROOT / "Snake.xcodeproj"

_ids = {}


def oid(name):
    """Stable, unique 24-character hex object ID."""
    if name not in _ids:
        _ids[name] = f"{len(_ids) + 1:024X}"
    return _ids[name]


APP = "Snake"
TESTS = "SnakeTests"
BUNDLE_ID = "com.example.snakegame"

APP_SOURCES = [
    ("SnakeApp.swift", None),
    ("SnakeEngine.swift", "Game"),
    ("GameViewModel.swift", "Game"),
    ("GameView.swift", "Views"),
    ("GameBoardView.swift", "Views"),
    ("MenuView.swift", "Views"),
]
TEST_SOURCES = ["SnakeEngineTests.swift"]

lines = []
w = lines.append

w("// !$*UTF8*$!")
w("{")
w("\tarchiveVersion = 1;")
w("\tclasses = {")
w("\t};")
w("\tobjectVersion = 56;")
w("\tobjects = {")
w("")

# ---------------------------------------------------------------- build files
w("/* Begin PBXBuildFile section */")
for name, _ in APP_SOURCES:
    w(f"\t\t{oid('build:' + name)} /* {name} in Sources */ = {{isa = PBXBuildFile; "
      f"fileRef = {oid('file:' + name)} /* {name} */; }};")
for name in TEST_SOURCES:
    w(f"\t\t{oid('build:' + name)} /* {name} in Sources */ = {{isa = PBXBuildFile; "
      f"fileRef = {oid('file:' + name)} /* {name} */; }};")
w(f"\t\t{oid('build:assets')} /* Assets.xcassets in Resources */ = {{isa = PBXBuildFile; "
  f"fileRef = {oid('file:assets')} /* Assets.xcassets */; }};")
w("/* End PBXBuildFile section */")
w("")

# --------------------------------------------------------------- file refs
w("/* Begin PBXFileReference section */")
w(f"\t\t{oid('file:product')} /* {APP}.app */ = {{isa = PBXFileReference; "
  "explicitFileType = wrapper.application; includeInIndex = 0; "
  f"path = {APP}.app; sourceTree = BUILT_PRODUCTS_DIR; }};")
w(f"\t\t{oid('file:testproduct')} /* {TESTS}.xctest */ = {{isa = PBXFileReference; "
  "explicitFileType = wrapper.cfbundle; includeInIndex = 0; "
  f"path = {TESTS}.xctest; sourceTree = BUILT_PRODUCTS_DIR; }};")
for name, _ in APP_SOURCES + [(t, "Tests") for t in TEST_SOURCES]:
    w(f"\t\t{oid('file:' + name)} /* {name} */ = {{isa = PBXFileReference; "
      f"lastKnownFileType = sourcecode.swift; path = {name}; sourceTree = \"<group>\"; }};")
w(f"\t\t{oid('file:assets')} /* Assets.xcassets */ = {{isa = PBXFileReference; "
  "lastKnownFileType = folder.assetcatalog; path = Assets.xcassets; "
  "sourceTree = \"<group>\"; };")
w(f"\t\t{oid('file:plist')} /* Info.plist */ = {{isa = PBXFileReference; "
  "lastKnownFileType = text.plist.xml; path = Info.plist; "
  "sourceTree = \"<group>\"; };")
w(f"\t\t{oid('file:readme')} /* README.md */ = {{isa = PBXFileReference; "
  "lastKnownFileType = net.daringfireball.markdown; path = README.md; "
  "sourceTree = \"<group>\"; };")
w("/* End PBXFileReference section */")
w("")

# --------------------------------------------------------------- frameworks
w("/* Begin PBXFrameworksBuildPhase section */")
for key, label in (("app", "Frameworks"), ("tests", "Frameworks")):
    w(f"\t\t{oid('phase:frameworks:' + key)} /* {label} */ = {{")
    w("\t\t\tisa = PBXFrameworksBuildPhase;")
    w("\t\t\tbuildActionMask = 2147483647;")
    w("\t\t\tfiles = (")
    w("\t\t\t);")
    w("\t\t\trunOnlyForDeploymentPostprocessing = 0;")
    w("\t\t};")
w("/* End PBXFrameworksBuildPhase section */")
w("")

# ------------------------------------------------------------------ groups
w("/* Begin PBXGroup section */")

w(f"\t\t{oid('group:main')} = {{")
w("\t\t\tisa = PBXGroup;")
w("\t\t\tchildren = (")
w(f"\t\t\t\t{oid('group:app')} /* {APP} */,")
w(f"\t\t\t\t{oid('group:tests')} /* {TESTS} */,")
w(f"\t\t\t\t{oid('file:readme')} /* README.md */,")
w(f"\t\t\t\t{oid('group:products')} /* Products */,")
w("\t\t\t);")
w("\t\t\tsourceTree = \"<group>\";")
w("\t\t};")

w(f"\t\t{oid('group:app')} /* {APP} */ = {{")
w("\t\t\tisa = PBXGroup;")
w("\t\t\tchildren = (")
w(f"\t\t\t\t{oid('file:SnakeApp.swift')} /* SnakeApp.swift */,")
for group in ("Game", "Views"):
    w(f"\t\t\t\t{oid('group:' + group)} /* {group} */,")
w(f"\t\t\t\t{oid('file:assets')} /* Assets.xcassets */,")
w(f"\t\t\t\t{oid('file:plist')} /* Info.plist */,")
w("\t\t\t);")
w(f"\t\t\tpath = {APP};")
w("\t\t\tsourceTree = \"<group>\";")
w("\t\t};")

w(f"\t\t{oid('group:tests')} /* {TESTS} */ = {{")
w("\t\t\tisa = PBXGroup;")
w("\t\t\tchildren = (")
for name in TEST_SOURCES:
    w(f"\t\t\t\t{oid('file:' + name)} /* {name} */,")
w("\t\t\t);")
w(f"\t\t\tpath = {TESTS};")
w("\t\t\tsourceTree = \"<group>\";")
w("\t\t};")

w(f"\t\t{oid('group:products')} /* Products */ = {{")
w("\t\t\tisa = PBXGroup;")
w("\t\t\tchildren = (")
w(f"\t\t\t\t{oid('file:product')} /* {APP}.app */,")
w(f"\t\t\t\t{oid('file:testproduct')} /* {TESTS}.xctest */,")
w("\t\t\t);")
w("\t\t\tname = Products;")
w("\t\t\tsourceTree = \"<group>\";")
w("\t\t};")

for group in ("Game", "Views"):
    w(f"\t\t{oid('group:' + group)} /* {group} */ = {{")
    w("\t\t\tisa = PBXGroup;")
    w("\t\t\tchildren = (")
    for name, g in APP_SOURCES:
        if g == group:
            w(f"\t\t\t\t{oid('file:' + name)} /* {name} */,")
    w("\t\t\t);")
    w(f"\t\t\tpath = {group};")
    w("\t\t\tsourceTree = \"<group>\";")
    w("\t\t};")
w("/* End PBXGroup section */")
w("")

# --------------------------------------------------------------- proxy/deps
w("/* Begin PBXContainerItemProxy section */")
w(f"\t\t{oid('proxy')} /* PBXContainerItemProxy */ = {{")
w("\t\t\tisa = PBXContainerItemProxy;")
w(f"\t\t\tcontainerPortal = {oid('project')} /* Project object */;")
w("\t\t\tproxyType = 1;")
w(f"\t\t\tremoteGlobalIDString = {oid('target:app')};")
w(f"\t\t\tremoteInfo = {APP};")
w("\t\t};")
w("/* End PBXContainerItemProxy section */")
w("")

w("/* Begin PBXTargetDependency section */")
w(f"\t\t{oid('dependency')} /* PBXTargetDependency */ = {{")
w("\t\t\tisa = PBXTargetDependency;")
w(f"\t\t\ttarget = {oid('target:app')} /* {APP} */;")
w(f"\t\t\ttargetProxy = {oid('proxy')} /* PBXContainerItemProxy */;")
w("\t\t};")
w("/* End PBXTargetDependency section */")
w("")

# --------------------------------------------------------------- targets
w("/* Begin PBXNativeTarget section */")
w(f"\t\t{oid('target:app')} /* {APP} */ = {{")
w("\t\t\tisa = PBXNativeTarget;")
w(f"\t\t\tbuildConfigurationList = {oid('configlist:app')} "
  f"/* Build configuration list for PBXNativeTarget \"{APP}\" */;")
w("\t\t\tbuildPhases = (")
w(f"\t\t\t\t{oid('phase:sources:app')} /* Sources */,")
w(f"\t\t\t\t{oid('phase:frameworks:app')} /* Frameworks */,")
w(f"\t\t\t\t{oid('phase:resources:app')} /* Resources */,")
w("\t\t\t);")
w("\t\t\tbuildRules = (")
w("\t\t\t);")
w("\t\t\tdependencies = (")
w("\t\t\t);")
w(f"\t\t\tname = {APP};")
w(f"\t\t\tproductName = {APP};")
w(f"\t\t\tproductReference = {oid('file:product')} /* {APP}.app */;")
w("\t\t\tproductType = \"com.apple.product-type.application\";")
w("\t\t};")

w(f"\t\t{oid('target:tests')} /* {TESTS} */ = {{")
w("\t\t\tisa = PBXNativeTarget;")
w(f"\t\t\tbuildConfigurationList = {oid('configlist:tests')} "
  f"/* Build configuration list for PBXNativeTarget \"{TESTS}\" */;")
w("\t\t\tbuildPhases = (")
w(f"\t\t\t\t{oid('phase:sources:tests')} /* Sources */,")
w(f"\t\t\t\t{oid('phase:frameworks:tests')} /* Frameworks */,")
w(f"\t\t\t\t{oid('phase:resources:tests')} /* Resources */,")
w("\t\t\t);")
w("\t\t\tbuildRules = (")
w("\t\t\t);")
w("\t\t\tdependencies = (")
w(f"\t\t\t\t{oid('dependency')} /* PBXTargetDependency */,")
w("\t\t\t);")
w(f"\t\t\tname = {TESTS};")
w(f"\t\t\tproductName = {TESTS};")
w(f"\t\t\tproductReference = {oid('file:testproduct')} /* {TESTS}.xctest */;")
w("\t\t\tproductType = \"com.apple.product-type.bundle.unit-test\";")
w("\t\t};")
w("/* End PBXNativeTarget section */")
w("")

# --------------------------------------------------------------- project
w("/* Begin PBXProject section */")
w(f"\t\t{oid('project')} /* Project object */ = {{")
w("\t\t\tisa = PBXProject;")
w("\t\t\tattributes = {")
w("\t\t\t\tBuildIndependentTargetsInParallel = 1;")
w("\t\t\t\tLastSwiftUpdateCheck = 1600;")
w("\t\t\t\tLastUpgradeCheck = 1600;")
w("\t\t\t\tTargetAttributes = {")
w(f"\t\t\t\t\t{oid('target:app')} = {{")
w("\t\t\t\t\t\tCreatedOnToolsVersion = 16.0;")
w("\t\t\t\t\t};")
w(f"\t\t\t\t\t{oid('target:tests')} = {{")
w("\t\t\t\t\t\tCreatedOnToolsVersion = 16.0;")
w(f"\t\t\t\t\t\tTestTargetID = {oid('target:app')};")
w("\t\t\t\t\t};")
w("\t\t\t\t};")
w("\t\t\t};")
w(f"\t\t\tbuildConfigurationList = {oid('configlist:project')} "
  f"/* Build configuration list for PBXProject \"{APP}\" */;")
w("\t\t\tcompatibilityVersion = \"Xcode 14.0\";")
w("\t\t\tdevelopmentRegion = en;")
w("\t\t\thasScannedForEncodings = 0;")
w("\t\t\tknownRegions = (")
w("\t\t\t\ten,")
w("\t\t\t\tBase,")
w("\t\t\t);")
w(f"\t\t\tmainGroup = {oid('group:main')};")
w(f"\t\t\tproductRefGroup = {oid('group:products')} /* Products */;")
w("\t\t\tprojectDirPath = \"\";")
w("\t\t\tprojectRoot = \"\";")
w("\t\t\ttargets = (")
w(f"\t\t\t\t{oid('target:app')} /* {APP} */,")
w(f"\t\t\t\t{oid('target:tests')} /* {TESTS} */,")
w("\t\t\t);")
w("\t\t};")
w("/* End PBXProject section */")
w("")

# --------------------------------------------------------------- phases
w("/* Begin PBXResourcesBuildPhase section */")
for key, files in (("app", [f"{oid('build:assets')} /* Assets.xcassets in Resources */,"]),
                   ("tests", [])):
    w(f"\t\t{oid('phase:resources:' + key)} /* Resources */ = {{")
    w("\t\t\tisa = PBXResourcesBuildPhase;")
    w("\t\t\tbuildActionMask = 2147483647;")
    w("\t\t\tfiles = (")
    for line in files:
        w("\t\t\t\t" + line)
    w("\t\t\t);")
    w("\t\t\trunOnlyForDeploymentPostprocessing = 0;")
    w("\t\t};")
w("/* End PBXResourcesBuildPhase section */")
w("")

w("/* Begin PBXSourcesBuildPhase section */")
w(f"\t\t{oid('phase:sources:app')} /* Sources */ = {{")
w("\t\t\tisa = PBXSourcesBuildPhase;")
w("\t\t\tbuildActionMask = 2147483647;")
w("\t\t\tfiles = (")
for name, _ in APP_SOURCES:
    w(f"\t\t\t\t{oid('build:' + name)} /* {name} in Sources */,")
w("\t\t\t);")
w("\t\t\trunOnlyForDeploymentPostprocessing = 0;")
w("\t\t};")
w(f"\t\t{oid('phase:sources:tests')} /* Sources */ = {{")
w("\t\t\tisa = PBXSourcesBuildPhase;")
w("\t\t\tbuildActionMask = 2147483647;")
w("\t\t\tfiles = (")
for name in TEST_SOURCES:
    w(f"\t\t\t\t{oid('build:' + name)} /* {name} in Sources */,")
w("\t\t\t);")
w("\t\t\trunOnlyForDeploymentPostprocessing = 0;")
w("\t\t};")
w("/* End PBXSourcesBuildPhase section */")
w("")

# --------------------------------------------------------------- configs
PROJECT_BASE = [
    "ALWAYS_SEARCH_USER_PATHS = NO;",
    "ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES;",
    "CLANG_ANALYZER_NONNULL = YES;",
    "CLANG_ENABLE_MODULES = YES;",
    "CLANG_ENABLE_OBJC_ARC = YES;",
    "COPY_PHASE_STRIP = NO;",
    "ENABLE_STRICT_OBJC_MSGSEND = YES;",
    "ENABLE_USER_SCRIPT_SANDBOXING = YES;",
    "GCC_C_LANGUAGE_STANDARD = gnu17;",
    "GCC_NO_COMMON_BLOCKS = YES;",
    "IPHONEOS_DEPLOYMENT_TARGET = 17.0;",
    "LOCALIZATION_PREFERS_STRING_CATALOGS = YES;",
    "MTL_FAST_MATH = YES;",
    "SDKROOT = iphoneos;",
]

APP_TARGET = [
    "ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;",
    "ASSETCATALOG_COMPILER_GLOBAL_ACCENT_COLOR_NAME = AccentColor;",
    "CODE_SIGN_STYLE = Automatic;",
    "CURRENT_PROJECT_VERSION = 1;",
    "ENABLE_PREVIEWS = YES;",
    "GENERATE_INFOPLIST_FILE = NO;",
    f"INFOPLIST_FILE = {APP}/Info.plist;",
    "INFOPLIST_KEY_UIApplicationSupportsIndirectInputEvents = YES;",
    "LD_RUNPATH_SEARCH_PATHS = (",
    '\t"$(inherited)",',
    '\t"@executable_path/Frameworks",',
    ");",
    "MARKETING_VERSION = 1.0;",
    f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};",
    'PRODUCT_NAME = "$(TARGET_NAME)";',
    'SUPPORTED_PLATFORMS = "iphoneos iphonesimulator";',
    "SWIFT_EMIT_LOC_STRINGS = YES;",
    "SWIFT_VERSION = 5.0;",
    'TARGETED_DEVICE_FAMILY = "1,2";',
]

TEST_TARGET = [
    "BUNDLE_LOADER = \"$(TEST_HOST)\";",
    "CODE_SIGN_STYLE = Automatic;",
    "CURRENT_PROJECT_VERSION = 1;",
    "GENERATE_INFOPLIST_FILE = YES;",
    f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID}.tests;",
    'PRODUCT_NAME = "$(TARGET_NAME)";',
    'SUPPORTED_PLATFORMS = "iphoneos iphonesimulator";',
    "SWIFT_EMIT_LOC_STRINGS = NO;",
    "SWIFT_VERSION = 5.0;",
    'TARGETED_DEVICE_FAMILY = "1,2";',
    f"TEST_HOST = \"$(BUILT_PRODUCTS_DIR)/{APP}.app/{APP}\";",
]


def write_config(config_id, name, settings):
    w(f"\t\t{config_id} /* {name} */ = {{")
    w("\t\t\tisa = XCBuildConfiguration;")
    w("\t\t\tbuildSettings = {")
    for setting in settings:
        w("\t\t\t\t" + setting)
    w("\t\t\t};")
    w(f"\t\t\tname = {name};")
    w("\t\t};")


w("/* Begin XCBuildConfiguration section */")

project_debug = PROJECT_BASE + [
    "DEBUG_INFORMATION_FORMAT = dwarf;",
    "ENABLE_TESTABILITY = YES;",
    "GCC_DYNAMIC_NO_PIC = NO;",
    "GCC_OPTIMIZATION_LEVEL = 0;",
    "GCC_PREPROCESSOR_DEFINITIONS = (",
    '\t"DEBUG=1",',
    '\t"$(inherited)",',
    ");",
    "MTL_ENABLE_DEBUG_INFO = INCLUDE_SOURCE;",
    "ONLY_ACTIVE_ARCH = YES;",
    'SWIFT_ACTIVE_COMPILATION_CONDITIONS = "DEBUG $(inherited)";',
    'SWIFT_OPTIMIZATION_LEVEL = "-Onone";',
]
project_release = PROJECT_BASE + [
    'DEBUG_INFORMATION_FORMAT = "dwarf-with-dsym";',
    "ENABLE_NS_ASSERTIONS = NO;",
    "MTL_ENABLE_DEBUG_INFO = NO;",
    "SWIFT_COMPILATION_MODE = wholemodule;",
    "VALIDATE_PRODUCT = YES;",
]

write_config(oid("config:project:debug"), "Debug", project_debug)
write_config(oid("config:project:release"), "Release", project_release)
write_config(oid("config:app:debug"), "Debug", APP_TARGET)
write_config(oid("config:app:release"), "Release", APP_TARGET)
write_config(oid("config:tests:debug"), "Debug", TEST_TARGET)
write_config(oid("config:tests:release"), "Release", TEST_TARGET)
w("/* End XCBuildConfiguration section */")
w("")

w("/* Begin XCConfigurationList section */")
for key, label, settings_ids in (
    ("project", f"PBXProject \"{APP}\"", ("project:debug", "project:release")),
    ("app", f"PBXNativeTarget \"{APP}\"", ("app:debug", "app:release")),
    ("tests", f"PBXNativeTarget \"{TESTS}\"", ("tests:debug", "tests:release")),
):
    w(f"\t\t{oid('configlist:' + key)} /* Build configuration list for {label} */ = {{")
    w("\t\t\tisa = XCConfigurationList;")
    w("\t\t\tbuildConfigurations = (")
    for config in settings_ids:
        name = "Debug" if config.endswith("debug") else "Release"
        w(f"\t\t\t\t{oid('config:' + config)} /* {name} */,")
    w("\t\t\t);")
    w("\t\t\tdefaultConfigurationIsVisible = 0;")
    w("\t\t\tdefaultConfigurationName = Release;")
    w("\t\t};")
w("/* End XCConfigurationList section */")
w("\t};")
w(f"\trootObject = {oid('project')} /* Project object */;")
w("}")

PROJ.mkdir(parents=True, exist_ok=True)
(PROJ / "project.pbxproj").write_text("\n".join(lines) + "\n")

SCHEME = """<?xml version="1.0" encoding="UTF-8"?>
<Scheme
   LastUpgradeVersion = "1600"
   version = "1.7">
   <BuildAction
      parallelizeBuildables = "YES"
      buildImplicitDependencies = "YES">
      <BuildActionEntries>
         <BuildActionEntry
            buildForTesting = "YES"
            buildForRunning = "YES"
            buildForProfiling = "YES"
            buildForArchiving = "YES"
            buildForAnalyzing = "YES">
            <BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{app}"
               BuildableName = "Snake.app"
               BlueprintName = "Snake"
               ReferencedContainer = "container:Snake.xcodeproj">
            </BuildableReference>
         </BuildActionEntry>
      </BuildActionEntries>
   </BuildAction>
   <TestAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      shouldUseLaunchSchemeArgsEnv = "YES">
      <Testables>
         <TestableReference
            skipped = "NO">
            <BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{tests}"
               BuildableName = "SnakeTests.xctest"
               BlueprintName = "SnakeTests"
               ReferencedContainer = "container:Snake.xcodeproj">
            </BuildableReference>
         </TestableReference>
      </Testables>
   </TestAction>
   <LaunchAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      launchStyle = "0"
      useCustomWorkingDirectory = "NO"
      ignoresPersistentStateOnLaunch = "NO"
      debugDocumentVersioning = "YES"
      debugServiceExtension = "internal"
      allowLocationSimulation = "YES">
      <BuildableProductRunnable
         runnableDebuggingMode = "0">
         <BuildableReference
            BuildableIdentifier = "primary"
            BlueprintIdentifier = "{app}"
            BuildableName = "Snake.app"
            BlueprintName = "Snake"
            ReferencedContainer = "container:Snake.xcodeproj">
         </BuildableReference>
      </BuildableProductRunnable>
   </LaunchAction>
   <ProfileAction
      buildConfiguration = "Release"
      shouldUseLaunchSchemeArgsEnv = "YES"
      savedToolIdentifier = ""
      useCustomWorkingDirectory = "NO"
      debugDocumentVersioning = "YES">
      <BuildableProductRunnable
         runnableDebuggingMode = "0">
         <BuildableReference
            BuildableIdentifier = "primary"
            BlueprintIdentifier = "{app}"
            BuildableName = "Snake.app"
            BlueprintName = "Snake"
            ReferencedContainer = "container:Snake.xcodeproj">
         </BuildableReference>
      </BuildableProductRunnable>
   </ProfileAction>
   <AnalyzeAction
      buildConfiguration = "Debug">
   </AnalyzeAction>
   <ArchiveAction
      buildConfiguration = "Release"
      revealArchiveInOrganizer = "YES">
   </ArchiveAction>
</Scheme>
"""

scheme_dir = PROJ / "xcshareddata" / "xcschemes"
scheme_dir.mkdir(parents=True, exist_ok=True)
(scheme_dir / "Snake.xcscheme").write_text(
    SCHEME.format(app=oid("target:app"), tests=oid("target:tests"))
)

print("wrote", PROJ / "project.pbxproj")
print("wrote", scheme_dir / "Snake.xcscheme")
print("app target:", oid("target:app"), "tests target:", oid("target:tests"))
