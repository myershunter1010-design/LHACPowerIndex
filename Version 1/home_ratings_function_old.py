import pandas as pd

def get_home_adv (csv_path):
    home_df = pd.read_csv(csv_path)

    home_df['home_w_%'] = home_df['home_wins'] / home_df['home_games']
    home_df['avg_margin'] = home_df['total_home margin'] / home_df['home_games']

    home_df['home_%_z'] = (home_df['home_w_%'] - home_df['home_w_%'].mean()) / home_df['home_w_%'].std()
    home_df['avg_margin_z'] = (home_df['avg_margin'] - home_df['avg_margin'].mean()) / home_df['avg_margin'].std()

    home_df['home_bonus'] = (home_df['avg_margin_z'] * 0.6) + (home_df['home_%_z'] * 0.4)

    home_df['home_bonus_z'] = (home_df['home_bonus'] - home_df['home_bonus'].mean()) / home_df['home_bonus'].std()
    return home_df[['team', 'home_bonus_z']]
