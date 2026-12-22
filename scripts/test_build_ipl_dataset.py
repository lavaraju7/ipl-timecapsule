import unittest
from collections import Counter
from bs4 import BeautifulSoup
from build_ipl_dataset import drop_borrowed_pages, final_result, full_name, is_free_photo, is_ipl_era_cricketer, pick_price, pick_team, player_names, resolve, season_team, table_kind, table_rows, tx_from_html

LOOKUP = {
    'RG Sharma': {2025: {'Mumbai Indians'}, 2026: {'Mumbai Indians'}},
    'R Sharma': {2014: {'Delhi Daredevils'}},
    'RK Singh': {2026: {'Kolkata Knight Riders'}},
    'RP Singh': {2016: {'Mumbai Indians'}},
    'R Vinay Kumar': {2018: {'Kolkata Knight Riders'}},
    'B Sai Sudharsan': {2026: {'Gujarat Titans'}},
    'Joginder Sharma': {2026: {'Chennai Super Kings'}},
    'V Suryavanshi': {2026: {'Rajasthan Royals'}},
    'A Patel': {2026: {'Gujarat Titans'}},
    'AR Patel': {2026: {'Gujarat Titans'}},
}


class ResolveTest(unittest.TestCase):
    def check(self, name, team, expected):
        self.assertEqual(resolve(name, LOOKUP, 2027, team), expected)

    def test_prefers_player_from_the_same_team_and_era(self):
        self.check('Rohit Sharma', 'Mumbai Indians', 'RG Sharma')
        self.check('Rinku Singh', 'Kolkata Knight Riders', 'RK Singh')

    def test_matches_full_name_inside_cricsheet_name(self):
        self.check('Sai Sudharsan', 'Gujarat Titans', 'B Sai Sudharsan')

    def test_uses_alias_for_different_spelling(self):
        self.check('Vaibhav Sooryavanshi', 'Rajasthan Royals', 'V Suryavanshi')

    def test_rejects_different_spelled_out_names(self):
        self.check('Jitesh Sharma', 'Chennai Super Kings', 'Jitesh Sharma')
        self.check('Rajan Kumar', 'Kolkata Knight Riders', 'Rajan Kumar')

    def test_similarly_named_people_stay_separate(self):
        lookup = {'SA Yadav': {2024: {'Mumbai Indians'}}}
        self.assertEqual(resolve('Sonu Yadav', lookup, 2024, 'Royal Challengers Bengaluru'), 'Sonu Yadav')

    def test_debutant_only_matches_players_with_no_earlier_season(self):
        lookup = {'N Rana': {2016: {'Mumbai Indians'}}, 'C Connolly': {2026: {'Punjab Kings'}}}
        self.assertEqual(resolve('Nahid Rana', lookup, 2026, 'Lucknow Super Giants', debut=True), 'Nahid Rana')
        self.assertEqual(resolve('Cooper Connolly', lookup, 2026, 'Punjab Kings', debut=True), 'C Connolly')

    def test_keeps_full_name_when_ambiguous(self):
        self.check('Axar Patel', 'Gujarat Titans', 'Axar Patel')


class TableRowsTest(unittest.TestCase):
    def rows(self, body):
        return table_rows(BeautifulSoup(f'<table>{body}</table>', 'html.parser'))

    def test_merged_cells_are_repeated_in_following_rows(self):
        rows = self.rows(
            '<tr><th>Date</th><th>Name</th><th>From</th><th>To</th></tr>'
            '<tr><td rowspan="2">1 Nov</td><td>A</td><td>X</td><td rowspan="2">Y</td></tr>'
            '<tr><td>B</td><td>Z</td></tr>')
        self.assertEqual(rows[1], {'date': '1 Nov', 'name': 'B', 'from': 'Z', 'to': 'Y'})

    def test_colspan_fills_each_column(self):
        rows = self.rows('<tr><th>A</th><th>B</th><th>C</th></tr><tr><td colspan="2">x</td><td>y</td></tr>')
        self.assertEqual(rows, [{'a': 'x', 'b': 'x', 'c': 'y'}])


class TableKindTest(unittest.TestCase):
    def test_kind_comes_from_the_tables_own_heading(self):
        self.assertEqual(table_kind('Retained players', 'Chennai Super Kings'), 'retained')
        self.assertEqual(table_kind('Sold players', 'Set 1: capped batters (BA1)'), 'auction')
        self.assertEqual(table_kind('Transfers'), 'trade')

    def test_caption_overrides_a_general_heading(self):
        self.assertEqual(table_kind('Pre-auction', 'Traded players'), 'trade')

    def test_players_who_left_are_not_squad_members(self):
        self.assertIsNone(table_kind('Released players', 'Chennai Super Kings'))
        self.assertIsNone(table_kind('Pre-auction', 'Retired players'))


class PickTeamTest(unittest.TestCase):
    def test_uses_this_seasons_team_not_an_earlier_one(self):
        row = {'ipl 2023 team': 'Gujarat Titans', 'ipl 2024 team': 'Kolkata Knight Riders'}
        self.assertEqual(pick_team(row, 2024), 'Kolkata Knight Riders')

    def test_reads_a_franchise_column(self):
        self.assertEqual(pick_team({'player': 'Shane Bond', 'franchise': 'Kolkata Knight Riders'}, 2010), 'Kolkata Knight Riders')

    def test_ignores_the_team_a_player_left(self):
        self.assertEqual(pick_team({'from': 'Gujarat Titans', 'to': 'Mumbai Indians'}, 2024), 'Mumbai Indians')
        self.assertEqual(pick_team({'2023 team': 'Chennai Super Kings'}, 2024), '')


class PickPriceTest(unittest.TestCase):
    def test_uses_the_final_bid_not_the_base_price(self):
        self.assertEqual(pick_price({'base price (in lacs)': '200', 'auctioned price (in lacs)': '2475'}), '2475')
        self.assertEqual(pick_price({'winning bid': '750', 'base price': '100'}), '750')

    def test_keeps_the_currency_from_the_column_name(self):
        self.assertEqual(pick_price({'sold price (usd)': '750,000', 'base price (usd)': '100,000'}), '$750,000')

    def test_base_price_alone_is_not_a_price_paid(self):
        self.assertEqual(pick_price({'base price': '100'}), '')


class SeasonTeamTest(unittest.TestCase):
    def test_renamed_teams_use_the_name_of_that_season(self):
        self.assertEqual(season_team('Delhi Capitals', 2018), 'Delhi Daredevils')
        self.assertEqual(season_team('Delhi Capitals', 2019), 'Delhi Capitals')
        self.assertEqual(season_team('Punjab', 2020), 'Kings XI Punjab')


class RetainedListTest(unittest.TestCase):
    def test_team_rows_apply_to_the_players_below_them(self):
        html = (
            '<h3>Retained players</h3><table class="wikitable">'
            '<tr><th>Player</th><th>Nationality</th><th>Salary</th></tr>'
            '<tr><th colspan="5">Chennai Super Kings</th></tr>'
            '<tr><td>MS Dhoni</td><td>India</td><td>15 crore</td></tr>'
            '<tr><th colspan="5">Mumbai Indians</th></tr>'
            '<tr><td>Rohit Sharma</td><td>India</td><td>15 crore</td></tr></table>')
        found = {(t.player, t.team, t.method, t.pl) for t in tx_from_html(html, 2019, 'url')}
        self.assertEqual(found, {
            ('MS Dhoni', 'Chennai Super Kings', 'retained', 1500),
            ('Rohit Sharma', 'Mumbai Indians', 'retained', 1500),
        })


class TradedAwayTest(unittest.TestCase):
    def test_player_traded_after_being_retained_is_only_in_the_new_team(self):
        html = (
            '<h3>Retained players</h3><table class="wikitable"><tr><th>Player</th><th>Salary</th></tr>'
            '<tr><th colspan="2">Rajasthan Royals</th></tr><tr><td>Robin Uthappa</td><td>3 crore</td></tr></table>'
            '<h3>Transfers</h3><table class="wikitable"><tr><th>Player</th><th>From</th><th>To</th></tr>'
            '<tr><td>Robin Uthappa</td><td>Rajasthan Royals</td><td>Chennai Super Kings</td></tr></table>')
        self.assertEqual([(t.team, t.method) for t in tx_from_html(html, 2021, 'url')], [('Chennai Super Kings', 'trade')])


class SwapCellsTest(unittest.TestCase):
    def test_reads_players_listed_under_the_team_they_joined(self):
        html = (
            '<h3>Trades</h3><table class="wikitable">'
            '<tr><th>Date</th><th colspan="2">Trade</th></tr>'
            '<tr><td>17 January</td>'
            '<td>To <a>Delhi Daredevils</a><hr/><ul><li><a>Ashish Nehra</a></li></ul></td>'
            '<td>To <a>Royal Challengers Bangalore</a><hr/>'
            '<ul><li><a>Gaurav Dhiman</a> (from Mumbai)</li><li><a>Pankaj Singh</a> (from Rajasthan)</li></ul></td></tr></table>')
        self.assertEqual([(t.player, t.team, t.method) for t in tx_from_html(html, 2009, 'url')], [
            ('Ashish Nehra', 'Delhi Daredevils', 'trade'),
            ('Gaurav Dhiman', 'Royal Challengers Bengaluru', 'trade'),
            ('Pankaj Singh', 'Royal Challengers Bengaluru', 'trade'),
        ])


class SharedNameTest(unittest.TestCase):
    def info(self, date, team, name, pid):
        return {'dates': [date], 'players': {team: [name]}, 'registry': {'people': {name: pid}}}

    def test_two_people_with_one_name_get_separate_names(self):
        names = player_names([
            self.info('2012-04-01', 'Kings XI Punjab', 'Harmeet Singh', 'a'),
            self.info('2013-04-01', 'Kings XI Punjab', 'Harmeet Singh', 'a'),
            self.info('2013-04-02', 'Rajasthan Royals', 'Harmeet Singh', 'b')])
        self.assertEqual(names, {'a': 'Harmeet Singh', 'b': 'Harmeet Singh (Rajasthan Royals)'})

    def test_one_person_spelled_two_ways_gets_one_name(self):
        names = player_names([
            self.info('2023-04-01', 'Rajasthan Royals', 'Navdeep Saini', 'a'),
            self.info('2023-04-02', 'Rajasthan Royals', 'Navdeep Saini', 'a'),
            self.info('2023-04-03', 'Rajasthan Royals', 'NA Saini', 'a')])
        self.assertEqual(names, {'a': 'Navdeep Saini'})

    def test_namesakes_are_told_apart_by_team(self):
        lookup = {
            'Harmeet Singh': {2013: {'Kings XI Punjab'}},
            'Harmeet Singh (Rajasthan Royals)': {2013: {'Rajasthan Royals'}}}
        self.assertEqual(resolve('Harmeet Singh', lookup, 2013, 'Rajasthan Royals'), 'Harmeet Singh (Rajasthan Royals)')
        self.assertEqual(resolve('Harmeet Singh', lookup, 2013, 'Kings XI Punjab'), 'Harmeet Singh')


class FinalResultTest(unittest.TestCase):
    def test_reads_champion_and_runner_up_from_the_final_only(self):
        info = {'event': {'stage': 'Final'}, 'teams': ['Gujarat Titans', 'Royal Challengers Bengaluru'],
                'outcome': {'winner': 'Royal Challengers Bengaluru'}}
        self.assertEqual(final_result(info), ('Royal Challengers Bengaluru', 'Gujarat Titans'))
        self.assertIsNone(final_result({**info, 'event': {'stage': 'Qualifier 1'}}))


class FullNameTest(unittest.TestCase):
    def test_prefers_the_most_used_spelled_out_name(self):
        self.assertEqual(full_name('V Kohli', Counter({'Virat Kohli': 9})), 'Virat Kohli')
        self.assertEqual(full_name('SK Warne', Counter()), 'SK Warne')

    def test_the_identified_page_wins_over_squad_lists(self):
        self.assertEqual(full_name('SK Trivedi', Counter({'Sagar Trivedi': 1}), 'Siddharth Trivedi'), 'Siddharth Trivedi')
        self.assertEqual(full_name('A Singh', Counter(), 'Amit Singh (cricketer)'), 'Amit Singh')


class PlayerPageTest(unittest.TestCase):
    def test_only_accepts_pages_about_ipl_era_cricketers(self):
        self.assertTrue(is_ipl_era_cricketer({'description': 'Indian cricketer (born 1988)'}))
        self.assertFalse(is_ipl_era_cricketer({'description': 'English cricketer (born 1901)'}))
        self.assertFalse(is_ipl_era_cricketer({'description': 'Topics referred to by the same term'}))
        self.assertFalse(is_ipl_era_cricketer({}))

    def test_a_player_with_a_photo_but_no_page_is_kept(self):
        known = {'Aryaman Birla': {'imageUrl': 'x'}, 'B': {}}
        drop_borrowed_pages({'Aryaman Birla': 'Aryaman Birla', 'B': 'B'}, known, {})
        self.assertEqual(known, {'Aryaman Birla': {'imageUrl': 'x'}, 'B': {}})

    def test_flags_and_unfree_files_are_not_photos(self):
        base = 'https://thumb.wikimedia.org/wikipedia/'
        self.assertTrue(is_free_photo(base + 'commons/thumb/a/ab/Player.jpg/330px-Player.jpg'))
        self.assertFalse(is_free_photo(base + 'en/thumb/4/41/Flag_of_India.svg/330px-Flag_of_India.svg.png'))
        self.assertFalse(is_free_photo(base + 'en/6/64/Player.jpg'))

    def test_a_redirect_does_not_lend_one_players_photo_to_another(self):
        page = {'wikiUrl': 'w/Karn_Sharma', 'wikiTitle': 'Karn Sharma'}
        known = {'KV Sharma': dict(page), 'KS Sharma': dict(page)}
        drop_borrowed_pages({'KV Sharma': 'Karn Sharma', 'KS Sharma': 'Karan Sharma'}, known, {})
        self.assertEqual(known, {'KV Sharma': page, 'KS Sharma': {}})

    def test_an_identified_player_keeps_a_page_a_namesake_also_found(self):
        page = {'wikiUrl': 'w/Amit_Singh_(cricketer)', 'wikiTitle': 'Amit Singh (cricketer)'}
        known = {'A Singh': dict(page), 'Amit Singh': dict(page)}
        drop_borrowed_pages({'A Singh': 'Amit Singh', 'Amit Singh': 'Amit Singh'}, known, {'A Singh': {'title': 'Amit Singh (cricketer)'}})
        self.assertEqual(known, {'A Singh': page, 'Amit Singh': {}})


if __name__ == '__main__':
    unittest.main()
