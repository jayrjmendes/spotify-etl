
import requests
import datetime
import sqlite3
import base64
import pandas as pd
import sqlalchemy
from json import loads, dumps
import uuid
from copy import deepcopy
import os
from extract import *

def load_env_file(path=".env"):
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                os.environ.setdefault(key, value)

load_env_file()

CLIENT_ID = os.environ.get('CLIENT_ID')
CLIENT_SECRET  = os.environ.get('CLIENT_SECRET')
DATABASE_LOCATION  = os.environ.get('DATABASE_LOCATION')
TOKEN  = os.environ.get('TOKEN')
BASE_PATH  = os.environ.get('BASE_PATH')

def data_check(df: pd.DataFrame)-> bool:
    """"
    Checks the Data Frame infos, keys and constraints.

    Args:
        df (pd.Dataframe): Pandas DataFrame to be checked.

    Returns:
        bool: True if the dataframe pass all the checks.
        False otherwise.
    """
    
    if df.empty:
        print("No songs downloaded. Finishing the execution.")
        return False

    if not pd.Series(df['played_at']).is_unique:
        print(pd.Series(df['played_at']))
        raise Exception('Primary key is not unique')
        


    if df.isnull().values.any():
        raise Exception('Invalid data.')
    
    now = datetime.datetime.now(datetime.timezone.utc)
    
    yesterday = (now - datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    timestamps = df['played_at'].to_list()

    for tmstp in timestamps:
        played_at = datetime.datetime.strptime(tmstp, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc)
        
        if played_at <= yesterday:
            raise Exception('At least one track does not come from within the last 24 hours.')

    return True


# def handle_request(req: requests.Response) -> dict:
#     print("Request: ", req)
#     print("Request json: ", req.json())

#     data = {}

#     result = {}

#     result.setdefault('success', False)
#     result.setdefault('response', {})

#     # failure:
#     # result.setdefault('success', False)



#     try:
#         data = req.json()
#         # if not 
#         # result.update()
#     except:
#         raise Exception('Unable to parse data.')

#     return data


if __name__ == '__main__':



    # extraction_window = 

    headers = {
        "Accept":"application/json",
        "Content-Type":"application/json",
        "Authorization": f"Bearer {TOKEN}",
    }

    # _start_ts = yesterday_unix_ts

    print("TOKEN", TOKEN)
    print("BASE_PATH", BASE_PATH)

    url_recent_tracks = f'{BASE_PATH}player/recently-played?after='

    params = {
        'headers': headers,
        'url': url_recent_tracks,
    }


    extract = Extract(**params)
    extract.handle_request()
    print('ohmagad')
    
    while False:

        # print(url_recent_tracks)
        # req = requests.get(url_recent_tracks,
        #                     headers=headers)
        

        schema_definition = {
            'id':'',
            'duration_ms':'',
            'popularity':'',
            'played_at':'',
            'artist':'',
            'song_name':''
        }

        tracks_dict = []
        
        data = req.json()
        print('data', data)
        for track in data.get('items', []):
            schema = deepcopy(schema_definition)
            schema['id']            = track['track']['id']
            schema['duration_ms']   = track['track']['duration_ms']
            schema['popularity']    = track['track']['popularity']
            schema['played_at']     = track['played_at']
            schema['timestamp']     = track['played_at'][0:10]
            schema['artist']        = track['track']['album']['artists'][0]['name']
            schema['song_name']     = track['track']['name']
            print("Played at: ",track['played_at'])
            tracks_dict.append(schema)
            
        columns = list(schema.keys())
        tracks_df = pd.DataFrame(tracks_dict, columns=columns)

        if data_check(tracks_df):
            print('All checks passed. Data is valid. Proceed to Load Stage.')
        else: 
            print('Something is wrong with the data. Check the load.')


        engine = sqlalchemy.create_engine(DATABASE_LOCATION)
        conn = sqlite3.connect('my_tracks.sqlite')
        cursor = conn.cursor()

        sql_query = """
        CREATE TABLE IF NOT EXISTS my_tracks (
            id              VARCHAR(200),
            duration_ms     VARCHAR(200),
            popularity      VARCHAR(200),
            played_at       VARCHAR(200),
            timestamp       VARCHAR(200),
            artist          VARCHAR(200),
            song_name       VARCHAR(200),
            CONSTRAINT  pk_constraint PRIMARY KEY (played_at)
        )
        """

        cursor.execute(sql_query)

        print("Opened database successfully")

        try:
            tracks_df.to_sql('my_tracks', engine, index=False, if_exists='append')
        except:
            print('Data already exists on the Database.')


        conn.close()
        print('Connection Closed Successfully')

    # // TODO:
    # - checkpoint
    # classes e ETL formatting
    # upgrade data types
    # handle default response