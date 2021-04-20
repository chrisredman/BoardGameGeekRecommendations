"""Retrieves list of game ids from beefsack, parses them against bggXMLAPI2, creates HTML file"""
import datetime
import pandas as pd
import numpy as np
import bgg
import beefsack
import constants

sourceData = beefsack.Beefsack(datetime.date.today())
masterFrame = sourceData.get_data()
collection = bgg.BoardGameGeekCollection(constants.user_name)
collection.getData()

for game in collection.games_collection:
    masterFrame.drop(masterFrame[masterFrame["Name"]==game].index,inplace=True)
 
ids = masterFrame['ID'].values.tolist()

games = bgg.BoardGameGeekGames(ids)
detailFrame = games.getData()

detailFrame.drop(detailFrame[detailFrame["BestorRecommended"]==False].index,inplace=True)
detailFrame.drop(detailFrame[detailFrame["Weight"]<constants.minComplexity].index,inplace=True)
detailFrame.drop(detailFrame[detailFrame["Weight"]>constants.maxComplexity].index,inplace=True)
detailFrame.drop(detailFrame[detailFrame["User Rating"]<constants.minRating].index,inplace=True)

outputFrame = pd.merge(detailFrame,masterFrame[['ID','URL']],left_on=['ID'],right_on=['ID'],how='inner')

unknownTitles = outputFrame.index[outputFrame['Name']=='Unknown'].tolist()

for i in unknownTitles:
     outputFrame.at[i,'Name'] = ' '+str(outputFrame.at[i,'URL']).replace(str(outputFrame.at[i,'ID']),"")
     outputFrame.at[i,'Name'] = outputFrame.at[i,'Name'].replace("boardgame","")
     outputFrame.at[i,'Name'] = outputFrame.at[i,'Name'].replace("/","")
     outputFrame.at[i,'Name'] = outputFrame.at[i,'Name'].replace("-"," ")
     

outputFrame['Thumbnail'] = "<img src=\""+outputFrame['Thumbnail']+"\">"
outputFrame['Name'] = "<a href=\"https://boardgamegeek.com"+outputFrame["URL"]+"\">"+outputFrame['Name']+"</a>"

del outputFrame['BestorRecommended']
del outputFrame['URL']
del outputFrame['ID']
 



outputFrame.to_csv(constants.outputDirectory+datetime.date.today().strftime("%Y-%m-%d")+".csv"
                   ,index=False,encoding="utf-8")
#html version
html = outputFrame.to_html(index=False,justify='center')
html = html.replace("&lt;","<")
html = html.replace("&gt;",">")
html = html.replace("<td><img","<td align=\"center\"><img")
html = html.replace(">/boardgame/","")
html =  html.encode('utf8')
text_file = open(constants.outputDirectory+datetime.date.today().strftime("%Y-%m-%d")+".html", "wb")
text_file.write(html)
text_file.close()
