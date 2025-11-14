import pandas as pd

def get_player_bonus(csv_path):
    player_df = pd.read_csv(csv_path) #reads the csv and saves as player_df

    player_df['ret_pasy_%'] = player_df['ret_pass_yds'] / player_df['pass_yds']
    player_df['ret_pastd_%'] = player_df['ret_pass_tds'] / player_df['pass_tds']
    player_df['ret_rec_%'] = player_df['ret_rec'] / player_df['rec']
    player_df['ret_rushy_%'] = player_df['ret_rush_yds'] / player_df['rush_yds']
    player_df['ret_rusht_%'] = player_df['ret_rush_tds'] / player_df['rush_tds']
    player_df['ret_turnover_%'] = player_df['ret_turnovers'] / player_df['turnovers']

    col_to_stand = ['ret_pass_yds', 'ret_rush_yds',
                    'ret_rec', 'ret_pass_tds', 'ret_rush_tds',
                    'ret_turnovers', 'pts', 'pts_all', 'ret_pasy_%',
                    'ret_pastd_%', 'ret_rec_%', 'ret_rushy_%' ,
                    'ret_rusht_%', 'ret_turnover_%']

    for col in col_to_stand:
        mean = player_df[col].mean()
        std = player_df[col].std()
        z_col = col + '_z'
        player_df[z_col] = (player_df[col] - mean) / std

    player_df['pass_off_rat'] = (player_df['ret_pass_yds_z'] * 0.55) + (player_df['ret_rec_z'] * 0.15) + (player_df['ret_pass_tds_z'] * .3)
    player_df['rush_off_rat'] = (player_df['ret_rush_yds_z'] * 0.65) + (player_df['ret_rush_tds_z'] * .35)
    player_df['def_rat'] = (player_df['ret_turnovers_z'] * .25) + ((player_df['pts_all_z'] * -1) * .75)

    player_df['off_rat'] = (player_df['pass_off_rat'] * .5) + (player_df['rush_off_rat'] * .5)

    player_df['p_bonus'] = (player_df['off_rat'] * .5) + (player_df['def_rat'] * .5)

    player_df['p_bonus_z'] = (player_df['p_bonus'] - player_df['p_bonus'].mean()) / player_df['p_bonus'].std()
    return player_df[['team', 'p_bonus_z']]
