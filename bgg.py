import requests
import xmltodict
import pandas as pd
from decimal import Decimal
import constants
import time
import json

class BoardGameGeekGames:
    def __init__(self,game_ids):
     self.game_ids = game_ids

    def __calculatePolls(self,pollJson):
        try:
            playerIndex = constants.numPlayers - 1
            totalVotes =  Decimal(pollJson["@totalvotes"])
            playerBest = Decimal(pollJson["results"][playerIndex]["result"][0]["@numvotes"])
            playerRecommended =Decimal(pollJson["results"][playerIndex]["result"][1]["@numvotes"])
            if round((playerBest+playerRecommended)/totalVotes*100,2) > 50.0:
                return True
            return False
        except:
            pass

    def __findData(self,inputJson):
        rows_list = []
        for game in inputJson["items"]["item"]:
            #print(json.dumps(json.loads(json.dumps(game)),indent=4, sort_keys=True))
            try:
                game_id = int(game["@id"])
            except:
                game_id = 0
            try:
                name = game["name"][0]["@value"]
            except:
                name = 'Unknown'
            try:
                thumbnail = game["thumbnail"]
            except:
                thumbnail = ''
            try:
                year_published = game["yearpublished"]["@value"]
            except:
                year_published = 0
            try:
                playingTime = game["playingtime"]["@value"]
            except:
                playingTime = 0
            try:
                userRating = round(Decimal(game["statistics"]["ratings"]["average"]["@value"]),2)
            except:
                userRating = 10.0
            try:
                rank = game["statistics"]["ratings"]["ranks"]["rank"][0]["@value"]
            except:
                rank = 0
            try:
                weight = round(Decimal(game["statistics"]["ratings"]["averageweight"]["@value"]),2)
            except:
                weight = 6.0
            try:
                BestorRecommended = self.__calculatePolls(game["poll"][0])
            except:
                BestorRecommended = True
            rowDictionary = {"Rank":rank,
                            "ID":game_id,
                            "Name":name,
                            "Year Published":year_published,
                            "Playing Time":playingTime,
                            "User Rating":userRating,
                            "Weight":weight,
                            "BestorRecommended":BestorRecommended,
                            "Thumbnail":thumbnail}
            rows_list.append(rowDictionary)
        return pd.DataFrame(rows_list)

    def getData(self):
        response = requests.get(constants.games_url+str(self.game_ids)+"&stats=1")
        if response.status_code == 200:
            return self.__findData(xmltodict.parse(response.content))
        else:
            print(f"except in getData  status_code: {response.status_code}")
        return pd.DataFrame([])
        
class BoardGameGeekCollection:

    def __init__(self,username):
        self.userName = username
        self.games_collection = []
    
    def __findData(self,inputJson):
        itemsCollection = inputJson["items"]["item"]
        for item in itemsCollection:
            self.games_collection.append(item["name"]["#text"])

          
    def getData(self):
        response = requests.get(constants.collection_url+self.userName+"&own=1")
        if response.status_code == 200:
            self.__findData(xmltodict.parse(response.content))
        elif response.status_code == 429:
            print(f"upset them {self.userName}")
            time.sleep(10)
            self.getData()