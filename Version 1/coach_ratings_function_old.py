import pandas as pd


#def get_coach_bonus(csv_path):
    #coach_df = pd.read_csv(csv_path) #saves df with coaches data from csv

    #cols_to_numeric = ['wins', 'losses', 'playoff_wins', 'playoff_losses', 'playoff_app', 'experience']
    #for col in cols_to_numeric:
        #coach_df[col] = pd.to_numeric(coach_df[col], errors='coerce').fillna(0)

    #win_pct = []  

    #for index, row in coach_df.iterrows():
       # total_games = row['wins'] + row['losses']
       # if total_games != 0:
         #   win_pct.append(row['wins'] / total_games)
        #else:
         #   win_pct.append(0)
    #coach_df['win_%'] = win_pct

    #playoff_win_pct = []
    #for index, row in coach_df.iterrows():
        #total_playoff_games = row['playoff_wins'] + row['playoff_losses']
        #if total_playoff_games != 0:
          #  playoff_win_pct.append(row['playoff_wins'] / total_playoff_games)
       # else:
           # playoff_win_pct.append(0)
    #coach_df['playoff_win_%'] = playoff_win_pct

    #coach_df['playoff_appearances_rate'] = coach_df['playoff_app'] / 5 #playoff appearances rate
    #coach_df['experience_rate'] = coach_df['experience'].apply(lambda x: min(x, 20) / 20) #normalizes coach experience
    #coach_df['rating'] = (coach_df['experience_rate'] *.2) + (coach_df['playoff_appearances_rate'] * .25) + (coach_df['playoff_win_%'] * .25) + (coach_df['win_%'] * .3)

    #coach_df['coach_z'] = (coach_df['rating'] - coach_df['rating'].mean()) / coach_df['rating'].std() #standardizes the ratings on a normal distribution
    #return coach_df[['team', 'coach_name', 'coach_z']]
    


