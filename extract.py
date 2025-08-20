import requests
import datetime
import sqlite3
import base64
import pandas as pd
import sqlalchemy
# from json import loads, dumps
import gzip
import json
import uuid
from copy import deepcopy
from checkpoint_manager import *

# CHECKPOINT_BASE_PATH = "checkpoints/"

class Extract:

    def __init__(self, **kwargs):
        # self._start_ts = kwargs.get('_start_ts', None)
        self.url = kwargs.get('url', None)
        self.headers = kwargs.get('headers', {})
        self.checkpoint_ts = None
        self.filename = None
        self.checkpoint_manager = CheckpointManager(f"checkpoint.json")

    def extraction_window(self, last_checkpoint = None) -> int:

        # If there isnt any checkpoint
        if not last_checkpoint:

            today = datetime.datetime.now()
            yesterday = today - datetime.timedelta(days=1)
            epoch = datetime.datetime.fromtimestamp(0)
            delta = yesterday - epoch

            print('delta', delta)
            print('delta.seconds', delta.seconds)
            time_window_unix_ts = int(delta.seconds * 1000)
        
        else:
            time_window_unix_ts = None

        return time_window_unix_ts
    
    def build_url_with_params(self):

        last_checkpoint = self.checkpoint_manager.get_last_checkpoint()

        checkpoint_ts = self.extraction_window(last_checkpoint)


        if checkpoint_ts is None:
            return self.url
        self.url = f"{self.url}{checkpoint_ts}"

        return self.url


    def handle_request(self):

        self.url = self.build_url_with_params()
        print("self.url", self.url)

        try:
            req = requests.get(url=self.url,
                                headers=self.headers)

            response = req.json()

            # print(response)

            batch_id = str(uuid.uuid4())
            load_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            load_at_date = datetime.datetime.now().strftime("%Y-%m-%d")

            now_ts = datetime.datetime.now()
            epoch = datetime.datetime.fromtimestamp(0)
            delta = now_ts - epoch

            new_checkpoint_ts = int(delta.seconds * 1000)
            

            self.filename = f"{load_at_date}_{batch_id}.json.gz"

            print("self.filename", self.filename)

            self.checkpoint_manager.append_checkpoint(filename=self.filename, checkpoint_timestamp=new_checkpoint_ts)

            data = {
                'batch_id': batch_id,
                'load_at': load_at,
                'checkpoint_ts': new_checkpoint_ts,
                'response': response
            }

            with gzip.open(self.filename, 'w') as fout:
                fout.write(json.dumps(data).encode('utf-8'))  
            
        except Exception as e:
            print("Failed to extract data from API. Check log for details", e)


