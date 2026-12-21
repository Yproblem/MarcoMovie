"""Regression checks for the personalized 观影视频 iOS build."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "Sources"


class GuanyingVideoBuildTests(unittest.TestCase):
    def test_independent_app_identity_and_ios_floor(self):
        prepare = (ROOT / "prepare_ios.py").read_text(encoding="utf-8")
        patcher = (ROOT / "patch_ios_ipa.py").read_text(encoding="utf-8")
        self.assertIn('BUNDLE_IDENTIFIER = "com.yproblem.guanyingvideo"', prepare)
        self.assertIn('"CFBundleDisplayName": "观影视频"', prepare)
        self.assertIn('"MinimumOSVersion": min_ios', prepare)
        self.assertIn('DEFAULT_BUNDLE_ID = "com.yproblem.guanyingvideo"', patcher)
        self.assertIn('DEFAULT_MIN_IOS = "15.0"', patcher)

    def test_first_launch_default_source_is_non_destructive(self):
        app_state = (SOURCES / "MarcoMovieIOS" / "App" / "AppStateStore.swift").read_text(encoding="utf-8")
        self.assertIn("self.storage.subscriptions().isEmpty", app_state)
        self.assertIn("https://ysc.tengxuntaobao.win/api.php/provide/vod/", app_state)
        self.assertIn('name: "4K影视源"', app_state)
        self.assertIn("addSubscriptionFromRawJson(", app_state)

    def test_home_and_search_only_expose_explicit_4k_metadata(self):
        models = (SOURCES / "MarcoIOSCore" / "Models" / "MarcoModels.swift").read_text(encoding="utf-8")
        home = (SOURCES / "MarcoMovieIOS" / "Features" / "Home" / "HomeViewController.swift").read_text(encoding="utf-8")
        search = (SOURCES / "MarcoMovieIOS" / "Features" / "Search" / "SearchViewController.swift").read_text(encoding="utf-8")
        self.assertIn("var hasExplicit4KSourceLabel: Bool", models)
        self.assertIn('contains { $0.id == "res_4k" }', models)
        self.assertIn("let fourKVideos = Self.deduplicateVideos(videos)", home)
        self.assertIn("for v in videos where v.hasExplicit4KSourceLabel", home)
        self.assertIn("found.filter(\\.hasExplicit4KSourceLabel)", search)
        self.assertIn("for v in videos where v.hasExplicit4KSourceLabel", search)

    def test_simulator_smoke_uses_the_renamed_bundle_identifier(self):
        simulator = (ROOT / "run_ios_simulator_verify.py").read_text(encoding="utf-8")
        self.assertIn('BUNDLE_ID = "com.yproblem.guanyingvideo"', simulator)
        self.assertIn("_run_cold_start_smoke(", simulator)
        self.assertIn("stayed_alive_5s", simulator)

    def test_live_tv_is_not_a_primary_navigation_destination(self):
        nav = (SOURCES / "MarcoMovieIOS" / "App" / "RootNavigationCoordinator.swift").read_text(encoding="utf-8")
        dock = (SOURCES / "MarcoMovieIOS" / "DesignSystem" / "MarcoFloatingDockView.swift").read_text(encoding="utf-8")
        pill = (SOURCES / "MarcoMovieIOS" / "DesignSystem" / "MarcoDynamicPillDockView.swift").read_text(encoding="utf-8")
        pad = (SOURCES / "MarcoMovieIOS" / "DesignSystem" / "MarcoPadTopTabBarView.swift").read_text(encoding="utf-8")
        brand = (SOURCES / "MarcoMovieIOS" / "DesignSystem" / "MarcoBrandHeaderView.swift").read_text(encoding="utf-8")
        home = (SOURCES / "MarcoMovieIOS" / "Features" / "Home" / "HomeViewController.swift").read_text(encoding="utf-8")
        curated = (SOURCES / "MarcoMovieIOS" / "Features" / "Home" / "CuratedDiscoveryViewController.swift").read_text(encoding="utf-8")
        self.assertIn("public static let compactTabs: [AppSection] = [.home, .library, .settings]", nav)
        self.assertIn("public static let padTopTabs: [AppSection] = [.home, .discover, .library, .settings]", nav)
        self.assertIn("public static let regularSidebarItems: [AppSection] = [.home, .discover, .search, .library, .settings]", nav)
        self.assertNotIn('(.live, "marco.dock.tab.live")', dock)
        self.assertIn("DynamicPillCardKind.allCases.filter { $0 != .live && $0 != .cloud }", pill)

        editorial = (SOURCES / "MarcoMovieIOS" / "DesignSystem" / "MarcoEditorialTopBarView.swift").read_text(encoding="utf-8")
        self.assertIn("public static let primarySections: [AppSection] = [.home, .discover, .library]", editorial)
        self.assertIn('.home: "4K影视"', editorial)
        self.assertIn('.discover: "推荐"', editorial)
        self.assertIn('.library: "收藏"', editorial)
        self.assertIn('brandTitleLabel.text = "观影视频"', editorial)
        self.assertIn('title: "推荐"', pad)
        self.assertIn('brandTitleLabel.text = "观影视频"', brand)
        self.assertIn('let isGuanyingVideoBuild = Bundle.main.bundleIdentifier == "com.yproblem.guanyingvideo"', home)
        self.assertIn('!isGuanyingVideoBuild && prefs.showCuratedDiscovery', home)
        self.assertIn('return !isGuanyingVideoBuild || video.hasExplicit4KSourceLabel', curated)
        self.assertNotIn('"发现",', editorial)
        self.assertNotIn('"直播",', editorial)


if __name__ == "__main__":
    unittest.main()
