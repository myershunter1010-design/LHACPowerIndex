#import pandas as pd
#from coach_ratings_function import get_coach_bonus as c_bon
#from home_ratings_function import get_home_adv as h_bon
#from player_ratings_function import get_player_bonus as p_bon

# === Load schedule and initial split (will re-split later) ===
#schedule_df = pd.read_csv('data/schedule_2025.csv')

# === Static team structure for grouping standings ===
#team_structure = {
    'Bishop Guilfoyle': {'conference': 'East', 'division': 'East 1'},
    'Central': {'conference': 'East', 'division': 'East 1'},
    'Bellwood-Antis': {'conference': 'East', 'division': 'East 1'},
    'Tyrone': {'conference': 'East', 'division': 'East 1'},
    'Huntingdon': {'conference': 'East', 'division': 'East 1'},
    'Clearfield': {'conference': 'East', 'division': 'East 2'},
    'Bellefonte': {'conference': 'East', 'division': 'East 2'},
    'Bald Eagle': {'conference': 'East', 'division': 'East 2'},
    'Philipsburg': {'conference': 'East', 'division': 'East 2'},
    'Penns Valley': {'conference': 'East', 'division': 'East 2'},
    'Richland': {'conference': 'West', 'division': 'West 1'},
    'McCort': {'conference': 'West', 'division': 'West 1'},
    'Somerset': {'conference': 'West', 'division': 'West 1'},
    'Johnstown': {'conference': 'West', 'division': 'West 1'},
    'Westmont': {'conference': 'West', 'division': 'West 1'},
    'Penn Cambria': {'conference': 'West', 'division': 'West 2'},
    'Bedford': {'conference': 'West', 'division': 'West 2'},
    'Chestnut Ridge': {'conference': 'West', 'division': 'West 2'},
    'Forest Hills': {'conference': 'West', 'division': 'West 2'},
    'Central Cambria': {'conference': 'West', 'division': 'West 2'}
}

# === Initialize records with 0s ===
records = {team: {'wins': 0, 'losses': 0, 'proj_wins': 0, 'proj_losses': 0} for team in team_structure}

# === ELO calculation functions ===
def calculate_win_prob(home_elo, away_elo, home_bonus):
    diff = home_elo + home_bonus - away_elo
    win_prob = 1 / (1 + 10 ** (-diff / 400))
    margin = diff / 15
    return win_prob, margin

def update_elo(home_elo, away_elo, home_score, away_score, k=50, home_bonus=0):
    diff = home_elo + home_bonus - away_elo
    win_prob = 1 / (1 + 10 ** (-diff / 400))

    if home_score > away_score:
        actual_home = 1
    elif home_score < away_score:
        actual_home = 0
    else:
        actual_home = 0.5

    change = k * (actual_home - win_prob)
    return home_elo + change, away_elo - change

# === Decay function for preseason bonuses ===
def get_decay(week, max_weeks=10):
    return max(0, 1 - (week / max_weeks))

# === Update records from played games ===
played_games = schedule_df.dropna(subset=['home_score', 'away_score'])
for _, row in played_games.iterrows():
    h_team, a_team = row['home_team'], row['away_team']
    h_score, a_score = row['home_score'], row['away_score']
    if h_score > a_score:
        records[h_team]['wins'] += 1
        records[a_team]['losses'] += 1
    elif a_score > h_score:
        records[a_team]['wins'] += 1
        records[h_team]['losses'] += 1

# === Load bonuses ===
coach_df = c_bon('data/coaches_2025.csv')
player_df = p_bon('data/players_2025.csv')
home_df = h_bon('data/home_2025.csv')

bonus_df = pd.merge(coach_df, player_df, on='team')
bonus_df = pd.merge(bonus_df, home_df, on='team')
bonus_df['Home_Elo_Bonus'] = bonus_df['home_bonus_z'] * 75

# --- Merge raw coach/player/home bonuses for home and away teams into schedule_df ---
schedule_df = schedule_df.merge(
    bonus_df[['team', 'coach_z', 'p_bonus_z', 'home_bonus_z']],
    left_on='home_team', right_on='team', how='left'
).rename(columns={
    'coach_z': 'home_coach_z',
    'p_bonus_z': 'home_p_bonus_z',
    'home_bonus_z': 'home_home_bonus_z'
}).drop(columns='team')

schedule_df = schedule_df.merge(
    bonus_df[['team', 'coach_z', 'p_bonus_z', 'home_bonus_z']],
    left_on='away_team', right_on='team', how='left'
).rename(columns={
    'coach_z': 'away_coach_z',
    'p_bonus_z': 'away_p_bonus_z',
    'home_bonus_z': 'away_home_bonus_z'
}).drop(columns='team')

# === Apply decay by week to preseason bonuses ===
schedule_df['decay'] = schedule_df['week'].apply(get_decay)

schedule_df['home_coach_z_decayed'] = schedule_df['home_coach_z'] * schedule_df['decay']
schedule_df['home_p_bonus_z_decayed'] = schedule_df['home_p_bonus_z'] * schedule_df['decay']
schedule_df['away_coach_z_decayed'] = schedule_df['away_coach_z'] * schedule_df['decay']
schedule_df['away_p_bonus_z_decayed'] = schedule_df['away_p_bonus_z'] * schedule_df['decay']

# === Recalculate ELO bonuses and base ELOs per game with decay applied ===
schedule_df['home_elo_bonus'] = 150 * (schedule_df['home_coach_z_decayed'] * 0.15 + schedule_df['home_p_bonus_z_decayed'] * 0.85)
schedule_df['home_elo'] = 1500 + schedule_df['home_elo_bonus']

schedule_df['away_elo_bonus'] = 150 * (schedule_df['away_coach_z_decayed'] * 0.15 + schedule_df['away_p_bonus_z_decayed'] * 0.85)
schedule_df['away_elo'] = 1500 + schedule_df['away_elo_bonus']

# Add home field advantage bonus (unchanged by decay)
schedule_df['home_elo_bonus'] += schedule_df['home_home_bonus_z'] * 30

# === Split played and unplayed AFTER merges and decay ===
played_games = schedule_df.dropna(subset=['home_score', 'away_score']).copy()
unplayed_mask = schedule_df['home_score'].isna() | schedule_df['away_score'].isna()
unplayed_games = schedule_df.loc[unplayed_mask].reset_index()

# === Calculate initial win probabilities and margins using decayed ELOs and bonuses ===
schedule_df['win_prob'], schedule_df['predicted_margin'] = zip(*schedule_df.apply(
    lambda row: calculate_win_prob(row['home_elo'], row['away_elo'], row['home_elo_bonus']),
    axis=1
))

# === Initialize ELO dict for teams (use original Adj_Elo for starting point) ===
bonus_df['base_bonus'] = (bonus_df['coach_z'] * 0.15) + (bonus_df['p_bonus_z'] * 0.85)
bonus_df['elo_bonus'] = 150 * bonus_df['base_bonus']
bonus_df['Base_Elo'] = 1500
bonus_df['Adj_Elo'] = bonus_df['elo_bonus'] + bonus_df['Base_Elo']

team_elos = dict(zip(bonus_df['team'], bonus_df['Adj_Elo']))

# === Update ELOs from played games using decayed home bonuses ===
for _, row in played_games.iterrows():
    h_team = row['home_team']
    a_team = row['away_team']
    h_score = row['home_score']
    a_score = row['away_score']
    h_bonus = row['home_elo_bonus']

    new_h_elo, new_a_elo = update_elo(
        team_elos[h_team], team_elos[a_team], h_score, a_score, home_bonus=h_bonus
    )
    team_elos[h_team] = new_h_elo
    team_elos[a_team] = new_a_elo

# === Predict unplayed games using updated ELOs and decayed bonuses ===
def predict_row(row):
    h_team = row['home_team']
    a_team = row['away_team']
    h_elo = team_elos.get(h_team, 1500)
    a_elo = team_elos.get(a_team, 1500)
    h_bonus = row['home_elo_bonus']
    return calculate_win_prob(h_elo, a_elo, h_bonus)

preds = unplayed_games.apply(predict_row, axis=1, result_type='expand')
schedule_df.loc[unplayed_games['index'], ['win_prob', 'predicted_margin']] = preds.values

# === Recreate unplayed_games to include new predictions ===
unplayed_games = schedule_df.loc[unplayed_mask].copy()

# === Add projected win/loss to records ===
for _, row in schedule_df.loc[unplayed_mask].iterrows():
    h_team = row['home_team']
    a_team = row['away_team']
    prob = row['win_prob']

    if pd.notna(prob):
        records[h_team]['proj_wins'] += prob
        records[h_team]['proj_losses'] += 1 - prob
        records[a_team]['proj_wins'] += 1 - prob
        records[a_team]['proj_losses'] += prob

# === Build standings DataFrame ===
standings_rows = []
for team, rec in records.items():
    standings_rows.append({
        'team': team,
        'conference': team_structure[team]['conference'],
        'division': team_structure[team]['division'],
        'wins': rec['wins'],
        'losses': rec['losses'],
        'proj_wins': round(rec['proj_wins'], 2),
        'proj_losses': round(rec['proj_losses'], 2)
    })

standings_df = pd.DataFrame(standings_rows)
standings_df = standings_df.sort_values(
    by=['conference', 'wins', 'proj_wins'],
    ascending=[True, False, False]
)
east_standings = standings_df[standings_df['conference'] == 'East'].sort_values(by=['wins', 'proj_wins'], ascending=[False, False]).reset_index(drop=True)
west_standings = standings_df[standings_df['conference'] == 'West'].sort_values(by=['wins', 'proj_wins'], ascending=[False, False]).reset_index(drop=True)

# === Generate and simulate crossover games ===
week_num = schedule_df['week'].max() + 1
crossover_games = []

for rank in range(len(east_standings)):
    if rank < len(west_standings):
        east_team = east_standings.loc[rank, 'team']
        west_team = west_standings.loc[rank, 'team']
        crossover_games.append({
            'week': week_num,
            'home_team': east_team,
            'away_team': west_team
        })

crossover_df = pd.DataFrame(crossover_games)

# Add ELOs and home bonuses to crossover games (no decay applied to these as it's postseason)
crossover_df = crossover_df.merge(
    bonus_df[['team', 'Adj_Elo', 'Home_Elo_Bonus']],
    left_on='home_team', right_on='team', how='left'
).rename(columns={'Adj_Elo': 'home_elo', 'Home_Elo_Bonus': 'home_elo_bonus'}).drop(columns='team')

crossover_df = crossover_df.merge(
    bonus_df[['team', 'Adj_Elo']],
    left_on='away_team', right_on='team', how='left'
).rename(columns={'Adj_Elo': 'away_elo'}).drop(columns='team')

# Predict win probabilities and margins for crossover
crossover_df['win_prob'], crossover_df['predicted_margin'] = zip(*crossover_df.apply(
    lambda row: calculate_win_prob(row['home_elo'], row['away_elo'], row['home_elo_bonus']),
    axis=1
))

# Add crossover predictions to projected standings
for _, row in crossover_df.iterrows():
    h_team = row['home_team']
    a_team = row['away_team']
    prob = row['win_prob']

    if pd.notna(prob):
        records[h_team]['proj_wins'] += prob
        records[h_team]['proj_losses'] += 1 - prob
        records[a_team]['proj_wins'] += 1 - prob
        records[a_team]['proj_losses'] += prob

# Optional: add crossover_df to schedule_df (for full tracking if needed)
schedule_df = pd.concat([schedule_df, crossover_df], ignore_index=True)

# === Rebuild standings to include crossover impact ===
standings_rows = []
for team, rec in records.items():
    standings_rows.append({
        'team': team,
        'conference': team_structure[team]['conference'],
        'division': team_structure[team]['division'],
        'wins': rec['wins'],
        'losses': rec['losses'],
        'proj_wins': round(rec['proj_wins'], 2),
        'proj_losses': round(rec['proj_losses'], 2)
    })

standings_df = pd.DataFrame(standings_rows)
standings_df = standings_df.sort_values(
    by=['conference', 'wins', 'proj_wins'],
    ascending=[True, False, False]
)

east_standings = standings_df[standings_df['conference'] == 'East'].sort_values(by=['wins', 'proj_wins'], ascending=[False, False]).reset_index(drop=True)
west_standings = standings_df[standings_df['conference'] == 'West'].sort_values(by=['wins', 'proj_wins'], ascending=[False, False]).reset_index(drop=True)

# === Print outputs ===
unplayed_games[['week', 'home_team', 'away_team', 'win_prob', 'predicted_margin']].head(10).to_csv('predictions.csv', index=False)

final_elos = pd.DataFrame.from_dict(team_elos, orient='index', columns=['Updated_Elo'])
final_elos.to_csv('powerratings.csv')


east_standings.to_csv('east_standings.csv', index=False)

west_standings.to_csv('west_standings.csv', index=False)
