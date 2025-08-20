
import gzip
import json

jsonfilename = "2025-08-19_282f3699-d0b6-4d2a-8c97-b13deaee3fdc.json.gz"

if __name__ == "__main__":
    data = []
    with gzip.open(jsonfilename, 'r') as fin:
        data = json.loads(fin.read().decode('utf-8'))

    print(data)
