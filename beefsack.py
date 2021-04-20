import datetime
import pandas as pd
import constants

class Beefsack:
    """retrieve today's beefsack data from github"""
    def __init__(self,date):
        self.start_date = date

    def get_data(self):
        """public method to get data for the given start date"""
        return self.__get_data_for_date(self.start_date)

    def __get_data_for_date(self,request_date):
        """private method used for recursion in case today's file has not been published"""
        try:
            print(f"getting data for {request_date}")
            my_date = request_date.strftime("%Y-%m-%d")
            data = pd.read_csv(constants.beefSackUrl+my_date+".csv")
            data = data[data.Average >= constants.minRating]
            data = data[data.Rank <= constants.maxRank]
            if data.size == 0:
                raise IOError(f"{request_date} contains no data")
            return data
        except IOError:
            print(f"No data for {request_date}")
            new_date = request_date - datetime.timedelta(days=1)
            self.__get_data_for_date(new_date)
            return data
        #never get here.  makes the linter shut up
        return data
