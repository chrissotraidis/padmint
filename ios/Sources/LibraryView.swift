import PhotosUI
import SwiftUI

struct LibraryView: View {
    @EnvironmentObject private var library: LibraryModel
    @EnvironmentObject private var covers: CoverStore
    @EnvironmentObject private var focus: ControllerFocus
    @Environment(\.horizontalSizeClass) private var sizeClass
    @Environment(\.verticalSizeClass) private var heightClass
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @AppStorage("layout") private var layout: Layout = .grid
    @AppStorage("sort") private var sort: SortOrder = .recent
    @AppStorage("officialTitles") private var official = false
    @AppStorage("onlyInstalled") private var onlyInstalled = false
    @AppStorage("console") private var console = ""
    @AppStorage("showReadyMade") private var showReadyMade = true
    @AppStorage("appearance") private var appearance: Appearance = .dark
    @AppStorage("carouselStyle") private var carouselStyle: CarouselStyle = .boxes
    @State private var path: [Game] = []
    @State private var search = ""
    @State private var searching = false
    /// With a controller connected the library has no search field until the player asks
    /// for one: iPadOS's own controller focus reaches a text field and opens its keyboard.
    @State private var controller = false
    @State private var onSecondScreen = false
    @Environment(\.dynamicTypeSize) private var typeSize
    /// The window's height in points, for sizing text on a TV.
    @State private var windowHeight: CGFloat = 0
    @State private var searchRequested = false
    /// A game was opened from here; the search closes when PadMint is back in front.
    @State private var launched = false
    @State private var missing: Game?
    @State private var coverTarget: Game?
    @State private var pickingCover = false
    @State private var picked: PhotosPickerItem?
    @State private var askBoxArt = false
    @State private var showSettings = false
    @State private var started = false

    private var filter: LibraryFilter {
        LibraryFilter(console: console, search: search, onlyInstalled: onlyInstalled, showReadyMade: showReadyMade)
    }

    private var shown: [Game] {
        let filter = filter
        return library.sorted(library.games.filter { filter.matches($0, installed: library.installed) }, by: sort, official: official)
    }

    /// The screen in front, for the controller's selection.
    private var activeScope: String {
        if askBoxArt { return "boxArt" }
        if showSettings { return "settings" }
        if missing != nil { return "get" }
        if let game = path.last { return "detail:\(game.id)" }
        return "library"
    }

    private var gameCount: some View {
        Text("\(library.installed.count) installed · \(library.games.count) games")
            .font(.subheadline.weight(.medium)).foregroundStyle(.secondary)
            .onTapGesture { if searching { closeSearch() } }
    }

    private var libraryPage: some View {
        VStack(spacing: 0) {
            content
            hintBar
        }
    }

    var body: some View {
        NavigationStack(path: $path) {
            libraryPage
                .safeAreaInset(edge: .top, spacing: 0) {
                    VStack(spacing: 10) {
                        if heightClass != .compact {
                            gameCount.frame(maxWidth: .infinity, alignment: .trailing).padding(.horizontal)
                        }
                        FilterBar()
                    }
                    .padding(.bottom, 8)
                    // Covers scroll under the header; it keeps a bar behind it so it stays readable.
                    .background {
                        Rectangle().fill(.bar).ignoresSafeArea(edges: .top)
                            .overlay(alignment: .bottom) { Divider() }
                    }
                }
                .navigationTitle("")
                .navigationBarTitleDisplayMode(.inline)
                .navigationDestination(for: Game.self) { game in
                    VStack(spacing: 0) {
                        GameDetail(game: game)
                        hintBar
                    }
                }
                .modifier(LibrarySearch(attached: !controller || searchRequested, text: $search, isPresented: $searching))
                .toolbar {
                    // The logo sits in the bar with the buttons, level with them; in the
                    // header below it sat under an empty bar and looked too low.
                    if #available(iOS 26.0, *) {
                        ToolbarItem(placement: .topBarLeading) { logo }.sharedBackgroundVisibility(.hidden)
                    } else {
                        ToolbarItem(placement: .topBarLeading) { logo }
                    }
                    if heightClass == .compact {
                        ToolbarItem(placement: .principal) { gameCount }
                    }
                    if controller && !searchRequested {
                        ToolbarItem {
                            Button(action: openSearch) {
                                Label("Search", systemImage: search.isEmpty ? "magnifyingglass" : "magnifyingglass.circle.fill")
                            }
                        }
                    }
                    ToolbarItem {
                        Menu {
                            Picker("Layout", selection: $layout.animation(.snappy)) {
                                ForEach(Layout.allCases) { Label($0.label, systemImage: $0.symbol).tag($0) }
                            }
                            if layout == .carousel {
                                Picker("Carousel", selection: $carouselStyle) {
                                    ForEach(CarouselStyle.allCases) { Text($0.label).tag($0) }
                                }
                            }
                        } label: {
                            Label("Layout", systemImage: layout.symbol)
                        }
                    }
                    ToolbarItem {
                        Button { showSettings = true } label: { Label("Settings", systemImage: "gearshape") }
                    }
                }
        }
        .tint(.padMint)
        // The library draws its own selection; no system focus highlight on top of it.
        .focusEffectDisabled()
        .onGeometryChange(for: CGFloat.self) { $0.size.height } action: { windowHeight = $0 }
        .background { SecondScreenProbe(onSecondScreen: $onSecondScreen) }
        .preferredColorScheme(appearance.scheme)
        .environment(\.gameActions, GameActions(play: play, open: { path.append($0) }, chooseCover: chooseCover,
                                                showConsole: showConsole))
        .sheet(item: $missing) { GetGameSheet(game: $0).environmentObject(focus) }
        .sheet(isPresented: $askBoxArt) { BoxArtSheet().environmentObject(focus) }
        .sheet(isPresented: $showSettings) { SettingsView().environmentObject(focus) }
        .onChange(of: activeScope, initial: true) { _, scope in focus.scope = scope }
        .onChange(of: scenePhase) { _, phase in
            guard phase == .active, launched else { return }
            launched = false
            closeSearch()
        }
        .onReceive(focus.pressed) { press($0) }
        .onReceive(focus.connection.removeDuplicates()) { connected in
            // onReceive hears the current value again whenever this view redraws.
            guard connected != controller else { return }
            controller = connected
            if connected && !searching { searchRequested = false }
        }
        .onChange(of: searching) { _, open in
            // Closed or cancelled: with a controller, the field goes again.
            if !open { searchRequested = false }
        }
        .photosPicker(isPresented: $pickingCover, selection: $picked, matching: .images)
        .onChange(of: picked) { _, item in
            guard let item, let game = coverTarget else { return }
            Task {
                if let data = try? await item.loadTransferable(type: Data.self) { covers.choose(data, for: game) }
                picked = nil
                coverTarget = nil
            }
        }
        .task {
            guard !started else { return }
            started = true
            if covers.boxArt == .ask { askBoxArt = true }
        }
        // A higher-resolution TV gives the window more points, so text at its usual size is smaller there. Last, so
        // the sheets (Settings, Get the Game, Box Art) grow with the library.
        .dynamicTypeSize(TVText.size(base: typeSize, onSecondScreen: onSecondScreen, height: windowHeight))
    }

    @ViewBuilder private var content: some View {
        switch layout {
        case .grid: GridLayout(games: shown, sort: sort, searching: !search.isEmpty || !console.isEmpty || onlyInstalled)
        case .carousel:
            if carouselStyle == .boxes { BoxCarousel(games: shown) } else { FlatCarousel(games: shown) }
        case .list: ListLayout(games: shown, sort: sort)
        }
    }

    private func play(_ game: Game) {
        guard library.canTry(game) else {
            missing = game
            return
        }
        // Leaving with the search field active brings its keyboard back on return.
        closeSearch()
        launched = true
        Task { if await !library.play(game) { missing = game } }
    }

    private func closeSearch() {
        searching = false
        UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
    }

    private func chooseCover(_ game: Game) {
        coverTarget = game
        pickingCover = true
    }

    /// A game page's console badge: back to the library, showing that console's games.
    private func showConsole(_ name: String) {
        var filter = filter
        filter.show(console: name, in: library.games, installed: library.installed)
        withAnimation(reduceMotion ? nil : .snappy) {
            console = filter.console
            search = filter.search
            onlyInstalled = filter.onlyInstalled
        }
        closeSearch()
        path = []
    }

    /// B on a controller: closes a sheet, or goes back a page.
    private func back() {
        if askBoxArt { return }
        if searching { closeSearch() }
        else if showSettings { showSettings = false }
        else if missing != nil { missing = nil }
        else if !path.isEmpty { path.removeLast() }
    }

    /// Controller buttons other than A and the D-pad.
    private func press(_ press: ControllerFocus.Press) {
        let animation: Animation? = reduceMotion ? nil : .snappy
        switch press {
        case .back: back()
        // Settings can't open over another sheet; Menu there would only take its focus.
        case .menu: if !askBoxArt && missing == nil { showSettings.toggle() }
        case .search: if activeScope == "library" && !searching { openSearch() }
        case .layout: if activeScope == "library" { withAnimation(animation) { layout = layout.next } }
        case .console(let step):
            guard activeScope == "library" else { return }
            withAnimation(animation) { console = LibraryFilter.console(after: console, step: step, in: library.consolesShown) }
        }
    }

    /// PadMint's mark for the navigation bar (no glass behind it, unlike the buttons).
    private var logo: some View {
        PadMintMark(size: sizeClass == .regular ? 40 : 30, animated: true).fixedSize()
    }

    // Reserve the bar's height on each page. Keep it clear of the iPadOS window handle on a TV.
    @ViewBuilder private var hintBar: some View {
        if controller {
            ControllerHints(items: hints)
                .padding(.top, 6)
                .padding(.bottom, onSecondScreen ? 36 : 0)
        }
    }

    /// What the hint bar shows for the screen in front.
    private var hints: [ControllerHints.Item] {
        let glyph = { (name: String, fallback: String) in focus.glyphs[name] ?? fallback }
        let settings = ControllerHints.Item(symbols: [glyph("Menu", "line.3.horizontal.circle")], label: "Settings")
        switch activeScope {
        case "library":
            return [.init(symbols: [glyph("A", "a.circle")], label: "Play"),
                    .init(symbols: [glyph("View", "rectangle.on.rectangle.circle")], label: "Details"),
                    .init(symbols: [glyph("LB", "lb.rectangle.roundedbottom"), glyph("RB", "rb.rectangle.roundedbottom")], label: "Console"),
                    .init(symbols: [glyph("Y", "y.circle")], label: "Layout"), settings]
        case let scope where scope.hasPrefix("detail:"):
            return [.init(symbols: [glyph("A", "a.circle")], label: "Select"),
                    .init(symbols: [glyph("B", "b.circle")], label: "Back"), settings]
        default:
            return [.init(symbols: [glyph("A", "a.circle")], label: "Select"),
                    .init(symbols: [glyph("B", "b.circle")], label: "Close")]
        }
    }

    /// The search field, attached only on request while a controller is connected.
    private func openSearch() {
        searchRequested = true
        DispatchQueue.main.async { searching = true }
    }
}

// MARK: - Grid

/// A game's small line: a check mark when it's installed, its subheading, and its status
/// unless the check mark already says it all.
private struct GameNote: View {
    @EnvironmentObject private var library: LibraryModel
    @AppStorage("officialTitles") private var official = false
    let game: Game

    var body: some View {
        HStack(spacing: 4) {
            if library.installed.contains(game.id) {
                Image(systemName: "checkmark.circle.fill").foregroundStyle(Color.padMint)
                    .accessibilityLabel("Installed")
            }
            Text([game.subheading(official: official), library.note(game)].compactMap { $0 }.joined(separator: " · "))
        }
        .foregroundStyle(.secondary)
    }
}

/// A small bar at the bottom while a controller is connected: which button does what here.
private struct ControllerHints: View {
    struct Item: Hashable {
        var symbols: [String]
        var label: String
    }
    let items: [Item]

    private func row(_ group: ArraySlice<Item>) -> some View {
        HStack(spacing: group.count == items.count ? 16 : 10) {
            ForEach(group, id: \.self) { item in
                HStack(spacing: 4) {
                    ForEach(item.symbols, id: \.self) { Image(systemName: $0) }
                    Text(item.label)
                }
            }
        }
        .fixedSize()
    }

    var body: some View {
        // A wide hint bar must never expand the navigation stack past the screen.
        ViewThatFits(in: .horizontal) {
            row(items[...])
            VStack(spacing: 6) {
                let split = (items.count + 1) / 2
                row(items.prefix(split))
                row(items.dropFirst(split))
            }
            ScrollView(.horizontal) { row(items[...]) }
                .scrollIndicators(.hidden)
        }
        .font(.footnote.weight(.semibold))
        .foregroundStyle(.secondary)
        .padding(.horizontal, 16)
        .padding(.vertical, 8)
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 18))
        .overlay { RoundedRectangle(cornerRadius: 18).strokeBorder(Color.primary.opacity(0.1), lineWidth: 0.5) }
        .padding(.bottom, 6)
        .accessibilityHidden(true)
    }
}

/// Tells whether the library's window is on a second screen (a TV or monitor), which
/// often crops the picture's edges.
private struct SecondScreenProbe: UIViewRepresentable {
    @Binding var onSecondScreen: Bool

    func makeUIView(context: Context) -> Probe { Probe { onSecondScreen = $0 } }
    func updateUIView(_ view: Probe, context: Context) {}

    final class Probe: UIView {
        private let report: (Bool) -> Void
        private var last: Bool?

        init(report: @escaping (Bool) -> Void) {
            self.report = report
            super.init(frame: .zero)
            isUserInteractionEnabled = false
        }
        required init?(coder: NSCoder) { nil }

        override func didMoveToWindow() { super.didMoveToWindow(); check() }
        // Moving the window to another screen resizes it.
        override func layoutSubviews() { super.layoutSubviews(); check() }

        private func check() {
            guard let screen = window?.windowScene?.screen else { return }
            let second = screen !== UIScreen.screens.first
            guard second != last else { return }
            last = second
            DispatchQueue.main.async { self.report(second) }
        }
    }
}

/// `.searchable` when `attached`; otherwise the library has no text field at all.
private struct LibrarySearch: ViewModifier {
    let attached: Bool
    @Binding var text: String
    @Binding var isPresented: Bool

    func body(content: Content) -> some View {
        if attached {
            content.searchable(text: $text, isPresented: $isPresented, prompt: "Search games")
        } else {
            content
        }
    }
}

/// A banner for the game you played last, your installed games, then every cover.
private struct GridLayout: View {
    @EnvironmentObject private var library: LibraryModel
    let games: [Game]
    let sort: SortOrder
    let searching: Bool

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 30) {
                if !searching {
                    if let hero = library.installedGames.first {
                        HeroBanner(game: hero)
                        if library.installedGames.count > 1 {
                            CoverRow(title: "Your games", games: library.installedGames)
                        }
                    } else {
                        EmptyShelf()
                    }
                }
                GameGrid(games: games, sort: sort, heading: searching ? (games.count == 1 ? "1 game" : "\(games.count) games") : "All games")
            }
            .padding(.vertical)
        }
    }
}

private struct HeroBanner: View {
    @AppStorage("boxMotion") private var boxMotion = true
    @AppStorage("reflections") private var reflections = true
    @EnvironmentObject private var library: LibraryModel
    @EnvironmentObject private var covers: CoverStore
    @Environment(\.gameActions) private var actions
    @Environment(\.horizontalSizeClass) private var sizeClass
    @AppStorage("officialTitles") private var official = false
    let game: Game

    var body: some View {
        let height: CGFloat = sizeClass == .regular ? 300 : 210
        HStack(alignment: .bottom, spacing: 24) {
            SpinningBox(game: game, faces: covers.faces(for: game))
                .id("\(reflections)-\(boxMotion)")
                .frame(width: height * 0.95, height: height)
                .onTapGesture { actions.open(game) }
                .controllerFocus("hero", isDefault: true, corner: 20, lift: 1.03, details: { actions.open(game) }) { actions.play(game) }
            VStack(alignment: .leading, spacing: 10) {
                Text(library.lastPlayed[game.id] == nil ? "READY TO PLAY" : "CONTINUE PLAYING")
                    .font(.caption.weight(.semibold)).foregroundStyle(.secondary).tracking(0.8)
                Text(game.heading(official: official))
                    .font(sizeClass == .regular ? .largeTitle.bold() : .title2.bold())
                    .lineLimit(3).minimumScaleFactor(0.7)
                Text(game.subheading(official: official)).font(.headline).foregroundStyle(.secondary)
                if let played = library.playedText(game) {
                    Text(played).font(.subheadline).foregroundStyle(.secondary)
                }
                Button { actions.play(game) } label: {
                    Label("Play", systemImage: "play.fill").font(.headline).padding(.horizontal, 14)
                }
                .buttonStyle(PrimaryButtonStyle())
                .controllerFocus("hero-play", lift: 1.04, details: { actions.open(game) }) { actions.play(game) }
                .padding(.top, 6)
            }
            Spacer(minLength: 0)
        }
        .padding(20)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background { Backdrop(game: game).clipShape(RoundedRectangle(cornerRadius: 28, style: .continuous)) }
        .overlay { RoundedRectangle(cornerRadius: 28, style: .continuous).strokeBorder(Color.padMint.opacity(0.35)) }
        .padding(.horizontal)
    }
}

/// Covers you swipe through, each at its own shape; tap one to play.
private struct CoverRow: View {
    @EnvironmentObject private var covers: CoverStore
    @Environment(\.gameActions) private var actions
    @Environment(\.horizontalSizeClass) private var sizeClass
    @AppStorage("officialTitles") private var official = false
    @AppStorage("coverSize") private var coverSize: CoverSize = .medium
    @AppStorage("showNames") private var showNames = false
    let title: String
    let games: [Game]

    var body: some View {
        let height: CGFloat = (sizeClass == .regular ? 240 : 170) * coverSize.scale
        VStack(alignment: .leading, spacing: 12) {
            Text(title).font(.title2.bold()).padding(.horizontal)
            ScrollView(.horizontal, showsIndicators: false) {
                LazyHStack(alignment: .bottom, spacing: 22) {
                    ForEach(games) { game in
                        let width = height * covers.aspect(for: game)
                        Button { actions.play(game) } label: {
                            VStack(alignment: .leading, spacing: 8) {
                                CoverArt(game: game).frame(width: width, height: height)
                                if showNames {
                                    Text(game.heading(official: official)).font(.subheadline.weight(.semibold)).lineLimit(1)
                                        .frame(width: width, alignment: .leading)
                                }
                            }
                        }
                        .buttonStyle(PressableStyle())
                        .contextMenu { GameMenu(game: game) }
                        .accessibilityLabel(game.heading(official: official))
                        .accessibilityIdentifier("row-\(game.id)")
                        .controllerFocus("row-\(game.id)", details: { actions.open(game) }) { actions.play(game) }
                        .scrollTransition { content, phase in
                            content
                                .rotation3DEffect(.degrees(phase.value * -18), axis: (x: 0, y: 1, z: 0), perspective: 0.6)
                                .scaleEffect(phase.isIdentity ? 1 : 0.92).opacity(phase.isIdentity ? 1 : 0.6)
                        }
                    }
                }
                .padding(.vertical, 8)
                .scrollTargetLayout()
            }
            .scrollTargetBehavior(.viewAligned)
            .contentMargins(.horizontal, 20, for: .scrollContent)
        }
    }
}

// MARK: - Grid

/// Every game in a grid; with console sorting, a heading per console.
struct GameGrid: View {
    @EnvironmentObject private var library: LibraryModel
    @Environment(\.horizontalSizeClass) private var sizeClass
    @AppStorage("coverSize") private var coverSize: CoverSize = .medium
    let games: [Game]
    let sort: SortOrder
    let heading: String?
    @AppStorage("showNames") private var showNames = false
    @ScaledMetric(relativeTo: .subheadline) private var labelWidth: CGFloat = 104

    var body: some View {
        let regular = sizeClass == .regular
        let scale = coverSize.scale
        let minimum = max((regular ? 150 : 104) * scale, showNames ? min(labelWidth, 240) : 0)
        VStack(alignment: .leading, spacing: 18) {
            if let heading { Text(heading).font(.title2.bold()).padding(.horizontal) }
            ForEach(library.sections(games, by: sort), id: \.title) { section in
                if let title = section.title {
                    Text(title).font(.title3.bold()).foregroundStyle(.secondary).padding(.horizontal).padding(.top, 8)
                }
                // Cells align at the bottom, so covers of mixed shapes stand on one line and a
                // row is only as tall as its tallest cover (a row of wide N64 boxes stays short).
                LazyVGrid(columns: [GridItem(.adaptive(minimum: minimum), spacing: regular ? 22 : 14,
                                             alignment: .bottom)],
                          alignment: .leading, spacing: 26) {
                    ForEach(section.games) { GameTile(game: $0, coverHeight: (regular ? 210 : 140) * scale) }
                }
                .padding(.horizontal)
            }
            if games.isEmpty {
                ContentUnavailableView("No games match", systemImage: "magnifyingglass",
                                       description: Text("Try another console or search."))
            }
        }
    }
}

struct GameTile: View {
    @EnvironmentObject private var library: LibraryModel
    @Environment(\.gameActions) private var actions
    @AppStorage("officialTitles") private var official = false
    @AppStorage("showNames") private var showNames = false
    let game: Game
    let coverHeight: CGFloat

    var body: some View {
        Button { actions.open(game) } label: {
            VStack(alignment: .leading, spacing: 4) {
                CoverArt(game: game)
                    .frame(maxWidth: .infinity, maxHeight: coverHeight, alignment: .bottomLeading)
                    .padding(.bottom, showNames ? 6 : 0)
                if showNames {
                    Text(game.heading(official: official))
                        .font(.subheadline.weight(.semibold)).lineLimit(2, reservesSpace: true)
                        .multilineTextAlignment(.leading)
                    Text(game.subheading(official: official)).font(.caption).foregroundStyle(.secondary).lineLimit(2)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .buttonStyle(PressableStyle())
        .contextMenu { GameMenu(game: game) }
        .accessibilityIdentifier("tile-\(game.id)")
        .accessibilityLabel("\(game.heading(official: official)), \(game.subheading(official: official))")
        // A plays, as in the carousel; View (and a tap) opens the game's page.
        .controllerFocus("tile-\(game.id)", isDefault: true, details: { actions.open(game) }) { actions.play(game) }
    }
}

// MARK: - Carousel

// In landscape on a phone, give the controls their own column so the covers
// don't collapse as the text grows. Only the caption needs to scroll.
private struct CarouselStage<Art: View, Caption: View>: View {
    @Environment(\.verticalSizeClass) private var heightClass
    @ViewBuilder let art: () -> Art
    @ViewBuilder let caption: () -> Caption

    var body: some View {
        let compact = heightClass == .compact
        let layout = compact ? AnyLayout(HStackLayout(spacing: 8)) : AnyLayout(VStackLayout(spacing: 0))
        layout {
            art().clipped()
            if compact {
                GeometryReader { space in
                    ScrollView {
                        caption().frame(maxWidth: .infinity, minHeight: space.size.height)
                    }
                    .scrollBounceBehavior(.basedOnSize)
                }
            } else {
                caption().fixedSize(horizontal: false, vertical: true).layoutPriority(1)
                Spacer(minLength: 0)
            }
        }
    }
}

/// The focused game's name, status and buttons under either carousel.
private struct CarouselCaption: View {
    @EnvironmentObject private var library: LibraryModel
    @Environment(\.gameActions) private var actions
    @Environment(\.horizontalSizeClass) private var sizeClass
    @AppStorage("officialTitles") private var official = false
    @Environment(\.verticalSizeClass) private var heightClass
    let game: Game
    let position: String
    /// Turns the carousel by one game, for a controller's left and right.
    let step: (Int) -> Void

    var body: some View {
        VStack(spacing: heightClass == .compact ? 4 : 8) {
            Text(position).font(.caption.weight(.semibold)).foregroundStyle(.secondary).tracking(0.8)
            Text(game.heading(official: official))
                .font(sizeClass == .regular ? .largeTitle.bold() : .title.bold())
                .multilineTextAlignment(.center).lineLimit(2).minimumScaleFactor(0.7)
                .accessibilityIdentifier("carousel-title")
                .padding(.horizontal, 10)
                .contentShape(Rectangle())
                .onTapGesture { actions.open(game) }
                .accessibilityAction(named: "Open") { actions.open(game) }
                // The carousel is one stop: left and right turn it, LT/RT jump five, A plays and
                // View opens the game's page (as tapping the title or the front box does).
                .controllerFocus("carousel-game", isDefault: true, lift: 1, handles: .horizontal,
                                 move: { step($0 == .left ? -1 : $0 == .right ? 1 : 0) },
                                 page: { step($0 * 5) }, details: { actions.open(game) }) { actions.play(game) }
            GameNote(game: game).font(.headline).multilineTextAlignment(.center)
            Button { actions.play(game) } label: {
                Label(library.canTry(game) ? "Play" : "Get It", systemImage: library.canTry(game) ? "play.fill" : "arrow.down.circle")
                    .font(.headline).fixedSize(horizontal: false, vertical: true).padding(.horizontal, 12)
            }
            .buttonStyle(PrimaryButtonStyle())
            .padding(.top, 6)
        }
        .padding(.horizontal)
        .id(game.id)
        .transition(.opacity.combined(with: .offset(y: 8)))
    }
}

/// Real 3D boxes on a reflective floor.
private struct BoxCarousel: View {
    @Environment(\.verticalSizeClass) private var heightClass
    @AppStorage("boxMotion") private var boxMotion = true
    @AppStorage("reflections") private var reflections = true
    @EnvironmentObject private var covers: CoverStore
    @EnvironmentObject private var focus: ControllerFocus
    @Environment(\.gameActions) private var actions
    @AppStorage("haptics") private var haptics = true
    let games: [Game]
    @State private var focused = 0

    private var current: Game? { games.indices.contains(focused) ? games[focused] : games.first }

    var body: some View {
        GeometryReader { geo in
            ZStack {
                Backdrop(game: current)
                if games.isEmpty {
                    ContentUnavailableView("No games match", systemImage: "magnifyingglass")
                } else {
                    CarouselStage {
                        CoverFlow3D(games: games, focused: $focused, faces: { covers.faces(for: $0) }, open: actions.open,
                                    prefetch: { covers.prefetch($0) },
                                    spin: focus.spin.filter { $0.scope == "library" }.map(\.radians).eraseToAnyPublisher())
                            .id("\(reflections)-\(boxMotion)")
                            // Up to 70% of the height: on a wide screen (a TV) the caption below
                            // keeps its room and the boxes take what is left.
                            .frame(maxHeight: heightClass == .compact ? .infinity : geo.size.height * 0.7)
                            // The reflection fades into the floor instead of ending at the edge.
                            .mask {
                                LinearGradient(stops: [.init(color: .black, location: 0), .init(color: .black, location: 0.7),
                                                       .init(color: .clear, location: 0.88)],
                                               startPoint: .top, endPoint: .bottom)
                            }
                    } caption: {
                        if let current {
                            CarouselCaption(game: current, position: "\(focused + 1) of \(games.count)") { delta in
                                focused = min(max(focused + delta, 0), games.count - 1)
                            }
                        }
                    }
                    .animation(.easeInOut(duration: 0.25), value: current?.id)
                }
            }
        }
        .sensoryFeedback(.selection, trigger: focused) { _, _ in haptics }
        .onChange(of: games.map(\.id)) { _, _ in focused = 0 }
    }
}

/// Flat covers turning in a cover flow, for those who prefer it.
private struct FlatCarousel: View {
    @Environment(\.verticalSizeClass) private var heightClass
    @Environment(\.gameActions) private var actions
    @Environment(\.horizontalSizeClass) private var sizeClass
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @AppStorage("haptics") private var haptics = true
    let games: [Game]
    @State private var focused: String?

    private var current: Game? { games.first { $0.id == focused } ?? games.first }

    var body: some View {
        GeometryReader { geo in
            let compact = heightClass == .compact
            let width = compact ? max(0, geo.size.width - 8) / 2 : geo.size.width
            let itemWidth = min(width * (sizeClass == .regular ? 0.36 : 0.66), 460)
            // Leave the caption (name, status and Play) its room on a wide screen such as a TV.
            let height = compact ? max(80, geo.size.height - 32)
                : max(min(geo.size.height * 0.6, geo.size.height - 250, itemWidth * 1.45), 80)
            ZStack {
                Backdrop(game: current)
                CarouselStage {
                    ScrollView(.horizontal, showsIndicators: false) {
                        LazyHStack(alignment: .bottom, spacing: 0) {
                            ForEach(games) { game in
                                Button {
                                    if game.id == current?.id { actions.open(game) }
                                    else { withAnimation(.snappy) { focused = game.id } }
                                } label: {
                                    CoverSlot(game: game, height: height).padding(.horizontal, 10)
                                }
                                .buttonStyle(PressableStyle())
                                .frame(width: itemWidth)
                                .contextMenu { GameMenu(game: game) }
                                .scrollTransition(.interactive, axis: .horizontal) { content, phase in
                                    content
                                        .rotation3DEffect(.degrees(phase.value * -45), axis: (x: 0, y: 1, z: 0), perspective: 0.6)
                                        .scaleEffect(1 - abs(phase.value) * 0.16)
                                        .opacity(1 - abs(phase.value) * 0.3)
                                }
                                .id(game.id)
                            }
                        }
                        .scrollTargetLayout()
                    }
                    .scrollTargetBehavior(.viewAligned)
                    .scrollPosition(id: $focused, anchor: .center)
                    .contentMargins(.horizontal, max((width - itemWidth) / 2, 0), for: .scrollContent)
                    .frame(height: height + 20)
                    .frame(maxHeight: .infinity)
                } caption: {
                    if let current {
                        let index = games.firstIndex(of: current) ?? 0
                        CarouselCaption(game: current, position: "\(index + 1) of \(games.count)") { delta in
                            let next = min(max(index + delta, 0), games.count - 1)
                            withAnimation(reduceMotion ? nil : .snappy) { focused = games[next].id }
                        }
                    }
                }
                .animation(.easeInOut(duration: 0.25), value: current?.id)
            }
        }
        .sensoryFeedback(.selection, trigger: focused) { _, _ in haptics }
    }
}

// MARK: - List

/// One compact row per game: its cover, name, one line of detail and Play.
private struct ListLayout: View {
    @EnvironmentObject private var library: LibraryModel
    @Environment(\.gameActions) private var actions
    @Environment(\.dynamicTypeSize) private var typeSize
    @AppStorage("officialTitles") private var official = false
    @ScaledMetric(relativeTo: .body) private var coverHeight: CGFloat = 46
    let games: [Game]
    let sort: SortOrder

    var body: some View {
            List {
                ForEach(library.sections(games, by: sort), id: \.title) { section in
                    Section {
                        ForEach(section.games) { row($0) }
                    } header: {
                        if let title = section.title { Text(title) }
                    }
                }
            }
            .listStyle(.plain)
    }

    private func row(_ game: Game) -> some View {
        HStack(spacing: 12) {
            Button { actions.open(game) } label: {
                HStack(spacing: 12) {
                    CoverArt(game: game, corner: 4, badge: false)
                        .frame(width: coverHeight * 0.85, height: coverHeight)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(game.heading(official: official))
                            .font(.body.weight(.semibold))
                            .lineLimit(typeSize.isAccessibilitySize ? 3 : 1)
                        GameNote(game: game)
                            .font(.footnote)
                            .lineLimit(typeSize.isAccessibilitySize ? 3 : 1)
                    }
                    Spacer(minLength: 0)
                }
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            // One stop per row: A plays, View opens the page.
            .controllerFocus("list-\(game.id)", isDefault: true, corner: 8, inset: 0, lift: 1,
                             details: { actions.open(game) }) { actions.play(game) }
            if library.canTry(game) {
                Button("Play") { actions.play(game) }
                    .buttonStyle(PrimaryButtonStyle(compact: true))
            }
        }
        .listRowInsets(EdgeInsets(top: 6, leading: 16, bottom: 6, trailing: 16))
        .contextMenu { GameMenu(game: game) }
    }
}

private struct EmptyShelf: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label("No games here yet", systemImage: "gamecontroller").font(.title2.bold())
            Text("Build a game with PadMint and install it on this device, and it shows up here with a check mark. A game installed before PadMint added launch links shows up after you rebuild it.")
                .foregroundStyle(.secondary)
        }
        .padding(20)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 20, style: .continuous))
        .overlay { RoundedRectangle(cornerRadius: 20, style: .continuous).strokeBorder(Color.padMint.opacity(0.35)) }
        .padding(.horizontal)
    }
}

