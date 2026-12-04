import unittest
from bs4 import BeautifulSoup
import upcoming_sources

class UpcomingSourceTests(unittest.TestCase):
    def test_confirmed_multilingual_cinebuds_release(self):
        html = """<table><tr class="ott-row">
          <td><time datetime="2026-11-12">12 Nov</time></td>
          <td><a class="ott-title" href="/movie/jailer-2">Jailer 2</a></td>
          <td class="ott-lang">Tamil Also in Malayalam, Telugu, Kannada, Hindi</td>
          <td><span class="cb-badge">Confirmed</span></td>
          <td><span class="cb-badge">Prime Video</span></td>
        </tr></table>"""
        rows = upcoming_sources._cinebuds(
            BeautifulSoup(html, "html.parser"),
            "Cinebuds upcoming calendar",
            "https://cinebuds.com/ott-releases-this-week/",
            "2026-11-11",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({x["language"] for x in rows}, {"tamil", "malayalam", "telugu", "hindi"})
        self.assertTrue(all(x["ottDate"] == "2026-11-12" for x in rows))
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(x["type"] == "movie" for x in rows))
        self.assertTrue(all(x["platforms"] for x in rows))

    def test_reported_calendar_entry_without_year_is_accepted(self):
        html = '''<article>
          <p>Fri 13 Nov</p>
          <h3><a href='/movie/bandra'>Bandra</a></h3>
          <p>ZEE5 Malayalam Film Reported</p>
        </article>'''
        rows = upcoming_sources._generic(
            BeautifulSoup(html, 'html.parser'),
            'New Indian Movies OTT calendar',
            'https://newindianmovies.com/ott-releases',
            '2026-11-12',
            {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'},
            lambda value: value.lower().replace(' ', ''),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['name'], 'Bandra')
        self.assertEqual(rows[0]['ottDate'], '2026-11-13')
        self.assertEqual(rows[0]['platforms'], ['ZEE5'])
        self.assertEqual(rows[0]['language'], 'malayalam')

    def test_rumoured_calendar_entry_is_still_excluded(self):
        html = '''<article>
          <p>Fri 13 Nov</p>
          <h3><a href='/movie/sample'>Sample</a></h3>
          <p>ZEE5 Malayalam Film Rumoured</p>
        </article>'''
        rows = upcoming_sources._generic(
            BeautifulSoup(html, 'html.parser'),
            'New Indian Movies OTT calendar',
            'https://newindianmovies.com/ott-releases',
            '2026-11-12',
            {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'},
            lambda value: value.lower().replace(' ', ''),
        )
        self.assertEqual(rows, [])
    def test_dailyott_verified_future_dates_are_included(self):
        rows = upcoming_sources._dailyott([{
            'title': 'Bandra', 'type': 'Movie', 'releaseDate': '2026-11-13',
            'platform': 'ZEE5', 'languages': ['Malayalam'], 'source_verified': True,
            'tmdbDetails': {'originalLanguage': 'ml', 'releaseDate': '2023-11-10'}
        }], 'https://www.dailyott.in/', '2026-11-12',
           {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['ottDate'], '2026-11-13')
        self.assertEqual(rows[0]['language'], 'malayalam')
        self.assertEqual(rows[0]['releaseKind'], 'digital')

    def test_dailyott_does_not_promote_unverified_future_dates(self):
        rows = upcoming_sources._dailyott([{
            'title': 'Unverified', 'type': 'Movie', 'releaseDate': '2026-11-13',
            'platform': 'ZEE5', 'languages': ['Malayalam']
        }], 'https://www.dailyott.in/', '2026-11-12',
           {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'})
        self.assertEqual(rows, [])
    def test_expected_or_predicted_dates_are_excluded(self):
        html = """<table><tr class="ott-row">
          <td><time datetime="2026-11-13">13 Nov</time></td>
          <td><a class="ott-title" href="/movie/sample">Sample Film</a></td>
          <td class="ott-lang">Tamil</td>
          <td><span class="cb-badge">Expected</span></td>
          <td><span class="cb-badge">Netflix</span></td>
        </tr></table>"""
        rows = upcoming_sources._cinebuds(
            BeautifulSoup(html, "html.parser"),
            "Cinebuds upcoming calendar",
            "https://cinebuds.com/ott-releases-this-week/",
            "2026-11-11",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual(rows, [])


    def test_ottasia_confirmed_section_is_parsed_but_predictions_are_not(self):
        html = """<h2>Upcoming OTT releases in India: confirmed dates</h2>
        <div><a href="/shows/mr-mrs-office">Mr &amp; Mrs Office</a>
        <p>Series · Tamil</p><p>Streaming on JioHotstar from November 18, 2026</p></div>
        <h3>Friday, November 20</h3><a href="/movie/anbil-avan">Anbil Avan</a>
        <p>Film · Tamil</p><p>Digital release on November 20, 2026</p>
        <h2>Predicted next on OTT</h2>
        <div><a href="/movie/almari">Almari</a><p>Hindi · Netflix · Predicted November 20, 2026</p></div>"""
        rows = upcoming_sources._ottasia(
            BeautifulSoup(html, "html.parser"), "OTTASIA confirmed calendar",
            "https://ottasia.com/ott-releases-this-week?country=IN", "2026-11-17",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({row["name"] for row in rows}, {"Mr & Mrs Office", "Anbil Avan"})
        self.assertEqual(next(row for row in rows if row["name"] == "Mr & Mrs Office")["type"], "series")
        self.assertEqual(next(row for row in rows if row["name"] == "Anbil Avan")["type"], "movie")
        self.assertEqual(next(row for row in rows if row["name"] == "Mr & Mrs Office")["ottDate"], "2026-11-18")
        self.assertEqual(next(row for row in rows if row["name"] == "Anbil Avan")["platforms"], [])

    def test_ottasia_detail_path_overrides_inconsistent_card_type(self):
        html = """<h2>Upcoming OTT releases in India: confirmed dates</h2>
        <div><a href="/title/movie/1765369/jindey">Jindey</a>
        <p>Series · Hindi</p><p>Streaming on JioHotstar from November 27, 2026</p></div>
        <div><a href="/title/movie/1787832/hatela-gang">Hatela Gang</a>
        <p>Series · Hindi</p><p>Streaming on Netflix from November 28, 2026</p></div>
        <h2>Predicted next on OTT</h2>"""
        rows = upcoming_sources._ottasia(
            BeautifulSoup(html, "html.parser"), "OTTASIA confirmed calendar",
            "https://ottasia.com/ott-releases-this-week?country=IN", "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({row["name"]: row["type"] for row in rows},
                         {"Jindey": "movie", "Hatela Gang": "movie"})
        self.assertEqual({row["name"]: row["sourceRecord"].get("tmdbId") for row in rows},
                         {"Jindey": 1765369, "Hatela Gang": 1787832})

    def test_ottasia_sibling_layout_preserves_tmdb_id_from_detail_url(self):
        html = """<h2>Upcoming OTT releases in India: confirmed dates</h2>
        <div><a href="/title/movie/1624274/aaram"><img alt="Aaram" src="https://images.example/aaram.jpg"/>Aaram</a></div>
        <p>Film · Malayalam</p><p>Streaming on SonyLIV from December 11, 2026</p>
        <h2>Predicted next on OTT</h2>"""
        rows = upcoming_sources._ottasia(
            BeautifulSoup(html, "html.parser"), "OTTASIA confirmed calendar",
            "https://ottasia.com/ott-releases-this-week?country=IN", "2026-12-02",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "Aaram")
        self.assertEqual(rows[0]["sourceRecord"]["tmdbId"], 1624274)
        self.assertEqual(rows[0]["sourceRecord"]["posterUrl"], "https://images.example/aaram.jpg")

    def test_myvi_s_numbered_title_is_classified_as_series(self):
        html = """<table>
        <tr><th>Movie/Show</th><th>Platform</th><th>Release Date</th><th>Language</th><th>Genre</th></tr>
        <tr><td>Panchayat S5</td><td>Prime Video</td><td>Dec 3, 2026</td><td>Hindi</td><td>Drama</td></tr>
        </table>"""
        rows = upcoming_sources._myvi(
            BeautifulSoup(html, "html.parser"), "Vi weekly OTT calendar",
            "https://www.myvi.in/blog/ott-releases-this-week", "2026-12-02",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "Panchayat S5")
        self.assertEqual(rows[0]["type"], "series")

    def test_new_indian_movies_weekly_ott_rail_is_parsed(self):
        html = """<h2>New on OTT this week</h2>
        <a href="/title/anbil-avan">Fri 20 Nov Anbil Avan Tamil·SonyLIV</a>
        <a href="/title/campus-diaries">Wed 18 Nov Campus Diaries season 2 Hindi·Prime Video·Series</a>
        <h2>In cinemas now</h2><a href="/title/other">Fri 20 Nov Other Tamil·Cinemas</a>"""
        rows = upcoming_sources._new_indian_movies(
            BeautifulSoup(html, "html.parser"), "New Indian Movies OTT calendar",
            "https://newindianmovies.com/", "2026-11-17",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({x["name"] for x in rows}, {"Anbil Avan", "Campus Diaries season 2"})
        self.assertEqual({x["type"] for x in rows}, {"movie", "series"})
        self.assertTrue(all(x["ottDate"] >= "2026-11-17" for x in rows))


    def test_indian_movie_reviews_cards_require_date_language_and_title(self):
        html = """<h1>OTT release calendar</h1>
        <article><h3><a href="/review/mazhalai">Mazhalai</a></h3>
        <p>Tamil · on OTT Mon 16 Nov · Streaming</p></article>
        <article><h3><a href="/review/queen">Queen</a></h3>
        <p>Hindi · Series · on OTT Wed 18 Nov · Streaming</p></article>
        <article><h3><a href="/review/rumour">Rumour</a></h3>
        <p>Malayalam · expected 20 Nov</p></article>"""
        rows = upcoming_sources._calendar_cards(
            BeautifulSoup(html, "html.parser"), "Indian Movie Reviews OTT calendar",
            "https://indianmoviereviews.com/ott-releases/", "2026-11-17",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({x["name"] for x in rows}, {"Queen"})
        self.assertEqual(rows[0]["language"], "hindi")
        self.assertEqual(rows[0]["type"], "series")
        self.assertEqual(rows[0]["ottDate"], "2026-11-18")
        self.assertFalse(rows[0]["confirmed"])

    def test_ottclock_confirmed_upcoming_feed_parses_compact_cards(self):
        html = """<a href="/movie/example">Movie 20 Nov Netflix Example Film Movie · Hindi</a>
        <a href="/series/sample">New 21 Nov Prime Video Sample Series Series · Malayalam</a>
        <a href="/movie/tba">Movie TBA Prime Video Awarapan 2 Movie · Hindi</a>
        <a href="/movie/dub">Movie 22 Nov Netflix Dubbed Movie Movie · Tamil, Hindi</a>"""
        rows = upcoming_sources._ottclock(
            BeautifulSoup(html, "html.parser"), "OTTClock confirmed upcoming calendar",
            "https://ottclock.com/upcoming-ott-releases/", "2026-11-17",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({x["name"] for x in rows}, {"Example Film", "Sample Series", "Dubbed Movie"})
        self.assertEqual({x["type"] for x in rows}, {"movie", "series"})
        self.assertEqual({x["language"] for x in rows}, {"hindi", "malayalam", "tamil"})
        self.assertTrue(all(x["confirmed"] for x in rows))

    def test_ottasia_live_weekday_first_date_format(self):
        html = """<h2>Upcoming OTT releases in India: confirmed dates</h2>
        <h3>Wednesday, November 18</h3>
        <div><img alt="Mr &amp; Mrs Office"><a href="/series/mr-mrs-office">Mr &amp; Mrs Office</a>
        <p>Series · Tamil</p><p>Streaming on JioHotstar from Wed, Nov 18</p></div>
        <h3>Friday, November 20</h3>
        <div><a href="/movie/anbil-avan">Anbil Avan</a>
        <p>Film · Tamil</p><p>Digital release on November 20, 2026</p></div>
        <h2>Predicted next on OTT</h2>
        <div><a href="/movie/almari">Almari</a><p>Film · Malayalam · Netflix · Predicted November 20, 2026</p></div>"""
        rows = upcoming_sources._ottasia(
            BeautifulSoup(html, "html.parser"), "OTTASIA confirmed calendar",
            "https://ottasia.com/ott-releases-this-week?country=IN", "2026-11-17",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({row["name"] for row in rows}, {"Mr & Mrs Office", "Anbil Avan"})
        self.assertEqual(next(row for row in rows if row["name"] == "Mr & Mrs Office")["ottDate"], "2026-11-18")
        self.assertEqual(next(row for row in rows if row["name"] == "Anbil Avan")["ottDate"], "2026-11-20")
        self.assertTrue(all(row["confirmed"] for row in rows))

    def test_ottasia_live_nested_card_layout_extracts_confirmed_future_titles(self):
        html = """<h2>Upcoming OTT releases in India: confirmed dates</h2>
        <section class="release-grid">
          <article class="release-card"><div><a href="/title/mr-mrs-office">Mr &amp; Mrs Office</a></div>
            <div><span>Series · Tamil</span></div><div>Streaming on JioHotstar from Wed, Nov 18</div></article>
          <article class="release-card"><div><a href="/title/anbil-avan">Anbil Avan</a></div>
            <div><span>Film · Tamil</span></div><div>Digital release on November 20, 2026</div></article>
          <article class="release-card"><div><a href="/title/supreme-solaris">Supreme Solaris</a></div>
            <div><span>Series · Hindi</span></div><div>Streaming on YouTube from November 22, 2026</div></article>
          <article class="release-card"><div><a href="/title/takshakudu">Takshakudu</a></div>
            <div><span>Film · Telugu</span></div><div>Digital release on November 26, 2026</div></article>
        </section>
        <h2>Predicted next on OTT</h2>
        <article><a href="/title/almari">Almari</a><span>Film · Malayalam</span>
          <p>Predicted November 28, 2026</p></article>"""
        rows = upcoming_sources._ottasia(
            BeautifulSoup(html, "html.parser"), "OTTASIA confirmed calendar",
            "https://ottasia.com/ott-releases-this-week?country=IN", "2026-11-17",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual({row["name"] for row in rows},
                         {"Mr & Mrs Office", "Anbil Avan", "Supreme Solaris", "Takshakudu"})
        self.assertEqual({row["type"] for row in rows}, {"movie", "series"})
        self.assertEqual({row["language"] for row in rows}, {"tamil", "hindi", "telugu"})
        self.assertEqual(next(row for row in rows if row["name"] == "Mr & Mrs Office")["ottDate"], "2026-11-18")
        self.assertTrue(all(row["confirmed"] for row in rows))


    def test_ottchecker_recent_release_parses_past_streaming_rows(self):
        html = """<section><ul>
          <li><a href="/movie/madhuramee-jeevitham-2026">Madhuramee Jeevitham (2026) Movie · IMDb 7.2 Amazon Prime Video Streaming since 12 Nov</a></li>
          <li><a href="/movie/bandra-2023">Bandra (2023) Movie · IMDb 3.9 ZEE5 Streaming since 12 Nov</a></li>
          <li><a href="/movie/tony-xavier-2026">Tony Xavier (2026) Movie Manorama Max Streaming since 10 Nov</a></li>
          <li><a href="/movie/not-yet">Not Yet (2026)</a>
            Movie · Prime Video Expected 22 Nov</li>
          <li><a href="/movie/no-date">No Date (2026)</a> Movie · Prime Video</li>
          <li><a href="/movie/ramayana-part-two-2028">Ramayana: Part Two (2028) Movie · YouTube Streaming since 13 Nov</a></li>
        </ul></section>"""
        rows = upcoming_sources._ottchecker_recent(
            BeautifulSoup(html, "html.parser"),
            "https://www.ottchecker.com/ott-releases/malayalam",
            "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
        )
        self.assertEqual({x["name"] for x in rows}, {"Madhuramee Jeevitham", "Bandra", "Tony Xavier"})
        movie = next(x for x in rows if x["name"] == "Madhuramee Jeevitham")
        self.assertEqual(movie["language"], "malayalam")
        self.assertEqual(movie["type"], "movie")
        self.assertEqual(movie["ottDate"], "2026-11-12")
        self.assertEqual(movie["year"], "2026")
        self.assertEqual(movie["platforms"], ["Amazon Prime Video"])
        self.assertTrue(movie["confirmed"])
        self.assertEqual(movie["detail"], "https://www.ottchecker.com/movie/madhuramee-jeevitham-2026")

    def test_keralatv_discovers_recent_and_upcoming_titles_for_all_four_languages(self):
        html = """<section>
          <article><h2><a href="/madhuramee">Madhuramee Jeevitham OTT Release Date – Malayalam Movie Now Streaming</a></h2>
            <p>The Malayalam family drama Madhuramee Jeevitham started streaming on Prime Video on 13 November 2026.</p></article>
          <article><h2><a href="/anbil-avan">Anbil Avan OTT Release Date – Tamil Movie</a></h2>
            <p>The Tamil romantic drama Anbil Avan will premiere on SonyLIV on 20 November 2026.</p></article>
          <article><h2><a href="/418">418 Telugu Movie OTT Release Date</a></h2>
            <p>The Telugu film 418 is scheduled to premiere on Netflix on 20 November 2026.</p></article>
          <article><h2><a href="/teen-tigada">Teen Tigada OTT Release Date – Hindi Series</a></h2>
            <p>The Hindi original series Teen Tigada will begin streaming on ZEE5 on 20 November 2026.</p></article>
        </section>"""
        rows = upcoming_sources._keralatv(
            BeautifulSoup(html, "html.parser"), "Kerala TV multi-language OTT releases",
            "https://www.keralatv.in/channel/ott/", "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
            lambda *args: "",
        )
        self.assertEqual({(x["name"], x["language"], x["type"], x["ottDate"]) for x in rows}, {
            ("Madhuramee Jeevitham", "malayalam", "movie", "2026-11-13"),
            ("Anbil Avan", "tamil", "movie", "2026-11-20"),
            ("418", "telugu", "movie", "2026-11-20"),
            ("Teen Tigada", "hindi", "series", "2026-11-20"),
        })
        self.assertTrue(all(x["confirmed"] for x in rows))

    def test_calendar_title_cleanup_and_linked_type_are_correct(self):
        html = """<article>
          <h2><a href="/series/madam-police-2026/">Coming Thu 3 Dec Madam Police Tamil · Series SonyLIV</a></h2>
          <p>Confirmed Tamil series Madam Police premieres on SonyLIV on 3 December 2026.</p>
        </article>"""
        rows = upcoming_sources._generic(
            BeautifulSoup(html, "html.parser"),
            "Indian Movie Reviews OTT calendar",
            "https://indianmoviereviews.com/ott-releases/",
            "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "Madam Police")
        self.assertEqual(rows[0]["type"], "series")
        self.assertEqual(rows[0]["language"], "tamil")
        self.assertEqual(rows[0]["ottDate"], "2026-12-03")

    def test_keralatv_ignores_awaiting_and_publication_date_only_articles(self):
        html = """<section>
          <article><h2><a href="/chiram">Chiram Malayalam Movie OTT Release Date – Sun NXT Streaming From</a></h2>
            <p>The Malayalam movie Chiram will be streaming from Sun NXT on 20 November 2026.</p></article>
          <article><h2><a href="/aashram">Aashram Season 4 Shooting Completed – Streaming Date Awaiting</a></h2>
            <p>The Hindi series release date is awaiting confirmation. Article updated 4 December 2026.</p></article>
          <article><h2><a href="/other-worlds">Other Worlds: A Stranger Things Adventure – New Prequel Series for 2028</a></h2>
            <p>Netflix announced a new series. Article updated 4 December 2026.</p></article>
        </section>"""
        rows = upcoming_sources._keralatv(
            BeautifulSoup(html, "html.parser"), "Kerala TV multi-language OTT releases",
            "https://www.keralatv.in/channel/ott/", "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
            lambda *args: "",
        )
        self.assertEqual([(x["name"], x["type"], x["ottDate"]) for x in rows],
                         [("Chiram", "movie", "2026-11-20")])

    def test_keralatv_preserves_all_languages_listed_by_the_source(self):
        html = """<section>
          <article><h2><a href="/rings-of-power">The Rings of Power Season 3 Now Streaming on Prime Video – Malayalam, Tamil, Telugu and Hindi Audio Available</a></h2>
            <p>Now streaming on Prime Video from 11 November 2026. Malayalam, Tamil, Telugu and Hindi audio tracks are available.</p></article>
        </section>"""
        rows = upcoming_sources._keralatv(
            BeautifulSoup(html, "html.parser"), "Kerala TV multi-language OTT releases",
            "https://www.keralatv.in/channel/ott/", "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: value.lower().replace(" ", ""),
            lambda *args: "",
        )
        self.assertEqual({x["language"] for x in rows}, {"malayalam", "tamil", "telugu", "hindi"})
        self.assertEqual(len(rows), 4)

    def test_ottchecker_recent_release_is_language_scoped_and_windowed(self):
        html = """<ul>
          <li><a href="/movie/old">Old Film (2024) Movie · Netflix Streaming since 1 Jan 2025</a></li>
          <li><a href="/movie/future">Future Film (2026) Movie · Netflix Streaming since 20 Nov</a></li>
          <li><a href="/series/sample">Sample Series (2026) Series · Netflix Streaming since 18 Nov</a></li>
        </ul>"""
        rows = upcoming_sources._ottchecker_recent(
            BeautifulSoup(html, "html.parser"),
            "https://www.ottchecker.com/ott-releases/tamil",
            "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
        )
        self.assertEqual([x["name"] for x in rows], ["Sample Series"])
        self.assertEqual(rows[0]["language"], "tamil")
        self.assertEqual(rows[0]["type"], "series")

class RegionalTheatricalDiscoveryTests(unittest.TestCase):
    def test_filmibeat_malayalam_theatrical_cards_are_discovered(self):
        html = """<section><h2>Latest Malayalam Releases</h2>
        <article><h3><a href="/malayalam/movies/mayan-chapter-1.html">Mayan: Chapter 1</a></h3>
        <p>03 Dec 2026 · Jayasurya · Malayalam · Theatrical release</p></article>
        <article><h3><a href="/malayalam/movies/many-many-happy-returns.html">Many Many Happy Returns</a></h3>
        <p>04 Dec 2026 · Kalidas Jayaram · Malayalam · Theatrical release</p></article></section>"""
        rows = upcoming_sources._regional_theatrical_calendar(
            BeautifulSoup(html, "html.parser"), "Filmibeat Malayalam theatrical calendar",
            "https://www.filmibeat.com/malayalam/movies.html", "2026-12-04",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: re.sub(r"[^a-z0-9]", "", value.lower()))
        self.assertEqual({x["name"] for x in rows}, {"Mayan: Chapter 1", "Many Many Happy Returns"})
        self.assertTrue(all(x["language"] == "malayalam" and x["releaseKind"] == "theatrical" for x in rows))
        self.assertEqual({x["ottDate"] for x in rows}, {"2026-12-03", "2026-12-04"})

    def test_filmibeat_tamil_page_does_not_leak_into_other_languages(self):
        html = """<article><h2><a href="/tamil/movies/sample.html">Sample Tamil Film</a></h2>
        <p>20 Nov 2026 · Tamil theatrical release</p></article>"""
        rows = upcoming_sources._regional_theatrical_calendar(
            BeautifulSoup(html, "html.parser"), "Filmibeat Tamil theatrical calendar",
            "https://www.filmibeat.com/tamil/movies.html", "2026-11-19",
            {"malayalam":"ml","tamil":"ta","telugu":"te","hindi":"hi"},
            lambda value: re.sub(r"[^a-z0-9]", "", value.lower()))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["language"], "tamil")

if __name__ == "__main__":
    unittest.main()
